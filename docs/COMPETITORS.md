# What other learning sites offer, and what LogicForge does about it

Research done on 22 Dec 2026 from each site's own pages, help centres and a few studies. Every claim
has its source. Where a page couldn't be read, it says "not confirmed". Prices change, so only two
are given, both read on their official pages that day.

## The sites

| Site | What it offers for learning | What it had that LogicForge lacked | Sources |
|---|---|---|---|
| LeetCode | Premium: company-tagged questions, timed company mock assessments, debugger, an AI helper. Daily challenge, check-in coins, weekly contests. Premium yearly US$299 (read 22 Dec 2026). | Company-style timed mocks, daily challenge, contests | https://leetcode.com/subscribe/ · https://leetcode.com/discuss/general-discussion/3620981/Different-Ways-of-Earning-LeetCoins/ |
| HackerRank | Interview prep kits, skills certifications, contests | Certification | https://www.hackerrank.com/llms.txt |
| Codecademy | AI learning assistant, AI interview simulator, job-readiness checker, certificates and exams, career paths | Job-readiness score, certificates | https://help.codecademy.com/hc/en-us/articles/23400751016859-AI-Features-available-on-Codecademy · https://help.codecademy.com/hc/en-us/articles/6844743588635-Difference-between-Plus-and-Pro |
| DataCamp | AI tutor that adapts to level and goals; certifications made of timed exams plus a practical case study | Certification with a timed exam | https://support.datacamp.com/hc/en-us/articles/39923800087703 · https://support.datacamp.com/hc/en-us/articles/7633418410519 |
| Coursera Coach | AI coach with skill checks, feedback and personal explanations | Little beyond LogicForge's coach | https://blog.coursera.org/coursera-coach-providing-essential-learner-support |
| Scrimba | Screencasts you can pause and edit, projects, certificates | Pause-and-edit video, projects | https://scrimba.com/articles/scrimba-vs-codecademy-which-is-better-for-learning-to-code/ |
| Brilliant | Daily streak with automatic streak protection, weekly leagues | Streak with protection | https://brilliant.org/help/features/what-is-a-streak · https://brilliant.org/help/features/what-are-leagues-and-leaderboards/ |
| Boot.dev | XP and leaderboards, a Socratic AI helper, practice made from weak spots and spacing, checked on the backend | Weak-spot practice generation | https://www.boot.dev/blog/news/training-grounds-launch |
| freeCodeCamp | Free verified Python certification: lessons, labs, 5 projects, then a randomised timed exam | Randomised timed certificate exam | https://www.freecodecamp.org/news/freecodecamps-new-python-certification-is-now-live/ |
| W3Schools | Try-it editor, exercises, quizzes, streaks, certificate exams (one adaptive) | Certificate exams | https://www.w3schools.com/academy/academy_certification_exams.php |
| GeeksforGeeks | Problem of the Day with streak rules (viewing the editorial first breaks the streak), thousands of user-written interview experiences | Daily problem with "no peeking" rule | https://www.geeksforgeeks.org/problem-of-the-day/rule-book |
| Coding Ninjas (Code360) | Company interview bundles and weekly contests exist; contents not confirmed (pages didn't load) | Not confirmed | https://www.naukri.com/code360/interview-bundle/coding-ninjas |
| Scaler | Live classes, mentors, mock interviews; Scaler Topics has challenges and contests | Human mentors | https://www.scaler.com/topics/scaler-academy-review-a-honest-look-at-the-program/ |
| PW Skills | Live and recorded classes, doubt support, a coding lab, certificates; teaching language not confirmed | Live doubt support | https://www.pw.live/pwskills |
| CodeWithHarry | Hindi video courses (Python, DSA, ML) and notes | Real Hindi teaching | https://www.codewithharry.com/videos/ |
| GUVI | Courses in many Indian languages: explains in the native language, keeps English tech terms | Real vernacular teaching | https://yourstory.com/2025/05/guvi-breaking-language-barriers-tech-vernacular-coding |
| Khanmigo | Tutor that never gives the answer; code feedback; voice. US$4/mo or US$44/yr (read 22 Dec 2026) | Voice input | https://khanmigo.ai/learners |
| Exercism | 151 Python exercises, free volunteer mentors, automatic code analysis | Human code review | https://www.exercism.org/tracks/python |
| CS50 Duck | Explains highlighted code, style feedback, guardrails against giving solutions | Explain-this-code | https://cs.harvard.edu/malan/publications/V1fp0567-liu.pdf |
| Python Tutor | Steps through code drawing variables, the call stack, aliasing | Code visualiser | https://pythontutor.com/articles/python-visualizer.html |
| Duolingo | Streak freezes and milestones, with measured effects on daily use | Streak freezes | https://blog.duolingo.com/how-duolingo-streak-builds-habit |

## What the evidence says

- Practice testing and spacing are "high utility"; rereading and highlighting are "low" (Dunlosky et al.).
  https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html
- Interleaved (mixed) practice: 61% vs 38% on a delayed test in a 54-classroom trial.
  https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-spaced-and-interleaved-mathematics-practice-rohrer-hartwig.pdf
- Learners whose first language isn't English struggle with English material; simpler language and
  inline dictionaries help (Guo, CHI 2018). https://pg.ucsd.edu/publications/non-native-english-speakers-learning-programming_CHI-2018.txt
- In an LLM tutor study, non-native speakers mixed English keywords into questions in their own language,
  and the tutor was changed to answer in the question's language. https://arxiv.org/html/2411.02725v1

## What we built (this release)

1. **Teaching fully in Hindi** with English tech terms kept (GUVI's approach). See docs/HINDI.md.
2. **Tap-a-term glossary**: 303 words with Hindi meanings, English and Hindi lines and an example, underlined in lessons; `/glossary` to search them (Guo 2018).
3. **Coach answers in the learner's language** (CodeHelp study).
4. **Daily challenge with a streak and freezes**: 3 questions (one recall, two fresh); showing an answer first doesn't count (GeeksforGeeks rule); a freeze every 7 days, up to 2 (Duolingo, Brilliant). `/daily`.
5. **Interleaved practice**: "Mixed practice" quiz scope (one question per topic, neighbours from different stages), and reviews and card drills now alternate subjects and topics.
6. **Timed online-assessment mocks**: campus-OA and product-company styles with section timers, no help, coding problems graded by hidden tests, and a report of where marks were lost (LeetCode's timed mocks; the campus OA as a first round). Styles only, never a company's real test. `/assess`.
7. **Certificate exam** per subject: unlocks after half the core and interview topics, 40 random questions in 45 minutes, pass 70%, a week between attempts, a public verify link that shows only name, subject, band and date (freeCodeCamp, W3Schools, DataCamp). Says plainly it's a LogicForge certificate, not a degree. `/certificate`, `/verify/<id>`.
8. **Step-through code visualiser** in the browser (Python Tutor): line, frames, variables, which names share one object, output. `/visualise`, and "Visualise my code" on exercises.
9. **Flashcard export**: interview cards and memory hooks to Anki (TSV), CSV and print. `/cards`.
10. **Job-readiness score** for five roles with the three biggest gains (Codecademy's job-readiness checker). `/readiness`, and a profile panel.

## Where LogicForge is already the same or better

- A hint ladder, then solution approaches, then an optional reveal: the AI tutors above refuse answers; LogicForge gives a path to the answer the learner controls.
- A skill check that builds a personal path, plus spaced reviews (on par with DataCamp and Boot.dev).
- Not seen at any site checked: paste a job description for a skill-gap plan, time-boxed plans (3 days to 3 months), "an AI wrote this code, find the bug" questions, and a mistakes page grouped by mistake type.
- One place for a full roadmap, a browser runner with hidden tests, twisted interview cards and a mock interview room.

## What we chose not to build yet, and why

- **Contests, leagues and leaderboards**: they need many active learners to mean anything.
- **Points redeemable for rewards**: real rewards cost money; no payments work in this release.
- **Human or peer code review, interview-experience library**: need moderators.
- **Voice questions to the coach in Hindi**: speech-to-text for Indian languages is still error-prone (https://arxiv.org/pdf/2601.15339).
- **AI-generated practice variants**: worth doing once a hidden-test sandbox can check every generated problem before a learner sees it.
- **Pause-and-edit video**: needs recorded courses of our own.
- **Company-named question sets**: only with publicly sourced patterns, never presented as official; left for later.
