import { describe, expect, it, vi } from "vitest";
import {
  buildRequest,
  claudeTakesEffort,
  classify,
  estimateCostUsd,
  keyHint,
  llmComplete,
  llmCompleteOrThrow,
  LlmError,
  parseResponse,
  redact,
  resolveLlmConfig,
  type LlmConfig,
} from "@/server/coach/llm";
import { aiDailyLimit, askCoach, builtInCoach } from "@/server/coach";
import { ALL_PACKS } from "@/content/registry";
import type { Item } from "@/content/schema";

const KEY = "AIzaSyTESTKEY_abcdefghijklmnopqrstuvw1234";
const args = { system: "Be brief.", prompt: "Hi", maxTokens: 100, temperature: 0.4 };

const cfg = (provider: LlmConfig["provider"], model: string, extra: Partial<LlmConfig> = {}): LlmConfig => ({
  provider,
  model,
  apiKey: KEY,
  ...extra,
});

type Body = Record<string, unknown>;
const body = (b: unknown) => b as Body;

/** A fetch stub that records calls and answers from a list. Never touches the network. */
function fakeFetch(...replies: Array<{ status: number; json?: unknown; text?: string; headers?: Record<string, string> }>) {
  const calls: { url: string; init: RequestInit }[] = [];
  let i = 0;
  const impl = (async (url: string | URL | Request, init?: RequestInit) => {
    calls.push({ url: String(url), init: init ?? {} });
    const r = replies[Math.min(i++, replies.length - 1)];
    const payload = r.text ?? JSON.stringify(r.json ?? {});
    return new Response(payload, { status: r.status, headers: { "content-type": "application/json", ...(r.headers ?? {}) } });
  }) as typeof fetch;
  return { impl, calls };
}

describe("resolveLlmConfig", () => {
  it("is built-in with nothing set", () => {
    expect(resolveLlmConfig({})).toEqual({ ok: false, provider: "built-in", reason: null });
  });

  it("takes AI_API_KEY for any provider and fills the default model", () => {
    const r = resolveLlmConfig({ AI_PROVIDER: "gemini", AI_API_KEY: KEY });
    expect(r.ok && r.config.model).toMatch(/^gemini-/);
    expect(r.ok && r.config.apiKey).toBe(KEY);
  });

  it("still reads the older per-provider key names", () => {
    const r = resolveLlmConfig({ AI_PROVIDER: "groq", GROQ_API_KEY: "gsk_x" });
    expect(r.ok && r.config.apiKey).toBe("gsk_x");
  });

  it("explains a missing key and an unknown provider", () => {
    const missing = resolveLlmConfig({ AI_PROVIDER: "anthropic" });
    expect(!missing.ok && missing.reason).toMatch(/AI_API_KEY/);
    const unknown = resolveLlmConfig({ AI_PROVIDER: "gemni" });
    expect(!unknown.ok && unknown.reason).toMatch(/not one of/);
  });

  it("needs a base URL and model for openai-compatible, but no key", () => {
    expect(resolveLlmConfig({ AI_PROVIDER: "openai-compatible", AI_MODEL: "m" }).ok).toBe(false);
    const r = resolveLlmConfig({ AI_PROVIDER: "openai-compatible", AI_MODEL: "m", AI_BASE_URL: "http://127.0.0.1:11434/v1/" });
    expect(r.ok && r.config.baseUrl).toBe("http://127.0.0.1:11434/v1");
  });

  it("lets AI_MODEL override the default", () => {
    const r = resolveLlmConfig({ AI_PROVIDER: "openai", AI_API_KEY: "sk-x", AI_MODEL: "gpt-5-mini" });
    expect(r.ok && r.config.model).toBe("gpt-5-mini");
  });
});

