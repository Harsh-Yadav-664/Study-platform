import { NextRequest, NextResponse } from "next/server";
import { CoachRequestSchema } from "@/lib/schemas";
import { getServerSession } from "@/server/auth";
import { SOCRATIC_SYSTEM_PROMPT } from "@/server/coach/prompts";
import { logCoachCall } from "@/server/db/queries";
import { checkRateLimit } from "@/server/rateLimit";

export async function POST(req: NextRequest) {
  const session = await getServerSession();
  if (!session) {
    return NextResponse.json({ error: "Authentication required" }, { status: 401 });
  }

  const limit = checkRateLimit(`coach:${session.user.id}`, 20, 60_000);
  if (!limit.allowed) {
    return NextResponse.json(
      { fallback: true, reason: `Rate limit reached. Retry in ${limit.retryAfterSeconds}s.` },
      { status: 429 }
    );
  }

  let raw: unknown;
  try {
    raw = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body" }, { status: 400 });
  }

  const parsed = CoachRequestSchema.safeParse(raw);
  if (!parsed.success) {
    return NextResponse.json(
      { error: "Validation error", issues: parsed.error.flatten() },
      { status: 400 }
    );
  }

  const body = parsed.data;
  const provider = process.env.AI_PROVIDER || "built-in";

  if (provider === "built-in") {
    return NextResponse.json({ fallback: true, reason: "Built-in Socratic mode active" });
  }

  const userContext = [
    `Mode: ${body.mode}${body.hintLevel ? ` (Hint level ${body.hintLevel}/4)` : ""}`,
    `Challenge: ${body.challengeTitle}`,
    `Prompt summary: ${body.challengePrompt.slice(0, 600)}`,
    body.selectedApproach ? `Chosen approach: ${body.selectedApproach}` : "",
    body.topMistakeTags?.length
      ? `Learner's recurring mistake tags: ${body.topMistakeTags.join(", ")}`
      : "",
    body.astWarnings?.length ? `AST warnings: ${body.astWarnings.join(" | ")}` : "",
    body.lastError ? `Latest error: ${body.lastError}` : "",
    body.failedTests?.length ? `Failed tests: ${body.failedTests.join(" | ")}` : "",
    body.localsSnapshot && Object.keys(body.localsSnapshot).length
      ? `Locals snapshot: ${JSON.stringify(body.localsSnapshot)}`
      : "",
    `Student code:\n\`\`\`python\n${body.userCode}\n\`\`\``,
    `Student asks: ${body.question}`,
  ]
    .filter(Boolean)
    .join("\n\n");

  try {
    if (provider === "gemini") {
      const key = process.env.GEMINI_API_KEY;
      if (!key) return NextResponse.json({ fallback: true, reason: "Missing server Gemini key" });
      const model = process.env.AI_MODEL || "gemini-2.5-flash";
      const resp = await fetch(
        `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(key)}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            systemInstruction: { parts: [{ text: SOCRATIC_SYSTEM_PROMPT }] },
            contents: [{ role: "user", parts: [{ text: userContext }] }],
            generationConfig: { temperature: 0.4, maxOutputTokens: 350 },
          }),
        }
      );
      if (!resp.ok) {
        return NextResponse.json({ fallback: true, reason: `Gemini HTTP ${resp.status}` });
      }
      const data = await resp.json();
      const text = data?.candidates?.[0]?.content?.parts?.[0]?.text as string | undefined;
      if (!text) return NextResponse.json({ fallback: true, reason: "Empty Gemini response" });
      const tokensIn = Number(data?.usageMetadata?.promptTokenCount ?? 0);
      const tokensOut = Number(data?.usageMetadata?.candidatesTokenCount ?? 0);
      await logCoachCall({
        userId: session.user.id,
        role: "assistant",
        content: text,
        model,
        tokensIn,
        tokensOut,
      });
      return NextResponse.json({ reply: text, provider: "gemini" });
    }

    if (provider === "openai" || provider === "groq") {
      const key = provider === "groq" ? process.env.GROQ_API_KEY : process.env.OPENAI_API_KEY;
      if (!key) return NextResponse.json({ fallback: true, reason: `Missing server ${provider} key` });
      const baseUrl =
        provider === "groq"
          ? "https://api.groq.com/openai/v1/chat/completions"
          : "https://api.openai.com/v1/chat/completions";
      const model =
        process.env.AI_MODEL ||
        (provider === "groq" ? "llama-3.3-70b-versatile" : "gpt-4o-mini");

      const resp = await fetch(baseUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${key}`,
        },
        body: JSON.stringify({
          model,
          temperature: 0.4,
          max_tokens: 350,
          messages: [
            { role: "system", content: SOCRATIC_SYSTEM_PROMPT },
            { role: "user", content: userContext },
          ],
        }),
      });
      if (!resp.ok) {
        return NextResponse.json({ fallback: true, reason: `${provider} HTTP ${resp.status}` });
      }
      const data = await resp.json();
      const text = data?.choices?.[0]?.message?.content as string | undefined;
      if (!text) return NextResponse.json({ fallback: true, reason: "Empty LLM response" });
      await logCoachCall({
        userId: session.user.id,
        role: "assistant",
        content: text,
        model,
        tokensIn: Number(data?.usage?.prompt_tokens ?? 0),
        tokensOut: Number(data?.usage?.completion_tokens ?? 0),
      });
      return NextResponse.json({ reply: text, provider });
    }

    return NextResponse.json({ fallback: true, reason: "Unsupported server AI provider" });
  } catch (err) {
    return NextResponse.json({
      fallback: true,
      reason: err instanceof Error ? err.message : "Coach route error",
    });
  }
}
