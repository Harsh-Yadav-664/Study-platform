"use client";

import { useEffect, useId, useMemo, useRef, useState, useSyncExternalStore } from "react";
import { useT } from "@/lib/i18n/client";
import { markdownToSpeech, rankVoices, type CodeMode, type SpeechLang, type SpeechSegment } from "@/lib/speech";

/**
 * Read-aloud bar for lesson text, using the browser's own voices (Web Speech API): free, nothing leaves the device.
 * Speaks one short sentence at a time with natural pauses, which also keeps Chrome and Android
 * from cutting long utterances off. Hidden where the browser has no speech synthesis.
 */

const STORE_KEY = "lf_speech";
const RATES = [0.9, 1, 1.15, 1.3] as const;

interface Prefs {
  rate: number;
  /** natural: the site's AI voice, when the site has one; device: the browser's own voices */
  engine: "natural" | "device";
  /** Chosen voice per language, by voiceURI; missing means "best available" */
  voice: Partial<Record<SpeechLang, string>>;
  codeMode: CodeMode;
}

const DEFAULT_PREFS: Prefs = { rate: 1, engine: "natural", voice: {}, codeMode: "mention" };

function readPrefs(): Prefs {
  if (typeof window === "undefined") return DEFAULT_PREFS;
  try {
    const raw: unknown = JSON.parse(window.localStorage.getItem(STORE_KEY) ?? "null");
    if (!raw || typeof raw !== "object") return DEFAULT_PREFS;
    const r = raw as Record<string, unknown>;
    const rate = typeof r.rate === "number" && (RATES as readonly number[]).includes(r.rate) ? r.rate : 1;
    const codeMode: CodeMode = r.codeMode === "skip" ? "skip" : "mention";
    const voice: Prefs["voice"] = {};
    if (r.voice && typeof r.voice === "object") {
      for (const l of ["en", "hi"] as const) {
        const v = (r.voice as Record<string, unknown>)[l];
        if (typeof v === "string" && v.length < 300) voice[l] = v;
      }
    }
    const engine: Prefs["engine"] = r.engine === "device" ? "device" : "natural";
    return { rate, engine, voice, codeMode };
  } catch {
    return DEFAULT_PREFS;
  }
}

function writePrefs(p: Prefs) {
  try {
    window.localStorage.setItem(STORE_KEY, JSON.stringify(p));
  } catch {
    // private mode or full storage: settings just won't stick
  }
}

/* ---------------- browser support and voices ---------------- */

function hasSpeech(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window && typeof window.SpeechSynthesisUtterance === "function";
}

const noop = () => () => {};
const NO_VOICES: SpeechSynthesisVoice[] = [];
let voiceCache: SpeechSynthesisVoice[] = NO_VOICES;

/** Same array until the list really changes, so useSyncExternalStore stays stable. */
function readVoices(): SpeechSynthesisVoice[] {
  if (!hasSpeech()) return NO_VOICES;
  const v = window.speechSynthesis.getVoices();
  if (v.length !== voiceCache.length || v.some((x, i) => x.voiceURI !== voiceCache[i]?.voiceURI)) voiceCache = v;
  return voiceCache;
}

/** Chrome fills the list later (voiceschanged); Safari may start empty and never fire it, so poll briefly too. */
function subscribeVoices(onChange: () => void): () => void {
  if (!hasSpeech()) return () => {};
  const synth = window.speechSynthesis;
  synth.addEventListener?.("voiceschanged", onChange);
  let tries = 0;
  const poll = window.setInterval(() => {
    onChange();
    if (++tries >= 16 || synth.getVoices().length > 0) window.clearInterval(poll);
  }, 250);
  return () => {
    synth.removeEventListener?.("voiceschanged", onChange);
    window.clearInterval(poll);
  };
}

function isAndroid(): boolean {
  return typeof navigator !== "undefined" && /android/i.test(navigator.userAgent);
}

/* ---------------- the player (plain object, outside React) ---------------- */

type Status = "idle" | "playing" | "paused";

/** Only one bar speaks at a time: starting one stops the other. */
const active: { player: SpeechPlayer | null } = { player: null };

