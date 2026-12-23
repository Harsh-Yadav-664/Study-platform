from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {
    "no": 0,
    "id": "cp-start",
    "title": "Getting started in contests",
    "goal": "Set up a contest environment, read constraints, and get your first Accepted verdicts.",
}

TOPICS = [
    topic(
        "cp-start-what", "What competitive programming is and why it helps", "core", 2, 3, 12,
        covers=[
            "Contests: Codeforces, AtCoder, CodeChef, LeetCode contests, ICPC",
            "Ratings and divisions",
            "How CP skill maps to interviews and quant firms",
            "The loop: solve, upsolve, learn the technique",
            "Choosing C++ for speed and the STL",
            "Realistic progress over months",
        ],
        brief=md("""
            - **Competitive programming (CP)**: solve well-defined algorithm problems against the clock; a judge runs your code on hidden tests.
            - Main platforms: **Codeforces** (frequent rated rounds, Div 1-4), **AtCoder** (clean problems; ABC for beginners), **CodeChef** (Starters), **LeetCode** weekly contests, and **ICPC** for university teams.
            - Your **rating** goes up or down after each rated contest, so it tracks real skill over time.
            - CP builds exactly what coding rounds test: reading a problem, picking an algorithm from the limits, and writing correct code fast. Quant and HFT firms often hire from strong CP ratings.
            - The habit that matters most: **upsolve**. After a contest, solve the problems you couldn't, using the editorial only when stuck.
            - **C++** is the usual choice: fast, with `sort`, `map`, `priority_queue` and more built in.
            - **Trap:** grinding easy problems forever. Progress comes from problems slightly above your level.
        """),
        deep=md("""
            ### What a contest looks like
            You get 4-8 problems and 2-3 hours. Each problem has a story, input and output formats, limits (n ≤ 2·10⁵, time 1 second, memory 256 MB) and sample tests. You submit code; the **judge** compiles it and runs it on hidden tests, then gives a verdict. The faster and more often you get **Accepted**, the higher you rank.

            ### The platforms
            - **Codeforces:** rounds several times a week, divided by rating (Div. 4 easiest, Div. 1 hardest). Ratings have colours: newbie, pupil, specialist, expert, candidate master, master and up.
            - **AtCoder:** Beginner Contests (ABC) on most weekends, with very well-made problems; good for learning standard techniques.
            - **CodeChef:** weekly Starters, popular in India.
            - **LeetCode contests:** weekly and biweekly, closest to interview style.
            - **ICPC:** the university team contest: three people, one computer, five hours. India has several regional sites.

            ### Why it pays off
            Coding interviews are small contest problems with a person watching. CP trains you to recognise patterns quickly ("n ≤ 20 means bitmasks", "minimum of maximum means binary search on the answer"), to write bug-free code under time pressure, and to test edge cases. Quant firms and some product companies value high ratings directly, and many campus online assessments are timed CP-style tests.

            ### The loop that makes you better
            1. **Compete** in rated contests regularly; the pressure is part of the training.
            2. **Upsolve:** afterwards, solve the next one or two problems you couldn't. Think for a fixed time (say 30-45 minutes), then read the editorial's idea, then code it yourself.
            3. **Learn the technique** behind each new problem and write it into your notes or template library.
            4. **Practise by topic** when a weakness shows (for example DP or graphs), then go back to mixed problems.

            ### Why C++
            Time limits are tight and usually set with C++ in mind. C++ gives you fast execution and a large standard library: `sort`, `lower_bound`, `set`, `map`, `priority_queue`, `bitset`, `__int128` on GCC. Python is fine for many easy problems but often too slow for heavy ones; Java works with fast I/O.

            ```cpp
            #include <bits/stdc++.h>
            using namespace std;
            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int t;
                cin >> t;
                while (t--) {
                    int n;
                    cin >> n;
                    cout << n * 2 << "\\n";
                }
            }
            ```

            ### Realistic progress
            Most people take months, not weeks, to move up a colour. Steady practice (an hour a day plus contests) beats occasional marathons. Track your rating graph and the problem ratings you can solve, not the number of problems.

            Use it when: preparing for coding rounds, online assessments, quant/HFT interviews, or ICPC; or simply to get much faster at turning ideas into correct code.
        """),
        interview=[
            card("How does competitive programming help in interviews?",
                 "It trains quick pattern recognition from constraints, fast and correct implementation, and edge-case testing under time pressure, which is what coding rounds and online assessments measure.",
                 twists=["What does CP not train that interviews still need?"]),
            card("What does 'upsolving' mean and why does it matter?",
                 "Solving, after the contest, the problems you couldn't solve during it. It's where most learning happens: you meet a new technique exactly when you've felt the need for it.",
                 twists=["How long should you think before reading the editorial?"]),
            card("Why do most competitive programmers use C++?",
                 "Speed (tight time limits), a rich standard library (sorting, ordered and hash containers, heaps, bitsets) and fine control over memory. Python is often too slow for heavy problems.",
                 twists=["When is Python a reasonable choice in a contest?"]),
            card("What do quant firms look for in CP experience?",
                 "Strong problem solving under pressure, mathematical maturity, and fast, correct code. A high rating is a signal, but they still test probability, mental maths and system knowledge separately.",
                 twists=["Is a high rating enough to clear a quant interview?"], trap=True),
        ],
        checks=[
            concept("What should you do right after a contest?", ["Upsolve the next problem or two you couldn't solve", "Start another contest immediately",
                                                                  "Only read the editorials of problems you solved", "Delete your wrong submissions"], 0,
                    "Upsolving turns a contest into learning."),
            concept("Which platform is closest to interview-style problems?", ["LeetCode weekly contests", "ICPC World Finals", "AtCoder Grand Contest", "Codeforces Div. 1"], 0,
                    "LeetCode contests use the function-signature format and difficulty mix that interviews use."),
            predict("""
                istringstream in("3\\n4\\n7\\n10\\n");
                int t;
                in >> t;
                while (t--) {
                    int n;
                    in >> n;
                    cout << n * 2 << "\\n";
                }
                """, ["8\n14\n20", "3\n4\n7", "14", "Error: CompileError"], 0, "The usual multi-test loop: read t, then handle each case."),
            predict("""
                vector<int> a{5, 1, 4, 2};
                sort(a.begin(), a.end());
                cout << a[0] << " " << a.back() << "\\n";
                """, ["1 5", "5 2", "1 2", "5 1"], 0, "The STL sort makes the smallest first and the largest last."),
            scenario("You've solved 300 easy problems but your rating hasn't moved in two months. What's the most likely fix?",
                     ["Practise problems a little above your current rating and upsolve", "Solve 300 more easy problems",
                      "Stop doing contests", "Switch to a new language"], 0, "Growth comes from problems that stretch you."),
            concept("In a Codeforces round, which division is meant for beginners?", ["Div. 4", "Div. 1", "Div. 2 only for masters", "There are no divisions"], 0,
                    "Div. 4 is the easiest; Div. 1 is for the highest-rated."),
            review("An AI wrote a contest solution that prints sums. It passes samples but fails later tests. Why?", """
                int n;
                cin >> n;
                int total = 0;
                for (int i = 0; i < n; i++) { int x; cin >> x; total += x; }
                cout << total << "\\n";
                // limits: n ≤ 2·10^5, x ≤ 10^9
                """, ["Line 3: the sum can reach 2·10¹⁴, so total must be long long", "Line 1: n must be long long",
                      "Line 5: '\\n' should be endl", "Nothing is wrong"], 0, "Always check the largest possible sum against int's 2.1·10⁹."),
            predict("""
                long long total = 0;
                for (int i = 0; i < 200000; i++) total += 1000000000;
                cout << total << "\\n";
                """, ["200000000000000", "-1", "1000000000", "Error: CompileError"], 0, "long long holds 2·10¹⁴ easily."),
            fill("Fill in the type so the sum fits for n = 2·10⁵ values of 10⁹ (prints 200000000000000).", """
                ____ total = 0;
                for (int i = 0; i < 200000; i++) total += 1000000000;
                cout << total << "\\n";
                """, ["long long", "int", "short", "unsigned char"], 0, "int would overflow; long long is the contest default for sums.", expect="200000000000000"),
            scenario("You can't solve a problem after 40 minutes of real effort while upsolving. What next?",
                     ["Read just the key idea in the editorial, then code it yourself", "Copy the editorial's code",
                      "Skip it forever", "Keep trying for another five hours"], 0, "Get the idea, then implement and understand it on your own."),
            order("Put the lines in order: read n numbers from the stream and print the largest (prints 9).", [
                "istringstream in(\"4 3 9 1 7\");",
                "int n; in >> n;",
                "int best = INT_MIN;",
                "for (int i = 0; i < n; i++) { int x; in >> x; best = max(best, x); }",
                "cout << best << \"\\n\";",
            ], "Set up the input, read n, start from the smallest int, loop, print.", expect="9"),
        ],
        hook=hook(
            "Contests are net practice for a cricketer: bowling machines at full speed, every day. Upsolving is watching the replay of the ball that got you out and facing it again until you can play it.",
            "Compete, upsolve, learn the technique, repeat.",
        ),
    ),
    topic(
        "cp-start-setup", "A contest template, fast I/O and compiling", "core", 3, 4, 14,
        covers=[
            "A minimal template: includes, fast I/O, main with test cases",
            "ios::sync_with_stdio(false) and cin.tie(nullptr)",
            "long long by default for sums",
            "Compiling with warnings and sanitizers locally",
            "Reading until the end of input",
            "Printing with \"\\n\" not endl",
        ],
        brief=md("""
            - A good template is short: `#include <bits/stdc++.h>`, `using namespace std;`, fast I/O, and a `solve()` called once per test case.
            - **Fast I/O:** `ios::sync_with_stdio(false); cin.tie(nullptr);` at the top of `main`. Don't mix `scanf`/`printf` with `cin`/`cout` after it.
            - Use `long long` for anything that can exceed about 2·10⁹. Many people write `#define int long long` (with `signed main()`); know the trade-off.
            - End lines with `"\\n"`, never `endl` (it flushes, which is slow).
            - Compile locally like the judge, plus checks: `g++ -std=c++20 -O2 -Wall -Wextra -fsanitize=address,undefined -o a a.cpp`.
            - Read until input ends with `while (cin >> x)`.
            - **Trap:** a global array like `int a[200005];` is fine, but a huge local array (on the stack) crashes; make big arrays global or use `vector`.
        """),
        deep=md("""
            ### A template you understand
            ```cpp
            #include <bits/stdc++.h>
            using namespace std;
            using ll = long long;

            void solve() {
                int n;
                cin >> n;
                vector<ll> a(n);
                for (auto& x : a) cin >> x;
                cout << accumulate(a.begin(), a.end(), 0LL) << "\\n";
            }

            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int t = 1;
                cin >> t;              // remove when there's a single test
                while (t--) solve();
            }
            ```

            `<bits/stdc++.h>` is a GCC header that includes the whole standard library: fine in contests, never in production. `using namespace std;` is also a contest-only habit. Keep the template small; macros you don't understand cause bugs you can't find.

            ### Fast input and output
            By default `cin` and `cout` are synchronised with C's stdio and `cin` flushes `cout` before every read. The two lines in `main` remove both costs and make stream I/O about as fast as `scanf`. After them, use only C++ streams. With `\\n` instead of `endl`, output stays buffered until the end. For truly huge inputs (10⁷ numbers) people use custom readers with `getchar_unlocked` or `fread`, but that's rarely needed.

            ### Types
            Overflow is the most common wrong answer in contests. Products of two values up to 10⁹, sums of 10⁵ values, and counts of pairs all exceed `int`. Use `long long` (`ll`) by default for sums and products, write `0LL` as the start value of `accumulate`, and cast before multiplying: `1LL * a * b`. GCC's `__int128` holds 128-bit values when even `long long` (9.2·10¹⁸) isn't enough, though `cin`/`cout` can't read or print it directly.

            Some people write `#define int long long` and `signed main()`. It removes overflow worries at the cost of more memory and occasionally slower code; if you use it, know that `int` no longer means 32 bits in your file.

            ### Compile like a careful judge
            The judge typically runs `g++ -std=c++20 -O2`. Locally add warnings and sanitizers:

            ```text
            g++ -std=c++20 -O2 -Wall -Wextra -Wshadow -fsanitize=address,undefined -D_GLIBCXX_DEBUG a.cpp -o a
            ./a < input.txt
            ```

            `-fsanitize=address` catches out-of-bounds and use-after-free; `undefined` catches signed overflow and bad shifts; `_GLIBCXX_DEBUG` makes STL containers check their indices. These turn "wrong answer on test 17" into a clear error on your own machine.

            ### Input patterns
            - `t` test cases, then each case: the template above.
            - No count given: `while (cin >> x) { ... }` reads until the end of input.
            - A whole line with spaces: `getline(cin >> ws, line)`.
            - A grid: `vector<string> g(n); for (auto& row : g) cin >> row;`.

            ### Memory
            Local variables live on the stack, which is often just a few MB. `int a[1000000];` inside a function can crash with a stack overflow; as a global, or as `vector<int> a(1000000);`, it's fine. Multiple test cases with globals need resetting between cases; resetting only the part you used avoids O(max n) work per test.

            Use it when: before your first contest. Write the template once, test it, and keep it next to you.
        """),
        interview=[
            card("What do `ios::sync_with_stdio(false)` and `cin.tie(nullptr)` do?",
                 "The first stops C++ streams syncing with C stdio, removing locking and buffering overhead; the second stops cin from flushing cout before each input. Together they make cin/cout fast. Afterwards, don't mix them with scanf/printf.",
                 twists=["Your output appears in the wrong order after adding these lines. What did you mix?"]),
            card("Why use `\"\\n\"` instead of `endl`?",
                 "endl flushes the output buffer every time; printing 10⁶ lines that way makes a million system calls and can cause TLE. \"\\n\" just adds a newline to the buffer.",
                 twists=["When would you want to flush explicitly?"]),
            card("Why can a large local array crash but a global one doesn't?",
                 "Local arrays live on the stack, which is small (often 1-8 MB); a 10⁶-int local array may exceed it. Globals live in static storage and vectors on the heap.",
                 twists=["How much memory is `int a[1000000]`?"]),
            card("What do sanitizers catch that samples don't?",
                 "AddressSanitizer catches out-of-bounds reads and writes and use-after-free; UBSan catches signed overflow, bad shifts and other undefined behaviour. They make silent memory bugs fail loudly on your own tests.",
                 twists=["Should you submit with -fsanitize flags? Why not?"]),
        ],
        checks=[
            predict("""
                istringstream in("3 4 5");
                int x;
                long long sum = 0;
                while (in >> x) sum += x;
                cout << sum << "\\n";
                """, ["12", "3", "Error: CompileError", "345"], 0, "Reading until input ends is `while (in >> x)`."),
            predict("""
                vector<int> a{1000000000, 1000000000, 1000000000};
                cout << accumulate(a.begin(), a.end(), 0) << " " << accumulate(a.begin(), a.end(), 0LL) << "\\n";
                """, ["-1294967296 3000000000", "3000000000 3000000000", "Error: CompileError", "0 3000000000"], 0,
                    "accumulate's start value sets the type: 0 sums in int (overflows), 0LL sums in long long."),
            predict("""
                int a = 1000000, b = 1000000;
                cout << 1LL * a * b << "\\n";
                """, ["1000000000000", "-727379968", "Error: CompileError", "1000000"], 0, "Casting first makes the multiplication 64-bit."),
            predict("""
                __int128 big = (__int128)1000000000000000000LL * 100;
                long long hi = (long long)(big / 1000000000000000000LL);
                cout << hi << "\\n";
                """, ["100", "0", "Error: CompileError", "-1"], 0, "GCC's __int128 holds 10²⁰; dividing back shows 100."),
            review("An AI's contest solution gets TLE although the algorithm is O(n). Which line is to blame?", """
                int main() {
                    int n; cin >> n;
                    for (int i = 0; i < n; i++) {
                        int x; cin >> x;
                        cout << x * 2 << endl;
                    }
                }
                """, ["Line 5: endl flushes on every line; use \"\\n\" and add fast I/O", "Line 2: n should be global",
                      "Line 4: x must be long long to be fast", "Nothing; it must be the judge"], 0,
                     "A flush per line is a system call per line. Buffer the output."),
            scenario("Your solution declares `int dp[5000][5000];` inside main and crashes immediately on the judge. Why?",
                     ["About 100 MB on the stack overflows it; make it global or a vector", "5000 is too big for an int index",
                      "The judge doesn't support 2D arrays", "You forgot fast I/O"], 0,
                     "Large arrays belong in static storage or on the heap. Also check the memory limit: 25·10⁶ ints is 100 MB."),
            concept("Which compile flags are best for testing locally?", ["-O2 -Wall -Wextra -fsanitize=address,undefined -D_GLIBCXX_DEBUG", "-O0 -w", "-O3 -ffast-math", "No flags"], 0,
                    "Warnings, sanitizers and checked STL catch bugs that samples miss."),
            fill("Fill in so the loop runs once per test case and prints `1 2 3`.", """
                istringstream in("3\\n1\\n2\\n3\\n");
                int t;
                in >> t;
                while (____) {
                    int x; in >> x;
                    cout << x << (t ? " " : "\\n");
                }
                """, ["t--", "--t", "t++", "t"], 0, "`t--` tests t, then decrements: it runs exactly t times.", expect="1 2 3"),
            predict("""
                istringstream in("2\\nhello world\\n");
                int n;
                string line;
                in >> n;
                getline(in >> ws, line);
                cout << n << ":" << line << "\\n";
                """, ["2:hello world", "2:", "2:hello", "Error: CompileError"], 0, "`in >> ws` skips the leftover newline before getline."),
            concept("After `ios::sync_with_stdio(false)`, what should you avoid?", ["Mixing printf/scanf with cout/cin", "Using vectors", "Reading strings", "Using long long"], 0,
                    "The C and C++ streams are no longer synchronised, so mixed output can come out in the wrong order."),
            order("Put the template lines in order (it prints `ok`).", [
                "#include <bits/stdc++.h>",
                "using namespace std;",
                "int main() {",
                "    ios::sync_with_stdio(false);",
                "    cin.tie(nullptr);",
                "    cout << \"ok\" << \"\\n\";",
                "}",
            ], "Header, namespace, main, fast-I/O lines, the work, then the closing brace.", expect="ok"),
        ],
        hook=hook(
            "Fast I/O is taking the elevator instead of the stairs: the same floors, a fraction of the time. `endl` is pressing the emergency stop on every floor.",
            "Fast I/O on, \"\\n\" not endl, long long for sums, sanitizers locally.",
        ),
    ),
    topic(
        "cp-start-verdicts", "Judges, verdicts and constraints", "core", 3, 4, 14,
        covers=[
            "AC, WA, TLE, MLE, RE and what each usually means",
            "About 10⁸ simple operations per second",
            "Reading n ≤ 10⁵ as 'O(n log n) is fine'",
            "Memory limits and array sizes",
            "Multiple test cases and the sum-of-n guarantee",
            "Hacks and uphacks",
        ],
        brief=md("""
            - **AC** (Accepted): correct on every test. **WA** (Wrong Answer): wrong output on some test. **TLE**: too slow. **MLE**: too much memory. **RE**: crashed (out-of-bounds, division by zero, stack overflow, uncaught exception).
            - Budget about **10⁸ simple operations per second** in C++. With a 1-2 second limit: n ≤ 10⁵-10⁶ → O(n log n); n ≤ 5000 → O(n²); n ≤ 500 → O(n³); n ≤ 20 → O(2ⁿ·n).
            - Memory: 256 MB holds about 6·10⁷ ints or 3·10⁷ long longs.
            - "The sum of n over all test cases doesn't exceed 2·10⁵" means each test can be O(n) or O(n log n) of *its own* n. Clearing a global array of size 2·10⁵ for every test can still TLE.
            - On Codeforces others can **hack** your solution with a tricky test; after the round, new tests may be added (**uphacks**).
            - **Trap:** WA on test 1 or 2 is usually a reading or output-format mistake, not a wrong idea.
        """),
        deep=md("""
            ### What each verdict usually means
            - **WA on test 1:** you misread the input or output format, or forgot a test-case loop, or print debug output.
            - **WA on a later test:** an edge case (n = 1, all equal, negative values), overflow, or a wrong idea that happens to pass small cases.
            - **TLE:** the complexity is too high for the limits, or slow I/O, or an accidental infinite loop, or clearing big arrays per test.
            - **MLE:** arrays far bigger than needed, or a recursion/vector that grows without bound.
            - **RE:** out-of-bounds index, division by zero, deep recursion (stack overflow), or dereferencing an end iterator.

            A careful habit is to guess the cause from the verdict and the test number before changing anything.

            ### From limits to complexity
            In C++, assume about 10⁸ simple operations per second; heavy operations (`map`, `set`, `unordered_map` with bad luck, modulo) count for more. Typical mapping for a 1-2 second limit:

            - n ≤ 10: O(n!) or O(nⁿ) brute force
            - n ≤ 20: O(2ⁿ · n)
            - n ≤ 100: O(n⁴)
            - n ≤ 500: O(n³)
            - n ≤ 5000: O(n²)
            - n ≤ 2·10⁵ to 10⁶: O(n log n) or O(n)
            - n ≤ 10⁹ to 10¹⁸: O(log n), O(√n), or a formula

            Reading the limits first often tells you the technique: n ≤ 20 hints at bitmasks, n ≤ 10¹⁸ at maths or binary search.

            ### Memory
            Check the limit (usually 256 MB): an `int` is 4 bytes, a `long long` 8. So `int a[5000][5000]` is 100 MB, and `long long dp[5000][5000]` is 200 MB. A `vector<int>` of 10⁷ is 40 MB; `vector<vector<int>>` adds overhead per row. Recursion depth of 10⁶ can overflow the stack on some judges.

            ### The sum-of-n guarantee
            ```text
            t ≤ 10⁴; each test has n; the sum of n over all tests ≤ 2·10⁵
            ```

            This means you may spend O(n log n) per test on that test's n. It doesn't let you spend O(MAXN) per test: resetting `memset(cnt, 0, sizeof cnt)` on a 2·10⁵-element array 10⁴ times is 2·10⁹ operations. Reset only what you used, or use a vector sized to n.

            ```cpp
            vector<int> cnt(n + 1, 0);      // O(n) for this test, not O(MAXN)
            ```

            ### Hacks
            In Codeforces rounds you can lock a problem and then read other people's code in your room and submit a test that breaks it. After the round, everyone's solutions are re-run on the final tests plus successful hacks (system testing). Weak spots that get hacked: overflow, `unordered_map` with crafted keys (anti-hash tests), unsorted assumptions, and O(n²) worst cases that the samples didn't show.

            ### A debugging order
            1. Re-read the statement and the output format.
            2. Check types for overflow and arrays for size.
            3. Try n = 1, all-equal values, and the maximum values.
            4. Write a brute force and stress test against random inputs (covered in the implementation stage).

            Use it when: before every submission (does the complexity fit?) and after every failed one (what does this verdict usually mean?).
        """),
        interview=[
            card("How do you estimate whether a solution will pass the time limit?",
                 "Work out its complexity with the maximum n, assume about 10⁸ simple operations per second in C++, and add a margin for heavy operations like maps or modulo.",
                 twists=["n = 2·10⁵ and your solution is O(n√n). Will it pass in 2 seconds?"]),
            card("What do WA, TLE, MLE and RE usually mean?",
                 "WA: logic, edge case, format or overflow bug. TLE: complexity too high or slow I/O. MLE: arrays or recursion too big. RE: out-of-bounds, division by zero, stack overflow or similar.",
                 twists=["You get WA on test 1. What do you check first?"]),
            card("What does 'the sum of n over all test cases ≤ 2·10⁵' allow?",
                 "Work proportional to each test's own n (O(n log n) per test is fine overall). It doesn't allow O(MAXN) work per test, like clearing a full-size global array every time.",
                 twists=["Why can `memset` of a global array per test cause TLE here?"], trap=True),
            card("How much memory does `long long dp[5000][5000]` need?",
                 "25·10⁶ × 8 bytes = 200 MB, too much for most 256 MB limits once other memory is counted, and too much for the stack if it's local.",
                 twists=["How would you cut it to one or two rows?"]),
        ],
        checks=[
            concept("n ≤ 5000 and the limit is 1 second. Which complexity fits?", ["O(n²)", "O(n³)", "O(2ⁿ)", "O(n!)"], 0, "25·10⁶ operations is comfortable; n³ would be 1.25·10¹¹."),
            concept("n ≤ 20. Which technique do the limits hint at?", ["Bitmasks over all 2ⁿ subsets", "A segment tree", "Sorting only", "Matrix exponentiation"], 0,
                    "2²⁰·20 ≈ 2·10⁷ fits easily."),
            concept("n ≤ 10¹⁸. What does that suggest?", ["O(log n) or a formula: binary search, fast power, maths", "O(n) with fast I/O", "O(n log n) sorting", "Brute force"], 0,
                    "You can't even loop to n; the answer must come from maths or halving."),
            concept("Your solution gets WA on test 1, though it passes the samples on your machine. Most likely?",
                    ["A difference in input/output format or leftover debug output", "The algorithm is too slow", "The judge is broken", "Memory limit"], 0,
                    "Test 1 is usually the sample; check exactly what you print."),
            predict("""
                cout << sizeof(long long) * 5000 * 5000 / (1024 * 1024) << "\\n";
                """, ["190", "95", "200", "25"], 0, "200,000,000 bytes is about 190 MB: too big for most limits."),
            predict("""
                vector<int> a{3, 1, 2};
                int idx = 3;
                cout << (idx < (int)a.size() ? a[idx] : -1) << "\\n";
                """, ["-1", "3", "Error: RuntimeError", "0"], 0, "Checking the index first avoids an out-of-bounds read (an RE or silent garbage)."),
            predict("""
                vector<int> a{1, 2, 3};
                cout << a.at(5) << "\\n";
                """, ["Error: std::out_of_range", "0", "3", "Error: CompileError"], 0, "`.at()` checks bounds and throws; `[]` wouldn't check."),
            review("An AI's solution TLEs on t = 10⁴ tests with sum of n ≤ 2·10⁵. Why?", """
                const int MAXN = 200005;
                int cnt[MAXN];
                void solve() {
                    int n; cin >> n;
                    memset(cnt, 0, sizeof cnt);
                    for (int i = 0; i < n; i++) { int x; cin >> x; cnt[x]++; }
                    // ...
                }
                """, ["Line 5: clearing all 200005 entries for every test is 2·10⁹ work in total", "Line 2: global arrays are slow",
                      "Line 6: cnt[x]++ is O(n)", "Nothing; memset is free"], 0,
                     "Reset only what this test used, or use a local vector sized n + 1."),
            scenario("A solution with `unordered_map<long long, int>` passed the round but was hacked afterwards with TLE. What happened?",
                     ["An anti-hash test made many keys collide; use a custom hash (splitmix64) or a sorted vector/map", "Unordered maps can't store long long",
                      "The judge's clock was wrong", "The memory limit changed"], 0,
                     "Crafted inputs can turn average O(1) into O(n) per operation for the default hash."),
            concept("t ≤ 10⁴ tests, sum of n ≤ 2·10⁵, values ≤ n. How should each test build its count array?",
                    ["`vector<int> cnt(n + 1)` sized for this test", "Clear a global array of size 200005 every test",
                     "Use a map for every value up to 10⁹", "Allocate cnt once and never clear it"], 0,
                    "Work per test must follow that test's n. A vector of n + 1 costs O(n); clearing the full array costs O(MAXN) every time."),
            order("Put the debugging steps in order (prints them).", [
                "vector<string> steps;",
                "steps.push_back(\"reread statement\");",
                "steps.push_back(\"check overflow and sizes\");",
                "steps.push_back(\"try edge cases\");",
                "steps.push_back(\"stress test\");",
                "for (auto& s : steps) cout << s << (&s == &steps.back() ? \"\\n\" : \", \");",
            ], "Cheapest checks first, stress testing last.", expect="reread statement, check overflow and sizes, try edge cases, stress test"),
        ],
        hook=hook(
            "Constraints are the menu prices: before you order, read them. n ≤ 2·10⁵ says 'you can afford n log n, not n²', just like a ₹200 budget says 'no lobster'.",
            "Read the limits first; they tell you the complexity, and the verdict tells you where to look.",
        ),
    ),
]
