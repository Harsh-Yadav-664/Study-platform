import {
  AstWarning,
  ExecutionResult,
  PublicChallenge,
  WatchdogSignal,
} from "@/types/learning";

export function extractMistakeTags(result: ExecutionResult): string[] {
  const tags = new Set<string>();

  if (result.syntaxError) {
    tags.add("Syntax & Indentation");
  }
  if (result.runtimeError) {
    const t = result.runtimeError.type;
    if (t === "KeyError" || t === "IndexError") tags.add("Bounds & Missing Keys");
    else if (t === "TypeError" || t === "AttributeError") tags.add("Types & None Returns");
    else if (t === "ValueError") tags.add("Input Validation & Shapes");
    else if (t === "NameError" || t === "UnboundLocalError") tags.add("Scope & Naming");
    else tags.add("Runtime Logic");
  }

  for (const w of result.astWarnings) {
    if (w.rule === "no_mutable_default" || w.rule === "ban_list_mutation_in_loop") {
      tags.add("Mutability & State Traps");
    } else if (w.rule === "no_loops_in_numpy") {
      tags.add("NumPy Vectorization");
    } else if (w.rule === "warn_nested_loops") {
      tags.add("Time Complexity (O(n²))");
    } else if (w.rule === "missing_class" || w.rule === "missing_method") {
      tags.add("OOP Structure");
    }
  }

  const failedTests = result.testResults.filter((t) => !t.passed);
  if (failedTests.length > 0 && !result.syntaxError && !result.runtimeError) {
    const anyAssertion = failedTests.some((t) => t.error?.type === "AssertionError");
    const anyValue = failedTests.some((t) => t.error?.type === "ValueError");
    if (anyValue) tags.add("Edge-Case Validation");
    else if (anyAssertion) tags.add("Edge Cases & Logic");
    else tags.add("Runtime Edge Cases");
  }

  return Array.from(tags);
}

export function buildWatchdogSignals(params: {
  challenge: PublicChallenge;
  code: string;
  selectedApproachId?: string;
  result?: ExecutionResult;
  astWarningsOnly?: AstWarning[];
  consecutiveFailures: number;
  editChurnCount: number;
}): WatchdogSignal[] {
  const {
    challenge,
    selectedApproachId,
    result,
    astWarningsOnly,
    consecutiveFailures,
    editChurnCount,
  } = params;
  const signals: WatchdogSignal[] = [];
  const now = Date.now();

  const warnings = result ? result.astWarnings : astWarningsOnly ?? [];

  for (const w of warnings) {
    signals.push({
      id: `ast-${w.rule}-${w.line ?? 0}`,
      severity: w.severity === "error" ? "error" : w.severity === "warning" ? "warning" : "nudge",
      title: w.title,
      message: w.message,
      source: "ast",
      timestamp: now,
    });
  }

  // Approach alignment check
  const chosen = challenge.approaches.find((a) => a.id === selectedApproachId);
  if (chosen && chosen.isOptimal && warnings.some((w) => w.rule === "warn_nested_loops")) {
    signals.push({
      id: "approach-mismatch",
      severity: "nudge",
      title: "Approach check",
      message: `You picked "${chosen.title}", which is awesome! Notice your current code still uses a nested loop—can a single dictionary or window pass replace the inner loop?`,
      source: "ast",
      timestamp: now,
    });
  }

  if (result) {
    if (result.ok) {
      signals.push({
        id: "solved-praise",
        severity: "praise",
        title: "Nailed it!",
        message:
          consecutiveFailures > 0
            ? `Solid persistence—you worked through ${consecutiveFailures} failing run(s) and passed all ${result.totalCount} tests without needing someone else to write it for you!`
            : `Clean first-try pass across all ${result.totalCount} test cases (${result.durationMs}ms). That logic is genuinely yours now.`,
        source: "telemetry",
        timestamp: now,
      });
    } else if (result.syntaxError) {
      signals.push({
        id: "syntax-friend",
        severity: "error",
        title: `Line ${result.syntaxError.line ?? "?"}: Syntax hiccup`,
        message: `${result.syntaxError.plainEnglish} ${result.syntaxError.suggestion}`,
        source: "traceback",
        timestamp: now,
      });
    } else if (result.runtimeError) {
      signals.push({
        id: "runtime-friend",
        severity: "error",
        title: `${result.runtimeError.type} on line ${result.runtimeError.line ?? "?"}`,
        message: `${result.runtimeError.plainEnglish} ${result.runtimeError.suggestion}`,
        source: "traceback",
        timestamp: now,
      });
    } else {
      const firstFail = result.testResults.find((t) => !t.passed);
      if (result.passedCount > 0 && firstFail) {
        signals.push({
          id: "partial-praise",
          severity: "praise",
          title: `Nice progress (${result.passedCount}/${result.totalCount} passing)`,
          message: `You already got the core cases working! Only "${firstFail.name}" tripped things up.`,
          source: "telemetry",
          timestamp: now,
        });
      }

      if (firstFail?.failureHint) {
        signals.push({
          id: "test-nudge",
          severity: "nudge",
          title: `Stuck on "${firstFail.name}"?`,
          message: firstFail.failureHint,
          source: "telemetry",
          timestamp: now,
        });
      } else if (firstFail?.error) {
        signals.push({
          id: "test-err",
          severity: "warning",
          title: `Failed "${firstFail.name}" (${firstFail.error.type})`,
          message: `${firstFail.error.plainEnglish} ${firstFail.error.suggestion}`,
          source: "traceback",
          timestamp: now,
        });
      }

      if (consecutiveFailures >= 3) {
        signals.push({
          id: "thrash-nudge",
          severity: "nudge",
          title: "Friendly Prof check-in",
          message: `You've hit ${consecutiveFailures} consecutive failing runs on this spot. Pause typing for 10 seconds, trace the failing input by hand, or unlock Hint #1 below instead of guessing edits!`,
          source: "telemetry",
          timestamp: now,
        });
      }
    }
  } else if (editChurnCount >= 18 && warnings.length === 0) {
    signals.push({
      id: "churn-nudge",
      severity: "nudge",
      title: "Lots of rewrites detected",
      message:
        "Take a breath and hit 'Run & Check' to test what you have so far—seeing real test output beats rewriting in your head!",
      source: "telemetry",
      timestamp: now,
    });
  }

  return signals;
}