class SpeechPlayer {
  segments: SpeechSegment[] = [];
  voice: SpeechSynthesisVoice | null = null;
  rate = 1;
  langTag = "en-IN";
  private status: Status = "idle";
  private index = 0;
  /** Bumped on every stop or restart, so late events from a cancelled utterance are ignored */
  private run = 0;
  /** Held so Chrome doesn't garbage-collect it mid-sentence and drop its end event */
  private utterance: SpeechSynthesisUtterance | null = null;
  private timers: number[] = [];
  private retried = -1;

  constructor(private readonly onChange: (status: Status, index: number) => void) {}

  get state() {
    return { status: this.status, index: this.index };
  }

  play() {
    if (this.status === "playing") return;
    if (active.player && active.player !== this) active.player.stop();
    active.player = this;
    if (this.status === "idle") this.index = 0;
    this.set("playing");
    this.speak(this.index, ++this.run);
  }

  /** Pausing cancels and remembers the sentence; resuming starts that sentence again, the way a person picks up. */
  pause() {
    if (this.status !== "playing") return;
    this.halt();
    this.set("paused");
  }

  stop() {
    this.halt();
    const changed = this.status !== "idle" || this.index !== 0;
    this.index = 0;
    if (changed) this.set("idle");
    if (active.player === this) active.player = null;
  }

  /** New voice or speed: restart the current sentence with it. */
  refresh() {
    if (this.status !== "playing") return;
    this.halt();
    this.speak(this.index, ++this.run);
  }

  destroy() {
    if (active.player === this) {
      this.halt();
      active.player = null;
    } else {
      this.clearTimers();
      this.run++;
    }
  }

  private set(status: Status) {
    this.status = status;
    this.onChange(status, this.index);
  }

  private clearTimers() {
    this.timers.forEach((t) => window.clearTimeout(t));
    this.timers.forEach((t) => window.clearInterval(t));
    this.timers = [];
  }

  private halt() {
    this.run++;
    this.clearTimers();
    this.utterance = null;
    try {
      window.speechSynthesis.cancel();
    } catch {
      // nothing to cancel
    }
  }

  private speak(index: number, run: number) {
    if (run !== this.run) return;
    const seg = this.segments[index];
    if (!seg) {
      this.stop();
      return;
    }
    this.index = index;
    this.onChange(this.status, index);
    const synth = window.speechSynthesis;
    // Chrome can be left paused or with a queue by another page: clear that first.
    if (synth.speaking || synth.pending) synth.cancel();
    if (synth.paused) synth.resume();

    const u = new SpeechSynthesisUtterance(seg.text);
    if (this.voice) {
      u.voice = this.voice;
      u.lang = this.voice.lang;
    } else {
      u.lang = this.langTag;
    }
    u.rate = this.rate;
    u.pitch = 1;
    this.utterance = u;

    let finished = false;
    let started = false;
    const startedAt = Date.now();
    const next = () => {
      if (finished || run !== this.run) return;
      finished = true;
      this.clearTimers();
      const pause = Math.round(seg.pauseAfterMs / this.rate);
      this.timers.push(window.setTimeout(() => this.speak(index + 1, run), pause));
    };
    u.onstart = () => {
      started = true;
    };
    u.onend = next;
    u.onerror = (e) => {
      if (run !== this.run || e.error === "interrupted" || e.error === "canceled") return;
      if (e.error === "not-allowed") {
        this.stop();
        return;
      }
      next(); // a voice that fails on one sentence shouldn't stop the whole lesson
    };

    // Watchdog: some engines drop the end event, and Android stops speaking after ~15 s without one.
    // If nothing is speaking any more, move on; if one sentence runs far too long, cancel and say it again once.
    const expectedMs = ((seg.text.length / 14) * 1000) / this.rate;
    const limitMs = expectedMs * 2.5 + 4000;
    this.timers.push(
      window.setInterval(() => {
        if (finished || run !== this.run) return;
        const elapsed = Date.now() - startedAt;
        const silent = !synth.speaking && !synth.pending;
        if (silent && started) {
          next();
        } else if ((silent && elapsed > 2500) || elapsed > limitMs) {
          // never started (Chrome sometimes drops a speak() call) or stuck: say it again once, then move on
          finished = true;
          this.clearTimers();
          if (this.retried === index) {
            this.retried = -1;
            synth.cancel();
            this.speak(index + 1, run);
          } else {
            this.retried = index;
            synth.cancel();
            this.speak(index, run);
          }
        }
      }, 500)
    );
    // Desktop Chrome stops network voices after ~15 s unless nudged. Android treats pause() as cancel, so not there.
    if (this.voice && !this.voice.localService && !isAndroid()) {
      this.timers.push(
        window.setInterval(() => {
          if (!finished && run === this.run && synth.speaking) {
            synth.pause();
            synth.resume();
          }
        }, 10_000)
      );
    }
    synth.speak(u);
  }
}

