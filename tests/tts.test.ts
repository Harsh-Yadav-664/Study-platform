import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { asWav, synthesize, ttsAvailable } from "@/server/tts";

describe("natural read-aloud voice", () => {
  const before = { ...process.env };
  beforeEach(() => {
    process.env.TTS_CACHE_DIR = mkdtempSync(path.join(tmpdir(), "tts-test-"));
    delete process.env.TTS_API_KEY;
    delete process.env.GEMINI_API_KEY;
    delete process.env.AI_API_KEY;
    delete process.env.AI_PROVIDER;
  });
  afterEach(() => {
    process.env = { ...before };
    vi.unstubAllGlobals();
  });

  it("is off without a key, and uses the coach's Gemini key when set", () => {
    expect(ttsAvailable()).toBe(false);
    process.env.AI_PROVIDER = "gemini";
    process.env.AI_API_KEY = "k";
    expect(ttsAvailable()).toBe(true);
  });

  it("wraps raw PCM in a WAV header and leaves WAV alone", () => {
    const wav = asWav(Buffer.alloc(480), "audio/L16;codec=pcm;rate=24000");
    expect(wav.subarray(0, 4).toString()).toBe("RIFF");
    expect(wav.readUInt32LE(24)).toBe(24000);
    expect(wav.length).toBe(524);
    expect(asWav(wav, "audio/wav")).toBe(wav);
  });

  it("asks Gemini once per sentence, then serves it from the cache", async () => {
    process.env.TTS_API_KEY = "k";
    const audio = asWav(Buffer.alloc(100), "audio/wav").toString("base64");
    const fetchMock = vi.fn(async () =>
      new Response(JSON.stringify({ candidates: [{ content: { parts: [{ inlineData: { data: audio, mimeType: "audio/wav" } }] } }] }))
    );
    vi.stubGlobal("fetch", fetchMock);
    const a = await synthesize("A list keeps order.", "en");
    const b = await synthesize("A list keeps order.", "en");
    expect(a).toMatchObject({ ok: true, cached: false });
    expect(b).toMatchObject({ ok: true, cached: true });
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const body = JSON.parse((fetchMock.mock.calls[0] as unknown as [string, RequestInit])[1].body as string);
    expect(body.generationConfig.responseModalities).toEqual(["AUDIO"]);
  });

  it("reports a failed request instead of throwing", async () => {
    process.env.TTS_API_KEY = "k";
    vi.stubGlobal("fetch", vi.fn(async () => new Response("no", { status: 403 })));
    expect(await synthesize("Hi", "en")).toEqual({ ok: false, error: "Voice service HTTP 403" });
  });
});
