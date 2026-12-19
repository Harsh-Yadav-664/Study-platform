/**
 * One small text-completion function for every AI feature (coach, translation, ...).
 *
 * Provider comes from AI_PROVIDER, the key from AI_API_KEY (the older per-provider names still work):
 *   built-in (default)  -> no model; llmComplete returns null and callers use their own fallback
 *   gemini              -> AI_API_KEY or GEMINI_API_KEY (default model below)
 *   groq                -> AI_API_KEY or GROQ_API_KEY (default model below)
 *   openai              -> AI_API_KEY or OPENAI_API_KEY (default model below)
 *   anthropic           -> AI_API_KEY or ANTHROPIC_API_KEY (default model below)
 *   openai-compatible   -> AI_BASE_URL + AI_MODEL, AI_API_KEY if the server needs one (OpenRouter, DeepSeek, vLLM, Ollama, ...)
 * AI_MODEL always overrides the default model.
 *
 * Rules: keys stay on the server and are never logged; every call has a timeout; one retry on
 * 429/5xx; output tokens are capped. llmComplete never throws: on any failure it returns null.
 */

export const AI_PROVIDERS = ["built-in", "gemini", "openai", "groq", "anthropic", "openai-compatible"] as const;
export type AiProvider = (typeof AI_PROVIDERS)[number];
export type RemoteProvider = Exclude<AiProvider, "built-in">;

/** Small, cheap defaults. AI_MODEL overrides them; `npm run ai:check` says when an id is not found. */
export const DEFAULT_MODELS: Partial<Record<RemoteProvider, string>> = {
  gemini: "gemini-3.5-flash-lite",
  groq: "llama-3.3-70b-versatile",
  openai: "gpt-4o-mini",
  anthropic: "claude-haiku-5-5",
};

/** A model to try when the default id is not found (older, widely available). */
export const FALLBACK_MODELS: Partial<Record<RemoteProvider, string>> = {
  gemini: "gemini-2.5-flash-lite",
  groq: "llama-3.1-8b-instant",
  openai: "gpt-4o-mini",
  anthropic: "claude-haiku-4-5",
};

/**
 * USD per 1M tokens (input, output), list prices for the defaults and close relatives.
 * Unknown models log cost 0 unless AI_PRICE_IN_PER_M and AI_PRICE_OUT_PER_M are set.
 */
export const MODEL_PRICES: Record<string, { in: number; out: number }> = {
  "gemini-3.5-flash-lite": { in: 0.3, out: 2.5 },
  "gemini-3.1-flash-lite": { in: 0.25, out: 1.5 },
  "gemini-2.5-flash-lite": { in: 0.1, out: 0.4 },
  "gemini-2.5-flash": { in: 0.3, out: 2.5 },
  "llama-3.3-70b-versatile": { in: 0.59, out: 0.79 },
  "llama-3.1-8b-instant": { in: 0.05, out: 0.08 },
  "gpt-4o-mini": { in: 0.15, out: 0.6 },
  "claude-haiku-5-5": { in: 0.1, out: 0.5 },
  "claude-haiku-4-5": { in: 1, out: 5 },
  "claude-sonnet-5-5": { in: 2, out: 10 },
};

/** Hard ceiling on visible output tokens per call, whatever a caller asks for. */
export const MAX_OUTPUT_TOKENS = 1024;
const DEFAULT_OUTPUT_TOKENS = 400;
/** Extra room for models that think before they answer (their thinking counts as output). */
const THINKING_HEADROOM = 1024;
const TIMEOUT_MS = 20_000;
const RETRY_DELAY_MS = 800;

export interface LlmArgs {
  system: string;
  prompt: string;
  maxTokens?: number;
  temperature?: number;
}

export interface LlmResult {
  text: string;
  model: string;
  tokensIn?: number;
  tokensOut?: number;
}

export interface LlmConfig {
  provider: RemoteProvider;
  model: string;
  apiKey: string;
  /** Only for openai-compatible: the base URL, e.g. https://openrouter.ai/api/v1 */
  baseUrl?: string;
}

export type LlmConfigResult =
  | { ok: true; config: LlmConfig }
  | { ok: false; provider: AiProvider; reason: string | null };

type Env = Record<string, string | undefined>;

/** Older per-provider key names, still read when AI_API_KEY is empty. */
export const KEY_VARS: Record<Exclude<RemoteProvider, "openai-compatible">, string> = {
  gemini: "GEMINI_API_KEY",
  openai: "OPENAI_API_KEY",
  groq: "GROQ_API_KEY",
  anthropic: "ANTHROPIC_API_KEY",
};

