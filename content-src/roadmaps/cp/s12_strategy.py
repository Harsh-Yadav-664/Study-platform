from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 12,
    "id": "cp-strat",
    "title": "Contest strategy and growth",
    "goal": "Improve your rating steadily and perform under contest pressure.",
}

TOPICS = [
    topic(
        "cp-strat-contest", "During a contest", "core", 3, 4, 16,
        covers=[
            "Reading all problems quickly in the first minutes",
            "Ordering by difficulty and points: problem order, the scoreboard, point values",
            "When to move on: a time box and the signs you are stuck",
            "Penalties and wrong submissions: Codeforces points, ICPC-style penalty time, AtCoder and LeetCode",
            "Last-minute submissions and partial credit in online assessments",
            "After the contest: upsolve and learn why you failed",
        ],
        brief=md("""
            - **Skim every problem** in the first few minutes: note the limits and a one-line guess at the technique for each.
            - **Order:** Codeforces and AtCoder problems roughly rise in difficulty; ICPC problems don't, so use the scoreboard (what many teams solved is probably easy).
            - **Time-box:** if 20-30 minutes pass without a new idea, switch problems and come back later.
            - **Know the penalty rules.** Codeforces Div. 1/2: points decay every minute, 50 lost per wrong try. ICPC: solved count, then penalty minutes (solve time + 20 per wrong try, only on solved problems). Div. 3/4 and Educational: 10 minutes.
            - **Last minutes:** submit the unproven idea that passes samples; in campus online assessments, submit a brute force for partial marks.
            - **After:** upsolve the first problem you couldn't solve.
            - **Trap:** resubmitting after WA without finding the bug. Each blind resubmit adds penalty and teaches nothing.
        """),
        deep=md("""
            ### The first five minutes
            Read every statement quickly, not just problem A. For each one write a line: the limits, what is asked, and a first guess ("C: n ≤ 2·10⁵, minimise the maximum, binary search on the answer?"). This costs a few minutes and pays back in three ways: you spot an easy problem hiding late in the set, your brain works on the harder ones in the background, and you won't spend an hour on a problem you would have skipped if you had read the next one.

            ### Choosing the order
            - **Codeforces Div. 2/3/4 and AtCoder ABC:** problems are roughly sorted by difficulty and AtCoder prints point values (100, 200, 300...). Solve in order, fast, then decide how far to go.
            - **ICPC and many team contests:** problems are in alphabetical order with no link to difficulty. After 15-20 minutes the scoreboard tells you which problems are easy: the one 40 teams have solved is the one to read again.
            - **Campus online assessments (HackerRank-style):** often 2-4 problems with marks per passed test case. Read all of them first, because the second may be easier than the first.
            - **Standard Codeforces rounds:** each problem's value decays with time, so a fast A and B matter as much as a slow C.

            ### Penalties: read the rules of this round
            | Format | Ranked by | A wrong submission costs |
            |---|---|---|
            | Codeforces Div. 1/2 | points; a problem worth x loses x/250 per minute in a two-hour round, never below 30% | 50 points, only if you later solve it |
            | Codeforces Div. 3/4, Educational | problems solved, then penalty time | 10 minutes, only if you later solve it |
            | ICPC | problems solved, then penalty time | 20 minutes, only if you later solve it |
            | AtCoder ABC | score, then time | 5 minutes |
            | LeetCode weekly | score, then finish time | 5 minutes |

            Compilation errors don't count on these platforms, and on Codeforces a failure on the first test usually doesn't either. Penalty time in ICPC is the sum, over solved problems, of the minute you solved it plus 20 per rejected try before that:

            ```cpp
            // solved at minutes 12 (0 wrong), 47 (2 wrong), 130 (1 wrong); one unsolved with 3 wrong
            // penalty = 12 + (47 + 40) + (130 + 20) = 249, solved = 3; the unsolved tries cost nothing
            ```

            Two consequences: in ICPC one more solved problem beats any amount of penalty, and solving easy problems early lowers penalty more than anything else. In standard Codeforces rounds, resubmitting a problem that already passed pretests counts the old submission as a wrong try and re-times the problem, so only do it for a real bug.

            ### When to move on
            Set a time box before you start a problem (say 25 minutes for "this should be my level"). Move on when:
            - the box is up and you have no new idea, only the same one rephrased;
            - you are changing code at random hoping WA goes away;
            - the scoreboard shows the next problem solved by many more people than this one.

            After a WA, run a two-minute checklist before resubmitting: overflow (`long long`?), n = 1 and all-equal input, output format, resetting globals between test cases. If that finds nothing and time allows, write a brute force and stress test.

            ### The last minutes
            - ICPC-style rules: an idea that passes the samples but isn't proven is worth submitting; wrong tries on a problem you don't solve cost nothing.
            - Standard Codeforces: a late solve still earns at least 30% of its value.
            - Online assessments: submit the brute force for the small tests now, then try the full solution.
            - Don't touch an Accepted problem to "clean it up" in the last five minutes.
            - Remove debug output from `cout` before every submit; print debug lines to `cerr` or wrap them in `#ifdef LOCAL`.

            ### After the contest
            The contest measures you; the upsolve improves you. Within a day, solve the first problem you couldn't, and maybe one more. Think for your time box, then read only the key idea of the editorial, then code it yourself. Write one line in your mistakes notebook: what blocked you ("didn't see it was a graph", "overflow in a product"). If a solution failed system tests or got hacked, find the exact test that broke it.

            Use it when: every rated contest, every online assessment and every timed interview round.
        """),
        interview=[
            card("You have 90 minutes for three problems in a campus online assessment. How do you plan it?",
                 "Read all three first (5 minutes), estimate each, and start with the one you can finish. Because marks are usually per test case, submit a correct brute force early for partial credit, then improve the complexity. Keep the last 10 minutes for submitting whatever you have.",
                 twists=["Problem 2 looks easier than problem 1. Do you still solve them in order?",
                         "Your O(n²) solution passes 6 of 15 tests. Do you optimise it or move to problem 3?"]),
            card("How does ICPC penalty time work, and what does it change about strategy?",
                 "Teams are ranked by problems solved, then by penalty: for each solved problem, the minute it was solved plus 20 minutes per rejected try before it. Wrong tries on unsolved problems are free, so late gambles cost nothing, and solving easy problems early matters a lot.",
                 twists=["Team X solved 6 with 900 penalty minutes, team Y 5 with 300. Who ranks higher?",
                         "Does a compile error add 20 minutes?"], trap=True),
            card("When do you abandon a problem mid-contest?",
                 "When a time box set in advance runs out with no new idea, when I'm changing code at random, or when the scoreboard shows an easier unsolved problem. I write down where I was so I can come back.",
                 twists=["What is the cost of not moving on, in a standard Codeforces round where points decay?"]),
            card("You got WA on test 5. What do you do before resubmitting?",
                 "Check the cheap causes: overflow, edge cases like n = 1 or all-equal values, output format, and state not reset between test cases. If none is it, write a brute force and compare on small random tests.",
                 twists=["Why is resubmitting with a small random change a bad idea under every scoring rule?"]),
            card("What does a good post-contest routine look like?",
                 "Upsolve the first problem I couldn't solve within a day, read only the editorial's idea after a time box, implement it myself, and log the reason I missed it so the same gap doesn't cost me again.",
                 twists=["Why is reading the editorial code first worse than reading only the idea?"]),
        ],
        checks=[
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct Attempt { bool solved; int minute; int wrong; };
                int main() {
                    vector<Attempt> ps{{true, 12, 0}, {true, 47, 2}, {false, 0, 3}, {true, 130, 1}};
                    int solved = 0, pen = 0;
                    for (auto& p : ps)
                        if (p.solved) { solved++; pen += p.minute + 20 * p.wrong; }
                    cout << solved << " " << pen << "\\n";
                }
                """, ["3 249", "3 309", "4 249", "3 189"], 0,
                    "ICPC penalty adds the solve minute plus 20 per wrong try, only for solved problems. The unsolved problem's 3 wrong tries cost nothing."),
            predict("""
                auto score = [](int x, int minute, int wrong) {
                    return max(3 * x / 10, x - x / 250 * minute - 50 * wrong);
                };
                cout << score(1000, 30, 2) << " " << score(500, 120, 3) << "\\n";
                """, ["780 150", "780 110", "880 260", "1000 500"], 0,
                    "1000 - 4·30 - 100 = 780. For the second, 500 - 240 - 150 = 110, but the score never falls below 30%, which is 150."),
            predict("""
                vector<tuple<int, int, string>> teams{{5, 610, "Alpha"}, {6, 900, "Beta"}, {5, 480, "Gamma"}};
                sort(teams.begin(), teams.end(), [](auto& a, auto& b) {
                    if (get<0>(a) != get<0>(b)) return get<0>(a) > get<0>(b);
                    return get<1>(a) < get<1>(b);
                });
                for (auto& t : teams) cout << get<2>(t) << " ";
                cout << "\\n";
                """, ["Beta Gamma Alpha", "Gamma Alpha Beta", "Beta Alpha Gamma", "Gamma Beta Alpha"], 0,
                    "More solved problems always wins; penalty only breaks ties. Beta's 900 minutes don't matter against 5-problem teams."),
            predict("""
                vector<pair<char, int>> solves{{'A', 8000}, {'B', 5200}, {'C', 900}, {'D', 2300}, {'E', 120}};
                sort(solves.begin(), solves.end(), [](auto& a, auto& b) { return a.second > b.second; });
                for (auto& [name, cnt] : solves) cout << name;
                cout << "\\n";
                """, ["ABDCE", "ABCDE", "EDCBA", "ABDEC"], 0,
                    "Reading the scoreboard: D has more solves than C, so D is probably easier. In ICPC sets this matters even more, since the letters say nothing."),
            predict("""
                vector<int> need{25, 10, 15, 30};   // estimated minutes per remaining problem
                sort(need.begin(), need.end());
                int left = 40, done = 0;
                for (int m : need)
                    if (m <= left) { left -= m; done++; }
                cout << done << " " << left << "\\n";
                """, ["2 15", "1 15", "3 0", "2 0"], 0,
                    "With little time left, take the quickest wins first: 10 + 15 = 25 minutes, leaving 15, which is too little for the 25-minute one."),
            concept("In ICPC rules, what does a rejected submission on a problem your team never solves cost?",
                    ["Nothing", "20 penalty minutes", "One solved problem", "Disqualification from that problem"], 0,
                    "Penalty minutes are only added for problems you solve, so a late gamble on an unsolved problem is free."),
            review("An AI wrote this ICPC scoreboard helper. Which line is wrong?", """
                int solved = 0, pen = 0;
                for (auto& p : problems) {
                    pen += 20 * p.wrong;
                    if (p.solved) {
                        solved++;
                        pen += p.minute;
                    }
                }
                """, ["Line 3: wrong tries on unsolved problems are counted; it must be inside the if", "Line 6: the minute shouldn't be added",
                      "Line 1: pen must be long long", "Nothing is wrong"], 0,
                   "Only problems you solve carry penalty. Moving line 3 inside the `if` fixes it."),
            review("An AI's DP solution passes every sample locally but gets WA on test 1 when submitted. Why?", """
                for (int i = 1; i <= n; i++) {
                    dp[i] = max(dp[i - 1], dp[i - 2] + a[i]);
                    cout << "dp[" << i << "] = " << dp[i] << "\\n";
                }
                cout << dp[n] << "\\n";
                """, ["Line 3: debug output goes to stdout, so the judge sees extra lines", "Line 2: the recurrence is wrong",
                      "Line 5: endl is required for the last line", "Nothing; the judge is broken"], 0,
                   "The checker reads everything on stdout. Print debug lines to cerr, or behind #ifdef LOCAL, or delete them."),
            scenario("You've spent 40 minutes on problem C with no new idea. The scoreboard shows D solved by twice as many people as C. What do you do?",
                     ["Write a note of where you are on C and switch to D", "Keep going on C; switching wastes the 40 minutes",
                      "Resubmit C with small changes", "Stop the contest"], 0,
                    "The 40 minutes are spent either way. D is probably easier for this field, and you can come back to C with a fresh head."),
            scenario("Eight minutes are left in an ICPC-style round. Your greedy for problem F passes the samples but you can't prove it. What's the best move?",
                     ["Submit it: a wrong try on an unsolved problem costs nothing", "Don't submit; unproven ideas add penalty",
                      "Spend the time writing a proof", "Resubmit your already-accepted problems to be safe"], 0,
                    "If it's wrong you lose nothing; if it's right it's one more problem, which beats any penalty."),
            fill("Fill in the comparator so teams with more solved problems rank first (prints `B A`).", """
                vector<pair<int, int>> t{{4, 300}, {5, 700}};   // {solved, penalty}
                vector<char> name{'A', 'B'};
                vector<int> idx{0, 1};
                sort(idx.begin(), idx.end(), [&](int x, int y) {
                    if (t[x].first != t[y].first) return t[x].first ____ t[y].first;
                    return t[x].second < t[y].second;
                });
                cout << name[idx[0]] << " " << name[idx[1]] << "\\n";
                """, [">", "<", "==", "<="], 0, "Solved count is compared first, higher is better, so `>`.", expect="B A"),
            order("Put the after-contest routine in order (it prints the steps).", [
                "vector<string> steps;",
                "steps.push_back(\"think within a time box\");",
                "steps.push_back(\"read only the editorial idea\");",
                "steps.push_back(\"code it yourself\");",
                "steps.push_back(\"log why you missed it\");",
                "for (auto& s : steps) cout << s << (&s == &steps.back() ? \"\\n\" : \", \");",
            ], "Try first, then take the smallest hint, then implement, then record the lesson.",
                expect="think within a time box, read only the editorial idea, code it yourself, log why you missed it"),
        ],
        hook=hook(
            "A contest is a board exam: spend the first minutes reading the whole paper, do the sure questions first, and never sink forty minutes into one two-mark question while easier marks wait on the next page.",
            "Read all, solve easy first, time-box, know the penalty rules, upsolve after.",
        ),
    ),
    topic(
        "cp-strat-practice", "A practice system for rating growth", "core", 3, 4, 16,
        covers=[
            "Solving slightly above your level: problems rated about 100-300 above you",
            "Topic-wise practice vs mixed practice, and hiding tags",
            "Virtual contests: past rounds under real time",
            "Keeping a mistakes notebook and reviewing it",
            "Reading editorials well: time box, smallest hint, re-solve later",
            "Reaching the next colour: Codeforces bands and what each needs",
        ],
        brief=md("""
            - Practise on problems rated about **100-300 above your rating**. Easier ones feel productive but don't move you; much harder ones just teach you to read editorials.
            - **Topic-wise** practice (10-15 problems on one technique) teaches a tool; **mixed** practice with tags hidden teaches you to recognise when to use it. You need both.
            - **Virtual contests:** replay a past round you haven't seen, with the real timer, then upsolve. They give contest practice on your schedule.
            - **Mistakes notebook:** one line per failure (problem, what blocked you, category). Review it weekly; repeat categories become drills.
            - **Editorials:** think for a fixed time first, read only as much as you need, then re-solve the problem days later without looking.
            - Codeforces colours: pupil 1200, specialist 1400, expert 1600, candidate master 1900, master 2100.
            - **Trap:** counting solved problems instead of tracking the ratings you can solve.
        """),
        deep=md("""
            ### The level that makes you better
            If your rating is r, most practice should be on problems rated about r + 100 to r + 300. At that level you solve many of them, but only after real thinking, which is exactly the skill a contest tests. Problems below r are useful for speed drills; problems 500+ above r usually end in the editorial before you have learnt to get close on your own.

            ```cpp
            int r = 1350;
            vector<int> pool{1200, 1500, 1700, 1450, 1600, 1800};
            for (int p : pool)
                if (p >= r + 100 && p <= r + 300) cout << p << " ";   // 1500 1450 1600
            ```

            ### Topic-wise, then mixed
            When you meet a new technique (binary search on the answer, DSU, bitmask DP), do 10-15 problems tagged with it, rising in rating. That builds the tool. But in a contest the problem doesn't tell you its tag, and recognising the technique is often the hard part. So most of your time should be mixed practice by rating with the tags hidden (Codeforces has a setting for that). A good split for most people: one topic week when the notebook shows a gap, mixed practice the rest of the time.

            ### Virtual contests
            A virtual contest replays a past round with its real timer and shows where you would have ranked. Rules that make it worth it: pick a round you have never opened, do it in one sitting with the phone away, don't read the editorial during it, and upsolve afterwards as for a live round. One or two a week, on top of live contests, is plenty. AtCoder's past ABCs are good virtual material for standard techniques; Codeforces Div. 2 rounds for speed and ideas.

            ### The mistakes notebook
            A plain file or sheet, one line per miss:

            | date | problem | what blocked me | category |
            |---|---|---|---|
            | 12 Mar | contest 1, C | didn't see the answer is monotonic | idea |
            | 14 Mar | virtual, B | `int` product overflowed | overflow |
            | 15 Mar | practice | forgot to clear the graph between tests | reset |

            Once a week, count the categories. If "overflow" appears five times, the fix isn't more problems, it's a habit (cast before multiplying, `long long` by default). If "idea" dominates in one area, that area gets a topic week.

            ### Reading editorials well
            - Think first for a fixed time: 30-45 minutes for practice problems, longer for ones you nearly have.
            - Read the smallest hint that unblocks you: the first paragraph or the key observation, not the code.
            - Close the editorial and implement it yourself. If you can't, read a little more.
            - After Accepted, read the full editorial and one or two short top solutions. Often the idea is the same but the code is half as long.
            - Write the key observation in one sentence, in your own words, and re-solve the problem from scratch three to ten days later.

            ### Reaching the next colour
            | Codeforces title | Rating | What usually gets you there |
            |---|---|---|
            | Newbie → Pupil | 1200 | Div. 2 A and B reliably: implementation, sorting, simple maths |
            | Pupil → Specialist | 1400 | A and B fast, C sometimes: greedy, prefix sums, two pointers, binary search |
            | Specialist → Expert | 1600 | C reliably: basic DP, BFS/DFS, DSU, number theory basics |
            | Expert → Candidate Master | 1900 | D reliably: segment trees, harder DP and graphs, proofs of greedy ideas |
            | Candidate Master → Master | 2100 | E sometimes: advanced data structures, maths, speed on everything before it |

            Speed matters as much as range: solving the same problems 20 minutes earlier can be worth a lot of rating, which is why speed drills on easier problems still have a place. A new Codeforces account's displayed rating starts low and gets bonus points over its first few rated rounds, so judge early progress by the problem ratings you solve, not the rating jumps.

            A sustainable week for a student: two or three rated contests with upsolving, about an hour a day of problems at r + 100 to r + 300, one notebook review. Months of that beat a two-week marathon.

            Use it when: planning practice for placements, an ICPC season or a rating goal.
        """),
        interview=[
            card("How do you choose which problems to practise?",
                 "Mostly problems rated about 100-300 above my current rating, mixed and with tags hidden, plus topic-wise sets when my mistakes log shows a gap. Below-level problems only for speed drills.",
                 twists=["Why is solving 500 easy problems a poor plan, even though each one is Accepted?",
                         "Your rating is 1500. Is a 2300 problem good practice?"]),
            card("What is the point of hiding tags?",
                 "In a contest the hardest step is often recognising the technique. A visible tag like 'binary search' skips that step, so you practise the implementation but not the recognition.",
                 twists=["You can solve every tagged DP problem at 1700 but freeze on DP in contests. Why?"]),
            card("How do you read an editorial so that you actually learn?",
                 "Only after a fixed thinking time, and only the smallest part I need, then I implement it myself. Afterwards I note the key observation and re-solve the problem days later without help.",
                 twists=["Why is copying the editorial's code and getting Accepted almost worthless?"]),
            card("What goes into a mistakes notebook, and how do you use it?",
                 "One line per failure: problem, what blocked me, and a category like idea, overflow, reading or reset. A weekly count shows patterns; repeated implementation mistakes become habits to fix, repeated idea gaps become topic weeks.",
                 twists=["The notebook shows 'overflow' eight times this month. What's the fix?"]),
        ],
        checks=[
            predict("""
                int r = 1350;
                vector<int> pool{1200, 1500, 1700, 1450, 1600, 1800};
                for (int p : pool)
                    if (p >= r + 100 && p <= r + 300) cout << p << " ";
                cout << "\\n";
                """, ["1500 1450 1600", "1450 1500 1600", "1500 1700 1450 1600", "1200"], 0,
                    "The filter keeps 1450-1650 in the pool's original order."),
            predict("""
                vector<string> log{"overflow", "reading", "overflow", "reset", "overflow", "reading"};
                map<string, int> cnt;
                for (auto& s : log) cnt[s]++;
                auto best = max_element(cnt.begin(), cnt.end(), [](auto& a, auto& b) { return a.second < b.second; });
                cout << best->first << " " << best->second << " " << cnt.size() << "\\n";
                """, ["overflow 3 3", "reading 2 3", "overflow 3 6", "reset 1 3"], 0,
                    "Counting categories in the notebook shows the repeated mistake: overflow, three times, among three categories."),
            predict("""
                auto band = [](int r) -> string {
                    if (r >= 1900) return "cm";
                    if (r >= 1600) return "expert";
                    if (r >= 1400) return "specialist";
                    if (r >= 1200) return "pupil";
                    return "newbie";
                };
                cout << band(1199) << " " << band(1200) << " " << band(1650) << " " << band(1900) << "\\n";
                """, ["newbie pupil expert cm", "pupil pupil expert cm", "newbie pupil specialist expert", "newbie newbie expert cm"], 0,
                    "Each band starts at its threshold: 1200 is already pupil, 1900 is candidate master."),
            predict("""
                int failedOn = 4;
                vector<int> gaps{3, 10};
                for (int g : gaps) cout << failedOn + g << " ";
                cout << "\\n";
                """, ["7 14", "3 10", "7 10", "4 7 14"], 0,
                    "Re-solving a missed problem a few days and again about ten days later is what makes the idea stick."),
            concept("Why switch from topic-wise to mixed practice with tags hidden?",
                    ["Contests don't announce the technique, so you must practise recognising it", "Mixed problems are easier",
                     "Tags are often wrong", "Topic-wise practice is against the rules"], 0,
                    "Topic sets build the tool; mixed sets train picking the tool."),
            concept("Which makes a virtual contest worth doing?",
                    ["A round you've never opened, done in one sitting with the real timer, then upsolved", "A round you upsolved last week",
                     "Reading the editorial during it to save time", "Pausing whenever you get stuck"], 0,
                    "It only measures and trains contest skill if conditions match a real round."),
            review("An AI wrote this to pick daily practice problems. What's the problem?", """
                vector<int> pick(const vector<int>& pool, int myRating) {
                    vector<int> out;
                    for (int p : pool)
                        if (p <= myRating) out.push_back(p);
                    return out;
                }
                """, ["Line 4: it only picks problems at or below your level, which won't move your rating", "Line 2: out should be a set",
                      "Line 1: pool should be passed by value", "Nothing is wrong"], 0,
                   "Practice that grows you sits above your level: something like `p >= myRating + 100 && p <= myRating + 300`."),
            review("An AI wrote this rating-to-title helper. Which input does it get wrong?", """
                string title(int r) {
                    if (r >= 1600) return "expert";
                    if (r > 1400) return "specialist";
                    if (r >= 1200) return "pupil";
                    return "newbie";
                }
                """, ["r = 1400 returns pupil; line 3 must be >= 1400", "r = 1600 returns specialist", "r = 1199 returns pupil", "Nothing is wrong"], 0,
                   "Band thresholds are inclusive. A classic off-by-one: mixing `>` and `>=` in one chain."),
            scenario("You've solved 150 tagged DP problems and still miss DP in contests. What's the best change?",
                     ["Practise mixed problems by rating with tags hidden", "Solve 150 more tagged DP problems",
                      "Stop doing contests until DP is perfect", "Memorise editorial code"], 0,
                    "You can do DP once told it's DP; the missing skill is noticing it."),
            scenario("A friend reads the editorial as soon as a practice problem looks hard, then submits the editorial's code. They're stuck at 1300. What do you suggest?",
                     ["Think for a fixed time first, read only the key idea, code it yourself, re-solve later", "Read editorials even faster",
                      "Only solve problems they can do without thinking", "Switch to Python"], 0,
                    "The struggle before the hint, and the implementation after it, are where the learning happens."),
            fill("Fill in so the filter keeps only problems 100-300 above a 1500 rating (prints `1650 1800`).", """
                int r = 1500;
                vector<int> pool{1500, 1650, 1900, 1800, 1550};
                for (int p : pool)
                    if (p >= r + ____ && p <= r + 300) cout << p << " ";
                cout << "\\n";
                """, ["100", "0", "300", "-100"], 0, "The lower edge is r + 100: 1550 and 1500 are too close to your level.", expect="1650 1800"),
            order("Put a practice week in order (it prints the plan).", [
                "vector<string> week;",
                "week.push_back(\"rated contest\");",
                "week.push_back(\"upsolve within a day\");",
                "week.push_back(\"log mistakes\");",
                "week.push_back(\"weekly notebook review\");",
                "for (auto& s : week) cout << s << (&s == &week.back() ? \"\\n\" : \", \");",
            ], "Compete, upsolve while it's fresh, log what went wrong, then review the log at the end of the week.",
                expect="rated contest, upsolve within a day, log mistakes, weekly notebook review"),
        ],
        hook=hook(
            "Rating growth is the gym: lifting weights you can already lift easily feels good and changes nothing; the bar that takes real effort for the last few reps is the one that builds strength. The mistakes notebook is your training log.",
            "Practise 100-300 above your rating, hide tags, log every miss, re-solve later.",
        ),
    ),
    topic(
        "cp-strat-icpc", "ICPC and team contests", "mastery", 2, 5, 22,
        covers=[
            "Team roles: implementer, problem solver, reader and tester",
            "One computer, three people: keep the keyboard busy, think and debug on paper",
            "A team notebook (team reference document) and what goes in it",
            "Regional and World Finals format: 5 hours, ranking, scoreboard freeze, eligibility",
            "Practising as a team: full-length sets, roles, post-mortems",
            "Indian ICPC regionals at a glance: online preliminary, onsite regionals, the path onward",
        ],
        brief=md("""
            - ICPC: **three students, one computer, five hours**, roughly 10-13 problems. Ranked by problems solved, then penalty time (solve minute + 20 per rejected try, solved problems only).
            - The **computer is the bottleneck.** Think and write solutions on paper; only a ready solution goes to the keyboard; debug on printouts so someone else can type.
            - **Roles** (flexible): a fast, careful **implementer**; a **problem solver** for maths and hard ideas; a **reader/tester** who triages problems, watches the scoreboard and writes tests.
            - Bring a printed **team notebook**: tested code for algorithms you might need. The World Finals allows a 25-page team reference document.
            - The scoreboard **freezes for the last hour**; you only see your own results.
            - In India: an online preliminary round, then onsite regionals at host universities; rules and hosts change each season.
            - **Trap:** three strong solo coders without a plan for sharing one keyboard often lose to a weaker, organised team.
        """),
        deep=md("""
            ### The format
            A team is three students from one university, plus a coach. The contest lasts five hours, with around 10-13 problems whose letters say nothing about difficulty. Ranking is by problems solved, then total penalty time. In the last hour the public scoreboard **freezes**: you still get your own verdicts, but you can't see who else solved what until the results are revealed at the ceremony. Balloons, one colour per problem, appear at desks as teams solve, which is a rough live scoreboard of the room.

            Each student can take part in at most five regional contests and two World Finals. The **World Finals** problems are harder and the field is the best teams from every region, but the rules are the same: three people, one machine, five hours.

            ### One computer, three people
            Typing is the scarce resource; thinking isn't. Good teams follow a few rules:
            - Nobody codes an idea that isn't worked out on paper. A teammate hears it first (two minutes of explaining catches many wrong ideas).
            - The keyboard is never idle. When someone is stuck debugging, they print the code and leave the machine to the next ready solution.
            - Whoever is at the keyboard says what they're doing; the others don't interrupt except for "I have the next one ready".
            - Short, specific handovers: "B is AC, D is ready on paper, F is mine but not ready".

            ```cpp
            // keyboard use in minutes; gaps are wasted machine time
            vector<pair<int, int>> busy{{0, 20}, {25, 60}, {60, 90}, {120, 150}};
            int idle = 0, last = 0;
            for (auto [s, e] : busy) { idle += s - last; last = e; }
            cout << idle << "\\n";   // 35
            ```

            ### Roles
            Roles help most at the start and shift as the contest goes on:

            | Role | Main job | Good at |
            |---|---|---|
            | Implementer | types most of the code, fast and clean | STL, long implementation, geometry code |
            | Problem solver | cracks the hard problems on paper | maths, DP, graph ideas, proofs |
            | Reader / tester | reads all problems first, sorts them, watches balloons and the scoreboard, writes tricky tests | edge cases, quick easy problems |

            A common start: all three read different problems at once, the implementer codes the easiest one immediately, and the team meets after 10-15 minutes to share a list ranked by difficulty. Late in the contest, two people on one hard problem often beats three people on three hard problems.

            ### The team notebook
            You may bring printed material; the World Finals allows a **team reference document** of up to 25 pages, and regionals set their own limits. Fill it with code you have tested and may need to type under pressure: the template, segment tree with lazy propagation, DSU, Dijkstra, max flow, strongly connected components, LCA, string algorithms (KMP, Z, suffix array, hashing), FFT/NTT, modular inverses and CRT, convex hull and geometry primitives, plus a page of formulas. Keep a table of contents and use a small font with two columns. Everything in it must have been tested against a brute force; a notebook bug at minute 250 is a disaster. The next topic covers building this library.

            ### Practising as a team
            - Do full five-hour sets from past regionals (Codeforces Gym hosts many) on one computer, at the same time each week.
            - Practise the roles and handovers, not only the problems.
            - After each set, a 30-minute post-mortem: where was the machine idle, which wrong tries were avoidable, which problem should have been started earlier.
            - Upsolve together and add any missing algorithm to the notebook.

            ### ICPC in India at a glance
            - Seasons usually start with an **online preliminary round** (hosted on CodeChef in recent years) that decides which teams go to the onsite regionals.
            - **Onsite regionals** are held at host universities; Amritapuri has hosted for many years, and sites such as Kanpur, Gwalior and Kolkata have hosted in different seasons.
            - Only a limited number of teams per college usually advance, so internal selection contests matter.
            - The top teams compete for World Finals slots; the exact path, sometimes with an extra continental round, changes between seasons. Read the current rules on icpc.global and the regional's own site before the season starts.

            ### Late-contest tactics
            With the scoreboard frozen, look at your own sheet: the unsolved problem that most teams solved before the freeze is your best target. If a wrong try costs nothing on an unsolved problem, submit reasonable attempts. Keep one person checking accepted problems' edge cases only if nothing else is in progress.

            Use it when: preparing an ICPC season, or any team contest where three people share a machine.
        """),
        interview=[
            card("How should an ICPC team use its one computer?",
                 "Treat it as the bottleneck: solve on paper first, explain to a teammate, then type; debug on printouts away from the machine so the next ready solution can be typed; never leave it idle.",
                 twists=["Your best coder is debugging at the keyboard for 25 minutes while two solutions wait on paper. What should happen?"]),
            card("What goes into a team notebook, and what doesn't?",
                 "Tested code for algorithms that are long or easy to get wrong (lazy segment tree, flows, suffix arrays, FFT, geometry), the template and a page of formulas. Not untested code, not things everyone can type in two minutes, and nothing that won't fit the page limit.",
                 twists=["Why is an untested notebook snippet worse than no snippet?"]),
            card("What does the scoreboard freeze change?",
                 "In the last hour you can't see other teams' new solves, only your own verdicts. You plan from the pre-freeze board and balloons: target the unsolved problem most teams had solved.",
                 twists=["Your team is one problem behind a World Finals slot at the freeze. How do you split the last hour?"]),
            card("How would you divide roles in a new ICPC team?",
                 "A fast implementer at the keyboard most of the time, a strong problem solver for hard ideas, and a reader/tester who triages problems, watches the board and writes edge-case tests. Roles shift later, and two people often pair on the hardest problem.",
                 twists=["Which is NOT a good role rule: 'nobody codes an idea they haven't explained', 'the keyboard is never idle', or 'each person owns four problems and never asks for help'?"], trap=True),
        ],
        checks=[
            predict("""
                vector<int> acceptedAt{35, 120, 238, 251, 290};
                int freeze = 240, visible = 0;
                for (int m : acceptedAt)
                    if (m < freeze) visible++;
                cout << visible << " of " << acceptedAt.size() << "\\n";
                """, ["3 of 5", "5 of 5", "2 of 5", "4 of 5"], 0,
                    "Solves after the freeze at minute 240 aren't shown publicly until the reveal; only three of five are visible."),
            predict("""
                vector<pair<int, int>> busy{{0, 20}, {25, 60}, {60, 90}, {120, 150}};
                int idle = 0, last = 0;
                for (auto [s, e] : busy) { idle += s - last; last = e; }
                cout << idle << "\\n";
                """, ["35", "30", "5", "0"], 0,
                    "Gaps: 20 to 25 and 90 to 120, so 35 minutes of keyboard time wasted."),
            predict("""
                vector<pair<string, int>> pages{{"template", 2}, {"graphs", 6}, {"dp", 3},
                                                {"strings", 4}, {"maths", 5}, {"geometry", 7}};
                int total = 0;
                for (auto& [name, n] : pages) total += n;
                cout << total << " " << max(0, total - 25) << "\\n";
                """, ["27 2", "25 0", "27 0", "6 0"], 0,
                    "27 pages against a 25-page limit: two must go. Cut what you can type from memory, not what's hard."),
            concept("How many World Finals can one student compete in?", ["At most two", "Only one", "Any number while a student", "Three"], 0,
                    "ICPC rules allow at most two World Finals (and five regionals) per student."),
            concept("Which is the best use of a team member whose code fails and who can't see why?",
                    ["Print the code and debug on paper while a teammate types the next solution", "Keep the keyboard until it's fixed",
                     "Rewrite it from scratch immediately", "Submit small random changes"], 0,
                    "The machine goes to whoever has a ready solution; debugging can happen away from it."),
            concept("What is a team reference document?",
                    ["Printed pages of the team's own tested code and notes allowed into the contest", "The official problem set",
                     "A list of the judges' test cases", "The team's registration form"], 0,
                    "The World Finals allows up to 25 pages; regionals set their own limits."),
            review("An AI wrote this to split 12 problems among a team of three for reading. What's wrong?", """
                vector<string> member{"Asha", "Ravi", "Meera"};
                for (int i = 0; i < 12; i++) {
                    char prob = 'A' + i;
                    cout << prob << " -> " << member[i / 3] << "\\n";
                }
                """, ["Line 4: i / 3 reaches 3, past the end of member; it should be i % 3", "Line 3: 'A' + i can't be stored in a char",
                      "Line 2: the loop should start at 1", "Nothing is wrong"], 0,
                   "i / 3 gives 0,0,0,1,1,1,...,3: problems J-L index member[3], which is undefined behaviour. Round-robin is i % 3."),
            review("This modular power is going into the team notebook. What's the problem?", """
                const int MOD = 1000000007;
                int power(int b, int e) {
                    int r = 1;
                    while (e > 0) {
                        if (e & 1) r = r * b % MOD;
                        b = b * b % MOD;
                        e >>= 1;
                    }
                    return r;
                }
                """, ["Lines 5-6: products of two values near 10⁹ overflow int; use long long", "Line 4: the loop never ends",
                      "Line 7: e >>= 1 should be e /= 3", "Nothing is wrong"], 0,
                   "r * b can reach about 10¹⁸, far beyond int. Notebook code must be tested at the largest inputs, not just small ones."),
            scenario("An hour before the end, the scoreboard freezes. Before the freeze, problem H had 30 solves and problem K had 2. Your team has neither. What's the usual best plan?",
                     ["Put two people on H and keep the third on the next most-solved problem", "All three on K, it's the prize",
                      "Stop and wait for the results", "Resubmit accepted problems to lower penalty"], 0,
                    "H is very likely within reach; one more solve is what moves you up."),
            scenario("Your team's practice sets go badly although each of you solves well alone. The post-mortem shows the computer was idle for 70 minutes. What do you change?",
                     ["Solve on paper first, debug on printouts, and hand over the keyboard as soon as someone is ready", "Buy a faster computer",
                      "Each person works on their own laptop during practice", "Do only individual contests"], 0,
                    "On contest day you get one machine; practise sharing it."),
            fill("Fill in the freeze minute for a five-hour contest that freezes for its last hour (prints `2`).", """
                vector<int> acceptedAt{100, 230, 245, 299};
                int visible = 0;
                for (int m : acceptedAt)
                    if (m < ____) visible++;
                cout << visible << "\\n";
                """, ["240", "300", "60", "250"], 0, "Five hours is 300 minutes; the last hour starts at minute 240.", expect="2"),
            order("Put a team practice day in order (it prints the plan).", [
                "vector<string> day;",
                "day.push_back(\"five-hour past regional on one computer\");",
                "day.push_back(\"post-mortem on idle time and wrong tries\");",
                "day.push_back(\"upsolve together\");",
                "day.push_back(\"add missing algorithms to the notebook\");",
                "for (auto& s : day) cout << s << (&s == &day.back() ? \"\\n\" : \"; \");",
            ], "Compete under real conditions, review how the team worked, learn the missed problems, then grow the notebook.",
                expect="five-hour past regional on one computer; post-mortem on idle time and wrong tries; upsolve together; add missing algorithms to the notebook"),
        ],
        hook=hook(
            "An ICPC team is a pit crew with one car: the tyres, fuel and repairs are planned before the car arrives, and nobody stands in front of it fiddling. The computer is the car; keep it moving.",
            "Think on paper, type only ready solutions, debug on printouts, never idle the keyboard.",
        ),
    ),
    topic(
        "cp-strat-library", "Building and testing your own library", "interview", 2, 4, 18,
        covers=[
            "What belongs in a template library: long, error-prone, often-needed code",
            "Testing each snippet against a brute force with random and edge-case inputs",
            "Naming and documenting for speed: purpose, complexity, indexing, ranges, a usage line",
            "Keeping the library in sync with your printed notebook: one source of truth",
            "Not over-relying on copy-paste: understand, adapt, and write it from scratch in interviews",
            "Online libraries and their licences (KACTL, AtCoder Library, cp-algorithms) and platform rules",
        ],
        brief=md("""
            - A library holds code that is **long, easy to get wrong and needed often**: lazy segment tree, DSU, Dijkstra, flows, string algorithms, modular arithmetic, geometry.
            - **Every snippet is tested against a brute force** on thousands of small random inputs, plus the edge cases (empty, one element, largest values).
            - Each snippet starts with a short header: what it does, complexity, **0- or 1-indexed**, **inclusive or half-open ranges**, one usage line.
            - Keep **one source of truth** (a repo); generate the printed notebook from it so a fix reaches both.
            - Understand every line. Problems often need a variation, and interviews ask you to write it from scratch.
            - Know the licences: the AtCoder Library and most of KACTL are CC0; cp-algorithms articles are CC BY-SA. Platforms usually allow code that was public before the round.
            - **Trap:** a snippet that "worked once" on a sample. Untested library code fails exactly when you trust it most.
        """),
        deep=md("""
            ### What goes in
            Ask three questions about each candidate: is it long, is it easy to get subtly wrong, and do I need it more than once a month? Good answers include:
            - the contest template and fast I/O;
            - modular arithmetic (`power`, inverse, factorials and nCr), sieve, extended Euclid, CRT;
            - DSU, Fenwick tree, segment tree (plain and lazy), sparse table;
            - Dijkstra, SCC and 2-SAT, LCA with binary lifting, max flow, bipartite matching;
            - KMP / Z-function, string hashing, suffix array;
            - FFT or NTT, convex hull and basic geometry primitives.

            Leave out what you can type correctly in a minute (BFS on a grid, prefix sums). Typing those from memory keeps them fresh for interviews.

            ### Test against a brute force
            A library bug costs you in every contest that uses it, so test each snippet harder than any single solution. Write the slowest obviously-correct version, generate many small random inputs with a **fixed, printed seed**, and compare:

            ```cpp
            int fastLess(const vector<int>& a, int x) {      // count of a[i] < x, a sorted
                return upper_bound(a.begin(), a.end(), x) - a.begin();   // bug: should be lower_bound
            }
            int bruteLess(const vector<int>& a, int x) {
                int c = 0;
                for (int v : a) if (v < x) c++;
                return c;
            }
            // 200 random tests with values in [0, 5) find the bug within the first few tries
            ```

            Small values matter: with values from 0 to 4 duplicates are common, and duplicates are where `lower_bound` and `upper_bound` differ. Then add fixed tests at the edges: n = 0, n = 1, all equal, the largest values (so overflow shows), and the maximum n (so complexity shows). Keep the tests in the repo next to the snippet and rerun them after every change.

            ### Document for speed
            At minute 200 you need to use a snippet without reading its code. A header answers the questions you'd otherwise get wrong:

            ```cpp
            // Fenwick: point add, prefix sum. O(log n) each.
            // 1-indexed: positions 1..n. sum(r) = a[1] + ... + a[r]; range = sum(r) - sum(l - 1).
            // Usage: Fenwick f(n); f.add(i, v); f.sum(r);
            ```

            Pick conventions once and use them everywhere: for example half-open ranges `[l, r)` for everything except structures that are naturally 1-indexed, and say so in each header. Use short, consistent names (`DSU`, `Fenwick`, `SegTree`, `power`, `inv`) so you can find them in a printed index.

            ### One source of truth
            Keep the library in a git repo with a folder per topic and the tests beside it. Generate the printed notebook (for ICPC) from the same files with a script, never by pasting into a document by hand. Then a fix made in practice reaches the notebook, and the notebook never holds a version you haven't tested.

            ### Don't let copy-paste think for you
            Problems often need a variation: a segment tree with a different merge, a DSU that stores component sizes or parity, Dijkstra on states. If you don't understand the snippet, you can't change it safely. Two habits help: write each snippet yourself first and only then compare it to well-known versions, and once a month type a few core ones from memory. In a job interview there is no library at all; the interviewer wants to see you write binary search, BFS or a heap usage from scratch and explain it.

            ### Other people's libraries and licences
            | Library | What it is | Licence |
            |---|---|---|
            | AtCoder Library (ACL) | AtCoder's official C++ library: segment trees, flows, convolution, modint | CC0 |
            | KACTL | KTH's ICPC notebook, short and well tested | mostly CC0, marked in each file's header |
            | cp-algorithms | explanations with code for many algorithms | articles under CC BY-SA 4.0 |

            Platforms usually allow code that was written, or publicly available, before the round started, but read each platform's current rules; most now also restrict using generative AI to solve problems in rated rounds. Licences matter more outside contests: CC0 asks nothing, CC BY-SA asks for attribution and share-alike, and GPL code copied into a company's closed-source product is a legal problem. When you reuse anything, keep a comment with its source.

            Use it when: before your first ICPC season or serious contest run, and every time you upsolve a problem whose technique you'd want again.
        """),
        interview=[
            card("How do you make sure your library code is correct?",
                 "Every snippet is tested against a brute force on many small random inputs with a fixed seed, plus edge cases (empty, one element, all equal, largest values, largest n). The tests live next to the code and rerun after every change.",
                 twists=["Why do small random values (say 0 to 4) find more bugs than values up to 10⁹?",
                         "Your stress test passed 10,000 cases, yet the snippet fails on the judge. What did the tests not cover?"]),
            card("What should a library snippet's header say?",
                 "What it does, its complexity, whether it is 0- or 1-indexed, whether ranges are inclusive or half-open, and one usage line. Those are the details you'd otherwise get wrong under time pressure.",
                 twists=["A teammate calls your 1-indexed Fenwick with index 0. What happens?"], trap=True),
            card("Is it fine to paste code from KACTL or the AtCoder Library into a contest submission?",
                 "Usually yes on platforms that allow code that was public before the round, and both libraries are CC0 (KACTL marks each file). The rules differ per platform and per contest, so check them; outside contests, licences like CC BY-SA or GPL carry real obligations.",
                 twists=["Could you copy a GPL-licensed segment tree into your company's closed-source product?"]),
            card("Why can a strong library hurt you in interviews?",
                 "If you only ever paste, you can't write the algorithm from scratch, adapt it, or explain it, which is exactly what interviews test. Write snippets yourself first and retype core ones from memory regularly.",
                 twists=["The interviewer asks for Dijkstra with a twist: at most k edges may be free. Can a pasted snippet help?"]),
        ],
        checks=[
            predict("""
                auto fastLess = [](const vector<int>& a, int x) { return int(upper_bound(a.begin(), a.end(), x) - a.begin()); };
                auto bruteLess = [](const vector<int>& a, int x) { int c = 0; for (int v : a) if (v < x) c++; return c; };
                mt19937 rng(7);
                int bad = 0;
                for (int it = 0; it < 200; it++) {
                    int n = rng() % 6;
                    vector<int> a(n);
                    for (auto& v : a) v = rng() % 5;
                    sort(a.begin(), a.end());
                    int x = rng() % 5;
                    if (fastLess(a, x) != bruteLess(a, x)) bad++;
                }
                cout << (bad > 0 ? "bug found" : "all ok") << "\\n";
                """, ["bug found", "all ok", "Error: CompileError", "Error: RuntimeError"], 0,
                    "With small values duplicates are common, and whenever x appears in the array upper_bound counts it too. The stress test catches it."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                // DSU: union by size + path compression. Near O(1) per op. 0-indexed.
                // Usage: DSU d(n); d.unite(a, b); d.find(a) == d.find(b); d.comps
                struct DSU {
                    vector<int> p, sz;
                    int comps;
                    DSU(int n) : p(n), sz(n, 1), comps(n) { iota(p.begin(), p.end(), 0); }
                    int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
                    bool unite(int a, int b) {
                        a = find(a), b = find(b);
                        if (a == b) return false;
                        if (sz[a] < sz[b]) swap(a, b);
                        p[b] = a; sz[a] += sz[b]; comps--;
                        return true;
                    }
                };
                int main() {
                    DSU d(6);
                    d.unite(0, 1); d.unite(2, 3); d.unite(1, 0); d.unite(3, 4);
                    cout << d.comps << " " << d.sz[d.find(4)] << " " << (d.find(0) == d.find(4)) << "\\n";
                }
                """, ["3 3 0", "2 3 0", "3 2 1", "4 3 0"], 0,
                    "Six singletons, three real merges (1, 0 is already joined): 3 components. 2, 3 and 4 form one of size 3, separate from 0."),
            predict("""
                // Prefix sums with a half-open range: sum(l, r) = a[l] + ... + a[r - 1], 0-indexed
                vector<int> a{5, 1, 4, 2};
                vector<long long> pre(a.size() + 1, 0);
                for (size_t i = 0; i < a.size(); i++) pre[i + 1] = pre[i] + a[i];
                auto sum = [&](int l, int r) { return pre[r] - pre[l]; };
                cout << sum(1, 3) << " " << sum(0, 4) << " " << sum(2, 2) << "\\n";
                """, ["5 12 0", "7 12 4", "5 7 0", "7 12 0"], 0,
                    "[1, 3) is a[1] + a[2] = 5; an empty range [2, 2) is 0. Writing the convention in the header is what stops 7 from sneaking in."),
            concept("Which of these most deserves a place in a contest library?", ["A segment tree with lazy propagation", "A loop that sums an array",
                                                                                  "BFS on a small grid", "Reading n integers"], 0,
                    "Long, error-prone and often needed. Short things are better typed from memory."),
            concept("Which licence lets you reuse code with no conditions at all?", ["CC0", "CC BY-SA 4.0", "GPL-3.0", "All rights reserved"], 0,
                    "CC0 waives rights. CC BY-SA needs attribution and share-alike; GPL needs derived works released under the GPL."),
            review("An AI added this Fenwick tree to your library, with the header 'positions 0..n-1'. What's wrong?", """
                struct Fenwick {
                    vector<long long> t;
                    Fenwick(int n) : t(n + 1, 0) {}
                    void add(int i, long long v) {
                        for (; i < (int)t.size(); i += i & -i) t[i] += v;
                    }
                    long long sum(int i) {
                        long long s = 0;
                        for (; i > 0; i -= i & -i) s += t[i];
                        return s;
                    }
                };
                """, ["Line 5: with i = 0, i & -i is 0, so add loops forever; the code is 1-indexed and the header is wrong",
                      "Line 3: t should have size n", "Line 9: should be i >= 0", "Nothing is wrong"], 0,
                   "Fenwick trees are naturally 1-indexed. Either shift indices (`i++` at the start of add and sum) or document 1-indexing."),
            review("An AI wrote this stress-test loop. It printed 'MISMATCH' once and you can't reproduce it. Why?", """
                srand(time(nullptr));
                for (int it = 0; it < 1000; it++) {
                    auto input = gen(rand());
                    if (fast(input) != brute(input)) {
                        cout << "MISMATCH\\n";
                        break;
                    }
                }
                """, ["Line 1 and line 5: the seed changes every run and the failing input isn't printed",
                      "Line 2: 1000 tests is too many", "Line 4: comparing results with != is wrong", "Nothing is wrong"], 0,
                   "Use a fixed or printed seed, and print the failing input, so a mismatch can be replayed and debugged."),
            scenario("During practice you fix a bug in your lazy segment tree, but the team's printed notebook still has the old version. How do you prevent this for good?",
                     ["Keep one repo as the source of truth and generate the notebook from it", "Remember to fix the PDF by hand",
                      "Stop printing a notebook", "Keep two copies and compare before contests"], 0,
                    "A notebook built from the tested files can't drift from them."),
            scenario("In an interview you're asked to implement a priority-queue-based shortest path where some edges are free up to k times. You know Dijkstra only from your library. What's the honest risk?",
                     ["You can't adapt code you don't understand; you need to write and modify Dijkstra from scratch", "None; interviewers allow libraries",
                      "Dijkstra can't handle this problem at all", "You should answer with BFS"], 0,
                    "It's Dijkstra on (node, free edges used) states, which is easy only if you know how the algorithm works inside."),
            fill("Fill in so the fast count of values below x matches the brute force (prints `all ok`).", """
                auto fastLess = [](const vector<int>& a, int x) { return int(____(a.begin(), a.end(), x) - a.begin()); };
                auto bruteLess = [](const vector<int>& a, int x) { int c = 0; for (int v : a) if (v < x) c++; return c; };
                mt19937 rng(11);
                int bad = 0;
                for (int it = 0; it < 300; it++) {
                    vector<int> a(rng() % 6);
                    for (auto& v : a) v = rng() % 4;
                    sort(a.begin(), a.end());
                    int x = rng() % 4;
                    if (fastLess(a, x) != bruteLess(a, x)) bad++;
                }
                cout << (bad ? "bug found" : "all ok") << "\\n";
                """, ["lower_bound", "upper_bound", "find"], 0,
                 "lower_bound returns the first element not less than x, so its position counts the elements below x.", expect="all ok"),
            order("Put a stress test in order (it prints `all ok` because the fast version is correct).", [
                "mt19937 rng(3);",
                "for (int it = 0; it < 100; it++) {",
                "    int a = rng() % 50, b = rng() % 50;",
                "    if (max(a, b) != (a > b ? a : b)) { cout << \"mismatch\\n\"; return 0; }",
                "}",
                "cout << \"all ok\\n\";",
            ], "Seed, loop, make an input, compare fast and brute, and only after every test passes report success.", expect="all ok"),
        ],
        hook=hook(
            "A contest library is a toolbox you built and tested yourself: every spanner checked on real bolts before the trip, labelled with its size, and you still know how to turn a bolt with your hands if the box is taken away at the interview door.",
            "Only long, tricky code; tested against brute force; documented; built from one source.",
        ),
    ),
]

