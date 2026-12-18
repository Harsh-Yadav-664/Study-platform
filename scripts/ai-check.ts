/**
 * npm run ai:check
 * Says which AI provider and model the coach will use, sends one tiny prompt and prints the reply,
 * the time it took and the tokens. Reads .env.local / .env. Never prints a key, only its last 4 characters.
 */
import {
  AI_PROVIDERS,
  DEFAULT_MODELS,
  FALLBACK_MODELS,
  KEY_VARS,
  LlmError,
  estimateCostUsd,
  hasPrice,
  keyHint,
  llmCompleteOrThrow,
  resolveLlmConfig,
  type LlmErrorKind,
  type RemoteProvider,
} from "../src/server/coach/llm";

const env = process.env;
const line = (s = "") => console.log(s);

function howToAdd(): void {
  line("No AI key is set, so the built-in coach answers (it works offline, no AI).");
  line();
  line("To try a real AI coach, get a free key:");
  line("  Gemini: https://aistudio.google.com/apikey");
  line("  Groq:   https://console.groq.com/keys");
  line();
  line("Then put these lines in .env.local in the project folder:");
  line("  AI_PROVIDER=gemini");
  line("  AI_API_KEY=paste-your-key-here");
  line();
  line("and run npm run ai:check again. README.md has the full steps.");
}

function fixFor(kind: LlmErrorKind, provider: RemoteProvider, model: string): string {
  const other = FALLBACK_MODELS[provider];
  switch (kind) {
    case "auth":
      return "Your key was rejected: check AI_API_KEY (copy it again, no spaces or quotes) and that AI_PROVIDER matches where the key is from.";
    case "rate":
      return "Rate limited: wait a minute or use another free key.";
    case "model":
      return `Model not found: set AI_MODEL=${other && other !== model ? other : "a model id from your provider's model list"}`;
    case "timeout":
      return "No reply in time: check your internet connection and try again.";
    case "network":
      return "Couldn't reach the provider: check your internet connection, VPN or firewall (and AI_BASE_URL if you set one).";
    case "server":
      return "The provider had a problem on its side: try again in a few minutes.";
    case "empty":
      return "The model sent an empty reply: try again, or set AI_MODEL to another model.";
    default:
      return "The provider refused the request: check AI_MODEL and AI_BASE_URL. The message above says what it didn't like.";
  }
}

async function main(): Promise<number> {
  line("LogicForge AI check");
  line();
  const resolved = resolveLlmConfig(env);
  if (!resolved.ok) {
    if (resolved.reason === null) {
      howToAdd();
      return 0;
    }
    line(`Provider: ${resolved.provider}`);
    line(`Problem:  ${resolved.reason}`);
    line();
    line(`AI_PROVIDER can be: ${AI_PROVIDERS.join(", ")}. See .env.example.`);
    return 1;
  }

  const { config } = resolved;
  const keySource =
    config.provider === "openai-compatible"
      ? env.AI_API_KEY?.trim()
        ? "AI_API_KEY"
        : "none"
      : env.AI_API_KEY?.trim()
        ? "AI_API_KEY"
        : KEY_VARS[config.provider];
  line(`Provider: ${config.provider}`);
  line(`Model:    ${config.model}${env.AI_MODEL?.trim() ? " (from AI_MODEL)" : DEFAULT_MODELS[config.provider] ? " (default)" : ""}`);
  if (config.baseUrl) line(`Base URL: ${config.baseUrl}`);
  line(`Key:      ${keySource === "none" ? "none" : `${keyHint(config.apiKey)} (from ${keySource})`}`);
  line();
  line("Sending one short test prompt...");

  const started = Date.now();
  try {
    const r = await llmCompleteOrThrow(
      {
        system: "You are a friendly Python tutor. Answer in one short sentence.",
        prompt: "In one sentence: what does len([1, 2, 3]) return?",
        maxTokens: 60,
      },
      { env }
    );
    const ms = Date.now() - started;
    if (!r) {
      howToAdd();
      return 0;
    }
    line();
    line(`Reply:    ${r.text.replace(/\s+/g, " ").slice(0, 300)}`);
    line(`Model:    ${r.model}`);
    line(`Time:     ${(ms / 1000).toFixed(1)} s`);
    line(`Tokens:   ${r.tokensIn ?? "?"} in, ${r.tokensOut ?? "?"} out`);
    if (hasPrice(r.model, env) || hasPrice(config.model, env)) {
      const cost = estimateCostUsd(hasPrice(r.model, env) ? r.model : config.model, r.tokensIn, r.tokensOut, env);
      line(`Cost:     about $${cost.toFixed(6)} (free tiers cost nothing)`);
    } else {
      line("Cost:     unknown for this model; set AI_PRICE_IN_PER_M and AI_PRICE_OUT_PER_M to log it");
    }
    line();
    line("It works. Start the app with npm run demo and open any practice exercise: the coach is in Hints & coach.");
    return 0;
  } catch (err) {
    const ms = Date.now() - started;
    line();
    if (err instanceof LlmError) {
      line(`Failed after ${(ms / 1000).toFixed(1)} s (${err.kind}${err.status ? `, HTTP ${err.status}` : ""}): ${err.message}`);
      line();
      line(fixFor(err.kind, config.provider, config.model));
    } else {
      line("Failed with an unexpected error. Run again; if it repeats, check your network.");
    }
    return 1;
  }
}

main().then((code) => process.exit(code));