describe("buildRequest", () => {
  it("gemini: key in the x-goog-api-key header, never in the URL", () => {
    const req = buildRequest(cfg("gemini", "gemini-2.5-flash-lite"), args);
    expect(req.url).toBe("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent");
    expect(req.url).not.toContain(KEY);
    expect(req.headers["x-goog-api-key"]).toBe(KEY);
    const b = body(req.body);
    expect(b.systemInstruction).toEqual({ parts: [{ text: "Be brief." }] });
    expect(b.contents).toEqual([{ role: "user", parts: [{ text: "Hi" }] }]);
    const gc = b.generationConfig as Body;
    expect(gc.temperature).toBe(0.4);
    expect(gc.thinkingConfig).toEqual({ thinkingBudget: 0 });
  });

  it("gemini 3+ flash-lite: no temperature, minimal thinking level", () => {
    const gc = body(buildRequest(cfg("gemini", "gemini-3.5-flash-lite"), args).body).generationConfig as Body;
    expect(gc.temperature).toBeUndefined();
    expect(gc.thinkingConfig).toEqual({ thinkingLevel: "minimal" });
  });

  it("gemini 3+ other models: low thinking level", () => {
    const gc = body(buildRequest(cfg("gemini", "gemini-3.8-flash"), args).body).generationConfig as Body;
    expect(gc.temperature).toBeUndefined();
    expect(gc.thinkingConfig).toEqual({ thinkingLevel: "low" });
  });

  it("anthropic: x-api-key and anthropic-version headers, no sampling params", () => {
    const req = buildRequest(cfg("anthropic", "claude-haiku-5-5"), args);
    expect(req.url).toBe("https://api.anthropic.com/v1/messages");
    expect(req.headers["x-api-key"]).toBe(KEY);
    expect(req.headers["anthropic-version"]).toMatch(/^\d{4}-\d{2}-\d{2}$/);
    expect(req.headers.Authorization).toBeUndefined();
    const b = body(req.body);
    expect(b.system).toBe("Be brief.");
    expect(b.messages).toEqual([{ role: "user", content: "Hi" }]);
    expect(b.temperature).toBeUndefined();
    expect(b.output_config).toEqual({ effort: "low" });
    expect(b.max_tokens).toBeGreaterThan(100);
  });

  it("anthropic: effort only on models that take it", () => {
    expect(claudeTakesEffort("claude-haiku-4-5")).toBe(false);
    expect(claudeTakesEffort("claude-sonnet-4-5")).toBe(false);
    expect(claudeTakesEffort("claude-sonnet-4-20250514")).toBe(false);
    expect(claudeTakesEffort("claude-3-5-haiku-latest")).toBe(false);
    expect(claudeTakesEffort("claude-opus-4-5")).toBe(true);
    expect(claudeTakesEffort("claude-sonnet-4-6")).toBe(true);
    expect(claudeTakesEffort("claude-haiku-5-5")).toBe(true);
    expect(claudeTakesEffort("claude-fable-5-2")).toBe(true);
    expect(body(buildRequest(cfg("anthropic", "claude-haiku-4-5"), args).body).output_config).toBeUndefined();
  });

  it("openai: bearer auth, max_completion_tokens; reasoning models get no temperature", () => {
    const req = buildRequest(cfg("openai", "gpt-4o-mini"), args);
    expect(req.url).toBe("https://api.openai.com/v1/chat/completions");
    expect(req.headers.Authorization).toBe(`Bearer ${KEY}`);
    const b = body(req.body);
    expect(b.max_completion_tokens).toBe(100);
    expect(b.max_tokens).toBeUndefined();
    expect(b.temperature).toBe(0.4);
    expect(b.messages).toEqual([
      { role: "system", content: "Be brief." },
      { role: "user", content: "Hi" },
    ]);
    const r = body(buildRequest(cfg("openai", "gpt-5-mini"), args).body);
    expect(r.temperature).toBeUndefined();
    expect(r.reasoning_effort).toBe("low");
  });

  it("groq and openai-compatible use their own base URLs", () => {
    expect(buildRequest(cfg("groq", "llama-3.3-70b-versatile"), args).url).toBe("https://api.groq.com/openai/v1/chat/completions");
    const compat = buildRequest(cfg("openai-compatible", "m", { baseUrl: "https://openrouter.ai/api/v1" }), args);
    expect(compat.url).toBe("https://openrouter.ai/api/v1/chat/completions");
    expect(body(compat.body).max_tokens).toBe(100);
  });

  it("caps output tokens whatever the caller asks", () => {
    const b = body(buildRequest(cfg("groq", "x"), { ...args, maxTokens: 999_999 }).body);
    expect(b.max_tokens).toBe(1024);
  });
});