MEDIA = {
    "cp-strat-contest": [
        diagram(
            "One problem, start to finish",
            "Time-box every problem. After a WA, check the cheap causes before stress testing, and switch when the box runs out.",
            [
                box("read", "read all problems", 0, 1, "limits, first guess", "name"),
                box("pick", "pick the easiest", 1, 1, "order, scoreboard", "plain"),
                box("solve", "solve on paper", 2, 1, "inside a time box", "plain"),
                box("code", "code and submit", 3, 1, "debug to cerr only", "object"),
                box("ac", "Accepted", 4, 0, "next problem", "accent"),
                box("wa", "WA / TLE", 4, 2, "overflow, n = 1, reset", "plain"),
                box("switch", "switch problems", 2, 3, "box ran out", "muted"),
                box("upsolve", "upsolve after", 0, 3, "first problem missed", "accent"),
            ],
            [
                arrow("read", "pick"), arrow("pick", "solve"), arrow("solve", "code"), arrow("code", "ac"),
                arrow("code", "wa"), arrow("wa", "solve", "fix"), arrow("solve", "switch", "stuck", True),
                arrow("switch", "pick", None, True),
            ],
        ),
    ],
    "cp-strat-icpc": [
        diagram(
            "Three people, one keyboard",
            "Ideas are solved and checked on paper; only ready solutions reach the keyboard, and failed code is debugged on a printout.",
            [
                box("reader", "reader / tester", 0, 0, "triage, scoreboard", "name"),
                box("solver", "problem solver", 0, 2, "hard ideas on paper", "name"),
                box("paper", "solution on paper", 1, 1, "explained to a teammate", "plain"),
                box("kb", "keyboard", 2, 1, "never idle", "accent"),
                box("judge", "judge", 3, 1, "verdict", "object"),
                box("print", "printout debug", 3, 3, "away from the machine", "muted"),
                box("impl", "implementer", 2, 3, "types most code", "name"),
            ],
            [
                arrow("reader", "paper"), arrow("solver", "paper"), arrow("paper", "kb", "ready"),
                arrow("impl", "kb"), arrow("kb", "judge"), arrow("judge", "print", "WA", True),
                arrow("print", "paper", "fix", True),
            ],
        ),
    ],
    "cp-strat-library": [
        diagram(
            "How a snippet earns its place",
            "Nothing goes into the printed notebook without passing a stress test against a brute force.",
            [
                box("write", "write it yourself", 0, 1, "then compare to known", "name"),
                box("brute", "brute force", 1, 0, "slow but obvious", "plain"),
                box("gen", "random small inputs", 1, 2, "fixed, printed seed", "plain"),
                box("cmp", "compare outputs", 2, 1, "thousands of tests", "object"),
                box("edge", "edge cases", 3, 0, "n = 0, 1, max values", "plain"),
                box("repo", "library repo", 3, 2, "one source of truth", "accent"),
                box("pdf", "printed notebook", 4, 2, "generated, not pasted", "accent"),
            ],
            [
                arrow("write", "cmp"), arrow("brute", "cmp"), arrow("gen", "cmp"), arrow("cmp", "edge"),
                arrow("edge", "repo", "pass"), arrow("repo", "pdf"),
            ],
        ),
    ],
}
