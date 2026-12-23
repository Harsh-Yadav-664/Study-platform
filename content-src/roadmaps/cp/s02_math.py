from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 2,
    "id": "cp-math",
    "title": "Number theory and combinatorics",
    "goal": "Use the number theory and counting that most contest maths needs.",
}

TOPICS = [
    # ------------------------------------------------------------------ primes
    topic(
        "cp-math-primes", "Primes, sieves and factorisation", "core", 3, 5, 26,
        covers=[
            "Trial division up to √n",
            "Sieve of Eratosthenes and the linear sieve",
            "Smallest prime factor (SPF) sieve for fast factorisation",
            "Counting divisors and the sum of divisors from the factorisation",
            "Primes up to 10⁷ in memory: vector<bool>, bitset and int tables",
            "Miller-Rabin and Pollard's rho at a glance",
        ],
        brief=md("""
            - **Trial division:** test divisors `i` while `i * i <= n`. For n ≤ 10¹² that's at most 10⁶ steps.
            - **Sieve of Eratosthenes:** for each prime `i`, cross out `i*i, i*i+i, ...`. O(n log log n) for all primes up to n.
            - **Linear sieve:** crosses out each composite exactly once, by its smallest prime; O(n) and gives the SPF table for free.
            - **SPF table:** `spf[x]` is x's smallest prime factor; divide by it repeatedly to factorise in O(log x).
            - If `n = p₁^e₁ · p₂^e₂ ...`, the number of divisors is `(e₁+1)(e₂+1)...` and their sum is the product of `(pᵏ⁺¹ − 1)/(p − 1)`.
            - Up to 10⁷: `vector<bool>` costs about 1.25 MB, an `int` SPF table about 40 MB.
            - n up to 10¹⁸: **Miller-Rabin** tests primality, **Pollard's rho** finds factors.
            - **Trap:** after trial division, a leftover `n > 1` is itself a prime factor. Forgetting it is the classic WA.
        """),
        deep=md("""
            ### Trial division
            Any composite n has a divisor at most √n, so you only test up to there. Write the loop with `long long` and `i * i <= n`; with `int i`, `i * i` overflows once i passes 46340.

            ```cpp
            vector<pair<long long, int>> factorise(long long n) {
                vector<pair<long long, int>> f;
                for (long long p = 2; p * p <= n; p++) {
                    if (n % p) continue;
                    int e = 0;
                    while (n % p == 0) { n /= p; e++; }
                    f.push_back({p, e});
                }
                if (n > 1) f.push_back({n, 1});   // the leftover is prime
                return f;
            }
            ```

            One number up to 10¹² is fine (10⁶ steps). 10⁵ such numbers is 10¹¹ steps: too slow, so you need something else.

            ### Sieve of Eratosthenes
            ```cpp
            int n = 100;
            vector<bool> comp(n + 1);
            for (int i = 2; 1LL * i * i <= n; i++)
                if (!comp[i])
                    for (int j = i * i; j <= n; j += i) comp[j] = true;
            ```

            Starting at `i * i` is safe because every smaller multiple `k·i` with k < i has a prime factor smaller than i and was already crossed out. The total work is n/2 + n/3 + n/5 + ... over primes, which is O(n log log n): practically linear. Sieving to 10⁷ takes well under a second.

            ### Linear sieve and the SPF table
            ```cpp
            const int N = 10000000;
            vector<int> lp(N + 1), primes;        // lp[x] = smallest prime factor
            for (int i = 2; i <= N; i++) {
                if (lp[i] == 0) { lp[i] = i; primes.push_back(i); }
                for (int p : primes) {
                    if (p > lp[i] || 1LL * i * p > N) break;
                    lp[i * p] = p;
                }
            }
            ```

            Every composite `x = p · i` is written once, with p its smallest prime, so the whole thing is O(N). With `lp`, factorising any x ≤ N is a loop: print `lp[x]`, set `x /= lp[x]`, until x is 1. A number up to 10⁶ has at most 19 prime factors counted with repeats (2¹⁹ = 524288), so each query is tiny. This is how you answer 2·10⁵ factorisation queries in a contest.

            ### Divisors from the factorisation
            For `360 = 2³ · 3² · 5`: a divisor picks an exponent 0-3 for 2, 0-2 for 3 and 0-1 for 5, so `d(360) = 4 · 3 · 2 = 24`. The sum of divisors is `(1+2+4+8)(1+3+9)(1+5) = 15 · 13 · 6 = 1170`. Both are **multiplicative**: you can multiply the answer per prime power.

            Useful sizes: the most divisors any n ≤ 10⁹ has is 1344, and for n ≤ 10¹⁸ it is 103680. So "loop over all divisors" is cheap even for huge n, once you have the factorisation.

            ### Memory for big sieves
            | table up to 10⁷ | memory |
            |---|---|
            | `vector<bool>` or `bitset` | about 1.25 MB |
            | `vector<char>` | about 10 MB |
            | `vector<int>` SPF | about 40 MB |
            | the primes themselves (664,579 of them) | about 2.7 MB as `int` |

            Up to 10⁸ an SPF table (400 MB) won't fit; a bit sieve (12.5 MB) or a segmented sieve will.

            ### Huge n: Miller-Rabin and Pollard's rho
            For n up to 10¹⁸, √n is 10⁹: trial division is too slow. **Miller-Rabin** writes `n − 1 = d · 2ˢ` and checks, for a base a, that `aᵈ ≡ 1` or that some `a^(d·2ʳ) ≡ −1 (mod n)`. A prime always passes. With the first 12 primes (2 to 37) as bases, the test is exact for every 64-bit n. Products need `__int128` so they don't overflow.

            **Pollard's rho** finds a factor of a composite n by iterating `x → x² + c (mod n)` and taking `gcd(|x − y|, n)` until it is not 1. It needs about n^(1/4) steps on average, so it splits 10¹⁸ in tens of thousands of steps. Factorise fully by recursion: if Miller-Rabin says prime, stop; otherwise split with rho and recurse on both parts. Keep a tested copy in your library; nobody writes it from scratch mid-contest.

            Use it when: primality and factorisation appear (divisor counts, gcd conditions, "product is a square"); pick trial division for a few numbers, a sieve for many, Miller-Rabin and rho for 64-bit values.
        """),
        interview=[
            card("How do you check whether one n ≤ 10¹² is prime, and what changes for 10⁵ such n?",
                 "One n: trial division up to √n, at most 10⁶ steps. For 10⁵ of them that is 10¹¹ steps, so use deterministic Miller-Rabin (O(log n) multiplications per base), or a sieve if the values are small.",
                 twists=["Your loop is `for (int i = 2; i * i <= n; i++)` with n = 10¹² − 11. What goes wrong?"]),
            card("Why does the Sieve of Eratosthenes start crossing out at i²?",
                 "Every multiple k·i with k < i has a smaller prime factor than i, so it was crossed out earlier. Starting at i² skips that repeat work; the total is O(n log log n).",
                 twists=["What would break if the outer loop ran to n and the inner loop started at `i * i` in int?"]),
            card("You must factorise 2·10⁵ numbers, each ≤ 10⁶. How?",
                 "Build a smallest-prime-factor table once (linear sieve, O(N)), then factorise each number by repeatedly dividing by `spf[x]`. Each query is O(log x), at most 19 divisions.",
                 twists=["What if the numbers go up to 10⁹ but there are only 100 of them?"]),
            card("How many divisors can a number up to 10⁹ have?",
                 "At most 1344 (for 735134400). Up to 10¹⁸ the maximum is 103680. Divisor counts grow far slower than √n, so iterating all divisors is cheap once you have the factorisation.",
                 twists=["A friend says 'about √n divisors, so 3·10⁴ for 10⁹'. What's wrong with that estimate?"], trap=True),
            card("Why isn't Fermat's test (aⁿ⁻¹ ≡ 1) enough, and what does Miller-Rabin add?",
                 "Carmichael numbers such as 561 pass Fermat's test for every base coprime to them. Miller-Rabin also checks the square roots of 1 along the way (x² ≡ 1 must mean x ≡ ±1 mod a prime), which no composite passes for all bases; 12 fixed bases make it exact for 64-bit n.",
                 twists=["Why does the 64-bit version need `__int128`?"]),
        ],
        checks=[
            predict("""
                int n = 100;
                vector<bool> comp(n + 1);
                int cnt = 0;
                for (int i = 2; i <= n; i++) {
                    if (comp[i]) continue;
                    cnt++;
                    for (long long j = 1LL * i * i; j <= n; j += i) comp[j] = true;
                }
                cout << cnt << "\\n";
                """, ["25", "26", "24", "50"], 0, "There are 25 primes up to 100; the sieve counts each number that was never crossed out."),
            predict("""
                const int N = 1000;
                vector<int> spf(N + 1);
                for (int i = 2; i <= N; i++)
                    if (spf[i] == 0)
                        for (int j = i; j <= N; j += i)
                            if (spf[j] == 0) spf[j] = i;
                int x = 360;
                while (x > 1) { cout << spf[x] << " "; x /= spf[x]; }
                cout << "\\n";
                """, ["2 2 2 3 3 5", "2 3 5", "2 3 3 5", "5 3 3 2 2 2"], 0,
                    "Dividing by the smallest prime factor each time prints the factorisation in increasing order, with repeats."),
            predict("""
                long long n = 360, d = 1, s = 1;
                for (long long p = 2; p * p <= n; p++) {
                    if (n % p) continue;
                    int e = 0; long long pk = 1;
                    while (n % p == 0) { n /= p; e++; pk *= p; }
                    d *= e + 1;
                    s *= (pk * p - 1) / (p - 1);
                }
                if (n > 1) { d *= 2; s *= n + 1; }
                cout << d << " " << s << "\\n";
                """, ["24 1170", "24 360", "12 1170", "18 1170"], 0,
                    "360 = 2³·3²·5, so d = 4·3·2 = 24 and σ = 15·13·6 = 1170. The leftover 5 contributes (1+1) and (5+1)."),
            predict("""
                const int N = 1000000;
                vector<int> lp(N + 1), primes;
                for (int i = 2; i <= N; i++) {
                    if (lp[i] == 0) { lp[i] = i; primes.push_back(i); }
                    for (int p : primes) {
                        if (p > lp[i] || 1LL * i * p > N) break;
                        lp[i * p] = p;
                    }
                }
                cout << primes.size() << " " << lp[999999] << "\\n";
                """, ["78498 3", "78498 9", "1000000 3", "78497 3"], 0,
                    "There are 78498 primes below 10⁶. 999999 = 3³·7·11·13·37, so its smallest prime factor is 3."),
            review("An AI wrote this primality test for n up to 10¹². What's wrong?", """
                bool isPrime(long long n) {
                    if (n < 2) return false;
                    for (int i = 2; i * i <= n; i++)
                        if (n % i == 0) return false;
                    return true;
                }
                """, ["Line 3: `i * i` is int and overflows once i passes 46340 (undefined behaviour)", "Line 2: 1 should count as prime",
                      "Line 3: the loop should go up to n / 2", "Nothing is wrong"], 0,
                   "For n above about 2.1·10⁹ the loop reaches i > 46340, where `i * i` overflows int. Declare i as long long."),
            review("An AI wrote this to list prime factors. Which input exposes the bug?", """
                vector<long long> primeFactors(long long n) {
                    vector<long long> f;
                    for (long long p = 2; p * p <= n; p++)
                        while (n % p == 0) { f.push_back(p); n /= p; }
                    return f;
                }
                """, ["n = 14: it returns only {2}, because the leftover 7 is never added", "n = 8: it returns {2} once",
                      "n = 1: it crashes", "Nothing is wrong"], 0,
                   "When the loop ends, any n > 1 left is a prime factor bigger than √(original n). Add `if (n > 1) f.push_back(n);`."),
            concept("Why is the Sieve of Eratosthenes O(n log log n)?",
                    ["The work is n/2 + n/3 + n/5 + ... over primes, and the sum of 1/p up to n grows like log log n",
                     "Each number is crossed out exactly once", "It sorts the primes at the end", "It uses binary search"], 0,
                    "Prime p crosses out about n/p numbers; summing 1/p over primes up to n gives log log n. The linear sieve is the one that crosses each number once."),
            concept("You need a smallest-prime-factor table up to 10⁷ with a 256 MB limit. Is `vector<int> spf(10000001)` OK?",
                    ["Yes: about 40 MB", "No: about 400 MB", "Yes: about 1.25 MB", "No: tables over 10⁶ never fit"], 0,
                    "10⁷ ints × 4 bytes is 40 MB. At 10⁸ it would be 400 MB, where only a bit sieve fits."),
            scenario("A problem gives 2·10⁵ values a ≤ 10⁶ and asks for each one's number of divisors. What's the plan?",
                     ["Build an SPF table up to 10⁶ once, factorise each value in O(log a), multiply (e + 1)",
                      "Trial-divide every value up to a", "Run Pollard's rho on each value", "Precompute all divisors of every value up to 10⁶ as lists"], 0,
                    "One O(N) sieve plus O(log a) per query is the standard pattern. Storing every divisor list would cost about 1.4·10⁷ entries and much more memory than needed."),
            scenario("You must factorise a single n ≤ 10¹⁸ inside a 1-second limit. What works?",
                     ["Miller-Rabin to test primality, Pollard's rho to split composites, recursively",
                      "Trial division up to √n", "A sieve up to 10¹⁸", "A sieve up to 10⁹"], 0,
                    "√(10¹⁸) = 10⁹ is too many trial divisions and far too big to sieve. Rho needs about n^(1/4) ≈ 3·10⁴ steps."),
            fill("Fill in the condition that adds the last prime factor (prints `2 7 13 | 2 | |`).", """
                auto print = [](long long n) {
                    for (long long p = 2; p * p <= n; p++)
                        while (n % p == 0) { cout << p << " "; n /= p; }
                    if (____) cout << n << " ";
                    cout << "| ";
                };
                print(182); print(2); print(1);
                cout << "\\n";
                """, ["n > 1", "n > 2", "n != 0", "n % 2 == 1"], 0,
                 "Whatever is left above 1 is prime. `n > 2` drops the factor 2 of n = 2, and `n != 0` prints 1 as if it were a factor.",
                 expect="2 7 13 | 2 | |"),
            order("Put the lines in order: a trial-division primality test (prints 0110).", [
                "auto isPrime = [](long long n) {",
                "    if (n < 2) return false;",
                "    for (long long i = 2; i * i <= n; i++)",
                "        if (n % i == 0) return false;",
                "    return true;",
                "};",
                "cout << isPrime(1) << isPrime(97) << isPrime(1000000007) << isPrime(91) << \"\\n\";",
            ], "Reject n < 2 first, test divisors up to √n, and only then declare it prime. 91 = 7·13.", expect="0110"),
        ],
        hook=hook(
            "A sieve is a school roll call where each prime student, when called, makes all their multiples sit down. Whoever is still standing at the end is prime. The SPF table remembers who made each student sit.",
            "Test to √n, sieve for many, keep the leftover, and use Miller-Rabin past 10¹².",
        ),
    ),
    # ------------------------------------------------------------------ gcd
    topic(
        "cp-math-gcd", "GCD, LCM and the extended Euclid algorithm", "core", 3, 5, 24,
        covers=[
            "gcd by Euclid in O(log min(a, b)); lcm without overflow as a / gcd(a, b) * b",
            "Extended Euclid: find x, y with ax + by = gcd(a, b)",
            "Linear Diophantine equations: when ax + by = c has solutions, and all of them",
            "gcd of a range: prefix and suffix gcds, sparse tables",
            "std::gcd and std::lcm in <numeric> (C++17)",
            "gcd tricks in array problems: differences, distinct gcds of subarrays",
        ],
        brief=md("""
            - **Euclid:** `gcd(a, b) = gcd(b, a % b)`, and `gcd(a, 0) = a`: O(log min(a, b)) steps.
            - **lcm:** write `a / gcd(a, b) * b`. Dividing first keeps the middle value small; `a * b / gcd` can overflow.
            - `std::gcd` and `std::lcm` (C++17, `<numeric>`) ignore signs; `gcd(0, 0)` is 0.
            - **Extended Euclid** also returns x, y with `ax + by = g`. On the way back up: `x = y1`, `y = x1 − (a / b) · y1`.
            - `ax + by = c` has integer solutions **only if** `g | c`. Then all solutions are `x0 + k·b/g`, `y0 − k·a/g`.
            - gcd is associative and `gcd(x, x) = x`, so prefix gcds, suffix gcds and sparse tables all work.
            - "All values equal mod d" means d divides every difference.
            - **Trap:** the lcm of many numbers explodes past 10¹⁸ quickly; cap it or work with prime exponents.
        """),
        deep=md("""
            ### Euclid and why it's fast
            `a % b` is less than b, and after two steps the larger number at least halves, so Euclid runs in O(log min(a, b)). The worst case is two consecutive Fibonacci numbers (Lamé's theorem), where every quotient is 1. In practice you can treat a gcd as almost free.

            ```cpp
            long long g = std::gcd(240LL, 46LL);       // 2
            long long l = 240 / g * 46;                // 5520, divide first
            ```

            `std::gcd` works on absolute values, so `gcd(-4, 6)` is 2. A hand-written `a % b` recursion can return a negative result for negative inputs, because C++ `%` keeps the sign of the left operand. `std::lcm` is undefined if the result doesn't fit the type, so check sizes yourself.

            ### Extended Euclid
            Besides g, it finds integers x, y with `ax + by = g` (Bézout's identity). The recursion solves `b·x1 + (a mod b)·y1 = g` first; since `a mod b = a − (a/b)·b`, you get `x = y1` and `y = x1 − (a/b)·y1`.

            ```cpp
            long long ext(long long a, long long b, long long& x, long long& y) {
                if (b == 0) { x = 1; y = 0; return a; }
                long long x1, y1;
                long long g = ext(b, a % b, x1, y1);
                x = y1;
                y = x1 - (a / b) * y1;
                return g;
            }
            // ext(240, 46, x, y) returns 2 with x = -9, y = 47: 240·(-9) + 46·47 = 2
            ```

            The x and y it returns are small: |x| ≤ b and |y| ≤ a. It's the standard way to get a modular inverse when the modulus is not prime.

            ### Linear Diophantine equations
            `ax + by = c` has integer solutions exactly when `g = gcd(a, b)` divides c. Scale the Bézout pair: `x0 = x · c/g`, `y0 = y · c/g`. Every other solution is

            `x = x0 + k · (b/g)`, `y = y0 − k · (a/g)` for any integer k.

            Contest versions ask for the smallest non-negative x (take x0 modulo b/g and fix the sign), or count solutions with x, y ≥ 0 in a range (find the range of k that keeps both in bounds). Example: buying exactly ₹100 of snacks with packs of ₹7 and ₹11 means `7x + 11y = 100`; Bézout gives x = −3, y = 2 for 1, so x0 = −300, y0 = 200, and shifting k gives x = 8, y = 4.

            ### Range gcd
            gcd is associative, so prefix gcds `pre[i] = gcd(pre[i−1], a[i])` and suffix gcds answer "gcd of everything except a[i]" as `gcd(pre[i−1], suf[i+1])` in O(1). Because `gcd(x, x) = x`, two overlapping halves are fine, so a **sparse table** answers any range gcd in O(1) after O(n log n) setup (really O(n log n · log A) with the gcd cost). A segment tree works too, with updates.

            ### Tricks that show up again and again
            - **All values equal modulo d** ⇔ d divides every `a[i] − a[0]`. So the largest such d is the gcd of the differences (use absolute values).
            - **Shifting:** `gcd(a[0] + x, a[1] + x, ...) = gcd(a[0] + x, gcd of differences)`, which lets you answer many x quickly.
            - **Distinct gcds of subarrays:** fix the right end i. As the left end moves left, the gcd only stays the same or drops to a divisor, so it changes at most log₂(A) times. Keeping a small list of (gcd, count) for subarrays ending at i gives an O(n log A) way to count subarrays with gcd exactly k.
            - **gcd(a, b) = 1 for consecutive integers**, and `gcd(F(m), F(n)) = F(gcd(m, n))` for Fibonacci numbers: handy in puzzles.

            Use it when: a problem mentions divisibility, "equal modulo", making amounts from two coin sizes, or the gcd/lcm of subarrays.
        """),
        interview=[
            card("How do you compute lcm(a, b) without overflow?",
                 "`a / gcd(a, b) * b`. a / g is exact, so the intermediate value never exceeds the lcm itself; `a * b / g` can overflow even when the lcm fits.",
                 twists=["You take the lcm of 50 numbers up to 10⁹ in long long. What can still go wrong, and how do you guard it?"]),
            card("What does the extended Euclidean algorithm return, and what is it used for?",
                 "gcd(a, b) plus integers x, y with ax + by = gcd(a, b). It gives modular inverses for any coprime modulus and solves linear Diophantine equations and CRT merges.",
                 twists=["Derive the update `y = x1 − (a / b) · y1` from the recursive call."]),
            card("When does 6x + 9y = c have integer solutions, and how do you get all of them?",
                 "Only when 3 = gcd(6, 9) divides c. From one solution (x0, y0), every other is x0 + 3k, y0 − 2k (adding b/g to x and subtracting a/g from y).",
                 twists=["Does 4x + 6y = 7 have a solution in integers? In non-negative integers?"], trap=True),
            card("How do you find the largest gcd you can get by deleting exactly one element of an array?",
                 "Build prefix and suffix gcd arrays; deleting a[i] leaves gcd(pre[i−1], suf[i+1]). Take the maximum over i in O(n log A).",
                 twists=["Why does a sparse table work for range gcd but not range sum?"]),
            card("Why is the number of distinct gcd values over subarrays ending at a fixed index small?",
                 "Moving the left end further left either keeps the gcd or replaces it with a proper divisor, which is at most half. So it changes at most log₂(max value) times.",
                 twists=["Use this to count subarrays whose gcd is exactly 1 in O(n log A)."]),
        ],
        checks=[
            predict("""
                cout << gcd(0, 5) << " " << gcd(0, 0) << " " << gcd(-4, 6) << " " << lcm(4, 6) << "\\n";
                """, ["5 0 2 12", "0 0 2 12", "5 0 -2 12", "5 1 2 24"], 0,
                    "gcd(0, n) = |n|, gcd(0, 0) is defined as 0, std::gcd ignores signs, and lcm(4, 6) = 12."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                long long ext(long long a, long long b, long long& x, long long& y) {
                    if (b == 0) { x = 1; y = 0; return a; }
                    long long x1, y1;
                    long long g = ext(b, a % b, x1, y1);
                    x = y1;
                    y = x1 - (a / b) * y1;
                    return g;
                }
                int main() {
                    long long x, y;
                    long long g = ext(240, 46, x, y);
                    cout << g << " " << x << " " << y << "\\n";
                }
                """, ["2 -9 47", "2 9 -47", "2 47 -9", "46 1 -5"], 0,
                    "240·(−9) + 46·47 = −2160 + 2162 = 2. The recursion passes through (46, 10), (10, 6), (6, 4), (4, 2), (2, 0)."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                long long ext(long long a, long long b, long long& x, long long& y) {
                    if (b == 0) { x = 1; y = 0; return a; }
                    long long x1, y1;
                    long long g = ext(b, a % b, x1, y1);
                    x = y1;
                    y = x1 - (a / b) * y1;
                    return g;
                }
                int main() {
                    long long a = 7, b = 11, c = 100, x, y;
                    long long g = ext(a, b, x, y);           // 7·(-3) + 11·2 = 1
                    x *= c / g; y *= c / g;                   // one solution
                    long long step = b / g;
                    long long nx = ((x % step) + step) % step; // smallest x >= 0
                    long long k = (nx - x) / step;
                    cout << nx << " " << y - k * (a / g) << "\\n";
                }
                """, ["8 4", "-300 200", "3 7", "4 8"], 0,
                    "x moves in steps of b/g = 11 and y in steps of a/g = 7. Shifting x from −300 to 8 takes k = 28, so y = 200 − 196 = 4, and 7·8 + 11·4 = 100."),
            predict("""
                vector<int> a{12, 18, 24, 7};
                int n = a.size();
                vector<int> pre(n), suf(n);
                for (int i = 0; i < n; i++) pre[i] = gcd(i ? pre[i - 1] : 0, a[i]);
                for (int i = n - 1; i >= 0; i--) suf[i] = gcd(i + 1 < n ? suf[i + 1] : 0, a[i]);
                int best = 0;
                for (int i = 0; i < n; i++)
                    best = max(best, gcd(i ? pre[i - 1] : 0, i + 1 < n ? suf[i + 1] : 0));
                cout << best << "\\n";
                """, ["6", "1", "12", "7"], 0,
                    "Deleting 7 leaves gcd(12, 18, 24) = 6. Starting with 0 works because gcd(0, x) = x."),
            predict("""
                vector<int> a{6, 4, 8, 3};
                set<int> all;
                vector<int> cur;                 // distinct gcds of subarrays ending here
                for (int x : a) {
                    vector<int> nxt{x};
                    for (int g : cur) {
                        int h = gcd(g, x);
                        if (h != nxt.back()) nxt.push_back(h);
                    }
                    cur = nxt;
                    all.insert(cur.begin(), cur.end());
                }
                cout << all.size() << "\\n";
                """, ["6", "10", "4", "5"], 0,
                    "The subarray gcds are 6, 4, 8, 3, 2 and 1. Each list `cur` stays O(log A) long, which is the whole trick."),
            review("An AI computes the lcm of an array (values ≤ 10⁶, n ≤ 10) in long long. What's the bug?", """
                long long l = 1;
                for (long long x : a)
                    l = l * x / gcd(l, x);
                cout << l << "\\n";
                """, ["Line 3: `l * x` can overflow before the division; write `l / gcd(l, x) * x`", "Line 1: l must start at 0",
                      "Line 3: gcd needs ints", "Nothing is wrong"], 0,
                   "Ten values up to 10⁶ can have an lcm near 10¹⁸ where `l * x` passes 9.2·10¹⁸ first. Divide first; if the lcm itself can exceed 10¹⁸, cap it."),
            review("An AI finds the largest d such that all values are equal modulo d. It sometimes prints a negative number. Why?", """
                long long g(long long a, long long b) { return b == 0 ? a : g(b, a % b); }
                // ...
                long long d = 0;
                for (int i = 1; i < n; i++) d = g(d, a[i] - a[0]);
                cout << d << "\\n";
                """, ["Line 4: differences can be negative and C++ `%` keeps the sign, so the result can be negative; use `abs` or std::gcd",
                      "Line 1: Euclid needs a ≥ b", "Line 3: d must start at 1", "Nothing is wrong"], 0,
                   "With a = {4, 0}, g(0, −4) returns −4. std::gcd works on absolute values; with a hand-written gcd, pass `abs(a[i] - a[0])`."),
            concept("Which equation has NO integer solution?", ["6x + 9y = 20", "6x + 9y = 21", "4x + 7y = 1", "10x + 15y = 5"], 0,
                    "gcd(6, 9) = 3 doesn't divide 20. In the others the gcd divides the right side."),
            concept("Which pair makes Euclid's algorithm take the most steps for its size?",
                    ["Two consecutive Fibonacci numbers", "Two equal numbers", "A number and 1", "Two powers of two"], 0,
                    "Every quotient is 1, so the numbers shrink as slowly as possible (Lamé's theorem). Even then the steps are O(log n)."),
            scenario("Given n ≤ 2·10⁵ values up to 10¹⁸, find the largest m ≥ 2 such that every value leaves the same remainder mod m (or say none exists). What's the idea?",
                     ["Take the gcd of |a[i] − a[0]| over all i; if it is 0 every m works, if it is 1 none does", "Try every m from 2 to 10¹⁸",
                      "Sort and take the smallest gap", "Take the gcd of the values themselves"], 0,
                     "a ≡ b (mod m) ⇔ m | (a − b). So m must divide every difference, and the gcd of the differences is the largest such m."),
            fill("Fill in the back-substitution step of extended Euclid (prints `2 -9 47`).", """
                #include <bits/stdc++.h>
                using namespace std;
                long long ext(long long a, long long b, long long& x, long long& y) {
                    if (b == 0) { x = 1; y = 0; return a; }
                    long long x1, y1;
                    long long g = ext(b, a % b, x1, y1);
                    x = y1;
                    y = ____;
                    return g;
                }
                int main() {
                    long long x, y;
                    long long g = ext(240, 46, x, y);
                    cout << g << " " << x << " " << y << "\\n";
                }
                """, ["x1 - (a / b) * y1", "x1 + (a / b) * y1", "y1 - (a / b) * x1", "x1 - (b / a) * y1"], 0,
                 "From b·x1 + (a − (a/b)·b)·y1 = g, collect the a and b terms: x = y1, y = x1 − (a/b)·y1.", expect="2 -9 47"),
            order("Put the lines in order: iterative Euclid on (48, 18) (prints 6).", [
                "long long a = 48, b = 18;",
                "while (b != 0) {",
                "    long long r = a % b;",
                "    a = b;",
                "    b = r;",
                "}",
                "cout << a << \"\\n\";",
            ], "Save the remainder before overwriting a, then shift: (48, 18) → (18, 12) → (12, 6) → (6, 0).", expect="6"),
        ],
        hook=hook(
            "Two ropes of 240 cm and 46 cm: keep cutting the longer rope by as many lengths of the shorter as fit. The piece left when nothing remains to cut is the longest ruler that measures both exactly.",
            "gcd(a, b) = gcd(b, a % b); divide before you multiply for lcm.",
        ),
    ),
    # ------------------------------------------------------------------ modular
    topic(
        "cp-math-modular", "Modular arithmetic and inverses", "core", 3, 5, 26,
        covers=[
            "Arithmetic mod 10⁹+7 and 998244353: why these primes, what fits in long long",
            "Fast exponentiation (binary power) in O(log e)",
            "Inverse by Fermat's little theorem: a^(p−2) mod p",
            "Inverse by extended Euclid for any modulus coprime to a",
            "Negative numbers and mod in C++",
            "A modint struct, and all inverses 1..n in O(n)",
        ],
        brief=md("""
            - "Print the answer modulo 10⁹+7" means the true answer is huge. Reduce after every `+`, `−` and `*`; the result is the same.
            - Both 10⁹+7 and 998244353 are prime and below 2³⁰, so the product of two reduced values (< 1.1·10¹⁸) fits in `long long`.
            - **Fast power:** square the base, multiply it in when the exponent's bit is 1; O(log e).
            - **Division** is multiplication by an **inverse**: `a / b ≡ a · b⁻¹`. For prime p, `b⁻¹ = b^(p−2) mod p` (Fermat), if p ∤ b.
            - For a non-prime m, extended Euclid gives the inverse when `gcd(b, m) = 1`; otherwise none exists.
            - C++ `-7 % 3` is `-1`. Fix it with `((x % m) + m) % m`.
            - A **modint** struct with overloaded operators removes most of these bugs.
            - **Trap:** `(a - b) % MOD` can be negative; add MOD before printing.
        """),
        deep=md("""
            ### Why everything can be reduced
            Remainders respect addition, subtraction and multiplication: `(a + b) mod m = ((a mod m) + (b mod m)) mod m`, and the same for `−` and `·`. So you can keep every intermediate value below m and still get the right final remainder. Division is the exception: `(a / b) mod m` is not `(a mod m) / (b mod m)`.

            Values below 10⁹+7 are below 2³⁰. The sum of two of them (under 2.0·10⁹ + 13) still fits in `int`, but their product needs 60 bits. Keep values in `long long` and reduce after each multiplication. For a modulus near 10¹⁸, multiply in `__int128`.

            **998244353** is `119 · 2²³ + 1`, so it has 2²³-th roots of unity: the number-theoretic transform (NTT, FFT without floating point) works with it. That's why problems on polynomials and convolutions use it. 10⁹+7 is just a convenient large prime.

            ### Fast power
            ```cpp
            long long power(long long a, long long e, long long m) {
                long long r = 1;
                a %= m;
                while (e > 0) {
                    if (e & 1) r = r * a % m;   // this bit of e is set
                    a = a * a % m;              // a becomes a^2, a^4, a^8, ...
                    e >>= 1;
                }
                return r;
            }
            // power(2, 10, 1e9+7) = 1024, power(3, 10^18, m) takes 60 steps
            ```

            ### Inverses
            **Fermat:** for prime p and p ∤ a, `a^(p−1) ≡ 1`, so `a · a^(p−2) ≡ 1` and the inverse is `power(a, p − 2, p)`. For example, the inverse of 2 mod 10⁹+7 is 500000004, because 2 · 500000004 = 10⁹+8 ≡ 1.

            **Extended Euclid:** when m is not prime (say 10⁹ or 2⁶⁴), solve `a·x + m·y = 1`; then x mod m is the inverse. It exists exactly when `gcd(a, m) = 1`. For m = 10, 3 has inverse 7 (21 ≡ 1), but 4 has none.

            **All inverses 1..n in O(n):** `inv[1] = 1` and `inv[i] = (p − p / i) · inv[p % i] % p`. It follows from writing `p = (p / i) · i + p % i` and reducing mod p. Useful when you need thousands of inverses and don't want a log factor each.

            ### Negative numbers
            C++ division truncates toward zero, so `%` takes the sign of the left operand: `-7 % 3` is `-1` and `7 % -3` is `1`. After a subtraction, write `(a - b + MOD) % MOD` when both are already reduced, or `((x % MOD) + MOD) % MOD` for an arbitrary x. A negative value printed as the answer is a guaranteed WA.

            ### A modint struct
            ```cpp
            const long long MOD = 1000000007;
            struct mint {
                long long v;
                mint(long long x = 0) : v(x % MOD) { if (v < 0) v += MOD; }
                mint operator+(mint o) const { return mint(v + o.v); }
                mint operator-(mint o) const { return mint(v - o.v); }
                mint operator*(mint o) const { return mint(v * o.v); }
                mint pow(long long e) const {
                    mint r = 1, b = *this;
                    for (; e > 0; e >>= 1, b = b * b) if (e & 1) r = r * b;
                    return r;
                }
                mint inv() const { return pow(MOD - 2); }
                mint operator/(mint o) const { return *this * o.inv(); }
            };
            ```

            Now `(mint(10) / 4).v` gives 500000006, the residue of 5/2. Every operation reduces and fixes the sign for you. Contest libraries (AtCoder Library's `modint998244353`, for one) do exactly this with faster tricks.

            ### What a "p/q modulo 10⁹+7" answer means
            When the answer is a fraction such as a probability, problems ask for `p · q⁻¹ mod M`. You never compute the real fraction: carry every step as a residue and divide by multiplying with inverses.

            Use it when: an answer must be printed modulo a prime, counts explode (paths, subsets, arrangements), or a probability must be printed as a residue.
        """),
        interview=[
            card("Why can you reduce modulo m after every addition and multiplication?",
                 "Because remainders are compatible with + and ×: (a·b) mod m depends only on a mod m and b mod m. Division is not compatible, so it becomes multiplication by an inverse.",
                 twists=["Why is `(a / b) % MOD` wrong when a has already been reduced?"]),
            card("How do you compute the inverse of a modulo a prime p?",
                 "By Fermat's little theorem, a^(p−1) ≡ 1, so a^(p−2) is the inverse; compute it with fast power in O(log p). It exists only if p does not divide a.",
                 twists=["What does your code return for the 'inverse' of 0, and why is that dangerous?"], trap=True),
            card("The modulus is 10⁹, not a prime. How do you divide?",
                 "Use extended Euclid: the inverse of a exists only when gcd(a, 10⁹) = 1, and is the x in ax + 10⁹·y = 1. If a shares a factor 2 or 5 with it, there is no inverse, so restructure the formula (for example, cancel factors before reducing).",
                 twists=["Why does Fermat's a^(m−2) give a wrong answer here?"]),
            card("Why do problems use 998244353 instead of 10⁹+7?",
                 "998244353 = 119·2²³ + 1, so it has roots of unity of order 2²³, which the number-theoretic transform needs for fast polynomial multiplication. Both are primes below 2³⁰.",
                 twists=["Would 10⁹+7 work for NTT of length 2²⁰?"]),
            card("What goes wrong in `int r = r * a % MOD` with r, a < MOD?",
                 "The product reaches about 10¹⁸, which overflows int (and is undefined behaviour) before the % runs. Use long long or 1LL * r * a.",
                 twists=["Is `long long` enough if the modulus is 10¹⁸ + 9?"]),
        ],
        checks=[
            predict("""
                cout << -7 % 3 << " " << ((-7 % 3) + 3) % 3 << " " << 7 % -3 << "\\n";
                """, ["-1 2 1", "2 2 1", "-1 2 -1", "2 2 -2"], 0,
                    "C++ `%` keeps the sign of the left operand. Adding the modulus and reducing again gives the mathematical residue 2."),
            predict("""
                const long long MOD = 1000000007;
                auto power = [&](long long a, long long e) {
                    long long r = 1;
                    a %= MOD;
                    while (e > 0) { if (e & 1) r = r * a % MOD; a = a * a % MOD; e >>= 1; }
                    return r;
                };
                cout << power(2, 10) << " " << power(3, MOD - 1) << " " << power(2, MOD - 2) << "\\n";
                """, ["1024 1 500000004", "1024 3 500000004", "1024 1 500000003", "1024 0 2"], 0,
                    "3^(p−1) ≡ 1 by Fermat, and 2^(p−2) is the inverse of 2: 2 · 500000004 = 10⁹+8 ≡ 1."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                const long long MOD = 1000000007;
                struct mint {
                    long long v;
                    mint(long long x = 0) : v(x % MOD) { if (v < 0) v += MOD; }
                    mint operator+(mint o) const { return mint(v + o.v); }
                    mint operator-(mint o) const { return mint(v - o.v); }
                    mint operator*(mint o) const { return mint(v * o.v); }
                    mint pow(long long e) const {
                        mint r = 1, b = *this;
                        for (; e > 0; e >>= 1, b = b * b) if (e & 1) r = r * b;
                        return r;
                    }
                    mint operator/(mint o) const { return *this * o.pow(MOD - 2); }
                };
                int main() {
                    mint a = 3, b = 5;
                    cout << (a - b).v << " " << (mint(1) / 3 * 3).v << " " << (mint(10) / 4).v << "\\n";
                }
                """, ["1000000005 1 500000006", "-2 1 2", "1000000005 0 2", "1000000005 1 2"], 0,
                    "3 − 5 wraps to MOD − 2. (1/3)·3 is exactly 1. 10/4 = 5/2, and 5 · inverse(2) reduces to 500000006."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                long long ext(long long a, long long b, long long& x, long long& y) {
                    if (b == 0) { x = 1; y = 0; return a; }
                    long long x1, y1, g = ext(b, a % b, x1, y1);
                    x = y1; y = x1 - (a / b) * y1;
                    return g;
                }
                long long inv(long long a, long long m) {
                    long long x, y;
                    if (ext(a, m, x, y) != 1) return -1;
                    return (x % m + m) % m;
                }
                int main() {
                    cout << inv(3, 10) << " " << inv(4, 10) << " " << inv(7, 1000000000) << "\\n";
                }
                """, ["7 -1 142857143", "7 3 142857143", "-3 -1 142857143", "7 -1 571428571"], 0,
                    "3·7 = 21 ≡ 1 (mod 10); gcd(4, 10) = 2 so 4 has no inverse; 7 · 142857143 = 1000000001 ≡ 1 (mod 10⁹)."),
            review("An AI wrote fast power for MOD = 10⁹+7. It gives wrong answers for large inputs. Why?", """
                int power(int a, int e) {
                    int r = 1;
                    while (e > 0) {
                        if (e & 1) r = r * a % MOD;
                        a = a * a % MOD;
                        e >>= 1;
                    }
                    return r;
                }
                """, ["Lines 4-5: `r * a` and `a * a` overflow int before the %; use long long", "Line 3: should be `e >= 0`",
                      "Line 6: should be `e /= 2` instead", "Nothing is wrong"], 0,
                   "Two values near 10⁹ multiply to about 10¹⁸. In int that's signed overflow, which is undefined behaviour."),
            review("An AI answers range-sum queries modulo MOD with prefix sums. Some answers print negative. Why?", """
                // pre[i] = (pre[i - 1] + a[i]) % MOD
                long long query(int l, int r) {
                    return (pre[r] - pre[l - 1]) % MOD;
                }
                """, ["Line 3: pre[r] can be smaller than pre[l − 1] after reduction; add MOD before the final %",
                      "Line 1: prefix sums don't work modulo a prime", "Line 3: l − 1 is out of range for l = 1", "Nothing is wrong"], 0,
                   "Both prefixes are reduced, so their difference can be negative. Write `(pre[r] - pre[l - 1] + MOD) % MOD`."),
            review("An AI must print the average of n values as p·q⁻¹ mod 998244353. What's wrong?", """
                long long sum = 0;
                for (long long x : a) sum = (sum + x) % MOD;
                cout << sum / n % MOD << "\\n";
                """, ["Line 3: integer division of a reduced sum is meaningless; multiply by the inverse of n instead",
                      "Line 2: the sum must not be reduced", "Line 3: should print sum % n", "Nothing is wrong"], 0,
                   "After reduction, `sum` is only a residue, so `/ n` doesn't divide the real sum. Use `sum * power(n, MOD - 2) % MOD`."),
            concept("When does `power(a, p - 2, p)` give the inverse of a?",
                    ["When p is prime and p does not divide a", "For every modulus p", "Only when a < p / 2", "Only when p is a power of two"], 0,
                    "Fermat's little theorem needs a prime modulus and a ≢ 0. For a composite modulus, use extended Euclid."),
            concept("Why does `long long` suffice for `a * b % MOD` with MOD = 10⁹+7 and a, b already reduced?",
                    ["a·b < (10⁹+7)² ≈ 1.0·10¹⁸, below the long long limit of about 9.2·10¹⁸",
                     "long long is 128 bits", "The compiler reduces it automatically", "It doesn't; you always need __int128"], 0,
                    "The product of two residues fits with room to spare. With a modulus near 10¹⁸ it would not, and you'd use __int128."),
            scenario("A problem asks for an answer modulo 10⁹ (not prime), and your formula divides by n. What do you do?",
                     ["Check gcd(n, 10⁹); if it is 1 use the extended-Euclid inverse, otherwise cancel the factor before reducing",
                      "Use n^(10⁹ − 2) as the inverse", "Use floating point and round", "Reduce modulo 10⁹+7 instead"], 0,
                     "Fermat only works for prime moduli. Inverses mod 10⁹ exist only for numbers coprime to 2 and 5."),
            fill("Fill in the exponent so `inv` is the inverse of 3 (prints 1).", """
                const long long MOD = 1000000007;
                auto power = [&](long long a, long long e) {
                    long long r = 1;
                    while (e > 0) { if (e & 1) r = r * a % MOD; a = a * a % MOD; e >>= 1; }
                    return r;
                };
                long long inv = power(3, ____);
                cout << 3 * inv % MOD << "\\n";
                """, ["MOD - 2", "MOD - 1", "MOD", "MOD / 2"], 0,
                 "a^(p−2) is the inverse; a^(p−1) is 1 and a^p is a itself.", expect="1"),
            order("Put the lines of fast power in order (prints 1024).", [
                "long long a = 2, e = 10, m = 1000000007, r = 1;",
                "while (e > 0) {",
                "    if (e & 1) r = r * a % m;",
                "    a = a * a % m;",
                "    e >>= 1;",
                "}",
                "cout << r << \"\\n\";",
            ], "Use the current bit, then square the base, then drop the bit.", expect="1024"),
        ],
        hook=hook(
            "Modular arithmetic is a 24-hour railway clock: 22:00 plus 5 hours is 03:00, and nobody cares how many days passed. The timetable only needs the time on the clock, never the total hours since the first train ran.",
            "Reduce after every step, fix negatives, and divide by multiplying with an inverse.",
        ),
    ),
    # ------------------------------------------------------------------ combinatorics
    topic(
        "cp-math-combinatorics", "nCr, factorials and counting", "interview", 3, 5, 28,
        covers=[
            "Precomputing factorials and inverse factorials in O(N)",
            "nCr mod p in O(1) per query, returning 0 outside 0 ≤ r ≤ n",
            "Stars and bars: identical items into distinct boxes",
            "Inclusion-exclusion: unions, 'none of the bad properties', derangements, surjections",
            "Catalan numbers and where they appear",
            "Lucas theorem for small primes; Pascal's triangle for any modulus",
        ],
        brief=md("""
            - Precompute `fact[i]` up to N, one Fermat inverse `inv[N] = fact[N]^(p−2)`, then go down: `inv[i−1] = inv[i] · i`.
            - `C(n, r) = fact[n] · inv[r] · inv[n−r]`: O(1) per query. Return 0 when `r < 0` or `r > n`.
            - **Stars and bars:** n identical items into k boxes: `C(n+k−1, k−1)`; with at least one per box: `C(n−1, k−1)`.
            - **Inclusion-exclusion:** count with no bad property = Σ over subsets S of bad properties of `(−1)^|S| · count(all of S hold)`.
            - **Catalan** `Cₙ = C(2n, n) / (n+1)`: 1, 1, 2, 5, 14, 42; counts balanced brackets, binary trees, non-crossing grid paths.
            - **Lucas:** for a small prime p, `C(n, r) mod p` is the product of C over base-p digits.
            - For a non-prime modulus and n ≤ 5000, build **Pascal's triangle** with additions only.
            - **Trap:** size the tables for the largest argument you'll pass, like `n + k − 1`, not just n.
        """),
        deep=md("""
            ### Factorials and inverse factorials
            ```cpp
            const long long MOD = 1000000007;
            const int N = 2000000;
            long long f[N + 1], fi[N + 1];
            void init() {
                f[0] = 1;
                for (int i = 1; i <= N; i++) f[i] = f[i - 1] * i % MOD;
                fi[N] = power(f[N], MOD - 2);                   // one O(log p) inverse
                for (int i = N; i > 0; i--) fi[i - 1] = fi[i] * i % MOD;
            }
            long long C(int n, int r) {
                if (r < 0 || r > n) return 0;
                return f[n] * fi[r] % MOD * fi[n - r] % MOD;
            }
            ```

            The downward loop works because `1/(i−1)! = i · 1/i!`. The whole setup is O(N + log p), and each `C` is three multiplications. It needs N < p (otherwise `fact[N]` is 0 mod p) and a prime modulus.

            ### Stars and bars
            Put n identical laddoos in a row as stars and add k − 1 bars to cut them into k groups. Every arrangement of n stars and k − 1 bars is one distribution, so there are `C(n + k − 1, k − 1)`. If every box needs at least one, give each one first and distribute the remaining n − k: `C(n − 1, k − 1)`. The same count gives the number of non-negative integer solutions of `x₁ + ... + x_k = n`, and the number of non-decreasing sequences of length n with values in 1..k.

            Upper limits (`xᵢ ≤ m`) are handled with inclusion-exclusion: subtract the cases where some chosen set of variables exceeds m.

            ### Inclusion-exclusion
            To count objects that have none of the bad properties B₁ … B_m:

            `good = Σ over S ⊆ {1..m} of (−1)^|S| · N(S)`, where N(S) counts objects where every property in S holds.

            Three classic uses:
            - **Divisible by any of a few primes:** numbers ≤ 100 divisible by 2, 3 or 5: `50 + 33 + 20 − 16 − 10 − 6 + 3 = 74`. With m primes, iterate over 2^m masks.
            - **Derangements** (nobody gets their own exam paper back): `D(n) = Σ (−1)^k · C(n, k) · (n − k)!`, giving 1, 0, 1, 2, 9, 44. Also `D(n) = (n − 1)(D(n − 1) + D(n − 2))`.
            - **Surjections** (every one of k boxes gets something): `Σ (−1)^j · C(k, j) · (k − j)^n`. For n = 4 items onto 3 boxes: 81 − 48 + 3 = 36.

            When the properties come with "how many hold" rather than "which", the sum often collapses to O(m) terms with binomial weights, as in the derangement formula.

            ### Catalan numbers
            `Cₙ = C(2n, n) / (n + 1) = C(2n, n) − C(2n, n + 1)`, with recurrence `C₀ = 1`, `C_{n+1} = Σ Cᵢ · C_{n−i}`. They count balanced bracket strings with n pairs, binary trees with n nodes, ways to triangulate an (n+2)-gon, and grid paths from (0, 0) to (n, n) that never go above the diagonal. The second formula comes from the **reflection principle**: a bad path, reflected after its first step above the diagonal, becomes a path to (n − 1, n + 1), and there are `C(2n, n + 1)` of those.

            ### Lucas theorem
            When p is a small prime (say 10⁶ + 3) and n is huge (10¹⁸), factorials up to n can't be stored, and n! ≡ 0 anyway. Lucas says: write n and r in base p, then `C(n, r) ≡ Π C(nᵢ, rᵢ) (mod p)`. Each digit is below p, so the small table works. If any rᵢ > nᵢ, the answer is 0; for example `C(10, 3) mod 3 = 0` because 10 = 101₃ and 3 = 010₃.

            ### Any modulus, small n
            Pascal's rule `C(n, r) = C(n−1, r−1) + C(n−1, r)` uses only additions, so it works modulo anything (even 10⁹ or 2⁶⁴ via unsigned overflow). A 5000 × 5000 table of `int` is 100 MB; keep one row at a time when you can.

            Use it when: the answer counts arrangements, selections, paths or distributions modulo a prime; reach for inclusion-exclusion when the condition says "none of", "at least one of" or "all different".
        """),
        interview=[
            card("How do you answer 10⁵ queries of C(n, r) mod 10⁹+7 with n ≤ 10⁶?",
                 "Precompute factorials up to 10⁶, compute the inverse of the last one with Fermat, fill inverse factorials downward with `inv[i−1] = inv[i]·i`, then each query is fact[n]·inv[r]·inv[n−r]. O(N + log p) setup, O(1) per query.",
                 twists=["Why compute inverse factorials downward instead of calling power() for each i?"]),
            card("How many ways can you split n identical items among k people?",
                 "Stars and bars: C(n + k − 1, k − 1). If everyone needs at least one, C(n − 1, k − 1).",
                 twists=["How do you count it when each person can get at most m items?"]),
            card("How many permutations of n leave no element in its own place?",
                 "Derangements, by inclusion-exclusion: D(n) = Σ (−1)^k C(n, k)(n − k)!, or D(n) = (n − 1)(D(n − 1) + D(n − 2)). D(4) = 9, and D(n)/n! tends to 1/e.",
                 twists=["What is the expected number of fixed points of a random permutation?"]),
            card("Where do Catalan numbers appear and what is the formula?",
                 "Cₙ = C(2n, n)/(n + 1): balanced bracket sequences, binary tree shapes, triangulations and grid paths that never cross the diagonal. The reflection principle gives C(2n, n) − C(2n, n + 1).",
                 twists=["How many distinct BST shapes hold keys 1..4?"]),
            card("The modulus is 10⁶ + 3 and n can be 10¹⁸. Does factorial precomputation still work?",
                 "No: you can't store n!, and every factorial from p on is 0 mod p, so inverses don't exist. Use Lucas: multiply C of the base-p digits of n and r, each from a table of size p.",
                 twists=["Why is C(2p, p) mod p equal to 2 even though (2p)! ≡ 0?"], trap=True),
        ],
        checks=[
            predict("""
                const long long MOD = 1000000007;
                const int N = 200;
                vector<long long> f(N + 1), fi(N + 1);
                auto power = [&](long long a, long long e) {
                    long long r = 1;
                    while (e > 0) { if (e & 1) r = r * a % MOD; a = a * a % MOD; e >>= 1; }
                    return r;
                };
                f[0] = 1;
                for (int i = 1; i <= N; i++) f[i] = f[i - 1] * i % MOD;
                fi[N] = power(f[N], MOD - 2);
                for (int i = N; i > 0; i--) fi[i - 1] = fi[i] * i % MOD;
                auto C = [&](int n, int r) -> long long {
                    if (r < 0 || r > n) return 0;
                    return f[n] * fi[r] % MOD * fi[n - r] % MOD;
                };
                cout << C(10, 3) << " " << C(3, 5) << " " << C(52, 5) << "\\n";
                """, ["120 0 2598960", "720 0 2598960", "120 1 2598960", "120 0 311875200"], 0,
                    "C(10, 3) = 120, C(3, 5) is defined as 0, and C(52, 5) = 2598960 poker hands (still below the modulus)."),
            predict("""
                auto C = [](long long n, long long r) {
                    long long res = 1;
                    for (long long i = 1; i <= r; i++) res = res * (n - r + i) / i;
                    return res;
                };
                int n = 10, k = 3;
                cout << C(n + k - 1, k - 1) << " " << C(n - 1, k - 1) << "\\n";
                """, ["66 36", "66 45", "120 36", "36 66"], 0,
                    "10 laddoos for 3 kids: C(12, 2) = 66 ways; if each kid gets at least one, C(9, 2) = 36. The running product stays exact because each prefix is itself a binomial."),
            predict("""
                vector<int> p{2, 3, 5};
                int n = 100, m = p.size();
                long long cnt = 0;
                for (int mask = 1; mask < (1 << m); mask++) {
                    long long prod = 1;
                    for (int i = 0; i < m; i++) if (mask >> i & 1) prod *= p[i];
                    int sign = __builtin_popcount(mask) % 2 ? 1 : -1;
                    cnt += sign * (n / prod);
                }
                cout << cnt << "\\n";
                """, ["74", "103", "26", "50"], 0,
                    "50 + 33 + 20 − 16 − 10 − 6 + 3 = 74. Odd-sized subsets add, even-sized subtract."),
            predict("""
                auto C = [](int n, int r) {
                    if (r < 0 || r > n) return 0;
                    int res = 1;
                    for (int i = 1; i <= r; i++) res = res * (n - r + i) / i;
                    return res;
                };
                auto lucas = [&](long long n, long long r, int p) {
                    long long res = 1;
                    while (n > 0 || r > 0) {
                        res = res * C(n % p, r % p) % p;
                        n /= p; r /= p;
                    }
                    return res;
                };
                cout << lucas(10, 3, 3) << " " << lucas(8, 3, 3) << "\\n";
                """, ["0 2", "120 56", "1 2", "0 0"], 0,
                    "10 = 101₃ and 3 = 010₃: the middle digit needs C(0, 1) = 0. 8 = 22₃, 3 = 10₃: C(2, 1)·C(2, 0) = 2, and 56 mod 3 is 2."),
            review("An AI wrote nCr for a problem where r can exceed n. It crashes or prints garbage on some tests. Why?", """
                long long C(int n, int r) {
                    return f[n] * fi[r] % MOD * fi[n - r] % MOD;
                }
                """, ["Line 2: no `if (r < 0 || r > n) return 0;`, so fi[n − r] reads a negative index",
                      "Line 2: the multiplication order is wrong", "Line 2: fi must be recomputed per call", "Nothing is wrong"], 0,
                   "C(n, r) is 0 outside 0 ≤ r ≤ n by definition. Without the guard, n − r < 0 indexes out of bounds: undefined behaviour."),
            review("An AI computes C(n, r) mod 10⁹+7 from precomputed factorials. Answers are wrong for n ≥ 13. Why?", """
                long long C(int n, int r) {
                    if (r < 0 || r > n) return 0;
                    return f[n] / (f[r] * f[n - r] % MOD) % MOD;
                }
                """, ["Line 3: dividing residues is meaningless; multiply by inverse factorials instead",
                      "Line 2: the guard should be r ≥ n", "Line 3: should use f[n - r + 1]", "Nothing is wrong"], 0,
                   "13! is the first factorial above 10⁹+7, so from there f[n] is a residue and integer division no longer means anything."),
            concept("How many functions from 4 students to 3 project groups leave no group empty?",
                    ["36", "81", "24", "54"], 0,
                    "Surjections by inclusion-exclusion: 3⁴ − 3·2⁴ + 3·1⁴ = 81 − 48 + 3 = 36."),
            concept("Which of these is NOT counted by the Catalan numbers?",
                    ["Subsets of an n-element set", "Balanced bracket strings with n pairs", "Binary tree shapes with n nodes",
                     "Grid paths to (n, n) that never go above the diagonal"], 0,
                    "Subsets number 2ⁿ. The other three are classic Catalan families: 1, 1, 2, 5, 14, 42, ..."),
            scenario("A problem asks for C(n, r) mod 1000003 (a prime) with n, r up to 10¹⁸. What do you use?",
                     ["Lucas theorem with factorial tables of size 1000003", "Factorials up to 10¹⁸", "Pascal's triangle",
                      "Fermat on n! directly"], 0,
                     "The prime is small, so tables up to p fit and Lucas handles any n in O(log_p n) digit steps."),
            scenario("Count monotone (right/down) paths across a 10⁵ × 10⁵ grid avoiding 2000 blocked cells, mod 10⁹+7. What's the standard approach?",
                     ["Sort blocked cells; dp[i] = paths to cell i avoiding earlier blocks, using C(dx+dy, dx) minus dp[j]·paths(j→i); O(k²)",
                      "Grid DP over all 10¹⁰ cells", "Inclusion-exclusion over all 2²⁰⁰⁰ subsets of blocks", "BFS from the start"], 0,
                     "Paths between two cells are a single binomial. Subtracting paths through the first blocked cell they hit turns inclusion-exclusion into an O(k²) DP."),
            fill("Fill in the inverse-factorial step (prints `120 1`).", """
                const long long MOD = 1000000007;
                const int N = 20;
                vector<long long> f(N + 1), fi(N + 1);
                auto power = [&](long long a, long long e) {
                    long long r = 1;
                    while (e > 0) { if (e & 1) r = r * a % MOD; a = a * a % MOD; e >>= 1; }
                    return r;
                };
                f[0] = 1;
                for (int i = 1; i <= N; i++) f[i] = f[i - 1] * i % MOD;
                fi[N] = power(f[N], MOD - 2);
                for (int i = N; i > 0; i--) fi[i - 1] = ____;
                cout << f[10] * fi[3] % MOD * fi[7] % MOD << " " << f[7] * fi[7] % MOD << "\\n";
                """, ["fi[i] * i % MOD", "fi[i] * (i - 1) % MOD", "fi[i] * f[i - 1] % MOD", "power(f[i], MOD - 2)"], 0,
                 "1/(i − 1)! = i · 1/i!. The last option computes the inverse of i!, not (i − 1)!, so every entry is off by one place.",
                 expect="120 1"),
            order("Put the Catalan DP in order (prints `1 1 2 5 14 42`).", [
                "int n = 5;",
                "vector<long long> c(n + 1);",
                "c[0] = 1;",
                "for (int k = 1; k <= n; k++)",
                "    for (int i = 0; i < k; i++) c[k] += c[i] * c[k - 1 - i];",
                "for (int k = 0; k <= n; k++) cout << c[k] << (k == n ? \"\\n\" : \" \");",
            ], "Each structure of size k splits into a first block of size i and the rest of size k − 1 − i.", expect="1 1 2 5 14 42"),
        ],
        hook=hook(
            "Sharing 10 identical laddoos among 3 cousins is just choosing where to put 2 dividers in a row of 10 laddoos: 12 slots, choose 2. Every counting trick here is a clever way of lining things up.",
            "Factorials up, one inverse, inverse factorials down; nCr is then three multiplications.",
        ),
    ),
    # ------------------------------------------------------------------ advanced number theory
    topic(
        "cp-math-advanced-nt", "Euler's totient, CRT and multiplicative functions", "mastery", 2, 6, 34,
        covers=[
            "Euler's totient φ(n): formula, single n in O(√n), and a sieve for all n",
            "Euler's theorem for exponents mod m, and the generalised form when gcd(a, m) > 1",
            "Chinese remainder theorem, including non-coprime moduli",
            "The Möbius function, Möbius inversion and counting coprime pairs",
            "Discrete logarithm by baby-step giant-step in O(√m)",
            "Primitive roots: when they exist and how to test one",
        ],
        brief=md("""
            - **φ(n)** counts 1..n coprime to n: `n · Π (1 − 1/p)` over primes p | n. φ(36) = 12, φ(p) = p − 1.
            - Sieve: start with `phi[i] = i`; for each prime i, apply `phi[j] -= phi[j] / i` to its multiples.
            - **Euler:** if gcd(a, m) = 1, exponents reduce mod φ(m). Otherwise use `a^e ≡ a^(e mod φ(m) + φ(m))` once e ≥ log₂ m.
            - **CRT:** coprime moduli give one solution mod their product. Merge pairs with extended Euclid; if g = gcd > 1, the residues must agree mod g.
            - **Möbius μ(n):** 0 if a square divides n, else (−1)^(number of primes). `Σ_{d|n} μ(d) = [n = 1]`.
            - **Baby-step giant-step** solves `aˣ ≡ b (mod m)` in O(√m).
            - **Primitive root** g mod p: `g^((p−1)/q) ≠ 1` for every prime q | p − 1.
            - **Trap:** reducing an exponent mod p instead of mod p − 1.
        """),
        deep=md("""
            ### Euler's totient
            For `n = Π p^e`, `φ(n) = Π p^(e−1)(p − 1) = n · Π (1 − 1/p)`. Compute one value by trial division, using `n -= n / p` per distinct prime:

            ```cpp
            long long phi(long long n) {
                long long r = n;
                for (long long p = 2; p * p <= n; p++)
                    if (n % p == 0) {
                        while (n % p == 0) n /= p;
                        r -= r / p;
                    }
                if (n > 1) r -= r / n;
                return r;
            }
            // phi(36) = 12, phi(97) = 96
            ```

            For all values up to N, sieve: set `phi[i] = i`, and when `phi[i] == i` (i is prime), apply `phi[j] -= phi[j] / i` to every multiple j. The linear sieve also computes φ in O(N) using `φ(i·p) = φ(i)·p` when p | i and `φ(i)·(p − 1)` otherwise. Two facts worth remembering: `Σ_{d|n} φ(d) = n`, and the number of reduced fractions a/b with 1 ≤ a < b ≤ n is `Σ_{b=2..n} φ(b)`.

            ### Euler's theorem and power towers
            If gcd(a, m) = 1, `a^φ(m) ≡ 1 (mod m)`, so `a^e ≡ a^(e mod φ(m))`. For a prime p this is Fermat: reduce exponents mod p − 1. That's how you compute `a^(b^c) mod p`: the inner power is taken mod p − 1, not mod p (and watch the case p | a, where the answer is 0 for any positive exponent).

            When gcd(a, m) > 1 the plain rule fails: `2⁸ mod 10 = 6`, but `8 mod φ(10) = 0` would give 1. The **generalised** rule holds for any a: if `e ≥ log₂ m`, then `a^e ≡ a^(e mod φ(m) + φ(m)) (mod m)`. Power-tower problems (`a₁^(a₂^(a₃...)) mod m`) recurse with m → φ(m), which reaches 1 within O(log m) levels, tracking whether each exponent is "big".

            ### Chinese remainder theorem
            If m₁, ..., m_k are pairwise coprime, the system `x ≡ aᵢ (mod mᵢ)` has exactly one solution modulo `M = m₁ · ... · m_k`. In contests, merge two congruences at a time, which also handles moduli that share factors:

            ```cpp
            // merge x ≡ a1 (mod m1) and x ≡ a2 (mod m2); returns {x, lcm} or {-1, -1}
            pair<long long, long long> crt(long long a1, long long m1, long long a2, long long m2) {
                long long p, q, g = ext(m1, m2, p, q);          // m1·p + m2·q = g
                if ((a2 - a1) % g != 0) return {-1, -1};
                long long mod = m2 / g;
                long long t = (a2 - a1) / g % mod * p % mod;    // use __int128 for big moduli
                long long l = m1 / g * m2;
                return {((a1 + m1 * t) % l + l) % l, l};
            }
            ```

            Merging `2 (mod 3)` with `3 (mod 5)` gives `8 (mod 15)`, and with `2 (mod 7)` gives `23 (mod 105)`. The products overflow quickly, so use `__int128` once the lcm passes about 10⁹. CRT is also how you compute something modulo a composite like 10⁶ = 2⁶ · 5⁶: solve mod each prime power and combine.

            ### Möbius function and inversion
            `μ(1) = 1`, `μ(n) = 0` if p² | n for some prime p, otherwise `(−1)^k` for k distinct primes. The key identity is `Σ_{d|n} μ(d) = [n = 1]`. It gives **Möbius inversion**: if `g(n) = Σ_{d|n} f(d)` for all n, then `f(n) = Σ_{d|n} μ(d) · g(n/d)`.

            In contests it mostly appears as "count pairs with gcd 1": the number of pairs (a, b) with 1 ≤ a, b ≤ n and gcd(a, b) = 1 is `Σ_d μ(d) · ⌊n/d⌋²`, because each pair with gcd divisible by d is counted ⌊n/d⌋² times and μ cancels everything but gcd 1. For n = 10 that is 63. With the floor-block trick from the floor-sums topic, this becomes O(√n) after a μ prefix-sum sieve. Counting pairs with gcd exactly k is the same sum with n replaced by ⌊n/k⌋.

            ### Discrete logarithm: baby-step giant-step
            To find x with `aˣ ≡ b (mod m)` (gcd(a, m) = 1), write `x = n·i − j` with `n = ⌈√m⌉`, `0 ≤ j < n`. Then `a^(n·i) ≡ b · a^j`. Store all `b · a^j` in a hash map (baby steps), then walk `a^n, a^(2n), ...` (giant steps) until one is in the map. Time and memory are O(√m), so m up to about 10¹² is the practical limit. For 2ˣ ≡ 3 (mod 13), it finds x = 4.

            ### Primitive roots
            g is a **primitive root** mod m if its powers produce every number coprime to m, so the order of g is φ(m). They exist only for m = 1, 2, 4, pᵏ and 2pᵏ (p an odd prime), and there are φ(φ(m)) of them. To test g modulo a prime p, factor p − 1 and check `g^((p−1)/q) ≢ 1` for every prime q | p − 1; the smallest primitive root is small in practice, so trying g = 2, 3, ... is fast. Known values: 3 for 998244353 (used by NTT), 2 for 13, 3 for 7. With a primitive root, multiplication turns into addition of exponents, which solves "x^k ≡ a" and many counting-by-order problems.

            Use it when: exponents are astronomically large, answers must be found modulo a composite, conditions say gcd(a, b) = 1, or the problem asks for an unknown exponent.
        """),
        interview=[
            card("What is φ(n), and how do you compute it for all n up to 10⁶?",
                 "The count of 1..n coprime to n, equal to n·Π(1 − 1/p). Sieve: phi[i] = i, and for each prime i subtract phi[j]/i from every multiple j; O(N log log N), or O(N) with a linear sieve.",
                 twists=["Why is Σ_{d|n} φ(d) = n? Think of the fractions k/n in lowest terms."]),
            card("How do you compute 3^(10^18) mod 10⁹+7, and 2^(3^(10^18)) mod 10⁹+7?",
                 "First: fast power directly, 60 squarings. Second: the exponent must be reduced mod p − 1 = 10⁹+6 (Fermat), so compute 3^(10^18) mod (10⁹+6) first, then raise 2 to that.",
                 twists=["Why is reducing the inner exponent modulo 10⁹+7 wrong?"], trap=True),
            card("State the Chinese remainder theorem and how you solve it in code.",
                 "Pairwise coprime moduli give a unique solution modulo their product. Merge two congruences at a time with extended Euclid; for non-coprime moduli, a solution exists only if a₁ ≡ a₂ mod gcd(m₁, m₂), and the result is modulo the lcm.",
                 twists=["x ≡ 1 (mod 4) and x ≡ 2 (mod 6): solution or not?"]),
            card("How many pairs (a, b) with 1 ≤ a, b ≤ n have gcd 1?",
                 "Σ_d μ(d)·⌊n/d⌋², which is O(√n) with floor blocks and a μ prefix sum. Equivalently 2·(φ(1) + ... + φ(n)) − 1.",
                 twists=["How do you count pairs with gcd exactly k instead?"]),
            card("Solve aˣ ≡ b (mod p) for p around 10⁹.",
                 "Baby-step giant-step: store b·aʲ for j < ⌈√p⌉ in a hash map, then step through a^(n·i) until one matches, giving x = n·i − j. O(√p) time and memory, about 3·10⁴ each.",
                 twists=["What changes if gcd(a, m) > 1?"]),
            card("What is a primitive root, and why does NTT care?",
                 "An element whose powers generate every unit mod m, so its order is φ(m). NTT modulo 998244353 = 119·2²³ + 1 needs roots of unity of order 2ᵏ, which are powers of the primitive root 3.",
                 twists=["Does every modulus have a primitive root? Name one that doesn't."]),
        ],
        checks=[
            predict("""
                auto phi = [](long long n) {
                    long long r = n;
                    for (long long p = 2; p * p <= n; p++)
                        if (n % p == 0) {
                            while (n % p == 0) n /= p;
                            r -= r / p;
                        }
                    if (n > 1) r -= r / n;
                    return r;
                };
                cout << phi(36) << " " << phi(1) << " " << phi(97) << "\\n";
                """, ["12 1 96", "12 0 96", "24 1 96", "12 1 97"], 0,
                    "36 = 2²·3², so φ = 36·(1/2)·(2/3) = 12. φ(1) = 1 by definition (1 is coprime to itself), and φ(p) = p − 1."),
            predict("""
                auto power = [](long long a, long long e, long long m) {
                    long long r = 1 % m;
                    a %= m;
                    while (e > 0) { if (e & 1) r = r * a % m; a = a * a % m; e >>= 1; }
                    return r;
                };
                long long m = 10, ph = 4, e = 8;
                cout << power(2, e, m) << " " << power(2, e % ph, m) << " " << power(2, e % ph + ph, m) << "\\n";
                """, ["6 1 6", "6 6 6", "6 1 1", "1 1 6"], 0,
                    "2⁸ = 256 ends in 6. gcd(2, 10) ≠ 1, so plain Euler reduction (2⁰ = 1) is wrong; the generalised form e mod φ + φ gives 2⁴ = 16 → 6."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                long long ext(long long a, long long b, long long& x, long long& y) {
                    if (b == 0) { x = 1; y = 0; return a; }
                    long long x1, y1, g = ext(b, a % b, x1, y1);
                    x = y1; y = x1 - (a / b) * y1;
                    return g;
                }
                pair<long long, long long> crt(long long a1, long long m1, long long a2, long long m2) {
                    long long p, q, g = ext(m1, m2, p, q);
                    if ((a2 - a1) % g != 0) return {-1, -1};
                    long long mod = m2 / g;
                    long long t = (a2 - a1) / g % mod * p % mod;
                    long long l = m1 / g * m2;
                    return {((a1 + m1 * t) % l + l) % l, l};
                }
                int main() {
                    auto [x, m] = crt(2, 3, 3, 5);
                    auto [y, n] = crt(x, m, 2, 7);
                    auto [z, k] = crt(1, 4, 2, 6);
                    cout << x << " " << y << " " << n << " " << z << "\\n";
                }
                """, ["8 23 105 -1", "8 23 105 5", "2 23 105 -1", "8 53 105 -1"], 0,
                    "8 ≡ 2 (mod 3) and ≡ 3 (mod 5); 23 also ≡ 2 (mod 7). x ≡ 1 (mod 4) is odd but x ≡ 2 (mod 6) is even, so the last system has no solution."),
            predict("""
                int n = 10;
                vector<int> mu(n + 1, 1);
                vector<bool> comp(n + 1);
                for (int i = 2; i <= n; i++) {
                    if (comp[i]) continue;
                    for (int j = i; j <= n; j += i) { if (j > i) comp[j] = true; mu[j] = -mu[j]; }
                    for (long long j = 1LL * i * i; j <= n; j += 1LL * i * i) mu[j] = 0;
                }
                long long pairs = 0;
                for (int d = 1; d <= n; d++) pairs += 1LL * mu[d] * (n / d) * (n / d);
                cout << mu[6] << " " << mu[8] << " " << mu[7] << " " << pairs << "\\n";
                """, ["1 0 -1 63", "-1 0 -1 63", "1 0 -1 100", "1 -1 -1 63"], 0,
                    "6 = 2·3 has two primes (μ = 1), 8 has a square factor (μ = 0), 7 is prime (μ = −1). The Möbius sum counts 63 coprime pairs out of 100."),
            predict("""
                auto power = [](long long a, long long e, long long m) {
                    long long r = 1 % m;
                    a %= m;
                    while (e > 0) { if (e & 1) r = r * a % m; a = a * a % m; e >>= 1; }
                    return r;
                };
                auto bsgs = [&](long long a, long long b, long long m) -> long long {
                    if (b % m == 1 % m) return 0;
                    long long n = sqrtl(m) + 1;
                    unordered_map<long long, long long> baby;   // b * a^j -> largest j
                    long long cur = b % m;
                    for (long long j = 0; j < n; j++) { baby[cur] = j; cur = cur * a % m; }
                    long long an = power(a, n, m), g = 1;
                    for (long long i = 1; i <= n; i++) {
                        g = g * an % m;
                        if (baby.count(g)) return n * i - baby[g];
                    }
                    return -1;
                };
                cout << bsgs(2, 3, 13) << " " << bsgs(4, 3, 7) << "\\n";
                """, ["4 -1", "4 2", "3 -1", "-1 -1"], 0,
                    "2⁴ = 16 ≡ 3 (mod 13). The powers of 4 mod 7 are only 4, 2, 1, so 3 is never reached."),
            predict("""
                auto power = [](long long a, long long e, long long m) {
                    long long r = 1 % m;
                    a %= m;
                    while (e > 0) { if (e & 1) r = r * a % m; a = a * a % m; e >>= 1; }
                    return r;
                };
                auto primitiveRoot = [&](long long p) {
                    vector<long long> qs;
                    long long t = p - 1;
                    for (long long q = 2; q * q <= t; q++)
                        if (t % q == 0) { qs.push_back(q); while (t % q == 0) t /= q; }
                    if (t > 1) qs.push_back(t);
                    for (long long g = 2;; g++) {
                        bool ok = true;
                        for (long long q : qs) if (power(g, (p - 1) / q, p) == 1) { ok = false; break; }
                        if (ok) return g;
                    }
                };
                cout << primitiveRoot(7) << " " << primitiveRoot(13) << " " << primitiveRoot(998244353) << "\\n";
                """, ["3 2 3", "2 2 3", "3 2 2", "3 6 3"], 0,
                    "2³ ≡ 1 (mod 7), so 2 fails for 7 and 3 is the smallest. 2 generates everything mod 13, and 3 is the well-known root for 998244353."),
            review("An AI computes a^(b^c) mod p for prime p = 10⁹+7 (a not divisible by p). Answers are wrong. Why?", """
                long long e = power(b, c, MOD);
                cout << power(a, e, MOD) << "\\n";
                """, ["Line 1: the exponent must be reduced mod p − 1 (Fermat), not mod p", "Line 2: a must be reduced mod p − 1",
                      "Line 1: b^c must be computed exactly", "Nothing is wrong"], 0,
                   "a^(p−1) ≡ 1, so exponents repeat with period p − 1. Reducing them mod p changes the answer."),
            review("An AI merges x ≡ a1 (mod m1) and x ≡ a2 (mod m2) like this. On which input does it fail?", """
                long long inv_m1 = power(m1 % m2, m2 - 2, m2);      // inverse of m1 mod m2
                long long t = (a2 - a1) % m2 * inv_m1 % m2;
                long long x = ((a1 + m1 * t) % (m1 * m2) + m1 * m2) % (m1 * m2);
                """, ["Moduli 4 and 6: they aren't coprime and 6 isn't prime, so the 'inverse' is wrong; use extended Euclid and check (a2 − a1) % g",
                      "Moduli 3 and 5: CRT never works for primes", "Any input where a1 > a2", "Nothing is wrong"], 0,
                   "Fermat's inverse needs a prime m2, and an inverse needs gcd(m1, m2) = 1. The general merge divides by g and works modulo the lcm."),
            concept("If g(n) = Σ over divisors d of n of f(d), what is f(n)?",
                    ["Σ over d | n of μ(d) · g(n/d)", "g(n) − g(n − 1)", "Σ over d | n of φ(d) · g(d)", "g(n) / τ(n)"], 0,
                    "That's Möbius inversion. For example, with g(n) = n and f = φ, it gives φ(n) = Σ μ(d)·n/d."),
            scenario("You must find the smallest x with 5ˣ ≡ b (mod p) for a prime p ≈ 10¹², with only a few queries. What do you use?",
                     ["Baby-step giant-step: about 10⁶ map entries and 10⁶ giant steps", "Try x = 0, 1, 2, ... up to p",
                      "Möbius inversion", "Lucas theorem"], 0,
                     "BSGS costs O(√p) time and memory. Multiplications mod 10¹² need __int128."),
            fill("Fill in the totient sieve step (prints 32 = φ(1) + ... + φ(10)).", """
                int n = 10;
                vector<int> phi(n + 1);
                iota(phi.begin(), phi.end(), 0);
                for (int i = 2; i <= n; i++)
                    if (phi[i] == i)
                        for (int j = i; j <= n; j += i) ____;
                cout << accumulate(phi.begin() + 1, phi.end(), 0) << "\\n";
                """, ["phi[j] -= phi[j] / i", "phi[j] -= 1", "phi[j] /= i", "phi[j] = phi[j] * (i - 1)"], 0,
                 "Multiplying by (1 − 1/i) is `phi[j] -= phi[j] / i`, which stays exact because i still divides phi[j] at that point.", expect="32"),
            order("Put the lines in order: compute φ(n) for n = 36 (prints 12).", [
                "long long n = 36, r = n;",
                "for (long long p = 2; p * p <= n; p++) {",
                "    if (n % p) continue;",
                "    while (n % p == 0) n /= p;",
                "    r -= r / p;",
                "}",
                "if (n > 1) r -= r / n;",
                "cout << r << \"\\n\";",
            ], "Strip each prime fully, apply its (1 − 1/p) once, and remember the leftover prime.", expect="12"),
        ],
        hook=hook(
            "CRT is three friends each telling you the remainder when the number of students is grouped in 3s, 5s and 7s. Alone each clue is vague; together they pin the count down within 105.",
            "Exponents live mod φ(m); congruences combine with extended Euclid; μ cancels everything but gcd 1.",
        ),
    ),
    # ------------------------------------------------------------------ matrix
    topic(
        "cp-math-matrix", "Matrix exponentiation and linear recurrences", "interview", 2, 5, 28,
        covers=[
            "Writing a recurrence as a state vector times a matrix, including constants",
            "Fast matrix power in O(k³ log n)",
            "Fibonacci in O(log n), and fast doubling",
            "Counting walks of length exactly k with powers of the adjacency matrix",
            "Linear recurrences of order k and when k is too large for k³",
            "Berlekamp-Massey at a glance: finding the recurrence from terms",
        ],
        brief=md("""
            - A **linear recurrence** like `F(n) = F(n−1) + F(n−2)` is one matrix step on a **state vector**: `[F(n), F(n−1)] = M · [F(n−1), F(n−2)]`.
            - Then the n-th state is `Mⁿ` times the first one, and `Mⁿ` takes O(k³ log n) with binary powering. n = 10¹⁸ needs only about 60 squarings.
            - Fibonacci: `M = [[1, 1], [1, 0]]` and `Mⁿ = [[F(n+1), F(n)], [F(n), F(n−1)]]`.
            - Constants and extra terms (`+ 3`, `+ n`) get their own slot in the state vector.
            - `(Aᵏ)[i][j]` counts walks of exactly k edges from i to j. With (min, +) in place of (+, ×), it gives the cheapest such walk.
            - Order k up to about 100 is fine; larger k needs Kitamasa (O(k² log n)).
            - **Berlekamp-Massey** finds the shortest recurrence from its first 2k terms.
            - **Trap:** start the power from the identity matrix, not zero, and reduce inside the inner loop.
        """),
        deep=md("""
            ### From recurrence to matrix
            Put everything the next step needs into a vector. For tribonacci `T(n) = T(n−1) + T(n−2) + T(n−3)`, the state is `[T(n), T(n−1), T(n−2)]` and

            ```text
            | T(n)   |   | 1 1 1 |   | T(n-1) |
            | T(n-1) | = | 1 0 0 | · | T(n-2) |
            | T(n-2) |   | 0 1 0 |   | T(n-3) |
            ```

            The first row holds the coefficients; the rest just shift values down. This **companion matrix** works for any recurrence `a(n) = c₁·a(n−1) + ... + c_k·a(n−k)`.

            Extra terms get extra slots. For `a(n) = 2a(n−1) + 3`, keep `[a(n), 1]` with `M = [[2, 3], [0, 1]]`. For `a(n) = a(n−1) + n`, keep `[a(n), n, 1]`. Sums of the sequence so far, `S(n) = S(n−1) + a(n)`, also fit as one more slot.

            ### Fast power
            ```cpp
            using Mat = vector<vector<long long>>;
            const long long MOD = 1000000007;
            Mat mul(const Mat& a, const Mat& b) {
                int n = a.size(), m = b[0].size(), k = b.size();
                Mat c(n, vector<long long>(m));
                for (int i = 0; i < n; i++)
                    for (int t = 0; t < k; t++)
                        for (int j = 0; j < m; j++)
                            c[i][j] = (c[i][j] + a[i][t] * b[t][j]) % MOD;
                return c;
            }
            Mat mpow(Mat a, long long e) {
                Mat r(a.size(), vector<long long>(a.size()));
                for (int i = 0; i < (int)a.size(); i++) r[i][i] = 1;   // identity
                for (; e > 0; e >>= 1, a = mul(a, a)) if (e & 1) r = mul(r, a);
                return r;
            }
            // F(n) = mpow({{1, 1}, {1, 0}}, n)[0][1]
            ```

            Each multiplication is O(k³), and there are about 2 log₂ n of them. Reducing after every product keeps entries below MOD; summing 100 unreduced products would overflow. The `i, t, j` loop order is cache-friendly.

            ### Fibonacci without matrices
            **Fast doubling** uses `F(2m) = F(m)·(2F(m+1) − F(m))` and `F(2m+1) = F(m)² + F(m+1)²`. It is the 2 × 2 matrix power with the redundant work removed, about three times faster. Two more facts that turn up: `F(n) mod m` is periodic (the Pisano period, 60 for m = 10), and `gcd(F(a), F(b)) = F(gcd(a, b))`.

            ### Walks in graphs
            If `A[i][j]` is the number of edges from i to j, then `(A²)[i][j] = Σ A[i][t]·A[t][j]` counts two-step walks, and by induction `(Aᵏ)[i][j]` counts walks with exactly k edges. For a triangle graph, `(A³)[0][0] = 2`: around the triangle in either direction. With n ≤ 100 vertices and k up to 10¹⁸, that's 10⁶ · 60 · 2 ≈ 1.2·10⁸ operations: fine.

            Replace `+` with `min` and `×` with `+` and the same power computes the **shortest walk with exactly k edges**; the min-plus product is associative too, so binary powering still works. "Number of strings of length n avoiding a pattern" is also a walk count, in the automaton that tracks how much of the pattern you've matched.

            ### When k gets big
            O(k³ log n) handles k up to about 100-200. For an order-k recurrence with larger k, **Kitamasa's method** computes `xⁿ mod (characteristic polynomial)` in O(k² log n) (or O(k log k log n) with NTT) and reads the answer off as a combination of the first k terms.

            ### Berlekamp-Massey at a glance
            Sometimes you can compute the first few hundred terms by brute force or DP but don't know the recurrence. If the sequence satisfies some linear recurrence of order L modulo a prime, **Berlekamp-Massey** recovers the shortest one from 2L terms in O(L²). Then use Kitamasa or a matrix for the n-th term. Typical use: a DP whose transition is linear and fixed (walk counts, tiling counts) but whose matrix is awkward to build. Caveats: it needs a prime modulus (it divides), at least 2L terms, and the sequence must truly be linearly recurrent; feed it more terms than you think you need and check the result on extra terms.

            Use it when: n is huge (10¹⁸), each step depends linearly on a fixed number of previous values, or you count walks of an exact length.
        """),
        interview=[
            card("How do you compute the 10¹⁸-th Fibonacci number mod 10⁹+7?",
                 "Raise M = [[1, 1], [1, 0]] to the n-th power with binary exponentiation; Mⁿ[0][1] = F(n). That's about 120 2×2 multiplications. Fast doubling does the same with fewer operations.",
                 twists=["Write F(2m) and F(2m + 1) in terms of F(m) and F(m + 1)."]),
            card("How do you handle a(n) = 2·a(n−1) + 3·a(n−2) + 5 with matrices?",
                 "Add a constant slot: the state is [a(n), a(n−1), 1] and the matrix is [[2, 3, 5], [1, 0, 0], [0, 0, 1]]. The 1 stays 1 forever and feeds the +5 each step.",
                 twists=["And for a(n) = a(n−1) + n²?"]),
            card("What does (Aᵏ)[i][j] count for an adjacency matrix A?",
                 "The number of walks from i to j using exactly k edges (vertices may repeat). With min-plus multiplication it gives the minimum total weight of such a walk.",
                 twists=["Why are these walks and not simple paths?"], trap=True),
            card("What is the complexity of matrix exponentiation, and when is it too slow?",
                 "O(k³ log n) for a k × k matrix. With k = 100 and n = 10¹⁸ that's about 10⁸, fine; with k = 1000 it's about 10¹¹. For big-order recurrences use Kitamasa, O(k² log n).",
                 twists=["You have 10⁵ queries with different n on the same 50×50 matrix. How do you avoid 10⁵ full powers?"]),
            card("What does Berlekamp-Massey do, and what does it need?",
                 "Given the first terms of a sequence that satisfies an unknown linear recurrence mod a prime, it finds the shortest such recurrence; 2L terms suffice for order L, in O(L²) time.",
                 twists=["Why can't it run modulo 10⁹ (a composite)?"]),
        ],
        checks=[
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                using Mat = vector<vector<long long>>;
                const long long MOD = 1000000007;
                Mat mul(const Mat& a, const Mat& b) {
                    int n = a.size(), m = b[0].size(), k = b.size();
                    Mat c(n, vector<long long>(m));
                    for (int i = 0; i < n; i++)
                        for (int t = 0; t < k; t++)
                            for (int j = 0; j < m; j++)
                                c[i][j] = (c[i][j] + a[i][t] * b[t][j]) % MOD;
                    return c;
                }
                Mat mpow(Mat a, long long e) {
                    Mat r(a.size(), vector<long long>(a.size()));
                    for (int i = 0; i < (int)a.size(); i++) r[i][i] = 1;
                    for (; e > 0; e >>= 1, a = mul(a, a)) if (e & 1) r = mul(r, a);
                    return r;
                }
                int main() {
                    Mat fib = {{1, 1}, {1, 0}};
                    cout << mpow(fib, 10)[0][1] << " " << mpow(fib, 10)[0][0] << "\\n";
                }
                """, ["55 89", "89 55", "55 34", "34 55"], 0,
                    "Mⁿ = [[F(n+1), F(n)], [F(n), F(n−1)]], so M¹⁰ holds F(11) = 89 and F(10) = 55."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                using Mat = vector<vector<long long>>;
                Mat mul(const Mat& a, const Mat& b) {
                    int n = a.size();
                    Mat c(n, vector<long long>(n));
                    for (int i = 0; i < n; i++)
                        for (int t = 0; t < n; t++)
                            for (int j = 0; j < n; j++) c[i][j] += a[i][t] * b[t][j];
                    return c;
                }
                int main() {
                    Mat A = {{0, 1, 1}, {1, 0, 1}, {1, 1, 0}};   // a triangle
                    Mat A2 = mul(A, A), A3 = mul(A2, A);
                    cout << A2[0][0] << " " << A3[0][0] << " " << A3[0][1] << "\\n";
                }
                """, ["2 2 3", "2 0 1", "0 2 3", "2 2 2"], 0,
                    "Two-step walks 0→1→0 and 0→2→0; three-step walks back to 0 go round the triangle either way; there are 3 three-step walks from 0 to 1."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                using Mat = vector<vector<long long>>;
                Mat mul(const Mat& a, const Mat& b) {
                    int n = a.size(), m = b[0].size(), k = b.size();
                    Mat c(n, vector<long long>(m));
                    for (int i = 0; i < n; i++)
                        for (int t = 0; t < k; t++)
                            for (int j = 0; j < m; j++) c[i][j] += a[i][t] * b[t][j];
                    return c;
                }
                int main() {
                    Mat M = {{1, 1, 1}, {1, 0, 0}, {0, 1, 0}};
                    Mat v = {{1}, {0}, {0}};            // [T(2), T(1), T(0)]
                    for (int step = 0; step < 8; step++) v = mul(M, v);
                    cout << v[0][0] << "\\n";             // T(10)
                }
                """, ["81", "44", "149", "24"], 0,
                    "Tribonacci from 0, 0, 1: 1, 2, 4, 7, 13, 24, 44, 81. Eight steps from T(2) reach T(10) = 81."),
            predict("""
                long long a = 1, b = 1;                 // state [a(n), 1]
                long long M[2][2] = {{2, 3}, {0, 1}};
                vector<long long> out;
                for (int n = 1; n <= 10; n++) {
                    long long na = M[0][0] * a + M[0][1] * b;
                    long long nb = M[1][0] * a + M[1][1] * b;
                    a = na; b = nb;
                    if (n == 5 || n == 10) out.push_back(a);
                }
                cout << out[0] << " " << out[1] << "\\n";
                """, ["125 4093", "61 2045", "125 4096", "32 1024"], 0,
                    "a(n) = 2a(n−1) + 3 from a(0) = 1 gives a(n) = 4·2ⁿ − 3: 125 and 4093. The constant slot b stays 1."),
            review("An AI wrote matrix power mod 10⁹+7 for a 100 × 100 matrix. Results are wrong. What's the bug?", """
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < n; j++) {
                        long long s = 0;
                        for (int t = 0; t < n; t++) s += a[i][t] * b[t][j];
                        c[i][j] = s % MOD;
                    }
                """, ["Line 4: 100 products near 10¹⁸ overflow s before the final %; reduce inside the loop",
                      "Line 5: the % should be applied to i and j", "Line 2: the loops are in the wrong order", "Nothing is wrong"], 0,
                   "Each product is up to about 10¹⁸ and long long holds about 9.2·10¹⁸, so even 10 of them overflow. Reduce each step, or subtract MOD² when s passes it."),
            review("An AI's mpow returns an all-zero matrix for every input. Why?", """
                Mat mpow(Mat a, long long e) {
                    int n = a.size();
                    Mat r(n, vector<long long>(n, 0));
                    while (e > 0) {
                        if (e & 1) r = mul(r, a);
                        a = mul(a, a);
                        e >>= 1;
                    }
                    return r;
                }
                """, ["Line 3: r must start as the identity matrix, not zero", "Line 6: a should not be squared", "Line 7: should be e--", "Nothing is wrong"], 0,
                   "Multiplying a zero matrix by anything stays zero. The identity plays the role of the 1 in scalar fast power."),
            concept("What is the cost of computing Mⁿ for a k × k matrix with binary exponentiation?",
                    ["O(k³ log n)", "O(k² n)", "O(k³ n)", "O(k log n)"], 0,
                    "About 2·log₂ n multiplications, each O(k³) with the schoolbook method."),
            concept("You replace (+, ×) in matrix multiplication with (min, +). What does (Aᵏ)[i][j] become, if A holds edge weights (∞ for no edge)?",
                    ["The minimum weight of a walk from i to j with exactly k edges", "The number of shortest paths",
                     "The shortest path with at most k vertices, always simple", "Nothing meaningful: min-plus isn't associative"], 0,
                    "Min-plus multiplication is associative, so binary powering still works; it minimises over the middle vertex instead of summing."),
            scenario("Count strings of length n = 10¹⁸ over {a, b, c} with no two consecutive a's, mod 10⁹+7. What's the plan?",
                     ["States 'last was a' / 'last was not a'; a 2 × 2 transition matrix raised to the n-th power",
                      "DP over all n positions", "Inclusion-exclusion over the positions of 'aa'", "Stars and bars"], 0,
                     "From 'not a' you go to 'a' (1 way) or 'not a' (2 ways); from 'a' only to 'not a' (2 ways). n steps of a fixed linear transition is a matrix power."),
            scenario("You can compute the first 500 terms of a sequence with a slow DP, and you suspect it follows some linear recurrence mod 998244353. You need term 10¹⁸. What do you do?",
                     ["Run Berlekamp-Massey on the terms, verify the recurrence on extra terms, then compute the n-th term with Kitamasa or a matrix",
                      "Fit a polynomial through the 500 terms", "Run the DP to 10¹⁸", "Guess the recurrence from the first five terms"], 0,
                     "BM finds the shortest recurrence from 2L terms. Checking it against terms you didn't use guards against having too few."),
            fill("Fill in the Fibonacci matrix (prints 55).", """
                #include <bits/stdc++.h>
                using namespace std;
                using Mat = vector<vector<long long>>;
                Mat mul(const Mat& a, const Mat& b) {
                    int n = a.size();
                    Mat c(n, vector<long long>(n));
                    for (int i = 0; i < n; i++)
                        for (int t = 0; t < n; t++)
                            for (int j = 0; j < n; j++) c[i][j] += a[i][t] * b[t][j];
                    return c;
                }
                int main() {
                    Mat r = {{1, 0}, {0, 1}}, m = {{1, 1}, {1, ____}};
                    for (long long e = 10; e > 0; e >>= 1, m = mul(m, m)) if (e & 1) r = mul(r, m);
                    cout << r[0][1] << "\\n";
                }
                """, ["0", "1", "2", "-1"], 0,
                 "[F(n), F(n−1)] → [F(n) + F(n−1), F(n)]: the second row copies F(n), so it is [1, 0].", expect="55"),
            order("Put the lines in order: 2 × 2 matrix power for F(10) (prints 55).", [
                "auto mul = [](auto a, auto b) { decltype(a) c{}; for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) for (int k = 0; k < 2; k++) c[i][j] += a[i][k] * b[k][j]; return c; };",
                "array<array<long long, 2>, 2> r{{{1, 0}, {0, 1}}}, m{{{1, 1}, {1, 0}}};",
                "long long e = 10;",
                "while (e > 0) {",
                "    if (e & 1) r = mul(r, m);",
                "    m = mul(m, m);",
                "    e >>= 1;",
                "}",
                "cout << r[0][1] << \"\\n\";",
            ], "Same shape as scalar fast power: use the bit, square, shift. The result starts as the identity.", expect="55"),
        ],
        hook=hook(
            "A matrix power is a cricket scoreboard machine: feed in this over's state (runs, wickets, balls) and it prints the next over's state. Feeding it to itself doubles the overs each time, so 10¹⁸ overs need only 60 presses.",
            "Put the state in a vector, the step in a matrix, and square your way to n.",
        ),
    ),
    # ------------------------------------------------------------------ probability
    topic(
        "cp-math-probability", "Probability and expected value in contests", "interview", 2, 5, 28,
        covers=[
            "Linearity of expectation, even for dependent variables; indicator variables",
            "Expected value DP: E[state] = cost + Σ p · E[next], computed in the right order",
            "Probabilities and expectations modulo a prime: p · q⁻¹",
            "Geometric distribution and 'expected tries' (1/p), coupon collector",
            "Random walks: hitting probabilities and expected hitting times",
            "The contribution technique: sum over elements instead of over structures",
        ],
        brief=md("""
            - **Linearity:** `E[X + Y] = E[X] + E[Y]`, even for dependent X and Y.
            - Split a count into **indicators**; its mean is the sum of their probabilities. A random permutation has 1 fixed point on average.
            - **Expected value DP:** `E[s] = cost + Σ p · E[next]`, filled so every E you read is ready (usually backwards).
            - Modulo a prime, `a/b` is `a · b⁻¹`: a die's mean 7/2 is `7 · inverse(2)`.
            - Success with probability p takes `1/p` tries on average; collecting all n coupons takes `n · Hₙ`.
            - A fair ±1 walk from k between 0 and n hits n first with probability k/n, after k(n − k) steps on average.
            - **Contribution:** a[i] lies in `(i + 1)(n − i)` subarrays, which gives the sum of all subarray sums in O(n).
            - **Trap:** `E[X·Y] = E[X]·E[Y]` needs independence; linearity covers sums only.
        """),
        deep=md("""
            ### Linearity and indicators
            The expectation of a sum is the sum of the expectations, with no independence needed. The usual move is to split a complicated count into indicators. Example: shuffle n exam papers and hand them back; how many students get their own? Let Xᵢ be 1 if student i gets their own paper. `P(Xᵢ = 1) = 1/n`, so `E[Σ Xᵢ] = n · 1/n = 1`, whatever n is. The Xᵢ are dependent, and it doesn't matter.

            Other classics: the expected number of inversions in a random permutation is `C(n, 2)/2`, since each pair is inverted with probability 1/2. The expected number of distinct values when drawing k times from n with replacement is `n · (1 − (1 − 1/n)^k)`.

            ### Expected value DP
            Define `E[s]` as the expected remaining cost from state s. Then

            `E[s] = cost(s) + Σ P(s → t) · E[t]`, and `E[end] = 0`.

            Example: roll a die until the total reaches at least 10. From total s, one roll moves to s + 1 ... s + 6, so `E[s] = 1 + (E[s+1] + ... + E[s+6]) / 6`, with E = 0 for s ≥ 10. Fill s from 9 down to 0:

            ```cpp
            int n = 10;
            vector<double> E(n + 6, 0.0);
            for (int s = n - 1; s >= 0; s--) {
                double sum = 0;
                for (int k = 1; k <= 6; k++) sum += E[s + k];
                E[s] = 1 + sum / 6;
            }
            cout << fixed << setprecision(4) << E[0] << "\\n";   // 3.3237
            ```

            If a state can return to itself (with probability q you stay), move that term to the left: `E[s] = (1 + Σ_{t≠s} p·E[t]) / (1 − q)`. If states form cycles in general, you need to solve a linear system (Gaussian elimination), or the problem gives a structure that avoids it. Probabilities of reaching states (forward DP) and expected costs (backward DP) are different questions; compute each in its own natural direction.

            ### Modulo a prime
            When the answer is a rational number p/q, problems ask for `p · q⁻¹ mod M`. Do the whole DP in modular arithmetic: probability 1/6 becomes `inverse(6)`, and dividing by `1 − q` becomes multiplying by `inverse(1 − q)`. The arithmetic is exact, so there are no precision worries, and the answer is unique as long as q isn't divisible by M (guaranteed by the statement).

            ### Geometric distribution: "expected tries"
            If each try succeeds independently with probability p, the number of tries until the first success has mean `1/p`: 6 rolls for a six, 2 tosses for heads. **Coupon collector:** with i of n types already collected, a new type comes with probability `(n − i)/n`, so the expected total is `Σ n/(n − i) = n · Hₙ ≈ n ln n`. For 4 types that's `4 · (1 + 1/2 + 1/3 + 1/4) = 25/3 ≈ 8.33` purchases.

            Quant interviews love the sequence version: expected tosses of a fair coin until two heads in a row. With states "no progress" (a) and "one H" (b): `a = 1 + (a + b)/2` and `b = 1 + a/2`, which gives b = 4 and a = 6. HT, by contrast, needs only 4, because a failed H doesn't reset your progress.

            ### Random walks
            A walk on 0..n moves ±1 with probability 1/2 each and stops at 0 or n. Started at k:
            - It reaches n before 0 with probability `k/n` (the gambler's ruin; the walk is a fair game, so its expected final position equals its start).
            - The expected number of steps is `k(n − k)`.

            Biased walks (step up with probability p ≠ 1/2) have a closed form using the ratio `r = (1 − p)/p`: `P(hit n first) = (1 − rᵏ)/(1 − rⁿ)`. On graphs, hitting probabilities satisfy "my value is the average of my neighbours'", which is a linear system; on trees it can be solved with DP.

            ### The contribution technique
            Instead of summing over all structures (subarrays, pairs, subsets), sum over elements the amount each contributes. Element i of an array is in `(i + 1)(n − i)` subarrays (choose the left end in 0..i and the right end in i..n−1), so the sum of all subarray sums is `Σ a[i]·(i + 1)(n − i)`: O(n) instead of O(n²). For `[1, 2, 3]` that's 3 + 8 + 9 = 20. The same thinking turns expectations into sums of per-element probabilities, and it powers "sum of max over all subarrays" (with a monotonic stack to find where each element is the maximum).

            Use it when: a question says "expected", "on average", "probability", or "sum over all subarrays/pairs/subsets".
        """),
        interview=[
            card("What is the expected number of fixed points in a random permutation of n elements?",
                 "1, for every n. Each element is fixed with probability 1/n, and linearity of expectation adds n of those indicators even though they are dependent.",
                 twists=["The indicators are dependent. Why doesn't that break the argument?"], trap=True),
            card("How many times do you expect to toss a fair coin to get two heads in a row? And for heads followed by tails?",
                 "HH: 6. With states 'no progress' (a) and 'just saw H' (b): a = 1 + (a + b)/2, b = 1 + a/2, so a = 6. HT: 4, because after an H a further H keeps you one step away instead of resetting.",
                 twists=["Why are the answers for HH and HT different when both have probability 1/4?"]),
            card("How do you compute an expected value that the problem wants modulo 998244353?",
                 "Run the same DP with modular arithmetic: each probability a/b becomes a·b⁻¹ mod p, and division by (1 − q) becomes multiplication by its inverse. The final residue is p·q⁻¹ for the true fraction.",
                 twists=["Your DP divides by 1 − q where q can be 1. What does that mean for the process?"]),
            card("How many cereal boxes do you expect to buy to collect all n toys?",
                 "n·(1 + 1/2 + ... + 1/n) ≈ n ln n. Each new toy is a geometric wait with success probability (n − i)/n.",
                 twists=["What's the expected number of distinct toys after k boxes?"]),
            card("How do you find the sum of all subarray sums in O(n)?",
                 "Count each element's contribution: a[i] is in (i + 1)(n − i) subarrays, so the answer is Σ a[i]·(i + 1)(n − i).",
                 twists=["Extend the idea to the sum of the minimum of every subarray."]),
        ],
        checks=[
            predict("""
                vector<int> p{0, 1, 2, 3};
                int perms = 0, fixedTotal = 0;
                do {
                    perms++;
                    for (int i = 0; i < 4; i++) fixedTotal += (p[i] == i);
                } while (next_permutation(p.begin(), p.end()));
                cout << perms << " " << fixedTotal << "\\n";
                """, ["24 24", "24 4", "24 9", "16 24"], 0,
                    "24 permutations with 24 fixed points in total: an average of exactly 1, as linearity predicts."),
            predict("""
                int n = 10;
                vector<double> E(n + 6, 0.0);
                for (int s = n - 1; s >= 0; s--) {
                    double sum = 0;
                    for (int k = 1; k <= 6; k++) sum += E[s + k];
                    E[s] = 1 + sum / 6;
                }
                cout << fixed << setprecision(4) << E[0] << "\\n";
                """, ["3.3237", "2.8571", "3.5000", "10.0000"], 0,
                    "About 3.32 rolls. 10 / 3.5 ≈ 2.86 ignores the overshoot past 10, which the DP accounts for."),
            predict("""
                const long long MOD = 1000000007;
                auto power = [&](long long a, long long e) {
                    long long r = 1;
                    while (e > 0) { if (e & 1) r = r * a % MOD; a = a * a % MOD; e >>= 1; }
                    return r;
                };
                long long sixth = power(6, MOD - 2);
                long long mean = 0;
                for (int face = 1; face <= 6; face++) mean = (mean + face * sixth) % MOD;
                cout << sixth << " " << mean << " " << 7 * power(2, MOD - 2) % MOD << "\\n";
                """, ["166666668 500000007 500000007", "166666668 3 500000007", "6 21 7", "166666668 500000007 3"], 0,
                    "1/6 is 166666668 because 6 · 166666668 = 10⁹+8 ≡ 1. The mean 21/6 = 7/2 has the same residue whichever way you compute it."),
            predict("""
                int N = 4;
                vector<double> T(N + 1, 0), P(N + 1, 0);
                P[N] = 1;
                for (int it = 0; it < 2000; it++) {
                    vector<double> nt = T, np = P;
                    for (int k = 1; k < N; k++) {
                        nt[k] = 1 + (T[k - 1] + T[k + 1]) / 2;
                        np[k] = (P[k - 1] + P[k + 1]) / 2;
                    }
                    T = nt; P = np;
                }
                cout << fixed << setprecision(2) << T[1] << " " << P[1] << " " << T[2] << "\\n";
                """, ["3.00 0.25 4.00", "4.00 0.25 3.00", "3.00 0.50 4.00", "1.00 0.25 2.00"], 0,
                    "From k = 1 between walls 0 and 4: hit 4 first with probability 1/4, expected k(n − k) = 3 steps; from the middle, 2·2 = 4 steps."),
            predict("""
                vector<long long> a{1, 2, 3};
                long long n = a.size(), fast = 0, slow = 0;
                for (long long i = 0; i < n; i++) fast += a[i] * (i + 1) * (n - i);
                for (int l = 0; l < n; l++)
                    for (int r = l; r < n; r++)
                        for (int k = l; k <= r; k++) slow += a[k];
                cout << fast << " " << slow << "\\n";
                """, ["20 20", "14 20", "20 14", "6 20"], 0,
                    "Subarray sums 1, 2, 3, 3, 5, 6 add to 20; the contribution formula gets 1·3 + 2·4 + 3·3 = 20 directly."),
            review("An AI computes the expected number of die rolls to reach a total of at least n. The answer is too small. Why?", """
                vector<double> E(n + 6, 0.0);
                for (int s = 0; s < n; s++) {
                    double sum = 0;
                    for (int k = 1; k <= 6; k++) sum += E[s + k];
                    E[s] = 1 + sum / 6;
                }
                """, ["Line 2: it fills states forwards, so E[s + k] is still 0 when used; loop s from n − 1 down to 0",
                      "Line 5: should divide by 7", "Line 1: E needs size n only", "Nothing is wrong"], 0,
                   "Each E[s] depends on larger states. Computing small s first reads values that haven't been computed yet."),
            review("An AI computes the probability that a random pair from n items is 'good'. It always prints 0. Why?", """
                long long good = countGoodPairs();
                long long total = n * (n - 1) / 2;
                double p = good / total;
                cout << setprecision(9) << p << "\\n";
                """, ["Line 3: good / total is integer division; write (double)good / total", "Line 2: total should be n * n",
                      "Line 4: setprecision needs fixed", "Nothing is wrong"], 0,
                   "Both operands are long long, so the division truncates before the conversion to double."),
            concept("X = number of heads in 10 tosses, Y = number of tails. Which is true?",
                    ["E[X + Y] = 10 even though X and Y are completely dependent", "E[X + Y] can't be computed because X and Y are dependent",
                     "E[X·Y] = E[X]·E[Y] = 25", "E[X + Y] = 5"], 0,
                    "Linearity needs no independence. E[X·Y] is not 25 here: X·Y = X(10 − X), whose mean is 50 − 27.5 = 22.5."),
            concept("A sticker album has 4 kinds of stickers, each equally likely in a packet. Expected packets to complete it?",
                    ["25/3 ≈ 8.33", "4", "16", "6.25"], 0,
                    "4/4 + 4/3 + 4/2 + 4/1 = 1 + 1.33 + 2 + 4 = 8.33: the last missing sticker costs the most."),
            scenario("A quant interviewer asks: 'Expected fair-coin tosses until you see HH?' What's the cleanest route?",
                     ["Two states (no progress, one H), write E equations, solve: 6", "Simulate a million tosses in your head",
                      "1/p with p = 1/4: 4", "Count sequences with exactly one HH"], 0,
                     "a = 1 + (a + b)/2 and b = 1 + a/2 give a = 6. The 1/p shortcut ignores overlaps between attempts."),
            fill("Fill in the number of subarrays that contain index i (prints 20 for [1, 2, 3]).", """
                vector<long long> a{1, 2, 3};
                long long n = a.size(), total = 0;
                for (long long i = 0; i < n; i++) total += a[i] * (____);
                cout << total << "\\n";
                """, ["(i + 1) * (n - i)", "i * (n - i)", "(i + 1) * n", "n - i"], 0,
                 "There are i + 1 choices of left end (0..i) and n − i of right end (i..n−1).", expect="20"),
            order("Put the expected-value DP in order: expected rolls of a die to reach a total of at least 3 (prints 1.36).", [
                "int n = 3;",
                "vector<double> E(n + 6, 0.0);",
                "for (int s = n - 1; s >= 0; s--) {",
                "    double sum = 0;",
                "    for (int k = 1; k <= 6; k++) sum += E[s + k];",
                "    E[s] = 1 + sum / 6;",
                "}",
                "cout << fixed << setprecision(2) << E[0] << \"\\n\";",
            ], "States at or past the target cost 0; fill the rest backwards so every E[s + k] is ready.", expect="1.36"),
        ],
        hook=hook(
            "Expected value is a kirana shop's daily average: some days ₹500, some ₹2000, but the monthly total is just the sum of each day's average. Linearity lets you add averages without caring how the days affect each other.",
            "Split into indicators, add their probabilities, and fill expectation DP backwards.",
        ),
    ),
    # ------------------------------------------------------------------ floor sums
    topic(
        "cp-math-floor", "Floor sums and the harmonic lemma", "interview", 2, 5, 26,
        covers=[
            "⌊n/i⌋ takes only O(√n) distinct values",
            "Iterating blocks of equal ⌊n/i⌋ with r = n / (n / l)",
            "Sum of divisors (and divisor counts) of all numbers up to n in O(√n)",
            "Harmonic bounds: n/1 + n/2 + ... + n/n is O(n log n)",
            "Floor and ceil with negative numbers in C++",
            "Divisor enumeration tricks: one n in O(√n), all n up to N by multiples",
        ],
        brief=md("""
            - `⌊n/i⌋` has at most `2√n` distinct values: only √n choices of i below √n, and values below √n above it.
            - **Blocks:** for a block starting at l, with `q = n / l`, the last i with the same value is `r = n / q`. Jump `l = r + 1`.
            - `Σ ⌊n/i⌋` (= total number of divisors of 1..n) and `Σ i·⌊n/i⌋` (= sum of σ(k) for k ≤ n) both run in O(√n) with blocks.
            - Looping `for i, for j = i, 2i, 3i, ... ≤ n` costs about `n ln n` steps: the harmonic bound.
            - C++ `/` truncates toward zero: `-7 / 2` is `-3`, not −4. Write a `floorDiv` for negatives.
            - Divisors of one n: loop `i * i <= n` and take both i and n / i.
            - **Trap:** `(a + b − 1) / b` is ceil only for a ≥ 0 and b > 0.
        """),
        deep=md("""
            ### Why ⌊n/i⌋ has few values
            Split i at √n. Small i (≤ √n) give at most √n values. Large i (> √n) give ⌊n/i⌋ < √n, so again at most √n values. For n = 10¹², that's at most 2·10⁶ distinct values even though i runs to 10¹².

            ### Walking the blocks
            For a block starting at l, the value is `q = ⌊n/l⌋`. The largest i with ⌊n/i⌋ = q is `r = ⌊n/q⌋`. Every i in [l, r] shares q, so handle the whole block at once:

            ```cpp
            long long n = 10, total = 0;
            for (long long l = 1, r; l <= n; l = r + 1) {
                long long q = n / l;
                r = n / q;
                total += q * (r - l + 1);      // all i in [l, r] give q
            }
            // blocks: [1,1]:10 [2,2]:5 [3,3]:3 [4,5]:2 [6,10]:1, total = 27
            ```

            ### What these sums count
            - `Σ_{i=1..n} ⌊n/i⌋` counts pairs (i, j) with i·j ≤ n, which equals `Σ_{k≤n} d(k)`, the total number of divisors of 1..n: each i is a divisor of exactly ⌊n/i⌋ numbers up to n. For n = 10 it's 27.
            - `Σ_{i=1..n} i·⌊n/i⌋ = Σ_{k≤n} σ(k)`, the sum of all divisors of all numbers up to n. In a block, add `q · (l + ... + r) = q · (l + r)(r − l + 1)/2`. For n = 10 it's 87. Watch overflow: for n = 10¹² the sum is about 8·10²³, so work modulo a prime or with `__int128`.
            - With a prefix sum of μ (Möbius), the same blocks give coprime-pair counts in O(√n); with prefix sums of φ, gcd sums. Any `Σ f(i)·g(⌊n/i⌋)` works if f has fast prefix sums.

            Nested floors collapse: `⌊⌊n/a⌋/b⌋ = ⌊n/(ab)⌋`. So recursive methods that keep dividing n (the Dirichlet hyperbola trick, the min_25 sieve) only ever see the O(√n) values ⌊n/k⌋ and can memoise on them.

            ### The harmonic bound
            ```cpp
            for (int i = 1; i <= n; i++)
                for (int j = i; j <= n; j += i)
                    divisors[j].push_back(i);    // every divisor of every j ≤ n
            ```

            The inner loop runs n/i times, and `n/1 + n/2 + ... + n/n = n·Hₙ ≈ n ln n`: about 1.4·10⁷ for n = 10⁶. That is the standard way to precompute divisor lists, divisor sums, or "for each value, look at all its multiples" (counting pairs with a given gcd, for instance). The same bound explains why a sieve over multiples of only the primes is even cheaper, O(n log log n).

            ### Floor and ceil with negatives
            C++ integer division truncates toward zero, and `%` takes the sign of the dividend:

            | expression | C++ | mathematical floor |
            |---|---|---|
            | `7 / 2` | 3 | 3 |
            | `-7 / 2` | -3 | -4 |
            | `-7 % 2` | -1 | 1 (as a residue) |

            ```cpp
            long long floorDiv(long long a, long long b) {
                return a / b - ((a % b != 0) && ((a < 0) != (b < 0)));
            }
            long long ceilDiv(long long a, long long b) {
                return a / b + ((a % b != 0) && ((a < 0) == (b < 0)));
            }
            ```

            `(a + b − 1) / b` is a fine ceil for non-negative a and positive b, and wrong otherwise: with a = −8, b = 2 it gives −3 instead of −4. Binary searches on the answer and geometry with negative coordinates hit this constantly. Python's `//` is a true floor, which is why porting code between the two languages breaks here.

            ### Divisor enumeration tricks
            - One n: `for (i = 1; i * i <= n; i++) if (n % i == 0) take i and n / i`, but take a perfect square's root once. O(√n), and the divisors come in pairs, so sort if you need them in order.
            - All n up to N: the harmonic loop above, O(N log N).
            - Many large n: factorise (SPF or Pollard's rho) and generate divisors from the prime powers; even n ≤ 10¹⁸ has at most 103680 of them.

            ### Floor sums proper
            `Σ_{i=0..n−1} ⌊(a·i + b)/m⌋` has a Euclid-like O(log m) algorithm (AtCoder Library's `floor_sum`): reduce a and b mod m, then swap the roles of a and m, much as Euclid swaps a and b. It counts lattice points under a line and appears in problems about sums of `(a·i + b) mod m`.

            Use it when: n is up to 10¹² and the formula has ⌊n/i⌋ in it, when you loop over multiples, or when your division might see negative numbers.
        """),
        interview=[
            card("Why does ⌊n/i⌋ take only O(√n) distinct values?",
                 "For i ≤ √n there are at most √n choices of i; for i > √n the value ⌊n/i⌋ is below √n. So at most 2√n values in total.",
                 twists=["Given l, what is the largest r with ⌊n/r⌋ = ⌊n/l⌋? Prove it."]),
            card("Compute Σ_{i=1..n} ⌊n/i⌋ for n = 10¹².",
                 "Walk the blocks: q = n / l, r = n / q, add q·(r − l + 1), set l = r + 1. About 2·10⁶ iterations instead of 10¹².",
                 twists=["What does this sum count, in terms of divisors?"]),
            card("What is the complexity of looping over all multiples of every i from 1 to n?",
                 "O(n log n), because n/1 + n/2 + ... + n/n = n·Hₙ ≈ n ln n. For n = 10⁶ that's about 1.4·10⁷ steps.",
                 twists=["Is it still O(n log n) if you only loop over multiples of primes?"]),
            card("What does `-7 / 2` give in C++, and how do you compute a true floor?",
                 "−3: C++ truncates toward zero. A floor needs a correction when there is a remainder and the signs differ: a / b − (a % b != 0 && (a < 0) != (b < 0)).",
                 twists=["Is `(a + b - 1) / b` a correct ceiling for a = −8, b = 2?"], trap=True),
        ],
        checks=[
            predict("""
                long long n = 10;
                for (long long l = 1, r; l <= n; l = r + 1) {
                    long long q = n / l;
                    r = n / q;
                    cout << l << "-" << r << ":" << q << " ";
                }
                cout << "\\n";
                """, ["1-1:10 2-2:5 3-3:3 4-5:2 6-10:1", "1-1:10 2-2:5 3-3:3 4-4:2 5-10:1", "1-10:1", "1-2:10 3-4:5 5-10:1"], 0,
                    "⌊10/i⌋ is 10, 5, 3, 2, 2, 1, 1, 1, 1, 1: five blocks, with r = n / q marking where each ends."),
            predict("""
                long long n = 10, blocks = 0, divs = 0;
                for (long long l = 1, r; l <= n; l = r + 1) {
                    long long q = n / l;
                    r = n / q;
                    blocks += q * (r - l + 1);
                }
                for (int k = 1; k <= n; k++)
                    for (int d = 1; d <= k; d++) divs += (k % d == 0);
                cout << blocks << " " << divs << "\\n";
                """, ["27 27", "27 10", "55 27", "10 27"], 0,
                    "Σ ⌊n/i⌋ counts the pairs (i, multiple of i ≤ n), which is the total number of divisors of 1..10."),
            predict("""
                long long n = 10, s = 0;
                for (long long l = 1, r; l <= n; l = r + 1) {
                    long long q = n / l;
                    r = n / q;
                    s += q * (l + r) * (r - l + 1) / 2;
                }
                cout << s << "\\n";
                """, ["87", "55", "27", "100"], 0,
                    "Σ i·⌊n/i⌋ = σ(1) + ... + σ(10) = 1 + 3 + 4 + 7 + 6 + 12 + 8 + 15 + 13 + 18 = 87."),
            predict("""
                auto floorDiv = [](long long a, long long b) {
                    return a / b - ((a % b != 0) && ((a < 0) != (b < 0)));
                };
                cout << -7 / 2 << " " << -7 % 2 << " " << floorDiv(-7, 2) << " " << floorDiv(7, 2) << "\\n";
                """, ["-3 -1 -4 3", "-4 1 -4 3", "-3 1 -4 3", "-3 -1 -3 3"], 0,
                    "C++ truncates toward zero (−3) and the remainder keeps the dividend's sign (−1). The correction gives the true floor −4."),
            predict("""
                int n = 1000;
                long long steps = 0;
                for (int i = 1; i <= n; i++)
                    for (int j = i; j <= n; j += i) steps++;
                cout << steps << "\\n";
                """, ["7069", "1000", "500500", "6908"], 0,
                    "The inner loop runs ⌊1000/i⌋ times, for a total of 7069: close to n ln n ≈ 6908, nowhere near n² / 2."),
            review("An AI lists the divisors of n. For n = 36 the output has a repeated value. Which line?", """
                vector<long long> divs;
                for (long long i = 1; i * i <= n; i++)
                    if (n % i == 0) {
                        divs.push_back(i);
                        divs.push_back(n / i);
                    }
                sort(divs.begin(), divs.end());
                """, ["Line 5: when i * i == n, n / i equals i and 6 is added twice; guard with `if (i != n / i)`",
                      "Line 2: the loop should run to n / 2", "Line 7: sorting changes the divisors", "Nothing is wrong"], 0,
                   "For perfect squares the root pairs with itself. Duplicates break divisor counts and sums."),
            review("An AI computes ceil(a / b) for a binary search where a can be negative (b > 0). What's wrong?", """
                long long ceilDiv(long long a, long long b) {
                    return (a + b - 1) / b;
                }
                // used with a in [-10^9, 10^9], b in [1, 10^9]
                """, ["Line 2: for negative a, truncation already rounds up, so the + b − 1 overshoots (a = −8, b = 2 gives −3, not −4)",
                      "Line 2: a + b − 1 overflows long long", "Line 2: should be (a − b + 1) / b", "Nothing is wrong"], 0,
                   "The trick assumes truncation equals floor, which is false for negative a. Use a sign-aware ceilDiv."),
            concept("What is the largest number of distinct values ⌊n/i⌋ can take for i = 1..n?",
                    ["About 2√n", "About n / 2", "About log n", "About √n / 2"], 0,
                    "At most √n from small i and at most √n from large i."),
            concept("What is the total cost of `for i in 1..n: for j in multiples of i up to n: work(j)` with O(1) work?",
                    ["O(n log n)", "O(n²)", "O(n √n)", "O(n)"], 0,
                    "n/1 + n/2 + ... + n/n is n times the harmonic number Hₙ ≈ ln n."),
            scenario("You must output Σ_{i=1..n} (n mod i) for n ≤ 10¹², modulo 10⁹+7. How?",
                     ["Write n mod i = n − i·⌊n/i⌋, then sum i·⌊n/i⌋ over floor blocks in O(√n)", "Loop i from 1 to n",
                      "Use matrix exponentiation", "Precompute n mod i for all i in a table"], 0,
                     "n·n − Σ i·⌊n/i⌋, and the second sum is an arithmetic series in each block. Reduce the block sums modulo the prime to avoid overflow."),
            fill("Fill in the end of the block (prints 27 = Σ ⌊10/i⌋).", """
                long long n = 10, total = 0;
                for (long long l = 1, r; l <= n; l = r + 1) {
                    long long q = n / l;
                    r = ____;
                    total += q * (r - l + 1);
                }
                cout << total << "\\n";
                """, ["n / q", "n / l", "l + q - 1", "q"], 0,
                 "The largest i with ⌊n/i⌋ = q is ⌊n/q⌋. `n / l` is the value, not the end of the block.", expect="27"),
            order("Put the lines in order: count the distinct values of ⌊n/i⌋ for n = 100 (prints 19).", [
                "long long n = 100;",
                "int distinct = 0;",
                "for (long long l = 1, r; l <= n; l = r + 1) {",
                "    r = n / (n / l);",
                "    distinct++;",
                "}",
                "cout << distinct << \"\\n\";",
            ], "Each block is one distinct value; the loop jumps from block to block.", expect="19"),
        ],
        hook=hook(
            "Share ₹100 equally among i friends for every i from 1 to 100: from 51 friends onwards, everyone gets ₹1, so you can hand over that whole range in one go. Floor blocks are those groups of i where the share doesn't change.",
            "⌊n/i⌋ has at most 2√n values; jump with r = n / (n / l).",
        ),
    ),
    # ------------------------------------------------------------------ bits
    topic(
        "cp-math-bits", "Bitwise mathematics", "interview", 3, 5, 28,
        covers=[
            "XOR properties, XOR of 1..n, and prefix XOR for range queries",
            "AND and OR over a range of consecutive integers, and over subarrays",
            "Bit-by-bit counting arguments",
            "Maximum XOR pair with a binary trie",
            "Sums of XOR (and AND, OR) over all pairs",
            "Lowbit tricks: x & -x, x & (x − 1), builtins and submask enumeration",
        ],
        brief=md("""
            - XOR is addition without carry: `a ^ a = 0`, `a ^ 0 = a`, in any order.
            - **Prefix XOR:** `xor(l..r) = p[r + 1] ^ p[l]`. XOR of `1..n` follows n mod 4: `n, 1, n + 1, 0`.
            - AND of every integer in `[l, r]` is the common binary prefix of l and r; OR is that prefix followed by all ones.
            - **Bit by bit:** bits don't interact in XOR/AND/OR, so count per bit. Sum of XOR over all pairs = `Σ_b cnt1 · cnt0 · 2ᵇ`.
            - **Max XOR pair:** a binary trie from the top bit; walk toward the opposite bit. O(n · bits).
            - `x & -x` is the lowest set bit; `x & (x − 1)` clears it. `__builtin_popcount`, `__builtin_ctz`, C++20 `std::popcount`.
            - **Trap:** `x & 1 == 0` means `x & (1 == 0)`; `==` binds tighter than `&`. Write `(x & 1) == 0`.
        """),
        deep=md("""
            ### XOR facts that solve problems
            XOR is associative and commutative, 0 is its identity, and every value is its own inverse. Consequences:
            - XOR of a list where every value appears twice except one is that one value.
            - `a + b = (a ^ b) + 2·(a & b)`: XOR is the sum without carries, AND marks where carries happen. Given a sum and an XOR, this tells you whether a pair exists: `s − x` must be non-negative and even, and `(s − x)/2` must share no bits with x.
            - XOR of 1..n repeats every 4: for n mod 4 = 0, 1, 2, 3 it is n, 1, n + 1, 0.

            **Prefix XOR** works like prefix sums because XOR undoes itself: with `p[0] = 0` and `p[i + 1] = p[i] ^ a[i]`, the XOR of `a[l..r]` is `p[r + 1] ^ p[l]`. Counting subarrays with XOR equal to k is then "count pairs of prefixes with `p[j] ^ p[i] = k`": walk j, look up how many earlier prefixes equal `p[j] ^ k` in a hash map.

            ### AND and OR over ranges
            For consecutive integers l..r, any bit below the highest bit where l and r differ takes both values somewhere in the range. So the AND keeps only the common prefix, and the OR is the common prefix followed by all ones:

            ```cpp
            long long rangeAnd(long long l, long long r) {
                while (r > l) r &= r - 1;      // clear low bits until r drops to the prefix
                return r;
            }
            // rangeAnd(12, 15) = 12, rangeAnd(5, 7) = 4, rangeAnd(7, 8) = 0
            ```

            For an arbitrary array, the AND (or OR) of subarrays ending at a fixed index changes at most once per bit as the left end moves left, because bits can only be lost (AND) or gained (OR). That gives at most ~30 distinct values per right end, the same trick as distinct gcds, and an O(n log A) count of subarrays with OR ≥ k or AND = k.

            ### Counting bit by bit
            The XOR of a pair has bit b set exactly when one number has it and the other doesn't. If `c` of the n numbers have bit b, there are `c · (n − c)` such pairs, each adding 2ᵇ:

            ```cpp
            long long pairXorSum(const vector<int>& a) {
                long long n = a.size(), ans = 0;
                for (int b = 0; b < 30; b++) {
                    long long c = 0;
                    for (int x : a) c += x >> b & 1;
                    ans += c * (n - c) * (1LL << b);
                }
                return ans;
            }
            // {1, 2, 3, 4} gives 24 = 3 + 2 + 5 + 1 + 6 + 7
            ```

            AND over pairs uses `C(c, 2)` per bit; OR over pairs is all pairs minus pairs where neither has the bit, `C(n, 2) − C(n − c, 2)`. Over subarrays, track prefix parities per bit: the XOR of a subarray has bit b set when the two prefix parities differ.

            ### Maximum XOR pair: the binary trie
            Insert every number into a trie keyed by bits from the highest down. To find the best partner for x, walk down and at each level prefer the child with the opposite bit; a higher bit always beats all lower bits together, so greedy is optimal. O(n · B) for B bits. The same trie answers "max XOR of a subarray" (insert prefix XORs) and, with counts in nodes, "how many pairs have XOR < k". A sort-free alternative builds the answer bit by bit with a hash set of prefixes, also O(n · B).

            ### Lowbit tricks and builtins
            | expression | meaning | x = 12 (1100) |
            |---|---|---|
            | `x & -x` | lowest set bit | 4 |
            | `x & (x - 1)` | clear lowest set bit | 8 |
            | `__builtin_popcount(x)` | number of set bits | 2 |
            | `__builtin_ctz(x)` | trailing zeros (x ≠ 0) | 2 |
            | `31 - __builtin_clz(x)` | index of the highest set bit | 3 |

            Use the `ll` versions (`__builtin_popcountll`) for 64-bit values; C++20 `<bit>` has `std::popcount`, `std::countr_zero` and `std::bit_width` for unsigned types. `x & -x` is the step a Fenwick tree takes. `ctz`/`clz` of 0 are undefined, so guard them.

            **Submasks:** `for (int s = m; s > 0; s = (s - 1) & m)` visits every non-empty submask of m. Over all masks of n bits that totals 3ⁿ steps, the standard cost of "DP over subsets of subsets".

            ### Shifts and sizes
            `1 << 40` is an int shift: undefined. Write `1LL << 40`. Shifting a negative number left is also a trap; keep masks unsigned or non-negative.

            Use it when: the statement says XOR, AND or OR, values look like up to 2³⁰, or you need "sum over all pairs" of a bitwise operation.
        """),
        interview=[
            card("Every number in an array appears twice except one. Find it in O(n) time and O(1) memory.",
                 "XOR everything: pairs cancel because a ^ a = 0, and 0 ^ x = x, leaving the single value.",
                 twists=["Now two numbers appear once. How does the lowest set bit of their XOR split the array?"]),
            card("How do you compute the sum of a[i] XOR a[j] over all pairs in O(n · bits)?",
                 "Per bit b, count c numbers with that bit set; c·(n − c) pairs differ there, each adding 2ᵇ. Sum over bits.",
                 twists=["What changes for the sum of AND over all pairs? And over all subarrays?"]),
            card("Find the maximum XOR of two numbers in an array of 10⁵ values below 2³⁰.",
                 "Insert all values into a binary trie from bit 29 down; for each value walk down choosing the opposite bit when that child exists. O(n · 30).",
                 twists=["How do you get the maximum XOR of a subarray instead?"]),
            card("What is the AND of all integers from l to r?",
                 "The common binary prefix of l and r, with zeros below. Clear r's lowest bit while r > l, or shift both right until equal and shift back.",
                 twists=["And the OR of all integers from l to r?"]),
            card("What do `x & -x` and `x & (x - 1)` do, and where are they used?",
                 "The first isolates the lowest set bit (Fenwick trees step by it); the second clears it (counting bits in a loop, checking powers of two with `x && !(x & (x − 1))`).",
                 twists=["Why does `x & -x` work? Think of two's complement."]),
            card("What does `if (x & 1 == 0)` do in C++?",
                 "It parses as `x & (1 == 0)`, which is `x & 0`, always false. Bitwise operators bind looser than comparisons, so parenthesise: `(x & 1) == 0`.",
                 twists=["Is `a ^ b > 0` safe to write?"], trap=True),
        ],
        checks=[
            predict("""
                auto xorUpTo = [](long long n) {
                    switch (n % 4) {
                        case 0: return n;
                        case 1: return 1LL;
                        case 2: return n + 1;
                        default: return 0LL;
                    }
                };
                long long brute = 0;
                for (int i = 1; i <= 7; i++) brute ^= i;
                cout << xorUpTo(5) << " " << xorUpTo(6) << " " << xorUpTo(7) << " " << brute << " " << xorUpTo(8) << "\\n";
                """, ["1 7 0 0 8", "5 6 7 0 8", "1 7 0 7 8", "1 7 0 0 0"], 0,
                    "The period-4 pattern n, 1, n + 1, 0 gives 1, 7, 0 and 8, and the brute-force XOR of 1..7 agrees: 0."),
            predict("""
                auto rangeAnd = [](long long l, long long r) {
                    while (r > l) r &= r - 1;
                    return r;
                };
                cout << rangeAnd(12, 15) << " " << rangeAnd(5, 7) << " " << rangeAnd(7, 8) << "\\n";
                """, ["12 4 0", "15 7 8", "12 5 0", "0 4 0"], 0,
                    "12..15 share the prefix 11xx; 5..7 share 1xx; 7 = 0111 and 8 = 1000 share nothing."),
            predict("""
                vector<int> a{8, 1, 2, 12, 7, 6};
                vector<array<int, 2>> t(1, {0, 0});
                auto insert = [&](int x) {
                    int u = 0;
                    for (int b = 29; b >= 0; b--) {
                        int c = x >> b & 1;
                        if (!t[u][c]) { t[u][c] = t.size(); t.push_back({0, 0}); }
                        u = t[u][c];
                    }
                };
                auto best = [&](int x) {
                    int u = 0, r = 0;
                    for (int b = 29; b >= 0; b--) {
                        int c = x >> b & 1;
                        if (t[u][c ^ 1]) { r |= 1 << b; u = t[u][c ^ 1]; } else u = t[u][c];
                    }
                    return r;
                };
                int ans = 0;
                for (int x : a) { insert(x); ans = max(ans, best(x)); }
                cout << ans << "\\n";
                """, ["15", "14", "13", "12"], 0,
                    "8 ^ 7 = 1000 ^ 0111 = 1111. Inserting before querying means each x is compared with itself too, which only adds 0."),
            predict("""
                int x = 12;
                cout << (x & -x) << " " << (x & (x - 1)) << " " << __builtin_popcount(x) << " " << __builtin_ctz(x) << "\\n";
                """, ["4 8 2 2", "8 4 2 2", "4 8 2 3", "4 11 2 2"], 0,
                    "12 = 1100: lowest set bit 4, clearing it leaves 8, two set bits, two trailing zeros."),
            review("An AI counts the even numbers in an array, but the count is always 0. Which line is wrong?", """
                int even = 0;
                for (int x : a)
                    if (x & 1 == 0) even++;
                cout << even << "\\n";
                """, ["Line 3: `==` binds tighter than `&`, so it tests `x & (1 == 0)`, which is always 0", "Line 2: x should be unsigned",
                      "Line 3: should be `x | 1`", "Nothing is wrong"], 0,
                   "Write `(x & 1) == 0`. Compilers warn about this with -Wall (-Wparentheses), one more reason to compile with warnings."),
            review("An AI builds masks for values up to 2⁴⁰. Some checks give wrong answers. Why?", """
                long long mask = 0;
                for (int b : bits) mask |= 1 << b;      // b can be up to 40
                if (value & (1 << 35)) cout << "set\\n";
                """, ["Lines 2-3: `1 << b` is an int shift, undefined for b ≥ 31; write `1LL << b`", "Line 1: mask must be int",
                      "Line 2: `|=` should be `^=`", "Nothing is wrong"], 0,
                   "The literal 1 is an int, so the shift is done in 32 bits. Shifting by 31 or more is undefined, and the result never reaches the high bits."),
            concept("How do you count subarrays whose XOR equals k in O(n)?",
                    ["Walk prefix XORs p; at each j add the number of earlier prefixes equal to p ^ k, using a hash map",
                     "Two pointers, since XOR only grows", "Sort the array and binary search", "A trie of the values"], 0,
                    "xor(l..r) = p[r + 1] ^ p[l] = k means p[l] = p[r + 1] ^ k. XOR isn't monotonic, so two pointers fail."),
            concept("What is the OR of all integers from 5 to 9?",
                    ["15", "13", "9", "5"], 0,
                    "5 = 0101 and 9 = 1001 first differ at bit 3 and share no bits above it, so every bit from 3 down appears somewhere: 1111 = 15."),
            scenario("You need the sum of (a[l] ^ ... ^ a[r]) over all subarrays of a 2·10⁵ array of values < 2³⁰. What's the approach?",
                     ["For each bit, count pairs of prefixes with different parity of that bit; add count · 2ᵇ", "Enumerate all subarrays",
                      "A trie of the values", "Sort and use two pointers"], 0,
                     "A subarray's XOR has bit b set when its two prefix XORs differ at b. With c prefixes having the bit, there are c·(n + 1 − c) such pairs."),
            scenario("An interviewer asks for the maximum XOR of any subarray of 10⁵ numbers. What do you say?",
                     ["Insert prefix XORs into a binary trie and query each new prefix against the earlier ones: O(n · bits)",
                      "Kadane's algorithm with XOR in place of +", "Sort the numbers", "XOR of the whole array is always the maximum"], 0,
                     "Subarray XOR is a pair of prefixes, so it becomes the maximum XOR pair problem. Kadane needs + to be monotone in a way XOR isn't."),
            fill("Fill in the number of pairs that differ in bit b (prints 24 for {1, 2, 3, 4}).", """
                vector<int> a{1, 2, 3, 4};
                long long n = a.size(), ans = 0;
                for (int b = 0; b < 30; b++) {
                    long long cnt1 = 0;
                    for (int x : a) cnt1 += x >> b & 1;
                    long long cnt0 = n - cnt1;
                    ans += (____) * (1LL << b);
                }
                cout << ans << "\\n";
                """, ["cnt1 * cnt0", "cnt1 * cnt1", "cnt1 + cnt0", "cnt1"], 0,
                 "A pair's XOR has bit b exactly when one has it and the other doesn't: cnt1 · cnt0 pairs.", expect="24"),
            order("Put the lines in order: answer range-XOR queries with prefix XOR (prints `4 5`).", [
                "vector<int> a{5, 1, 7, 2, 4};",
                "vector<int> p(a.size() + 1, 0);",
                "for (size_t i = 0; i < a.size(); i++) p[i + 1] = p[i] ^ a[i];",
                "auto query = [&](int l, int r) { return p[r + 1] ^ p[l]; };",
                "cout << query(1, 3) << \" \" << query(0, 4) << \"\\n\";",
            ], "Build the prefix array first; then each query is two lookups. 1 ^ 7 ^ 2 = 4, and the whole array XORs to 5.", expect="4 5"),
        ],
        hook=hook(
            "XOR is a light switch on each bit: flip it twice and you're back where you started. That's why pairs vanish, prefixes undo each other, and each switch can be studied on its own.",
            "Bits are independent: count per bit, use the trie for max XOR, and parenthesise every &.",
        ),
    ),
    # ------------------------------------------------------------------ linear algebra
    topic(
        "cp-math-linear", "Gaussian elimination and the XOR basis", "mastery", 2, 6, 32,
        covers=[
            "Solving linear systems with Gaussian elimination, pivoting and eps",
            "Elimination mod p with inverses, and over GF(2) with bitsets",
            "Rank and determinant from elimination (and the matrix-tree theorem)",
            "Linear basis over GF(2): inserting numbers into an XOR basis",
            "Maximum subset XOR, representability, and counting distinct subset XORs",
        ],
        brief=md("""
            - **Gaussian elimination** solves n equations in n unknowns in O(n³): pick a pivot, clear the column in other rows, repeat.
            - With doubles, choose the largest |value| as pivot (partial pivoting) and treat |x| < 1e-9 as zero.
            - **Mod p** it's exact: divide by multiplying with the pivot's inverse. Over **GF(2)** subtraction is XOR, and a `bitset` row makes it O(n³/64).
            - **Rank** = number of pivots. **Determinant** = product of pivots, negated once per row swap.
            - An **XOR basis** keeps at most one number per leading bit. Insert x by XOR-ing away its high bits with basis entries; if it becomes 0, it was already reachable.
            - **Max subset XOR:** go from the top bit, `best = max(best, best ^ basis[b])`.
            - A basis of size r reaches exactly `2^r` distinct XOR values.
            - **Trap:** forgetting the row swap, or skipping a zero pivot, gives garbage or divides by zero.
        """),
        deep=md("""
            ### Gaussian elimination
            Write the system as an augmented matrix `[A | b]`. For each column, choose a pivot row, swap it into place, and subtract multiples of it from the other rows so the column becomes zero everywhere else (Gauss-Jordan). Then each row reads `xᵢ = value`.

            ```cpp
            // x + y + z = 6, 2x - y + z = 3, x + 2y - z = 2
            vector<vector<double>> a = {{1, 1, 1, 6}, {2, -1, 1, 3}, {1, 2, -1, 2}};
            int n = 3;
            for (int c = 0; c < n; c++) {
                int piv = c;
                for (int r = c + 1; r < n; r++)
                    if (fabs(a[r][c]) > fabs(a[piv][c])) piv = r;   // partial pivoting
                swap(a[c], a[piv]);
                for (int r = 0; r < n; r++) if (r != c) {
                    double f = a[r][c] / a[c][c];
                    for (int k = c; k <= n; k++) a[r][k] -= f * a[c][k];
                }
            }
            // x = a[i][n] / a[i][i]: 1, 2, 3
            ```

            A general solver must handle a column with no usable pivot (all entries below the current row are 0): skip that column, which makes its variable **free**. After elimination, a row of all zeros with a non-zero right-hand side means **no solution**; otherwise free variables mean **infinitely many**. With doubles, "zero" means `fabs(x) < eps`, and partial pivoting keeps the errors small. Cost: on the order of n³ multiply-adds, so n = 500 is comfortable.

            ### Mod p and GF(2)
            Counting problems often need the system solved modulo a prime. The same algorithm works exactly: a pivot is any non-zero entry, and "divide by the pivot" becomes "multiply by its inverse". No eps, no precision loss.

            Over **GF(2)** (bits, arithmetic mod 2) addition and subtraction are both XOR, so a row operation is `row[r] ^= row[c]`. With `bitset<N>` rows, each operation handles 64 columns per machine word: n = 2000 takes about 2000³/64 ≈ 1.25·10⁸ word operations. Light-toggling puzzles ("pressing a switch flips it and its neighbours; can you turn everything off?") are exactly such systems.

            ### Rank and determinant
            The **rank** is the number of pivots found. The **determinant** of a square matrix is the product of the pivots with a sign flip for each row swap (adding a multiple of one row to another doesn't change it). If some column has no pivot, the determinant is 0.

            A notable use: by **Kirchhoff's matrix-tree theorem**, the number of spanning trees of a graph is the determinant of its Laplacian (degree matrix minus adjacency matrix) with one row and column removed. For a triangle the answer is 3; for the complete graph on n vertices it is nⁿ⁻² (Cayley).

            ### The XOR basis (linear basis over GF(2))
            Treat each number below 2⁶⁰ as a vector of 60 bits. A set of numbers spans all XORs of its subsets, and a **basis** of that span has at most 60 numbers. Keep `basis[b]` = a number whose highest set bit is b:

            ```cpp
            long long basis[60];                 // all zero at the start
            bool insert(long long x) {
                for (int b = 59; b >= 0; b--) {
                    if (!(x >> b & 1)) continue;
                    if (!basis[b]) { basis[b] = x; return true; }   // new direction
                    x ^= basis[b];                                  // clear bit b
                }
                return false;                    // x was already a XOR of earlier numbers
            }
            ```

            Each insert is O(60). Then:
            - **Maximum subset XOR:** `best = 0; for b from 59 down: best = max(best, best ^ basis[b])`. Taking basis[b] whenever it raises bit b is optimal because bit b outweighs all lower bits.
            - **Is x reachable?** Run the insert loop without storing; x is reachable if it reduces to 0.
            - **How many distinct values?** With r basis elements, exactly `2^r`. Each reachable value comes from `2^(n − r)` of the n numbers' subsets, which gives "number of subsets with XOR = x" for free.
            - **Minimum non-zero XOR, k-th smallest XOR:** first reduce the basis so each leading bit appears in only one element (eliminate upward); then the k-th smallest value is the XOR of the elements chosen by k's binary digits.

            For example, inserting 5, 3, 6, 7, 1 keeps 5, 3 and 1 (6 = 5 ^ 3, and 7 reduces to 1 first), so r = 3, there are 8 reachable values, and the maximum is 7.

            Bases can be **merged** by inserting one into the other in O(60²), which allows segment trees of bases, and a "prefix linear basis" (keeping the latest index for each bit) answers max subset XOR on any subarray [l, r] after one O(60·n) pass.

            Use it when: the problem is a system of equations (real, mod p or mod 2), asks for a determinant or count of spanning trees, or asks about XORs of subsets.
        """),
        interview=[
            card("How does Gaussian elimination decide whether a system has no solution or infinitely many?",
                 "After elimination, a row that is all zeros on the left but non-zero on the right means no solution. Otherwise, any column without a pivot is a free variable, giving infinitely many solutions (or p^free mod p, 2^free over GF(2)).",
                 twists=["Over GF(2), how many solutions does a consistent system with 3 free variables have?"]),
            card("Why use partial pivoting with floating point?",
                 "Dividing by a tiny pivot multiplies rounding errors (or divides by zero). Choosing the row with the largest absolute value in the column keeps the multipliers at most 1 in size and the result stable.",
                 twists=["Do you need pivoting choices beyond 'non-zero' when working mod p?"], trap=True),
            card("How do you compute a determinant modulo a prime?",
                 "Eliminate to upper-triangular form using modular inverses; the determinant is the product of the diagonal, times −1 for each row swap. O(n³).",
                 twists=["How does this count the spanning trees of a graph?"]),
            card("What is an XOR basis, and how do you build one?",
                 "A smallest set of numbers whose subset XORs reach the same values as the original set. Keep one number per leading bit; to insert x, XOR it with the basis number for each set bit from the top until it either finds an empty slot or becomes 0.",
                 twists=["Why can the basis never have more than 60 elements for 60-bit numbers?"]),
            card("Find the maximum XOR of any subset of 10⁵ numbers below 2⁶⁰.",
                 "Build the XOR basis (O(60) per insert), then greedily from the top bit take a basis element whenever it increases the current value. O(60·n) total.",
                 twists=["How many subsets reach that maximum?", "How is this different from the maximum XOR of a pair?"]),
        ],
        checks=[
            predict("""
                vector<vector<double>> a = {{1, 1, 1, 6}, {2, -1, 1, 3}, {1, 2, -1, 2}};
                int n = 3;
                for (int c = 0; c < n; c++) {
                    int piv = c;
                    for (int r = c + 1; r < n; r++) if (fabs(a[r][c]) > fabs(a[piv][c])) piv = r;
                    swap(a[c], a[piv]);
                    for (int r = 0; r < n; r++) if (r != c) {
                        double f = a[r][c] / a[c][c];
                        for (int k = c; k <= n; k++) a[r][k] -= f * a[c][k];
                    }
                }
                for (int i = 0; i < n; i++) cout << fixed << setprecision(2) << a[i][n] / a[i][i] << (i + 1 < n ? " " : "\\n");
                """, ["1.00 2.00 3.00", "3.00 2.00 1.00", "6.00 3.00 2.00", "1.00 1.00 1.00"], 0,
                    "x = 1, y = 2, z = 3 satisfies all three equations; Gauss-Jordan leaves a diagonal system."),
            predict("""
                const long long P = 1000000007;
                auto power = [&](long long a, long long e) {
                    long long r = 1;
                    while (e > 0) { if (e & 1) r = r * a % P; a = a * a % P; e >>= 1; }
                    return r;
                };
                auto elim = [&](vector<vector<long long>> a) {
                    int n = a.size(), m = a[0].size(), rank = 0;
                    long long det = 1;
                    for (int c = 0; c < m && rank < n; c++) {
                        int piv = -1;
                        for (int r = rank; r < n; r++) if (a[r][c] % P) { piv = r; break; }
                        if (piv == -1) { det = 0; continue; }
                        if (piv != rank) { swap(a[piv], a[rank]); det = (P - det) % P; }
                        det = det * a[rank][c] % P;
                        long long inv = power(a[rank][c], P - 2);
                        for (int r = rank + 1; r < n; r++) {
                            long long f = a[r][c] * inv % P;
                            for (int k = c; k < m; k++) a[r][k] = ((a[r][k] - f * a[rank][k]) % P + P) % P;
                        }
                        rank++;
                    }
                    if (rank < n) det = 0;
                    return pair{det, rank};
                };
                auto [d1, r1] = elim({{2, 1, 1}, {1, 3, 2}, {1, 0, 0}});
                auto [d2, r2] = elim({{1, 2, 3}, {2, 4, 6}, {1, 0, 1}});
                cout << d1 << " " << r1 << " " << d2 << " " << r2 << "\\n";
                """, ["1000000006 3 0 2", "1 3 0 2", "1000000006 3 0 3", "-1 3 0 2"], 0,
                    "The first determinant is −1, which is P − 1 modulo P. The second matrix has row 2 = 2 · row 1, so its rank is 2 and its determinant 0."),
            predict("""
                vector<int> basis(30, 0);
                int rank = 0;
                auto insert = [&](int x) {
                    for (int b = 29; b >= 0; b--) {
                        if (!(x >> b & 1)) continue;
                        if (!basis[b]) { basis[b] = x; rank++; return; }
                        x ^= basis[b];
                    }
                };
                for (int x : {5, 3, 6, 7, 1}) insert(x);
                int best = 0;
                for (int b = 29; b >= 0; b--) best = max(best, best ^ basis[b]);
                cout << rank << " " << best << " " << (1 << rank) << "\\n";
                """, ["3 7 8", "5 7 32", "3 6 8", "2 7 4"], 0,
                    "6 = 5 ^ 3 adds nothing; 7 reduces to 1 and adds bit 0; the final 1 is then redundant. Three basis elements reach 2³ = 8 values, the largest 7."),
            predict("""
                vector<int> basis(30, 0);
                auto insert = [&](int x) {
                    for (int b = 29; b >= 0; b--) {
                        if (!(x >> b & 1)) continue;
                        if (!basis[b]) { basis[b] = x; return; }
                        x ^= basis[b];
                    }
                };
                auto reachable = [&](int x) {
                    for (int b = 29; b >= 0; b--)
                        if (x >> b & 1) {
                            if (!basis[b]) return false;
                            x ^= basis[b];
                        }
                    return true;
                };
                insert(6); insert(12);
                cout << reachable(10) << reachable(9) << reachable(0) << reachable(12) << "\\n";
                """, ["1011", "1111", "0011", "1001"], 0,
                    "From {6, 12} you can make 0, 6, 12 and 6 ^ 12 = 10. 9 is odd, and both numbers are even, so it can't be made."),
            review("An AI wrote Gaussian elimination with doubles. It prints nan on some valid systems. Why?", """
                for (int c = 0; c < n; c++)
                    for (int r = 0; r < n; r++) if (r != c) {
                        double f = a[r][c] / a[c][c];
                        for (int k = c; k <= n; k++) a[r][k] -= f * a[c][k];
                    }
                """, ["No pivot search: if a[c][c] is 0 (say the first equation lacks x), it divides by zero; swap in the row with the largest |a[r][c]|",
                      "Line 2: r should start at c + 1", "Line 4: k should start at 0", "Nothing is wrong"], 0,
                   "The system x·0 + y = 1, x + y = 2 is fine, but this code divides by a[0][0] = 0. Partial pivoting also limits rounding error."),
            review("An AI takes the maximum subset XOR from a correctly built basis. The answer is sometimes too small. What's wrong?", """
                long long best = 0;
                for (int b = 0; b < 60; b++)
                    best = max(best, best ^ basis[b]);
                """, ["Line 2: the greedy must go from the highest bit down; going up, a later high element can flip lower bits already chosen",
                      "Line 1: best must start at basis[0]", "Line 3: should use + instead of ^", "Nothing is wrong"], 0,
                   "The greedy is only safe top-down: once bit b is decided, lower elements can't change it. Bottom-up, a high basis element can undo earlier low choices."),
            concept("Five numbers have an XOR basis of size 3. How many of their 2⁵ subsets have XOR equal to a given reachable value?",
                    ["4", "8", "1", "32"], 0,
                    "There are 2³ = 8 reachable values and the 32 subsets split evenly among them: 2⁵⁻³ = 4 each."),
            concept("What does elimination reveal when a row becomes `0 0 0 | 5`?",
                    ["The system has no solution", "There are infinitely many solutions", "The determinant is 5", "The rank is 4"], 0,
                    "That row says 0 = 5. Free variables (columns without pivots) are what create infinitely many solutions in a consistent system."),
            scenario("A puzzle has 1000 switches; pressing one toggles some of 1000 lamps. Can you turn all lamps off, and how?",
                     ["A system over GF(2): 1000 equations, solve with bitset rows in about 1000³/64 operations", "Try all 2¹⁰⁰⁰ press patterns",
                      "Greedy: press any switch that lights a lamp", "BFS over lamp states"], 0,
                     "Pressing a switch twice cancels, so each switch is pressed 0 or 1 times and each lamp's final state is a XOR of presses: linear algebra mod 2."),
            scenario("You need the number of spanning trees of a 300-vertex graph modulo 998244353. What do you use?",
                     ["Matrix-tree theorem: the determinant of the Laplacian with one row and column removed, by elimination mod p", "Enumerate spanning trees with DFS",
                      "Kruskal's algorithm", "Cayley's formula nⁿ⁻² for any graph"], 0,
                     "Kirchhoff's theorem turns counting into one O(n³) determinant. Cayley's formula holds only for complete graphs."),
            fill("Fill in the reduction step of the XOR basis insert (prints `2 6 4` for {6, 5, 3}).", """
                vector<int> basis(30, 0);
                int rank = 0;
                auto insert = [&](int x) {
                    for (int b = 29; b >= 0; b--) {
                        if (!(x >> b & 1)) continue;
                        if (!basis[b]) { basis[b] = x; rank++; return; }
                        x ^= ____;
                    }
                };
                for (int x : {6, 5, 3}) insert(x);
                int best = 0;
                for (int b = 29; b >= 0; b--) best = max(best, best ^ basis[b]);
                cout << rank << " " << best << " " << (1 << rank) << "\\n";
                """, ["basis[b]", "1 << b", "basis[0]", "x - 1"], 0,
                 "XOR-ing with the basis number clears bit b while keeping x inside the span. `1 << b` clears the bit but changes the value, so 3 wrongly becomes independent.",
                 expect="2 6 4"),
            order("Put the lines in order: count how many of {6, 5, 3, 12} are independent (prints 3).", [
                "vector<long long> basis(60, 0);",
                "auto insert = [&](long long x) {",
                "    for (int b = 59; b >= 0; b--) {",
                "        if (!(x >> b & 1)) continue;",
                "        if (!basis[b]) { basis[b] = x; return true; }",
                "        x ^= basis[b];",
                "    }",
                "    return false; };",
                "int r = 0; for (long long x : {6, 5, 3, 12}) r += insert(x); cout << r << \"\\n\";",
            ], "3 = 6 ^ 5 is dependent; 12 brings a new leading bit. The rank is 3.", expect="3"),
        ],
        hook=hook(
            "An XOR basis is a box of coloured filters: each new filter is kept only if it creates a shade the box couldn't already make. However many filters you are handed, at most 60 stay in the box, and they make every reachable shade.",
            "Pivot, clear the column, repeat; for XOR keep one number per leading bit.",
        ),
    ),
]