describe("parseResponse", () => {
  it("gemini: joins visible text, skips thoughts, counts thinking as output", () => {
    const r = parseResponse(cfg("gemini", "gemini-2.5-flash-lite"), {
      candidates: [{ content: { parts: [{ text: "plan", thought: true }, { text: "Hello" }, { text: " there" }] } }],
      usageMetadata: { promptTokenCount: 12, candidatesTokenCount: 5, thoughtsTokenCount: 3 },
      modelVersion: "gemini-2.5-flash-lite",
    });
    expect(r).toMatchObject({ text: "Hello there", tokensIn: 12, tokensOut: 8, model: "gemini-2.5-flash-lite" });
  });

  it("anthropic: text blocks only, usage from the usage object", () => {
    const r = parseResponse(cfg("anthropic", "claude-haiku-5-5"), {
      model: "claude-haiku-5-5",
      content: [{ type: "thinking", thinking: "" }, { type: "text", text: "Hi!" }],
      stop_reason: "end_turn",
      usage: { input_tokens: 20, output_tokens: 7 },
    });
    expect(r).toMatchObject({ text: "Hi!", tokensIn: 20, tokensOut: 7, model: "claude-haiku-5-5" });
  });

  it("anthropic: a refusal is an error, not an empty hint", () => {
    expect(() => parseResponse(cfg("anthropic", "claude-haiku-5-5"), { stop_reason: "refusal", content: [] })).toThrow(LlmError);
  });

  it("openai-style: message content and usage", () => {
    const r = parseResponse(cfg("openai", "gpt-4o-mini"), {
      model: "gpt-4o-mini-2024-07-18",
      choices: [{ message: { role: "assistant", content: " 3 " } }],
      usage: { prompt_tokens: 9, completion_tokens: 2 },
    });
    expect(r).toEqual({ text: "3", model: "gpt-4o-mini-2024-07-18", tokensIn: 9, tokensOut: 2 });
  });

  it("openai-compatible: content parts and inline <think> are handled", () => {
    const r = parseResponse(cfg("openai-compatible", "m"), {
      choices: [{ message: { content: [{ type: "text", text: "<think>hmm</think>Answer" }] } }],
    });
    expect(r.text).toBe("Answer");
  });

  it("throws 'empty' when there is no text", () => {
    try {
      parseResponse(cfg("groq", "x"), { choices: [{ message: { content: null, refusal: "no" } }] });
      expect.unreachable();
    } catch (e) {
      expect(e).toBeInstanceOf(LlmError);
      expect((e as LlmError).kind).toBe("empty");
    }
  });
});

describe("errors", () => {
  it("maps status codes and provider messages to plain kinds", () => {
    expect(classify(401)).toBe("auth");
    expect(classify(403)).toBe("auth");
    expect(classify(429)).toBe("rate");
    expect(classify(404)).toBe("model");
    expect(classify(503)).toBe("server");
    expect(classify(400, "API key not valid. Please pass a valid API key.")).toBe("auth");
    expect(classify(400, "The model `llama-2` has been decommissioned")).toBe("model");
    expect(classify(400, "max_tokens too large")).toBe("bad-request");
  });

  it("a Gemini bad-key 400 comes back as 'auth' with the key removed", async () => {
    const { impl } = fakeFetch({ status: 400, json: { error: { code: 400, message: `API key not valid: ${KEY}`, status: "INVALID_ARGUMENT" } } });
    const err = await llmCompleteOrThrow(args, { env: { AI_PROVIDER: "gemini", AI_API_KEY: KEY }, fetchImpl: impl }).catch((e: unknown) => e);
    expect(err).toBeInstanceOf(LlmError);
    expect((err as LlmError).kind).toBe("auth");
    expect((err as LlmError).message).not.toContain(KEY);
  });

  it("retries once on 429, then succeeds", async () => {
    const { impl, calls } = fakeFetch(
      { status: 429, json: { error: { message: "slow down" } } },
      { status: 200, json: { choices: [{ message: { content: "ok" } }], usage: { prompt_tokens: 1, completion_tokens: 1 } } }
    );
    const r = await llmCompleteOrThrow(args, { env: { AI_PROVIDER: "groq", AI_API_KEY: "gsk_test" }, fetchImpl: impl, retryDelayMs: 1 });
    expect(r?.text).toBe("ok");
    expect(calls).toHaveLength(2);
    expect(calls[0].init.method).toBe("POST");
  });

  it("gives up after the retry with a 'rate' error", async () => {
    const { impl, calls } = fakeFetch({ status: 429, json: { error: { message: "quota" } } });
    const err = await llmCompleteOrThrow(args, { env: { AI_PROVIDER: "groq", AI_API_KEY: "gsk_test" }, fetchImpl: impl, retryDelayMs: 1 }).catch(
      (e: unknown) => e
    );
    expect((err as LlmError).kind).toBe("rate");
    expect(calls).toHaveLength(2);
  });

  it("times out with a 'timeout' error", async () => {
    const hang = ((_url: string | URL | Request, init?: RequestInit) =>
      new Promise((_, reject) => init?.signal?.addEventListener("abort", () => reject(new Error("aborted"))))) as typeof fetch;
    const err = await llmCompleteOrThrow(args, { env: { AI_PROVIDER: "groq", AI_API_KEY: "gsk_test" }, fetchImpl: hang, timeoutMs: 20 }).catch(
      (e: unknown) => e
    );
    expect((err as LlmError).kind).toBe("timeout");
  });

  it("llmComplete never throws and returns null on failure", async () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => undefined);
    const { impl } = fakeFetch({ status: 401, json: { error: { message: "bad key" } } });
    expect(await llmComplete(args, { env: { AI_PROVIDER: "openai", AI_API_KEY: "sk-test" }, fetchImpl: impl })).toBeNull();
    expect(String(warn.mock.calls[0]?.[0])).not.toContain("sk-test");
    warn.mockRestore();
  });

  it("returns null without calling anything when built-in", async () => {
    const { impl, calls } = fakeFetch({ status: 200 });
    expect(await llmCompleteOrThrow(args, { env: {}, fetchImpl: impl })).toBeNull();
    expect(calls).toHaveLength(0);
  });
});