function read(env: Env, name: string): string {
  return env[name]?.trim() ?? "";
}

/**
 * Reads AI_* env vars. `ok: false` with `reason: null` means "built-in on purpose";
 * a non-null reason says what's missing (used by `npm run ai:check` and the env check).
 */
export function resolveLlmConfig(env: Env = process.env): LlmConfigResult {
  const raw = read(env, "AI_PROVIDER").toLowerCase() || "built-in";
  if (!(AI_PROVIDERS as readonly string[]).includes(raw)) {
    return {
      ok: false,
      provider: "built-in",
      reason: `AI_PROVIDER="${raw}" is not one of: ${AI_PROVIDERS.join(", ")}.`,
    };
  }
  const provider = raw as AiProvider;
  if (provider === "built-in") return { ok: false, provider, reason: null };

  const model = read(env, "AI_MODEL") || DEFAULT_MODELS[provider] || "";

  if (provider === "openai-compatible") {
    const baseUrl = read(env, "AI_BASE_URL").replace(/\/+$/, "");
    const apiKey = read(env, "AI_API_KEY");
    if (!baseUrl) return { ok: false, provider, reason: "AI_BASE_URL is empty (e.g. https://openrouter.ai/api/v1)." };
    if (!/^https?:\/\//i.test(baseUrl)) return { ok: false, provider, reason: "AI_BASE_URL must start with https:// (or http:// for a model on this machine)." };
    if (!model) return { ok: false, provider, reason: "AI_MODEL is required for openai-compatible." };
    // Local servers (Ollama, vLLM) often need no key; send a placeholder so the header is well-formed.
    return { ok: true, config: { provider, model, apiKey: apiKey || "none", baseUrl } };
  }

  const apiKey = read(env, "AI_API_KEY") || read(env, KEY_VARS[provider]);
  if (!apiKey) return { ok: false, provider, reason: `AI_API_KEY is empty (AI_PROVIDER=${provider} needs a key).` };
  if (!model) return { ok: false, provider, reason: `AI_MODEL is required for ${provider} (no default is built in).` };
  return { ok: true, config: { provider, model, apiKey } };
}

/** True when an AI model will be called (otherwise the built-in coach answers). */
export function isLlmConfigured(env: Env = process.env): boolean {
  return resolveLlmConfig(env).ok;
}

/** Safe to show anywhere: provider and model, never keys. */
export function describeLlm(env: Env = process.env): { provider: AiProvider; model: string | null } {
  const r = resolveLlmConfig(env);
  return r.ok ? { provider: r.config.provider, model: r.config.model } : { provider: "built-in", model: null };
}

export type LlmErrorKind = "auth" | "rate" | "model" | "bad-request" | "server" | "timeout" | "network" | "empty";

export class LlmError extends Error {
  constructor(
    message: string,
    readonly kind: LlmErrorKind,
    readonly status?: number
  ) {
    super(message);
    this.name = "LlmError";
  }
}

interface HttpRequest {
  url: string;
  headers: Record<string, string>;
  body: unknown;
}

type Json = Record<string, unknown>;

function isObj(v: unknown): v is Json {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}
function arr(v: unknown): unknown[] {
  return Array.isArray(v) ? v : [];
}
function num(v: unknown): number | undefined {
  return typeof v === "number" && Number.isFinite(v) ? v : undefined;
}
function str(v: unknown): string {
  return typeof v === "string" ? v : "";
}

function clampTokens(n: number | undefined): number {
  const v = Math.floor(n ?? DEFAULT_OUTPUT_TOKENS);
  return Math.max(16, Math.min(MAX_OUTPUT_TOKENS, Number.isFinite(v) ? v : DEFAULT_OUTPUT_TOKENS));
}

function clampTemperature(t: number | undefined): number | undefined {
  if (t === undefined || !Number.isFinite(t)) return undefined;
  return Math.max(0, Math.min(1, t));
}

/** OpenAI reasoning models (o-series, gpt-5 family) reject `temperature` and spend output tokens on thinking. */
function isOpenAiReasoningModel(model: string): boolean {
  return /^(o\d|gpt-5)/i.test(model);
}

/** Gemini 3+ recommends the default sampling; 2.x still takes temperature. */
function geminiTakesTemperature(model: string): boolean {
  return /^gemini-(1|2)\./i.test(model);
}

/**
 * How a Gemini model's thinking is kept small: "minimal" on 3.x Flash-Lite (its default and the cheapest),
 * "low" on other 3+ models, a zero budget on 2.5 Flash and Flash-Lite.
 */
export function geminiThinking(model: string): Json | undefined {
  const major = Number(/^gemini-(\d+)/i.exec(model)?.[1] ?? 0);
  if (major >= 3 && /flash-lite/i.test(model)) return { thinkingLevel: "minimal" };
  if (major >= 3) return { thinkingLevel: "low" };
  if (/^gemini-2\.5-flash/i.test(model)) return { thinkingBudget: 0 };
  return undefined;
}

/**
 * Whether a Claude model takes output_config.effort: Opus 4.5+, Sonnet 4.6+, Haiku 5+, Fable and Mythos.
 * Haiku 4.5, Sonnet 4.5 and older reject it. Unknown names get no effort (safe either way).
 */
export function claudeTakesEffort(model: string): boolean {
  const m = /claude-(opus|sonnet|haiku|fable|mythos)(?:-(\d+))?(?:-(\d+))?/i.exec(model);
  if (!m) return false;
  const family = m[1].toLowerCase();
  if (family === "fable" || family === "mythos") return true;
  const major = Number(m[2] ?? 0);
  // A dated id like claude-sonnet-4-20250514 has no minor version.
  const minor = m[3] && m[3].length <= 2 ? Number(m[3]) : 0;
  const v = major + minor / 10;
  if (family === "opus") return v >= 4.5;
  if (family === "sonnet") return v >= 4.6;
  return v >= 5;
}

export function buildRequest(config: LlmConfig, args: LlmArgs): HttpRequest {
  const maxTokens = clampTokens(args.maxTokens);
  const temperature = clampTemperature(args.temperature);
  const json = { "Content-Type": "application/json" };

  switch (config.provider) {
    case "gemini": {
      const generationConfig: Json = { maxOutputTokens: maxTokens + THINKING_HEADROOM };
      if (temperature !== undefined && geminiTakesTemperature(config.model)) generationConfig.temperature = temperature;
      const thinkingConfig = geminiThinking(config.model);
      if (thinkingConfig) generationConfig.thinkingConfig = thinkingConfig;
      return {
        url: `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(config.model)}:generateContent`,
        headers: { ...json, "x-goog-api-key": config.apiKey },
        body: {
          systemInstruction: { parts: [{ text: args.system }] },
          contents: [{ role: "user", parts: [{ text: args.prompt }] }],
          generationConfig,
        },
      };
    }
    case "anthropic": {
      // API version 2026-10-21 rejects temperature/top_p/top_k on every model, so none are sent.
      // max_tokens has headroom because newer models think by default and thinking counts as output.
      const body: Json = {
        model: config.model,
        max_tokens: maxTokens + THINKING_HEADROOM,
        system: args.system,
        messages: [{ role: "user", content: args.prompt }],
      };
      if (claudeTakesEffort(config.model)) body.output_config = { effort: "low" };
      return {
        url: "https://api.anthropic.com/v1/messages",
        headers: { ...json, "x-api-key": config.apiKey, "anthropic-version": "2026-10-21" },
        body,
      };
    }
    default: {
      const base =
        config.provider === "groq"
          ? "https://api.groq.com/openai/v1"
          : config.provider === "openai"
            ? "https://api.openai.com/v1"
            : (config.baseUrl ?? "");
      const body: Json = {
        model: config.model,
        messages: [
          { role: "system", content: args.system },
          { role: "user", content: args.prompt },
        ],
      };
      if (config.provider === "openai" && isOpenAiReasoningModel(config.model)) {
        body.max_completion_tokens = maxTokens + THINKING_HEADROOM;
        body.reasoning_effort = "low";
      } else if (config.provider === "openai") {
        // OpenAI deprecated max_tokens on chat completions; max_completion_tokens works on every model.
        body.max_completion_tokens = maxTokens;
        if (temperature !== undefined) body.temperature = temperature;
      } else {
        body.max_tokens = maxTokens;
        if (temperature !== undefined) body.temperature = temperature;
      }
      return {
        url: `${base}/chat/completions`,
        headers: { ...json, Authorization: `Bearer ${config.apiKey}` },
        body,
      };
    }
  }
}

/** Pulls the reply text and token counts out of a provider's JSON. Throws LlmError("empty") when there's no text. */
export function parseResponse(config: LlmConfig, data: unknown): LlmResult {
  const d = isObj(data) ? data : {};
  let text = "";
  let tokensIn: number | undefined;
  let tokensOut: number | undefined;

  if (config.provider === "gemini") {
    const cand = arr(d.candidates)[0];
    const parts = isObj(cand) && isObj(cand.content) ? arr(cand.content.parts) : [];
    // Skip thought parts; join the visible text.
    text = parts
      .filter((p) => isObj(p) && p.thought !== true)
      .map((p) => (isObj(p) ? str(p.text) : ""))
      .join("");
    const usage = isObj(d.usageMetadata) ? d.usageMetadata : {};
    tokensIn = num(usage.promptTokenCount);
    tokensOut = (num(usage.candidatesTokenCount) ?? 0) + (num(usage.thoughtsTokenCount) ?? 0) || undefined;
  } else if (config.provider === "anthropic") {
    if (d.stop_reason === "refusal") throw new LlmError("The model declined this request.", "empty");
    text = arr(d.content)
      .filter((b) => isObj(b) && b.type === "text")
      .map((b) => (isObj(b) ? str(b.text) : ""))
      .join("");
    const usage = isObj(d.usage) ? d.usage : {};
    tokensIn = num(usage.input_tokens);
    tokensOut = num(usage.output_tokens);
  } else {
    const choice = arr(d.choices)[0];
    const message = isObj(choice) && isObj(choice.message) ? choice.message : {};
    // Some compatible servers send content as a list of parts.
    text = Array.isArray(message.content)
      ? message.content.map((p) => (isObj(p) && (p.type === undefined || p.type === "text") ? str(p.text) : "")).join("")
      : str(message.content);
    // Reasoning models served through compatible APIs may inline their thinking.
    text = text.replace(/<think>[\s\S]*?<\/think>/gi, "");
    const usage = isObj(d.usage) ? d.usage : {};
    tokensIn = num(usage.prompt_tokens);
    tokensOut = num(usage.completion_tokens);
  }

  text = text.trim();
  if (!text) throw new LlmError("The model returned an empty reply.", "empty");
  const model = typeof d.model === "string" && d.model ? d.model : config.model;
  return { text, model, tokensIn, tokensOut };
}

/**
 * Maps a status (and the provider's message) to a kind. Gemini answers a bad key with
 * 400 "API key not valid", and some providers answer an unknown model with 400, so the text counts too.
 */
export function classify(status: number, detail = ""): LlmErrorKind {
  if (status === 401 || status === 403) return "auth";
  if (status === 429) return "rate";
  if (status === 404) return "model";
  if (status >= 500) return "server";
  if (/api[ _-]?key|invalid[ _-]?key|unauthori[sz]ed|authentication/i.test(detail)) return "auth";
  if (/model.*(not found|does not exist|decommissioned|not supported|unknown|invalid)|(unknown|invalid) model/i.test(detail)) return "model";
  if (/quota|rate limit|resource[ _]exhausted/i.test(detail)) return "rate";
  return "bad-request";
}

/** A short reason from the provider's error body, with anything key-like removed. */
async function errorDetail(resp: Response, secrets: string[] = []): Promise<string> {
  try {
    const raw = (await resp.text()).slice(0, 2000);
    let msg = raw;
    try {
      const parsed: unknown = JSON.parse(raw);
      if (isObj(parsed)) {
        const e = parsed.error;
        if (isObj(e) && typeof e.message === "string") msg = e.message;
        else if (typeof e === "string") msg = e;
        else if (typeof parsed.message === "string") msg = parsed.message;
      }
    } catch {
      // not JSON
    }
    return redact(msg, secrets).replace(/\s+/g, " ").trim().slice(0, 300);
  } catch {
    return "";
  }
}

/** Removes the given secrets and anything that looks like an API key from text we might print. */
export function redact(text: string, secrets: string[] = []): string {
  let out = text;
  for (const s of secrets) if (s && s.length >= 6) out = out.split(s).join("[redacted]");
  return out
    .replace(/\b(sk|gsk|pk|rk|xai|AIza)[-_A-Za-z0-9]{12,}/g, "[redacted]")
    .replace(/\b[A-Za-z0-9_-]{32,}\b/g, "[redacted]");
}

/** Last 4 characters of a key, for showing which key is set. Never more. */
export function keyHint(key: string): string {
  const k = key.trim();
  return k.length >= 12 ? `...${k.slice(-4)}` : "(set)";
}

/** USD for one call; 0 when the price is unknown. AI_PRICE_IN_PER_M / AI_PRICE_OUT_PER_M override the table. */
export function estimateCostUsd(model: string, tokensIn = 0, tokensOut = 0, env: Env = process.env): number {
  const inEnv = Number(read(env, "AI_PRICE_IN_PER_M"));
  const outEnv = Number(read(env, "AI_PRICE_OUT_PER_M"));
  const listed = MODEL_PRICES[model] ?? MODEL_PRICES[model.replace(/^models\//, "")];
  const priceIn = read(env, "AI_PRICE_IN_PER_M") && Number.isFinite(inEnv) ? inEnv : (listed?.in ?? 0);
  const priceOut = read(env, "AI_PRICE_OUT_PER_M") && Number.isFinite(outEnv) ? outEnv : (listed?.out ?? 0);
  const usd = (tokensIn * priceIn + tokensOut * priceOut) / 1_000_000;
  return Math.round(usd * 1e8) / 1e8;
}

/** True when a price is known for this model (from the table or the env override). */
export function hasPrice(model: string, env: Env = process.env): boolean {
  return Boolean(MODEL_PRICES[model] || (read(env, "AI_PRICE_IN_PER_M") && read(env, "AI_PRICE_OUT_PER_M")));
}

const sleep = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

export interface CallOptions {
  env?: Env;
  fetchImpl?: typeof fetch;
  timeoutMs?: number;
  retryDelayMs?: number;
}

/**
 * Calls the configured provider and returns the reply, or throws LlmError.
 * Returns null when no provider is configured (built-in).
 * Use llmComplete in app code; this one is for `npm run ai:check` and tests.
 */
export async function llmCompleteOrThrow(args: LlmArgs, opts: CallOptions = {}): Promise<LlmResult | null> {
  const resolved = resolveLlmConfig(opts.env ?? process.env);
  if (!resolved.ok) {
    if (resolved.reason) throw new LlmError(resolved.reason, "bad-request");
    return null;
  }
  const config = resolved.config;
  const req = buildRequest(config, args);
  const doFetch = opts.fetchImpl ?? fetch;
  const timeoutMs = opts.timeoutMs ?? TIMEOUT_MS;

  for (let attempt = 0; attempt < 2; attempt++) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    let resp: Response;
    try {
      resp = await doFetch(req.url, {
        method: "POST",
        headers: req.headers,
        body: JSON.stringify(req.body),
        signal: controller.signal,
        cache: "no-store",
      });
    } catch (err) {
      clearTimeout(timer);
      const aborted = controller.signal.aborted;
      if (attempt === 0 && !aborted) {
        await sleep(opts.retryDelayMs ?? RETRY_DELAY_MS);
        continue;
      }
      throw new LlmError(
        aborted
          ? `No reply within ${Math.round(timeoutMs / 1000)}s.`
          : `Couldn't reach ${new URL(req.url).host}: ${redact(String(err), [config.apiKey])}`,
        aborted ? "timeout" : "network"
      );
    }
    clearTimeout(timer);

    if (resp.ok) {
      let data: unknown;
      try {
        data = await resp.json();
      } catch {
        throw new LlmError("The provider sent a reply that isn't JSON.", "server", resp.status);
      }
      return parseResponse(config, data);
    }

    const kind = classify(resp.status);
    if ((kind === "rate" || kind === "server") && attempt === 0) {
      const retryAfter = Number(resp.headers.get("retry-after"));
      const base = opts.retryDelayMs ?? RETRY_DELAY_MS;
      const wait = Number.isFinite(retryAfter) && retryAfter > 0 ? Math.min(retryAfter * 1000, 5000) : base * 2;
      await resp.body?.cancel().catch(() => undefined);
      await sleep(wait);
      continue;
    }
    const detail = await errorDetail(resp, [config.apiKey]);
    throw new LlmError(detail || `HTTP ${resp.status}`, classify(resp.status, detail), resp.status);
  }
  // Unreachable: the loop either returns or throws.
  throw new LlmError("No reply.", "network");
}

/**
 * The function every AI feature calls. Returns null when no provider is configured
 * or when the call fails for any reason, so callers can fall back without a try/catch.
 */
export async function llmComplete(args: LlmArgs, opts: CallOptions = {}): Promise<LlmResult | null> {
  try {
    return await llmCompleteOrThrow(args, opts);
  } catch (err) {
    if (err instanceof LlmError) {
      const who = describeLlm(opts.env ?? process.env).provider;
      console.warn(`[ai] ${who} call failed (${err.kind}${err.status ? ` ${err.status}` : ""}): ${err.message}`);
    } else {
      console.warn("[ai] call failed");
    }
    return null;
  }
}