/* ---------------- the natural (AI) voice ---------------- */

let naturalCheck: Promise<boolean> | null = null;
/** Asks the site once whether its natural voice is set up (GET /api/tts). */
function naturalAvailable(): Promise<boolean> {
  naturalCheck ??= fetch("/api/tts")
    .then((r) => (r.ok ? r.json() : { available: false }))
    .then((d: { available?: boolean }) => Boolean(d.available))
    .catch(() => false);
  return naturalCheck;
}

/**
 * Plays sentences made by the site's natural voice (src/server/tts.ts), fetching the next two ahead
 * so there's no gap. Same controls as SpeechPlayer. If the voice service fails, onFail switches the
 * bar back to the browser's voices.
 */
class NaturalPlayer {
  segments: SpeechSegment[] = [];
  rate = 1;
  lang: SpeechLang = "en";
  private status: Status = "idle";
  private index = 0;
  private run = 0;
  private audio: HTMLAudioElement | null = null;
  private clips = new Map<string, Promise<string>>();
  private timers: number[] = [];

  constructor(
    private readonly onChange: (status: Status, index: number) => void,
    private readonly onFail: () => void
  ) {}

  get state() {
    return { status: this.status, index: this.index };
  }

  play() {
    if (this.status === "playing") return;
    if (active.player && (active.player as unknown) !== this) active.player.stop();
    active.player = this as unknown as SpeechPlayer;
    if (this.status === "paused" && this.audio && this.audio.src) {
      this.set("playing");
      void this.audio.play().catch(() => this.speak(this.index, ++this.run));
      return;
    }
    if (this.status === "idle") this.index = 0;
    this.set("playing");
    void this.speak(this.index, ++this.run);
  }

  pause() {
    if (this.status !== "playing") return;
    this.clearTimers();
    this.audio?.pause();
    this.set("paused");
  }

  stop() {
    this.run++;
    this.clearTimers();
    if (this.audio) {
      this.audio.pause();
      this.audio.removeAttribute("src");
    }
    const changed = this.status !== "idle" || this.index !== 0;
    this.index = 0;
    if (changed) this.set("idle");
    if ((active.player as unknown) === this) active.player = null;
  }

  refresh() {
    if (this.audio) this.audio.playbackRate = this.rate;
  }

  destroy() {
    this.stop();
    for (const p of this.clips.values()) void p.then((u) => URL.revokeObjectURL(u)).catch(() => null);
    this.clips.clear();
  }

  private set(status: Status) {
    this.status = status;
    this.onChange(status, this.index);
  }

  private clearTimers() {
    this.timers.forEach((t) => window.clearTimeout(t));
    this.timers = [];
  }

  private clip(i: number): Promise<string> | null {
    const seg = this.segments[i];
    if (!seg) return null;
    const key = `${this.lang}\u0000${seg.text}`;
    let p = this.clips.get(key);
    if (!p) {
      p = fetch("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: seg.text, lang: this.lang }),
      }).then(async (r) => {
        if (!r.ok) throw new Error(`tts ${r.status}`);
        return URL.createObjectURL(await r.blob());
      });
      p.catch(() => this.clips.delete(key));
      this.clips.set(key, p);
    }
    return p;
  }

  private async speak(index: number, run: number) {
    if (run !== this.run) return;
    const seg = this.segments[index];
    if (!seg) {
      this.stop();
      return;
    }
    this.index = index;
    this.onChange(this.status, index);
    const url = this.clip(index);
    this.clip(index + 1);
    this.clip(index + 2);
    let src: string;
    try {
      src = await url!;
    } catch {
      if (run === this.run) {
        this.stop();
        this.onFail();
      }
      return;
    }
    if (run !== this.run) return;
    this.audio ??= new Audio();
    const a = this.audio;
    a.src = src;
    a.playbackRate = this.rate;
    a.onended = () => {
      if (run !== this.run) return;
      const pause = Math.round(seg.pauseAfterMs / this.rate);
      this.timers.push(window.setTimeout(() => void this.speak(index + 1, run), pause));
    };
    a.onerror = () => {
      if (run === this.run) void this.speak(index + 1, run);
    };
    try {
      await a.play();
    } catch {
      // the browser blocked playback (no click yet): leave it paused so the next press plays it
      if (run === this.run) this.set("paused");
    }
  }
}