describe("redact and keyHint", () => {
  it("never leaks a key", () => {
    const keys = [KEY, "sk-proj-abcdefghijklmnopqrstuvwxyz0123", "gsk_abcdefghijklmnopqrstuvwxyz", "sk-ant-api03-abcdefghijklmnop"];
    for (const k of keys) expect(redact(`oops ${k} here`)).not.toContain(k);
    expect(redact("my key is shortkey9", ["shortkey9"])).not.toContain("shortkey9");
    expect(redact("plain words stay")).toBe("plain words stay");
  });

  it("shows only the last 4 characters", () => {
    expect(keyHint(KEY)).toBe("...1234");
    expect(keyHint("short")).toBe("(set)");
  });
});

describe("cost", () => {
  it("uses the price table, the env override, or 0", () => {
    expect(estimateCostUsd("gemini-2.5-flash-lite", 1_000_000, 1_000_000, {})).toBeCloseTo(0.5);
    expect(estimateCostUsd("unknown-model", 1000, 1000, {})).toBe(0);
    expect(estimateCostUsd("unknown-model", 1_000_000, 0, { AI_PRICE_IN_PER_M: "2", AI_PRICE_OUT_PER_M: "4" })).toBeCloseTo(2);
  });
});

describe("askCoach", () => {
  const item = ALL_PACKS.flatMap((p) => p.items).find((i) => i.kind === "code" && i.hints?.length) as Extract<Item, { kind: "code" }>;
  const input = { item, question: "why does it fail?", mistakeTags: [], hintsSeen: 0, userId: "u1" };
  const ai = { text: "What does your loop do on the last item?", model: "m", tokensIn: 100, tokensOut: 20 };

  it("uses the built-in coach when no model is configured", async () => {
    const complete = vi.fn();
    const r = await askCoach(input, { configured: () => false, complete });
    expect(r.source).toBe("built-in");
    expect(complete).not.toHaveBeenCalled();
  });

  it("uses the model under the limit and returns tokens and cost", async () => {
    const r = await askCoach(input, { configured: () => true, repliesToday: async () => 3, limit: 40, complete: async () => ai });
    expect(r).toMatchObject({ source: "llm", text: ai.text, tokensIn: 100, tokensOut: 20 });
    expect(typeof r.costUsd).toBe("number");
  });

  it("falls back at the daily limit, says so, and doesn't call the model", async () => {
    const complete = vi.fn();
    const r = await askCoach(input, { configured: () => true, repliesToday: async () => 40, limit: 40, complete });
    expect(r.source).toBe("built-in");
    expect(r.text).toMatch(/today's AI coach replies/);
    expect(complete).not.toHaveBeenCalled();
  });

  it("falls back when the call fails or the count can't be read", async () => {
    expect((await askCoach(input, { configured: () => true, repliesToday: async () => 0, complete: async () => null })).source).toBe("built-in");
    const r = await askCoach(input, {
      configured: () => true,
      repliesToday: async () => {
        throw new Error("db down");
      },
      complete: async () => ai,
    });
    expect(r.source).toBe("built-in");
  });

  it("never passes a long code block through", async () => {
    const leaky = { ...ai, text: "Here:\n```python\na = 1\nb = 2\nc = 3\nreturn a\n```" };
    const r = await askCoach(input, { configured: () => true, repliesToday: async () => 0, complete: async () => leaky });
    expect(r.text).toContain("code removed");
    expect(r.text).not.toContain("b = 2");
  });

  it("reads AI_DAILY_LIMIT with a default of 40", () => {
    expect(aiDailyLimit({})).toBe(40);
    expect(aiDailyLimit({ AI_DAILY_LIMIT: "5" })).toBe(5);
    expect(aiDailyLimit({ AI_DAILY_LIMIT: "0" })).toBe(0);
    expect(aiDailyLimit({ AI_DAILY_LIMIT: "lots" })).toBe(40);
  });

  it("the built-in coach still keeps to hints", () => {
    expect(builtInCoach({ ...input, question: "just give me the solution" }).text).toMatch(/Show the answer/);
  });
});