MEDIA = {
    "cp-math-primes": [
        diagram(
            "Factorising 360 with an SPF table",
            "Each step divides by spf[x], the smallest prime factor, so the factors come out in order in O(log x) steps.",
            [
                box("a", "x = 360", 0, 0, "spf = 2", "name"),
                box("b", "x = 180", 1, 0, "spf = 2", "plain"),
                box("c", "x = 90", 2, 0, "spf = 2", "plain"),
                box("d", "x = 45", 3, 0, "spf = 3", "plain"),
                box("e", "x = 15", 3, 1, "spf = 3", "plain"),
                box("f", "x = 5", 2, 1, "spf = 5", "plain"),
                box("g", "x = 1: stop", 1, 1, "360 = 2³ · 3² · 5", "accent"),
            ],
            [arrow("a", "b", "÷2"), arrow("b", "c", "÷2"), arrow("c", "d", "÷2"), arrow("d", "e", "÷3"),
             arrow("e", "f", "÷3"), arrow("f", "g", "÷5")],
        ),
    ],
    "cp-math-gcd": [
        diagram(
            "Extended Euclid on (240, 46)",
            "Going down, Euclid shrinks the pair. Coming back up, each level turns the answer below into x and y for its own pair.",
            [
                box("a", "(240, 46)", 0, 0, "x = -9, y = 47", "name"),
                box("b", "(46, 10)", 1, 0, "x = 2, y = -9", "plain"),
                box("c", "(10, 6)", 2, 0, "x = -1, y = 2", "plain"),
                box("d", "(6, 4)", 3, 0, "x = 1, y = -1", "plain"),
                box("e", "(4, 2)", 3, 1, "x = 0, y = 1", "plain"),
                box("f", "(2, 0)", 2, 1, "x = 1, y = 0: g = 2", "accent"),
                box("r", "240·(-9) + 46·47 = 2", 0, 1, "Bezout pair found", "object"),
            ],
            [arrow("a", "b", "mod"), arrow("b", "c", "mod"), arrow("c", "d", "mod"), arrow("d", "e", "mod"),
             arrow("e", "f", "mod"), arrow("f", "r", "back up", dashed=True)],
        ),
    ],
    "cp-math-combinatorics": [
        diagram(
            "Stars and bars: 10 laddoos, 3 cousins",
            "Lay the 10 identical items in a row and drop 2 dividers among the 12 positions. Each choice of positions is one way to share.",
            [
                box("s", "10 stars", 0, 0, "identical items", "name"),
                box("b", "2 bars", 0, 1, "k - 1 dividers", "name"),
                box("row", "12 positions", 1, 0, "stars and bars mixed", "plain"),
                box("ex", "**|***|*****", 2, 0, "means 2, 3, 5", "object"),
                box("ans", "C(12, 2) = 66", 3, 0, "C(n + k - 1, k - 1)", "accent"),
                box("one", "at least one each", 3, 1, "C(n - 1, k - 1) = 36", "muted"),
            ],
            [arrow("s", "row"), arrow("b", "row"), arrow("row", "ex"), arrow("ex", "ans"), arrow("ans", "one", "give 1 first", dashed=True)],
        ),
    ],
    "cp-math-advanced-nt": [
        diagram(
            "CRT: merging congruences two at a time",
            "Each merge keeps one residue modulo the lcm of the two moduli. Three clues give one answer below 105.",
            [
                box("a", "x ≡ 2 (mod 3)", 0, 0, None, "name"),
                box("b", "x ≡ 3 (mod 5)", 0, 1, None, "name"),
                box("ab", "x ≡ 8 (mod 15)", 1, 0, "ext(3, 5) gives the step", "plain"),
                box("c", "x ≡ 2 (mod 7)", 1, 1, None, "name"),
                box("abc", "x ≡ 23 (mod 105)", 2, 0, "unique below 105", "accent"),
                box("bad", "1 (mod 4), 2 (mod 6)", 2, 1, "parity clash: none", "muted"),
            ],
            [arrow("a", "ab"), arrow("b", "ab"), arrow("ab", "abc"), arrow("c", "abc")],
        ),
    ],
    "cp-math-matrix": [
        diagram(
            "One matrix step for Fibonacci",
            "The state vector holds the last two values. Multiplying by M shifts the window by one; M to the n shifts it by n.",
            [
                box("v0", "[F(n-1), F(n-2)]", 0, 0, "state now", "name"),
                box("m", "M = [[1, 1], [1, 0]]", 1, 0, "row 1 adds, row 2 copies", "accent"),
                box("v1", "[F(n), F(n-1)]", 2, 0, "next state", "name"),
                box("p", "M^n by squaring", 1, 1, "M, M^2, M^4, M^8 ...", "plain"),
                box("r", "F(10^18) mod p", 2, 1, "about 60 squarings", "object"),
            ],
            [arrow("v0", "m"), arrow("m", "v1"), arrow("m", "p", "repeat", dashed=True), arrow("p", "r")],
        ),
    ],
    "cp-math-floor": [
        diagram(
            "Blocks of equal ⌊10/i⌋",
            "Ten values of i collapse into five blocks. Each block starts at l and ends at r = n / (n / l).",
            [
                box("b1", "i = 1", 0, 0, "q = 10", "name"),
                box("b2", "i = 2", 1, 0, "q = 5", "name"),
                box("b3", "i = 3", 2, 0, "q = 3", "name"),
                box("b4", "i = 4..5", 3, 0, "q = 2", "accent"),
                box("b5", "i = 6..10", 4, 0, "q = 1", "accent"),
                box("sum", "Σ = 10+5+3+2·2+1·5", 2, 1, "= 27 in 5 steps", "object"),
            ],
            [arrow("b1", "b2"), arrow("b2", "b3"), arrow("b3", "b4"), arrow("b4", "b5"), arrow("b5", "sum", dashed=True)],
        ),
    ],
    "cp-math-bits": [
        diagram(
            "Max XOR: walking the trie for x = 8",
            "At each level take the child with the opposite bit if it exists. A higher bit is worth more than all lower bits together.",
            [
                box("x", "x = 8 = 1000", 0, 0, "query", "name"),
                box("b3", "bit 3: want 0", 1, 0, "0111 exists: take it", "accent"),
                box("b2", "bit 2: want 1", 2, 0, "taken", "accent"),
                box("b1", "bit 1: want 1", 3, 0, "taken", "accent"),
                box("b0", "bit 0: want 1", 4, 0, "taken", "accent"),
                box("r", "partner 7 = 0111", 4, 1, "8 ^ 7 = 15", "object"),
            ],
            [arrow("x", "b3"), arrow("b3", "b2"), arrow("b2", "b1"), arrow("b1", "b0"), arrow("b0", "r")],
        ),
    ],
    "cp-math-linear": [
        diagram(
            "Inserting 5, 3, 6, 7, 1 into an XOR basis",
            "Each number is reduced from its top bit down. It is kept only if it reaches an empty slot; otherwise it was already reachable.",
            [
                box("i5", "5 = 101", 0, 0, "slot 2 empty: keep", "accent"),
                box("i3", "3 = 011", 1, 0, "slot 1 empty: keep", "accent"),
                box("i6", "6 = 110", 2, 0, "^5 = 011, ^3 = 0", "muted"),
                box("i7", "7 = 111", 3, 0, "^5 = 010, ^3 = 001", "accent"),
                box("i1", "1 = 001", 4, 0, "^1 = 0: redundant", "muted"),
                box("b", "basis {5, 3, 1}", 2, 1, "rank 3: 8 values, max 7", "object"),
            ],
            [arrow("i5", "i3"), arrow("i3", "i6"), arrow("i6", "i7"), arrow("i7", "i1"), arrow("i1", "b", dashed=True)],
        ),
    ],
}
