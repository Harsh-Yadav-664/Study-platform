# How LogicForge teaches (the teaching loop)

LogicForge's goal isn't more content. It's that a learner understands a topic the first time they really try,
can use it, and still knows it months later. This file says how each topic page does that and why.
The research and sources are in the Claude Doc "How LogicForge should teach so it sticks" (linked in the pull request that added this file).

## The loop on every topic page

1. **Guess first** (new topics only). One question before the notes. A guess, even a wrong one, makes the
   notes stick better (pretesting effect). Recorded as mode `pretest`; never counted as a miss.
2. **Picture it, then read.** The hook (an everyday picture and the one line to remember), then Brief or In depth.
3. **Where you'll use this / Try it for real.** 2-3 real situations and a 10-20 minute task on the learner's own
   laptop and data. Source: `content-src/uses/<track>.py` (rules in `content-src/uses/README.md`), all 574 topics.
4. **Did that click?** Yes / Partly / Not really. On "Partly" or "Not really":
   **Explain it another way.** The learner picks the part that lost them (any point of `covers`, or the whole idea),
   can say what confuses them in their own words, and picks a way:
   simpler words, an everyday picture, step by step, a real use, the common mix-up, or back to basics.
   - With an AI model set up: the explanation is written for them, grounded in the topic's own notes, in a different
     angle from the ones already tried, ending with "Your turn:". Counts toward the coach's daily AI limit.
   - Without one: a built-in explanation assembled from the topic's reviewed content in that shape
     (brief bullets, hook, a worked question with its answer and why, the trap line, real uses, earlier topics).
     Worked questions are never ones from this visit's quick check.
   - Every explanation asks "Did this one click?". Yes: one quick question to lock it in (mode `explain`).
     Still not: the next way is offered, and the topic is marked shaky. After two "still not" on a topic, the
     earlier topics it builds on are linked.
   - What clicks is saved (`explain_events`). The way that has clearly worked for this learner (2+ tries, half
     or more clicked) is picked first next time and named ("Step by step has clicked for you 4 of 5 times").
     The AI coach in practice exercises is told about it too.
   - No "learning style" quiz: matching lessons to a self-declared style has no good evidence (Pashler 2008).
     LogicForge adapts to what actually worked, topic by topic.
5. **Teach it back** (Feynman). Explain it in a few lines. With AI: marked against `covers` (covered, missing,
   wrong) with the one point to fix first; each missing point has "Explain a missing point", which opens step 4
   on it. Without AI: explain it without looking, then tick the points you managed. Under 60% marks the topic shaky.
   The text isn't stored, only the counts (`teachbacks`).
6. **Quick check with "How sure?"** Guessing / Fairly sure / Sure, per question (optional). Sure but wrong is
   flagged and marks the topic shaky (`attempts.confidence`).
7. **Recall later.** Topics come back on the spacing schedule. A shaky topic comes back one step sooner until a
   good recall (75%+) settles it (`topic_progress.shaky`, `effectiveReviews` in `src/server/learner/studyPlan.ts`).

## Code map

- Pure logic and built-in explanations: `src/server/learner/teaching.ts` (unit tests: `tests/teaching.test.ts`)
- Prompts: `src/server/coach/teachPrompt.ts`; coach rule 6b in `src/server/coach/prompts.ts`
- Actions: `src/server/actions/teaching.ts` (`explainAgain`, `rateExplanation`, `teachBack`, `getLearnerStyles`, `teachbackMode`);
  `answerTopicCheck` takes `mode` and `confidence`
- Storage: `src/server/learner/teachingStore.ts`; tables `explain_events`, `teachbacks`; columns `attempts.confidence`,
  `topic_progress.shaky` (migration 0007)
- UI: `src/components/teaching/` (GuessFirst, UsesPanel, ExplainAgain, TeachBack, SingleCheck); "How sure?" in
  `src/components/roadmap/CheckRunner.tsx`; strings in `src/lib/i18n/teaching.ts`
- Content: `content-src/uses/` → `npm run uses:build` → `src/content/uses/*.json`; checked by `npm run content:validate`

## Rules for changes

- Explanations explain for real. Never answer "I don't get it" with only questions (students abandon tutors that
  refuse; KQED 2026 on Khanmigo). Never write the solution to a graded exercise.
- Keep AI explanations grounded in the topic's notes (Kestin 2025: a prompt alone wasn't reliable).
- Don't store what learners type in "what confuses you" or "teach it back"; send it only to the AI model.