export function generateBuiltInMentorReply(params: {
  question: string;
  challenge: PublicChallenge;
  code: string;
  lastResult: ExecutionResult | null;
  hintsUsed: number;
}): string {
  const { question, challenge, code, lastResult, hintsUsed } = params;
  const q = question.toLowerCase();

  if (q.includes("give") && (q.includes("answer") || q.includes("solution") || q.includes("full code"))) {
    return "I won't spoil the full code in mentor mode—that's the exact ChatGPT trap we're breaking! Instead, check the next Hint or look at the Concept Card to write the next 3 lines yourself. (If you're totally done and want to compare, you can still use 'Reveal Solution'.)";
  }

  if (lastResult?.syntaxError) {
    return `Before worrying about logic, let's clear the ${lastResult.syntaxError.type} on line ${lastResult.syntaxError.line ?? "?"}: ${lastResult.syntaxError.plainEnglish}\n\nTry this: ${lastResult.syntaxError.suggestion}`;
  }

  if (lastResult?.runtimeError) {
    const locals = lastResult.runtimeError.localsSnapshot
      ? Object.entries(lastResult.runtimeError.localsSnapshot)
          .slice(0, 4)
          .map(([k, v]) => `${k}=${v}`)
          .join(", ")
      : "";
    return `Your code ran up to line ${lastResult.runtimeError.line ?? "?"} and hit a ${lastResult.runtimeError.type}.\n\n${lastResult.runtimeError.plainEnglish}\n\nNext step: ${lastResult.runtimeError.suggestion}${
      locals ? `\n\nVariables at the crash: ${locals}` : ""
    }`;
  }

  if (lastResult && !lastResult.ok) {
    const firstFail = lastResult.testResults.find((t) => !t.passed);
    const partial =
      lastResult.passedCount > 0
        ? `First, props—you're already passing ${lastResult.passedCount}/${lastResult.totalCount} tests! `
        : "Let's untangle this step-by-step. ";
    const specific = firstFail?.failureHint
      ? `For "${firstFail.name}": ${firstFail.failureHint}`
      : firstFail?.error
        ? `In "${firstFail.name}", ${firstFail.error.plainEnglish} ${firstFail.error.suggestion}`
        : "Trace your edge cases carefully.";
    const hintRef = challenge.hints[Math.min(hintsUsed, challenge.hints.length - 1)];
    return `${partial}${specific}\n\nMentor nudge: ${hintRef}`;
  }

  if (code.trim() === challenge.starterCode.trim()) {
    return `Good place to start! First pick an approach in the "Think Before Typing" panel, then write just the input validation or base step for ${challenge.title}.\n\nStarter nudge: ${challenge.hints[0]}`;
  }

  const nextHint = challenge.hints[Math.min(hintsUsed, challenge.hints.length - 1)];
  return `Looking at "${challenge.title}"—focus on ${challenge.conceptCard.mentalModel}\n\nTry running tests with a quick \`print(...)\` inside your function to inspect values, or check this nudge:\n${nextHint}`;
}
