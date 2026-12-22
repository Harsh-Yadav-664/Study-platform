"use server";

import { createHash } from "node:crypto";
import { z } from "zod";
import { getTopicRaw } from "@/content/roadmap";
import { t } from "@/lib/i18n";
import { getLang } from "@/lib/i18n/server";
import { isLlmConfigured, llmComplete, MAX_OUTPUT_TOKENS } from "@/server/coach/llm";
import {
  buildTranslatePrompt,
  checkTranslation,
  chunkMarkdown,
  protectCodeBlocks,
  restoreCodeBlocks,
  TRANSLATE_HINDI_SYSTEM_PROMPT,
} from "@/server/coach/translatePrompt";
import * as store from "@/server/learner/store";
import { ActionError, requireUser, run, type ActionResult } from "./guard";

/* Translations are the same for everyone, so they are kept in memory (lost on restart, which is fine). */
const CACHE_CAP = 300;
const cache = new Map<string, string>();
const inFlight = new Map<string, Promise<Translated>>();
const PARALLEL = 3;

interface Translated {
  markdown: string;
  model: string;
  tokensIn: number;
  tokensOut: number;
  calls: number;
}

function remember(key: string, markdown: string) {
  cache.delete(key);
  cache.set(key, markdown);
  while (cache.size > CACHE_CAP) {
    const oldest = cache.keys().next().value;
    if (oldest === undefined) break;
    cache.delete(oldest);
  }
}

class TranslateFailed extends Error {
  constructor(readonly totals: Translated) {
    super("translation failed its checks");
  }
}

/** Cost log like the coach's: model and tokens, never the text. */
async function logUsage(userId: string, topicId: string, depth: string, r: Translated, ok: boolean) {
  if (r.calls === 0) return;
  console.info(`[ai] translate topic=${topicId} depth=${depth} ok=${ok} model=${r.model} calls=${r.calls} in=${r.tokensIn} out=${r.tokensOut}`);
  try {
    await store.logCoachMessage({
      userId,
      role: "assistant",
      content: `[translate hi${ok ? "" : ", rejected"}] ${topicId} ${depth}`,
      model: r.model,
      tokensIn: r.tokensIn,
      tokensOut: r.tokensOut,
    });
  } catch {
    // the answer stands even if the log write fails
  }
}

/** One part of the lesson: ask, check, ask once more if the check fails. */
async function translateChunk(title: string, chunk: string, totals: Translated): Promise<string> {
  for (let attempt = 0; attempt < 2; attempt++) {
    const reply = await llmComplete({
      system: TRANSLATE_HINDI_SYSTEM_PROMPT,
      prompt: buildTranslatePrompt(title, chunk),
      maxTokens: MAX_OUTPUT_TOKENS,
      temperature: 0.2,
    });
    if (!reply) continue;
    totals.calls++;
    totals.model = reply.model;
    totals.tokensIn += reply.tokensIn ?? 0;
    totals.tokensOut += reply.tokensOut ?? 0;
    const checked = checkTranslation(chunk, reply.text);
    if (checked.ok) return checked.text;
    console.warn(`[ai] translate check failed (${checked.reason}), attempt ${attempt + 1}`);
  }
  throw new TranslateFailed(totals);
}

async function translateMarkdown(title: string, source: string): Promise<Translated> {
  const { text, blocks } = protectCodeBlocks(source);
  const chunks = chunkMarkdown(text);
  const totals: Translated = { markdown: "", model: "", tokensIn: 0, tokensOut: 0, calls: 0 };
  const out: string[] = new Array(chunks.length);
  let next = 0;
  let failed = false;
  // A few parts at a time: quicker than one by one, gentle on the provider's rate limit. One bad part stops the rest.
  await Promise.all(
    Array.from({ length: Math.min(PARALLEL, chunks.length) }, async () => {
      while (!failed && next < chunks.length) {
        const i = next++;
        try {
          out[i] = await translateChunk(title, chunks[i], totals);
        } catch (err) {
          failed = true;
          throw err;
        }
      }
    })
  );
  totals.markdown = restoreCodeBlocks(out.join("\n\n"), blocks);
  return totals;
}

const schema = z.object({
  topicId: z.string().min(1).max(80),
  depth: z.enum(["brief", "deep"]),
});

/** Hindi version of a topic's Brief or In depth text, made by the configured AI model. Code stays as it is. */
export async function translateTopic(input: z.infer<typeof schema>): Promise<ActionResult<{ markdown: string }>> {
  return run(async () => {
    const user = await requireUser("translate", 6);
    const { topicId, depth } = schema.parse(input);
    const topic = getTopicRaw(topicId);
    if (!topic) throw new ActionError("Unknown topic.", "invalid");
    const lang = await getLang();
    if (!isLlmConfigured()) throw new ActionError(t(lang, "speech.translateNeedsKey"), "unavailable");

    const source = depth === "brief" ? topic.brief : topic.deep;
    const hash = createHash("sha256").update(source).digest("hex").slice(0, 16);
    const key = `${topicId}:${depth}:hi:${hash}`;
    const hit = cache.get(key);
    if (hit) return { markdown: hit };

    let job = inFlight.get(key);
    const mine = !job;
    if (!job) {
      job = translateMarkdown(topic.title, source);
      inFlight.set(key, job);
    }
    let result: Translated;
    try {
      result = await job;
    } catch (err) {
      if (err instanceof TranslateFailed) {
        if (mine) await logUsage(user.id, topicId, depth, err.totals, false);
        throw new ActionError(t(lang, "speech.translateFailed"), "unavailable");
      }
      throw err;
    } finally {
      if (mine) inFlight.delete(key);
    }
    if (!mine) return { markdown: result.markdown };

    remember(key, result.markdown);
    await logUsage(user.id, topicId, depth, result, true);
    return { markdown: result.markdown };
  });
}