type Player = SpeechPlayer | NaturalPlayer;

/* ---------------- the bar ---------------- */

export function ReadAloud({ text, lang }: { text: string; lang: "en" | "hi" }) {
  const t = useT();
  const deviceVoices = useSyncExternalStore(noop, hasSpeech, () => false);
  const [natural, setNatural] = useState(false);
  const [naturalFailed, setNaturalFailed] = useState(false);
  useEffect(() => {
    let live = true;
    void naturalAvailable().then((ok) => live && setNatural(ok));
    return () => {
      live = false;
    };
  }, []);
  const voices = useSyncExternalStore(subscribeVoices, readVoices, () => NO_VOICES);
  const [prefs, setPrefs] = useState<Prefs>(readPrefs);
  const [state, setState] = useState<{ status: Status; index: number }>({ status: "idle", index: 0 });
  const [open, setOpen] = useState(false);
  const playerRef = useRef<Player | null>(null);
  const ids = useId();
  const useNatural = natural && !naturalFailed && prefs.engine === "natural";
  const supported = deviceVoices || useNatural;

  const segments = useMemo(
    // The natural voice reads longer pieces (fewer requests, better flow); browser voices need short ones.
    () => markdownToSpeech(text, { codeMode: prefs.codeMode, lang, maxChars: useNatural ? 420 : isAndroid() ? 170 : 220 }),
    [text, prefs.codeMode, lang, useNatural]
  );
  const ranked = useMemo(() => rankVoices(voices, lang), [voices, lang]);
  const chosenUri = prefs.voice[lang] ?? "";
  const voice = ranked.find((r) => r.voice.voiceURI === chosenUri)?.voice ?? ranked[0]?.voice ?? null;

  // One player per bar; stops when the bar goes away (route change, tab switch, unmount).
  useEffect(() => {
    if (!supported) return;
    const onChange = (status: Status, index: number) => setState({ status, index });
    const player: Player = useNatural ? new NaturalPlayer(onChange, () => setNaturalFailed(true)) : new SpeechPlayer(onChange);
    playerRef.current = player;
    return () => {
      player.destroy();
      playerRef.current = null;
    };
  }, [supported, useNatural]);

  // New text or code setting: start over.
  useEffect(() => {
    const p = playerRef.current;
    if (!p) return;
    p.stop();
    p.segments = segments;
  }, [segments, supported, useNatural]);

  // Voice and speed apply from the current sentence.
  useEffect(() => {
    const p = playerRef.current;
    if (!p) return;
    p.rate = prefs.rate;
    if (p instanceof SpeechPlayer) {
      p.voice = voice;
      p.langTag = lang === "hi" ? "hi-IN" : "en-IN";
    } else {
      p.lang = lang;
    }
    p.refresh();
  }, [voice, prefs.rate, lang, supported, useNatural]);

  // Leaving the tab pauses; leaving the page stops.
  useEffect(() => {
    if (!supported) return;
    const onHide = () => {
      if (document.visibilityState === "hidden") playerRef.current?.pause();
    };
    const onLeave = () => playerRef.current?.stop();
    document.addEventListener("visibilitychange", onHide);
    window.addEventListener("pagehide", onLeave);
    return () => {
      document.removeEventListener("visibilitychange", onHide);
      window.removeEventListener("pagehide", onLeave);
    };
  }, [supported]);

  if (!supported || segments.length === 0) return null;

  const update = (patch: Partial<Prefs>) => {
    const next = { ...prefs, ...patch };
    setPrefs(next);
    writePrefs(next);
  };
  const toggle = () => {
    const p = playerRef.current;
    if (!p) return;
    if (p.state.status === "playing") p.pause();
    else p.play();
  };

  const { status, index } = state;
  const playLabel = status === "playing" ? t("speech.pause") : status === "paused" ? t("speech.resume") : t("speech.listen");
  const good = ranked.filter((r) => r.good);
  const other = ranked.filter((r) => !r.good);
  const reading = status !== "idle" ? segments[index]?.text ?? "" : "";
  const selectClass = "bg-paper-2 text-ink border border-rule px-1.5 py-1 text-[13.5px] max-w-full";

  return (
    <div className="text-[14px]" role="group" aria-label={t("speech.label")}>
      <div className="flex flex-wrap items-center gap-2">
        <button type="button" className="btn btn-sm btn-paper" onClick={toggle} aria-label={playLabel}>
          <span aria-hidden>{status === "playing" ? "❚❚" : "▶"}</span> {playLabel}
        </button>
        {status !== "idle" && (
          <button type="button" className="btn btn-sm btn-paper" onClick={() => playerRef.current?.stop()} aria-label={t("speech.stop")}>
            <span aria-hidden>■</span>
          </button>
        )}
        <label htmlFor={`${ids}-rate`} className="sr-only">
          {t("speech.speed")}
        </label>
        <select
          id={`${ids}-rate`}
          className={selectClass}
          value={String(prefs.rate)}
          onChange={(e) => update({ rate: Number(e.target.value) })}
        >
          {RATES.map((r) => (
            <option key={r} value={String(r)}>
              {r}×
            </option>
          ))}
        </select>
        <button type="button" className="link-quiet text-[13.5px]" aria-expanded={open} aria-controls={`${ids}-opts`} onClick={() => setOpen((o) => !o)}>
          {t("speech.settings")}
        </button>
      </div>

      {open && (
        <div id={`${ids}-opts`} className="sheet-soft enter mt-2 p-3 flex flex-wrap items-center gap-x-5 gap-y-2">
          <label className="flex items-center gap-2 min-w-0">
            <span className="text-ink-2">{t("speech.voice")}</span>
            <select
              className={selectClass}
              value={useNatural ? "__natural" : ranked.some((r) => r.voice.voiceURI === chosenUri) ? chosenUri : ""}
              onChange={(e) =>
                e.target.value === "__natural"
                  ? update({ engine: "natural" })
                  : update({ engine: "device", voice: { ...prefs.voice, [lang]: e.target.value || undefined } })
              }
            >
              {natural && !naturalFailed && <option value="__natural">{t("speech.natural")}</option>}
              <option value="">
                {t("speech.voiceAuto")}
                {ranked[0] ? ` (${ranked[0].voice.name})` : ""}
              </option>
              {good.length > 0 && (
                <optgroup label={t("speech.goodVoices")}>
                  {good.map((r) => (
                    <option key={r.voice.voiceURI} value={r.voice.voiceURI}>
                      {r.voice.name}
                    </option>
                  ))}
                </optgroup>
              )}
              {other.length > 0 && (
                <optgroup label={t("speech.otherVoices")}>
                  {other.map((r) => (
                    <option key={r.voice.voiceURI} value={r.voice.voiceURI}>
                      {r.voice.name}
                    </option>
                  ))}
                </optgroup>
              )}
            </select>
          </label>
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={prefs.codeMode === "skip"} onChange={(e) => update({ codeMode: e.target.checked ? "skip" : "mention" })} />
            <span className="text-ink-2">{t("speech.skipCode")}</span>
          </label>
          {voices.length > 0 && ranked.length === 0 && <p className="basis-full text-[13.5px] text-ink-3">{t("speech.noVoice")}</p>}
        </div>
      )}

      {!useNatural && status !== "idle" && ranked.length > 0 && good.length === 0 && (
        <p className="mt-1.5 text-[13.5px] text-ink-3">{t("speech.robotNote")}</p>
      )}
      <p aria-live="polite" aria-atomic="true" className={reading ? "mt-1.5 truncate text-[13.5px] text-ink-3" : "sr-only"}>
        {reading && (
          <>
            <span className="kicker mr-1.5">{t("speech.reading")}</span>
            {reading}
          </>
        )}
      </p>
    </div>
  );
}
