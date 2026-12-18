/**
 * English strings for the site's shell: navigation, header, page intros and the buttons around them.
 * Lessons themselves are English content and are not in here.
 * Every key must also be in hi.ts (the type there enforces it, and tests/i18n.test.ts checks it).
 */
export const en = {
  /* ---------- language ---------- */
  "lang.label": "Language",
  "lang.note": "Lessons are in English. Hindi covers menus, buttons and page guides, and any topic can be translated to Hindi by AI.",
  "lang.toEnglish": "Switch to English",
  "lang.toHindi": "Switch to Hindi",

  /* ---------- app navigation ---------- */
  "nav.main": "Main",
  "nav.today": "Today",
  "nav.roadmap": "Roadmap",
  "nav.practice": "Practice",
  "nav.quiz": "Quiz",
  "nav.plan": "Plan",
  "nav.progress": "Progress",

  /* ---------- app header ---------- */
  "header.search": "Search topics",
  "header.profile": "Profile",
  "header.settings": "Settings",
  "header.saveProgress": "Save progress",
  "header.solvedAlone": "Solved alone",
  "header.solvedAloneTitle": "First tries on solo questions, with no hints",
  "header.focusTitle": "Your focus track. Switch it here.",

  /* ---------- public site header and footer ---------- */
  "site.nav": "Site",
  "site.roadmap": "Roadmap",
  "site.plans": "Plans",
  "site.howYouLearn": "How you learn",
  "site.syllabus": "Syllabus",
  "site.questions": "Questions",
  "site.signIn": "Sign in",
  "site.openMyDay": "Open my day",
  "site.startFree": "Start free",
  "site.pythonSyllabus": "Python syllabus",
  "site.aimlSyllabus": "AI and ML syllabus",
  "site.startCheck": "Start the check",

  /* ---------- page intro box ---------- */
  "intro.kicker": "On this page",
  "intro.hide": "Got it, hide this",
  "intro.show": "What's on this page?",

  "intro.today.title": "Your day, ready to go",
  "intro.today.body":
    "Everything for today in one place: reviews before you forget, skills you can skip by proving them, and one new thing to learn. Start at the top and work down.",
  "intro.today.start": "Just want the roadmap? Open it",

  "intro.roadmap.title": "Every topic, zero to interview-ready",
  "intro.roadmap.body":
    "Every topic in order, from zero to interview-ready. Open any topic and start reading; no test needed. Switch to “my path” to see only what you still need, or plan your days around a deadline.",
  "intro.roadmap.start": "Start the first topic",

  "intro.practice.title": "Pick how you want to practise",
  "intro.practice.body":
    "Each room trains something different, and each card below says what. Not sure where to begin? Do Review if something is due, otherwise try Interview questions.",
  "intro.practice.startReview": "Start with Review",
  "intro.practice.startQuestions": "Start with Interview questions",

  "intro.plan.title": "Turn the roadmap into a day-by-day plan",
  "intro.plan.body":
    "Pick a goal, how many days you have and minutes a day, then save. Your Today page then shows each day's topics. Less time makes topics shorter, never skipped.",

  "intro.planJob.title": "Plan from a real job ad",
  "intro.planJob.body":
    "Paste a job ad below. You'll see which skills you already have, which ones we teach that you still need, and what the ad asks for that we don't teach yet. Then make a plan for the gap.",

  "intro.progress.title": "Where you stand",
  "intro.progress.body":
    "Your skill map, your proof (problems solved alone), your repeat mistakes and how far you are on each track. Open any card for the details.",

  "intro.review.title": "Quick reviews, right on time",
  "intro.review.body":
    "Short questions on skills you've already proven, timed for just before you'd forget them. Answer without hints; a few minutes keeps them fresh.",

  "intro.questions.title": "Practise answering like in an interview",
  "intro.questions.body":
    "Questions from topics you've opened. Answer out loud first, then show the answer and rate how it went; your rating decides when it comes back, sometimes worded differently.",

  "intro.aiCode.title": "Find the bug an AI left behind",
  "intro.aiCode.body":
    "Each snippet looks fine and runs, but has the kind of mistake coding assistants really make. Read it, pick what's wrong, then see why.",

  "intro.interview.title": "A real interview, rehearsed",
  "intro.interview.body":
    "A timed 30-minute round with three problems and no help. Want to warm up first? Try the interview questions or the AI code review below.",

  "intro.mistakes.title": "Your repeat slips, fixed one by one",
  "intro.mistakes.body":
    "Every wrong answer is read for the habit behind it. The slips you repeat most are at the top. Press “Fix it” for a short exercise on that one habit.",

  "intro.mistakeTag.title": "One habit, one exercise",
  "intro.mistakeTag.body":
    "This exercise targets only this slip. Solve it, then try another one, until the habit stops coming back.",

  "intro.map.title": "Every skill and where you stand",
  "intro.map.body":
    "Each skill on your path with its status (the colour key is just below). Open a skill for its hands-on lesson, or press “Prove it” to skip one you already know.",

  "intro.proof.title": "Proof of what you can do",
  "intro.proof.body":
    "Only what you solved alone, first try, with no hints, counts here. It's the honest record of your skill, not the hours you spent.",

  "intro.tracks.title": "Choose your subject",
  "intro.tracks.body":
    "Pick the subject you're focusing on now. Roadmap and Plan open on your focus; progress on the other tracks stays saved when you switch.",

  "intro.check.title": "A 5-minute check, no pressure",
  "intro.check.body":
    "A few questions to find what you already know, so your path can skip it. “I don't know” is a fine answer. Don't want a test? The full roadmap is open anyway.",
  "intro.check.start": "Skip it, open the roadmap",

  "intro.settings.title": "Your plan and account",
  "intro.settings.body":
    "Change your minutes a day, target date and path here. Using a guest session? Add an email so your progress isn't lost.",

  "intro.prove.title": "Prove it and skip the lesson",
  "intro.prove.body":
    "Solo questions on this skill, no hints. Get them right and the lesson is skipped; miss one and the skill stays on your path.",

  /* ---------- topic translation ---------- */
  "translate.button": "Read in Hindi",
  "translate.hide": "Hide Hindi",
  "translate.loading": "Translating…",
  "translate.label": "AI translation — may contain mistakes; code and terms stay in English",
  "translate.again": "Try again",

  /* ---------- search (header box and /search) ---------- */
  "search.label": "Search topics",
  "search.placeholder": "Search topics",
  "search.shortcut": "Press / or Ctrl K to search",
  "search.loading": "Looking…",
  "search.none": "No topic matches that yet.",
  "search.error": "Search isn't working right now. Try again in a moment.",
  "search.seeAll": "See all results",
  "search.close": "Close search",
  "search.lesson": "Hands-on lesson",
  "search.page.kicker": "Search",
  "search.page.heading": "Find any topic.",
  "search.page.headingEm": "Type what you're stuck on.",
  "search.page.placeholder": "Try: dictionaries, decorators, overfitting",
  "search.page.button": "Search",
  "search.page.count": "{n} results for “{q}”",
  "search.page.countOne": "1 result for “{q}”",
  "search.page.none": "Nothing matched “{q}”.",
  "search.page.noneHint": "Check the spelling or try a shorter word. Or start with one of these:",
  "search.page.empty": "Type a word or two and we'll look through every topic and lesson, in every subject.",
  "search.page.popular": "Popular topics",
  "search.page.browse": "Or browse the whole roadmap",
  "intro.search.title": "Search every topic",
  "intro.search.body":
    "Small typos are fine, and short words like dict, ml or oop work too. Results are grouped by subject. Open one to read it and take its quick check.",

  /* ---------- random quiz ---------- */
  "quiz.kicker": "Quiz",
  "quiz.heading": "A fresh mix every time.",
  "quiz.headingEm": "See what stuck.",
  "quiz.track": "Subject",
  "quiz.scope": "Questions from",
  "quiz.scope.all": "Everything",
  "quiz.scope.allNote": "Any topic in the subject",
  "quiz.scope.stage": "One stage",
  "quiz.scope.stageNote": "Pick a part of the roadmap",
  "quiz.scope.studied": "What I've studied",
  "quiz.scope.studiedNote": "Topics you've read or checked",
  "quiz.scope.weak": "My weak spots",
  "quiz.scope.weakNote": "Low scores and topics due for a recall",
  "quiz.stage": "Stage",
  "quiz.count": "How many",
  "quiz.countN": "{n} questions",
  "quiz.topicsN": "{n} topics",
  "quiz.start": "Start the quiz",
  "quiz.done": "See my score",
  "quiz.mix": "{n} questions from {topics} topics. Mixed kinds, in random order.",
  "quiz.note.widenedToStudied": "You don't have many weak spots yet, so we added questions from topics you've studied.",
  "quiz.note.widenedToAll": "There weren't enough questions there yet, so we filled the rest from the whole subject.",
  "quiz.note.short": "This subject has fewer questions than that, so here's all of them.",
  "quiz.empty": "No questions to ask here yet. Try another subject or Everything.",
  "quiz.result": "{right} of {total} right",
  "quiz.result.great": "That held up well.",
  "quiz.result.ok": "Good base. A few to look at again.",
  "quiz.result.low": "Worth another pass. That's how it sticks.",
  "quiz.revisit": "Worth another look",
  "quiz.revisitNone": "Nothing missed. Everything you were asked held up.",
  "quiz.again": "Another quiz",
  "quiz.change": "Change settings",
  "intro.quiz.title": "A random quiz across a subject",
  "intro.quiz.body":
    "Pick a subject and where the questions come from: everything, one stage, what you've studied, or your weak spots. Every quiz is a new mix, and at the end you get the topics worth another look.",

  /* ---------- profile ---------- */
  "intro.profile.title": "Your whole record in one place",
  "intro.profile.body":
    "What you've finished, where you slip, and what to practise or revise next. It fills in as you learn, so come back after a few topics.",
  "profile.start": "Open the roadmap",
  "profile.kicker": "Profile",
  "profile.heading": "Everything you've done,",
  "profile.headingEm": "and what's next.",
  "profile.panelError": "This part didn't load. Refresh the page to try again.",
  "profile.empty.first": "Finish your first topic and this fills in.",
  "profile.empty.cta": "Open the roadmap",
  "profile.where.stage": "{track} · Stage {no}",
  "profile.ago.today": "today",
  "profile.ago.yesterday": "yesterday",
  "profile.ago.days": "{n} days ago",

  "profile.summary.title": "Your record",
  "profile.summary.description": "Everything you've done so far, in numbers.",
  "profile.summary.guest": "Guest",
  "profile.summary.guestName": "You, as a guest",
  "profile.summary.since": "Learning since {date}",
  "profile.summary.focus": "Focus: {track}",
  "profile.summary.focusTag": "Focus",
  "profile.summary.streak": "Day streak",
  "profile.summary.best": "best {n}",
  "profile.summary.daysActive": "Days active",
  "profile.summary.answered": "Questions answered",
  "profile.summary.firstTry": "Right first try",
  "profile.summary.of": "{right} of {total}",
  "profile.summary.tracks": "Tracks",
  "profile.summary.topicsDone": "{done} of {total} topics done",
  "profile.summary.skillsProven": "{proven} of {total} skills proven",
  "profile.summary.noRoadmap": "Hands-on skills only, no roadmap yet",
  "profile.summary.solo": "Solved alone, first try, no hints: {alone} of {total}.",

  "profile.nextSteps.title": "What to do next",
  "profile.nextSteps.description": "The three things most worth your time right now.",
  "profile.next.quiz.title": "Try a mixed quiz",
  "profile.next.quiz.why": "Questions from what you've covered, shuffled, so you practise picking the right idea.",
  "profile.next.check.title": "Take the skill check",
  "profile.next.check.why": "A few minutes. It marks what you already know so you can skip it.",
  "profile.next.roadmap.title": "Start the roadmap",
  "profile.next.roadmap.why": "Short topics, each ending in a quick check.",
  "profile.next.plan.title": "Set a time plan",
  "profile.next.plan.why": "Say how many days you have and the plan fits the topics into them.",
  "profile.next.reviews.title.one": "Do your {n} due review",
  "profile.next.reviews.title.other": "Do your {n} due reviews",
  "profile.next.reviews.why": "Recalling just before you'd forget is what makes it stick.",
  "profile.next.weak.title": "Revise {title}",
  "profile.next.weak.why": "{wrong} wrong of {total} so far",
  "profile.next.recall.title": "Recall {title}",
  "profile.next.mistake.title": "Fix the “{label}” habit",
  "profile.next.mistake.why": "It came up {n} times",
  "profile.next.stage.title": "Finish {title}",
  "profile.next.stage.why.one": "{n} topic left · next: {next}",
  "profile.next.stage.why.other": "{n} topics left · next: {next}",
  "profile.next.cards.title.one": "Answer {n} interview question",
  "profile.next.cards.title.other": "Answer {n} interview questions",
  "profile.next.cards.why": "They're due, asked in a new wording.",

  "profile.revise.title": "Revise these",
  "profile.revise.description": "Due for recall, scored low, or not seen in a while.",
  "profile.revise.skillsDue": "Skill reviews due",
  "profile.revise.cardsDue": "Questions due",
  "profile.revise.reason.due": "Recall due",
  "profile.revise.reason.low": "Scored low",
  "profile.revise.reason.old": "Been a while",
  "profile.revise.lastSeen": "Last seen {ago}",
  "profile.revise.lowDetail": "{wrong} wrong of {total} last time",
  "profile.revise.empty": "Nothing to revise yet. Topics you finish show up here when it's time to recall them.",
  "profile.revise.allClear": "All fresh. Nothing is due right now.",

  "profile.activity.title": "Last 14 days",
  "profile.activity.description": "One bar per day. Taller means you did more.",
  "profile.activity.day": "{date}: {n}",
  "profile.activity.topics": "Topics",
  "profile.activity.checks": "Checks",
  "profile.activity.reviews": "Reviews",
  "profile.activity.practice": "Exercises",
  "profile.activity.latest": "Latest",
  "profile.activity.quiet": "Nothing in the last 14 days. One topic today gets you going again.",
  "profile.act.read": "read",
  "profile.act.checks.one": "{right} of {n} check right",
  "profile.act.checks.other": "{right} of {n} checks right",
  "profile.act.practice.one": "{right} of {n} exercise passed",
  "profile.act.practice.other": "{right} of {n} exercises passed",
  "profile.act.reviews.one": "{n} review",
  "profile.act.reviews.other": "{n} reviews",
  "profile.act.cards.one": "{n} interview question",
  "profile.act.cards.other": "{n} interview questions",
  "profile.act.placement": "Skill check",
  "profile.act.interview": "Interview room",

  "profile.strengths.title": "Strong and weak spots",
  "profile.strengths.description": "Where your answers hold up, and where they slip.",
  "profile.strengths.strong": "Strong",
  "profile.strengths.weak": "Needs work",
  "profile.strengths.noneStrong": "Nothing solid yet. Get most of a topic's checks right and it shows here.",
  "profile.strengths.noneWeak": "No weak spots so far.",
  "profile.strengths.scoreLabel": "{right} of {total} right",
  "profile.strengths.stages": "{track}, stage by stage",
  "profile.strengths.stageNo": "Stage {no}",
  "profile.strengths.stageDone": "{done} of {total} topics done",
  "profile.strengths.stagesNote": "Topics done, then your quick-check score on the ones you finished.",

  "profile.mistakes.title": "Habits to fix",
  "profile.mistakes.description": "Slips that keep coming back, from your mistake notebook.",
  "profile.mistakes.empty": "No repeat slips yet. When the same kind of mistake shows up, it lands here with an exercise to fix it.",
  "profile.mistakes.lastSeen": "last on {date}",
  "profile.mistakes.fix": "Fix it",
  "profile.mistakes.total": "Slips logged: {n}",
  "profile.mistakes.all": "Open the mistake notebook",

  "profile.account.title": "Account and plans",
  "profile.account.description": "Who you're signed in as, and your study plans.",
  "profile.account.guest": "You're on a guest session. Add an email so your progress stays safe if this browser is cleared.",
  "profile.account.saveProgress": "Save my progress",
  "profile.account.signedIn": "Signed in as",
  "profile.account.plans": "Study plans",
  "profile.account.noPlans": "No plan yet. Set one and Today fills with the right topics.",
  "profile.account.makePlan": "Make a plan",
  "profile.account.daysLeft.one": "{n} day left",
  "profile.account.daysLeft.other": "{n} days left",
  "profile.account.jobPlan": "Job plan",
  "profile.account.settings": "Open settings",

  /* ---------- read aloud ---------- */
  "speech.label": "Read aloud",
  "speech.listen": "Listen",
  "speech.pause": "Pause",
  "speech.resume": "Resume",
  "speech.stop": "Stop reading",
  "speech.speed": "Reading speed",
  "speech.settings": "Voice settings",
  "speech.voice": "Voice",
  "speech.voiceAuto": "Best on this device",
  "speech.goodVoices": "Natural voices",
  "speech.otherVoices": "Other voices",
  "speech.skipCode": "Skip code examples quietly",
  "speech.noVoice": "This device has no voice for this language, so it may sound off. You can add one in your phone or computer's speech settings.",
  "speech.reading": "Reading",
  "speech.translateNeedsKey": "Hindi translation needs an AI key on the server. Once it's set up, this button works.",
  "speech.translateFailed": "The translation didn't come out right, so it isn't shown. Try again in a moment.",
} as const;

export type DictKey = keyof typeof en;
