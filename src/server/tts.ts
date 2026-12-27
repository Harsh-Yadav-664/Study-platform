import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";

/**
 * A natural read-aloud voice from Gemini's text-to-speech (https://ai.google.dev/gemini-api/docs/generate-content/speech-generation).
 * On when a key is set: TTS_API_KEY, else GEMINI_API_KEY, else AI_API_KEY when AI_PROVIDER=gemini.
 * Each sentence is made once and kept on disk, so the same lesson costs nothing the second time.
 * Without a key, read-aloud uses the browser's own voices.
 */
export const TTS_MAX_CHARS = 700;

function env(name: string): string {
  return process.env[name]?.trim() ?? "";
}

export function ttsKey(): string {
  return env("TTS_API_KEY") || env("GEMINI_API_KEY") || (env("AI_PROVIDER").toLowerCase() === "gemini" ? env("AI_API_KEY") : "");
}

export function ttsAvailable(): boolean {
  return ttsKey().length > 0;
}

export function ttsModel(): string {
  return env("TTS_MODEL") || "gemini-3.8-flash-tts";
}

export function ttsVoice(): string {
  return env("TTS_VOICE") || "Charon";
}

function cacheDir(): string {
  return env("TTS_CACHE_DIR") || path.join(tmpdir(), "logicforge-tts");
}

export function cacheKey(text: string, lang: string): string {
  return createHash("sha256").update([ttsModel(), ttsVoice(), lang, text].join("\0")).digest("hex");
}

/** Gemini returns WAV for a plain request; older models returned raw 24 kHz 16-bit PCM, which gets a WAV header here. */
export function asWav(bytes: Buffer, mime: string): Buffer {
  if (bytes.subarray(0, 4).toString("ascii") === "RIFF") return bytes;
  const rate = Number(/rate=(\d+)/.exec(mime)?.[1] ?? 24000);
  const header = Buffer.alloc(44);
  header.write("RIFF", 0);
  header.writeUInt32LE(36 + bytes.length, 4);
  header.write("WAVE", 8);
  header.write("fmt ", 12);
  header.writeUInt32LE(16, 16);
  header.writeUInt16LE(1, 20);
  header.writeUInt16LE(1, 22);
  header.writeUInt32LE(rate, 24);
  header.writeUInt32LE(rate * 2, 28);
  header.writeUInt16LE(2, 32);
  header.writeUInt16LE(16, 34);
  header.write("data", 36);
  header.writeUInt32LE(bytes.length, 40);
  return Buffer.concat([header, bytes]);
}

const STYLE: Record<string, string> = {
  en: "a calm, friendly teacher explaining to one student, natural pace",
  hi: "a calm, friendly teacher explaining in Hindi to one student, natural pace",
};

export type TtsResult = { ok: true; wav: Buffer; cached: boolean } | { ok: false; error: string };

export async function synthesize(text: string, lang: "en" | "hi"): Promise<TtsResult> {
  const key = ttsKey();
  if (!key) return { ok: false, error: "No voice key is set." };
  const clean = text.trim().slice(0, TTS_MAX_CHARS);
  const file = path.join(cacheDir(), `${cacheKey(clean, lang)}.wav`);
  try {
    return { ok: true, wav: await readFile(file), cached: true };
  } catch {
    // not made yet
  }
  const controller = new AbortController();
  const abort = setTimeout(() => controller.abort(), 30_000);
  try {
    const resp = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(ttsModel())}:generateContent`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-goog-api-key": key },
      signal: controller.signal,
      body: JSON.stringify({
        contents: [{ role: "user", parts: [{ text: clean, speech_metadata: { style: STYLE[lang] } }] }],
        generationConfig: { responseModalities: ["AUDIO"], speechConfig: { voiceConfig: { voice: ttsVoice() } } },
      }),
    });
    if (!resp.ok) return { ok: false, error: `Voice service HTTP ${resp.status}` };
    const data = (await resp.json()) as {
      candidates?: { content?: { parts?: { inlineData?: { data?: string; mimeType?: string } }[] } }[];
    };
    const part = data.candidates?.[0]?.content?.parts?.find((p) => p.inlineData?.data)?.inlineData;
    if (!part?.data) return { ok: false, error: "The voice service sent no audio." };
    const wav = asWav(Buffer.from(part.data, "base64"), part.mimeType ?? "audio/wav");
    try {
      await mkdir(path.dirname(file), { recursive: true });
      await writeFile(file, wav);
    } catch {
      // a read-only disk just means no cache
    }
    return { ok: true, wav, cached: false };
  } catch (e) {
    return { ok: false, error: e instanceof Error && e.name === "AbortError" ? "The voice service took too long." : "The voice service can't be reached." };
  } finally {
    clearTimeout(abort);
  }
}
