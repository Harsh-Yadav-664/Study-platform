from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 13,
    "id": "algo-math",
    "title": "Maths for coding rounds",
    "goal": "Handle number theory, combinatorics and geometry that show up in coding rounds.",
}

TOPICS = [
    topic(
        "algo-math-number", "GCD, primes and modular arithmetic", "interview", 3, 5, 26,
        covers=[
            "Euclid's GCD and LCM (divide before multiplying)",
            "Sieve of Eratosthenes and its O(n log log n) cost",
            "Modular addition, subtraction and multiplication, and the 10⁹+7 convention",
            "Fast exponentiation by squaring",
            "Modular inverse: Fermat for a prime modulus, extended Euclid otherwise",
            "Integer overflow in each language: C++ UB, Java wraparound, Python big ints",
        ],
        brief=md("""
            - **Euclid:** `gcd(a, b) = gcd(b, a % b)`, stop when b is 0. O(log min(a, b)) steps.
            - **LCM:** `a / gcd(a, b) * b`. Divide first so the product doesn't overflow.
            - **Sieve of Eratosthenes:** cross out multiples of each prime from p² upward. O(n log log n) time, O(n) memory.
            - **Mod rules:** `(a + b) % m`, `(a * b) % m` can be reduced after every step. Subtraction needs `(a - b + m) % m` in C++ and Java.
            - **10⁹+7** is prime; a product of two residues fits in 64 bits.
            - **Fast power:** square the base and halve the exponent: O(log e) multiplications.
            - **Inverse:** for prime p, `a⁻¹ = a^(p-2) mod p`. Otherwise extended Euclid, and only if gcd(a, m) = 1.
            - **Trap:** `int a, b; (a * b) % MOD` in C++ or Java overflows before the `%`. Multiply in 64 bits.
        """),
        deep=md("""
            ### Euclid's algorithm
            Any common divisor of a and b also divides a − b, and so a % b. So `gcd(a, b) = gcd(b, a % b)`, and the numbers shrink fast: at least halving every two steps, so O(log min(a, b)).

            ```python
            def gcd(a, b):
                while b:
                    a, b = b, a % b
                return a
            # math.gcd and math.lcm do this for you (lcm needs 3.9+)
            ```

            ```cpp
            long long gcd_ll(long long a, long long b) {
                while (b) { long long t = a % b; a = b; b = t; }
                return a;
            }
            // C++17: std::gcd and std::lcm in <numeric>
            ```

            ```java
            static long gcd(long a, long b) {
                while (b != 0) { long t = a % b; a = b; b = t; }
                return a;
            }
            // No int gcd in java.lang.Math; BigInteger has gcd()
            ```

            **LCM** is `a / gcd(a, b) * b`. Writing `a * b / gcd` overflows sooner in C++ and Java. Useful facts: `gcd(a, 0) = a`, gcd of a whole array is a fold, and `gcd(a, b) * lcm(a, b) = a * b` for positive a, b.

            ### Sieve of Eratosthenes
            ```python
            def primes_upto(n):
                is_p = [True] * (n + 1)
                is_p[0:2] = [False, False]
                for i in range(2, int(n ** 0.5) + 1):
                    if is_p[i]:
                        for j in range(i * i, n + 1, i):   # smaller multiples were crossed already
                            is_p[j] = False
                return [i for i, ok in enumerate(is_p) if ok]
            ```

            Starting at i² matters: 2i, 3i, ... (i−1)i already have a smaller prime factor. The total work is n/2 + n/3 + n/5 + ... ≈ n log log n. Memory is the real limit: a `vector<bool>` or `bitset` of 10⁸ bits is 12.5 MB. For primes in a far range like [10¹², 10¹² + 10⁶], use a **segmented sieve**: sieve primes up to √R, then cross out their multiples inside the window only. A sieve that stores the **smallest prime factor** of each number lets you factorise any number up to n in O(log n).

            For one number, trial division up to √n is O(√n). Quant and hard rounds sometimes ask about Miller-Rabin, a fast primality test for 64-bit numbers; know that it exists and that it is deterministic for 64-bit inputs with a fixed set of bases.

            ### Modular arithmetic
            Answers that would be astronomically large are asked "modulo 10⁹+7". The rules:

            - `(a + b) mod m = ((a mod m) + (b mod m)) mod m`, and the same for `*`.
            - Subtraction can go negative. Python's `%` always returns a value in [0, m) for positive m; C++ and Java keep the sign of the left operand, so `-7 % 3` is `-1` there. Write `((a - b) % m + m) % m`.
            - **Division is not allowed** directly. Multiply by the modular inverse instead.

            Why 10⁹+7: it is prime (so inverses exist for everything except 0), `2 * (10⁹+7)` still fits in a signed 32-bit int, and `(10⁹+6)²` ≈ 10¹⁸ fits in a signed 64-bit integer (max ≈ 9.2·10¹⁸). 998244353 is the other common prime; it suits the number-theoretic transform.

            ### Fast exponentiation
            Write the exponent in binary. Square the base each step; multiply it into the answer when the current bit is 1.

            ```python
            def power(b, e, m):
                result = 1
                b %= m
                while e:
                    if e & 1:
                        result = result * b % m
                    b = b * b % m
                    e >>= 1
                return result
            # built in: pow(b, e, m)
            ```

            ```cpp
            long long power(long long b, long long e, long long m) {
                long long r = 1 % m;  b %= m;
                while (e) {
                    if (e & 1) r = r * b % m;
                    b = b * b % m;
                    e >>= 1;
                }
                return r;
            }
            ```

            ```java
            static long power(long b, long e, long m) {
                long r = 1 % m;  b %= m;
                while (e > 0) {
                    if ((e & 1) == 1) r = r * b % m;
                    b = b * b % m;
                    e >>= 1;
                }
                return r;
            }
            ```

            O(log e) multiplications: 2¹⁰⁰⁰⁰⁰⁰⁰⁰⁰ mod p takes about 30 steps. The same loop with matrices gives matrix exponentiation (next topics).

            ### Modular inverse
            x is the inverse of a mod m when `a * x % m == 1`. It exists only when gcd(a, m) = 1.

            - **Prime m (Fermat):** a^(m−1) ≡ 1, so a⁻¹ = a^(m−2) mod m. One `pow` call.
            - **Any m (extended Euclid):** find x, y with a·x + m·y = gcd(a, m); if the gcd is 1, x mod m is the inverse.
            - **Python 3.8+:** `pow(a, -1, m)` does it and raises `ValueError` when no inverse exists.

            ```python
            def ext_gcd(a, b):
                if b == 0:
                    return a, 1, 0
                g, x, y = ext_gcd(b, a % b)
                return g, y, x - (a // b) * y
            ```

            ### Overflow, language by language
            | language | int behaviour | what to do |
            |---|---|---|
            | C++ | signed overflow is **undefined behaviour** | use `long long`, cast before multiplying, `__int128` for 64×64 |
            | Java | `int`/`long` wrap around silently (defined) | use `long`, `Math.multiplyExact` to detect, `BigInteger` |
            | Python | `int` never overflows | big ints get slow; NumPy `int64` arrays do wrap |

            A classic C++ bug: `long long x = a * b;` with `int a, b` multiplies in `int` first. Write `1LL * a * b`.

            Use it when: an answer is "modulo 10⁹+7", a problem mentions divisibility, primes, LCM of cycles (when do two buses meet again?), or numbers too big for 64 bits.
        """),
        interview=[
            card("How does Euclid's algorithm work and what is its complexity?",
                 "It replaces (a, b) with (b, a % b) until b is 0; the last non-zero value is the GCD. The numbers at least halve every two steps, so it's O(log min(a, b)).",
                 twists=["Which pair of inputs makes Euclid take the most steps for its size?", "What is gcd(0, 0) in Python, and why is that a sensible convention?"]),
            card("Why do problems ask for the answer modulo 10⁹+7?",
                 "The true answer is too big for 64 bits. 10⁹+7 is prime, so every non-zero value has an inverse; the sum of two residues fits in a 32-bit int and the product of two fits in a 64-bit integer.",
                 twists=["What breaks if the modulus were 10¹⁸ instead?"]),
            card("How do you compute a modular inverse?",
                 "If the modulus p is prime, use Fermat: a^(p−2) mod p with fast power. For any modulus, use extended Euclid, which works only when gcd(a, m) = 1. Python's `pow(a, -1, m)` does this directly.",
                 twists=["Does 4 have an inverse modulo 10? Why not?", "You need inverses of 1..n mod p. Can you do better than n pow calls?"], trap=True),
            card("What's the time complexity of the sieve of Eratosthenes, and why start crossing at p²?",
                 "O(n log log n) time and O(n) memory. Multiples below p² have a smaller prime factor and were already crossed out.",
                 twists=["You need primes in [10¹², 10¹² + 10⁶]. What changes?"]),
            card("Your C++ code computes `(a * b) % MOD` with `int a, b` and gives negative numbers. Why?",
                 "The product overflows `int` before the `%` runs, which is undefined behaviour in C++ (and silent wraparound in Java). Multiply in 64 bits: `1LL * a * b % MOD`.",
                 twists=["Would `long long r = a * b % MOD;` fix it?"], trap=True),
            card("How do you compute xⁿ mod m for n up to 10¹⁸?",
                 "Exponentiation by squaring: square the base, halve the exponent, multiply in the base when the low bit is 1. About 60 multiplications for n ≈ 10¹⁸.",
                 twists=["Write it iteratively without recursion. What's the result when m is 1?"]),
        ],
        checks=[
            predict("""
                import math
                print(math.gcd(48, 18), math.lcm(48, 18))
                """, ["6 144", "6 864", "3 144", "18 48"], 0,
                    "gcd(48, 18) = 6 and lcm = 48 / 6 * 18 = 144."),
            predict("""
                cout << -7 % 3 << " " << ((-7 % 3) + 3) % 3 << "\\n";
                """, ["-1 2", "2 2", "-1 -1", "1 2"], 0,
                    "C++ `%` keeps the sign of the left operand. Adding m and taking `%` again gives the mathematical residue.", lang="cpp"),
            predict("""
                print(-7 % 3, pow(3, -1, 7), pow(2, 10, 1000))
                """, ["2 5 24", "-1 5 24", "2 0.333 24", "2 5 1024"], 0,
                    "Python's `%` is never negative for a positive modulus; 3 · 5 = 15 ≡ 1 (mod 7); 1024 mod 1000 = 24."),
            predict("""
                long long M = 1000000007;
                long long a = M - 1, b = M - 1;
                cout << a * b % M << "\\n";
                """, ["1", "0", "-1", "1000000006"], 0,
                    "(−1)·(−1) ≡ 1. The product ≈ 10¹⁸ still fits in `long long`, which is why 10⁹+7 is chosen.", lang="cpp"),
            predict("""
                int x = Integer.MAX_VALUE;
                x++;
                long y = (long) Integer.MAX_VALUE + 1;
                System.out.println(x + " " + y);
                """, ["-2147483648 2147483648", "2147483648 2147483648", "Error: ArithmeticException", "-2147483648 -2147483648"], 0,
                    "Java `int` arithmetic wraps silently. Widening to `long` before adding avoids it.", lang="java"),
            predict("""
                def primes_upto(n):
                    is_p = [True] * (n + 1)
                    is_p[0:2] = [False, False]
                    for i in range(2, int(n ** 0.5) + 1):
                        if is_p[i]:
                            for j in range(i * i, n + 1, i):
                                is_p[j] = False
                    return [i for i, ok in enumerate(is_p) if ok]

                ps = primes_upto(30)
                print(len(ps), ps[-1])
                """, ["10 29", "11 31", "10 30", "9 23"], 0,
                    "The primes up to 30 are 2, 3, 5, 7, 11, 13, 17, 19, 23, 29."),
            review("An AI wrote modular subtraction for a C++ hashing routine. What's wrong?", """
                const long long MOD = 1000000007;
                long long sub(long long a, long long b) {
                    return (a - b) % MOD;
                }
                """, ["Line 3: when a < b the result is negative; use ((a - b) % MOD + MOD) % MOD",
                      "Line 1: MOD should be an int", "Line 3: `%` is undefined for long long", "Nothing is wrong"], 0,
                     "In C++ and Java `%` keeps the sign of the left side. A negative residue later breaks comparisons and array indexing.", lang="cpp"),
            review("An AI wrote this to list all primes ≤ n. Which input shows the bug?", """
                def primes(n):
                    is_p = [True] * n
                    is_p[0] = is_p[1] = False
                    for i in range(2, int(n ** 0.5) + 1):
                        if is_p[i]:
                            for j in range(i * i, n, i):
                                is_p[j] = False
                    return [i for i in range(n) if is_p[i]]
                """, ["n = 7: the list has size n, so 7 itself is never reported", "n = 100: it starts crossing at i*i, missing composites",
                      "n = 10: the outer loop stops too early", "Nothing is wrong"], 0,
                     "The array covers 0..n−1, so 'primes ≤ n' misses n when n is prime. It also crashes for n < 2. Allocate n + 1."),
            concept("Which statement about modular inverses is true?",
                    ["a has an inverse mod m only if gcd(a, m) = 1", "a^(m−2) is the inverse for any modulus m",
                     "Every non-zero number has an inverse mod 10", "Inverses let you divide only in Python"], 0,
                    "Fermat's shortcut needs a prime modulus. For composite m, extended Euclid works when a and m are coprime."),
            scenario("A DP counts ways to climb stairs; the answer must be reported mod 10⁹+7. Your Python version is correct but slows down badly for n = 10⁶. Why?",
                     ["You only take `% MOD` at the end, so the numbers grow to hundreds of thousands of digits", "Python can't do DP",
                      "10⁹+7 isn't prime", "The list is too long for memory"], 0,
                     "Python ints don't overflow, but they get huge and slow. Reduce after every addition so every value stays below MOD."),
            fill("Fill in the condition so fast exponentiation prints 9 (3²⁰⁰ mod 13).", """
                def power(b, e, m):
                    result = 1
                    b %= m
                    while e:
                        if ____:
                            result = result * b % m
                        b = b * b % m
                        e >>= 1
                    return result

                print(power(3, 200, 13))
                """, ["e & 1", "e % 2 == 0", "e > 1", "b & 1"], 0,
                 "Multiply the current square in only when the exponent's lowest bit is 1.", expect="9"),
            order("Put the lines in order: iterative Euclid that prints 6.", [
                "def gcd(a, b):",
                "    while b:",
                "        a, b = b, a % b",
                "    return a",
                "print(gcd(48, 18))",
            ], "Loop while b is non-zero, replacing (a, b) with (b, a % b); return a.", expect="6"),
        ],
        hook=hook(
            "Modular arithmetic is a clock. After 12 the hands start again, so 9 hours after 7 o'clock is 4, not 16. Adding, multiplying and taking the clock reading can happen in any order; only division needs a special key, the inverse.",
            "Reduce after every step, fix negatives in C++ and Java, and divide by multiplying with the inverse.",
        ),
    ),
    topic(
        "algo-math-combinatorics", "Counting and probability basics", "interview", 2, 5, 26,
        covers=[
            "Permutations, combinations, repeats and stars and bars",
            "Pascal's triangle and nCr mod p with factorials and inverse factorials",
            "Pigeonhole principle",
            "Expected value basics and linearity of expectation",
            "Random sampling: reservoir sampling and the Fisher-Yates shuffle",
            "Catalan numbers and what they count",
        ],
        brief=md("""
            - **Permutations** (order matters): n!/(n−k)!. **Combinations** (order doesn't): C(n, k) = n!/(k!(n−k)!).
            - Arrangements with repeats: n!/(a!·b!·…). **Stars and bars:** n identical items into k boxes is C(n+k−1, k−1).
            - **Pascal:** C(n, k) = C(n−1, k−1) + C(n−1, k). An O(n²) table works for any modulus.
            - **nCr mod p** for many queries: precompute `fact` and `inv_fact` in O(n), then each query is O(1).
            - **Pigeonhole:** n+1 items in n boxes means some box holds two. It proves duplicates exist.
            - **Expected value** is the probability-weighted average. **Linearity:** E[X + Y] = E[X] + E[Y], even when X and Y depend on each other.
            - **Reservoir sampling** picks k items uniformly from a stream of unknown length in O(k) memory. **Fisher-Yates** shuffles uniformly in O(n).
            - **Catalan** 1, 1, 2, 5, 14, 42: balanced brackets, BST shapes, triangulations.
            - **Trap:** dividing reduced factorials, `fact[n] // (fact[k] * fact[n-k]) % MOD`. Multiply by inverses instead.
        """),
        deep=md("""
            ### Counting rules
            - **Product rule:** 4 shirts and 3 trousers make 12 outfits.
            - **Permutations:** ordered picks of k from n: n·(n−1)·…·(n−k+1) = n!/(n−k)!. Gold, silver and bronze from 8 runners is 8·7·6 = 336.
            - **Combinations:** unordered picks: C(n, k). A playing XI from a squad of 15 is C(15, 11) = 1365.
            - **Repeats:** arrangements of the letters of "BANANA" are 6!/(3!·2!) = 60.
            - **Stars and bars:** splitting ₹10 coins (identical) among 3 friends, zero allowed, is C(12, 2) = 66.
            - **Grid paths:** moving right r times and down d times in any order is C(r+d, r).

            ### Pascal's triangle and nCr mod p
            Every entry is the sum of the two above it: C(n, k) = C(n−1, k−1) + C(n−1, k). A table up to n = 5000 costs O(n²) and needs only addition, so it works for **any** modulus, even a non-prime one.

            For many queries with n up to 10⁶ and a prime modulus, precompute factorials and their inverses once:

            ```python
            MOD = 10**9 + 7
            N = 10**6
            fact = [1] * (N + 1)
            for i in range(1, N + 1):
                fact[i] = fact[i - 1] * i % MOD
            inv_fact = [1] * (N + 1)
            inv_fact[N] = pow(fact[N], MOD - 2, MOD)        # one Fermat inverse
            for i in range(N, 0, -1):
                inv_fact[i - 1] = inv_fact[i] * i % MOD     # walk down: 1/(i-1)! = i/i!

            def nCr(n, r):
                if r < 0 or r > n:
                    return 0
                return fact[n] * inv_fact[r] % MOD * inv_fact[n - r] % MOD
            ```

            O(N) setup and O(1) per query. If n can exceed the prime p (small p like 13), use **Lucas's theorem**, which splits n and r into base-p digits. For one exact value without a modulus, multiply step by step: `r = r * (n - k + i) // i` stays an integer at every step.

            ### Pigeonhole
            If you put more than n items into n boxes, one box gets at least two. Interview uses:

            - An array of n+1 integers, each in 1..n, must contain a duplicate (the idea behind cycle-finding on such arrays).
            - Among any 13 people, two share a birth month.
            - Prefix sums mod k: among n+1 prefix sums there are only k possible remainders, so with n ≥ k two match and the elements between them sum to a multiple of k.

            ### Expected value
            E[X] = Σ value × probability. A fair die averages 3.5. If each try succeeds with probability p, the expected number of tries is **1/p** (expected rolls to see a six: 6).

            **Linearity of expectation** is the quant-round superpower: split a hard count into indicator variables and add their expectations. Expected number of people who get their own hat back when n hats are shuffled: each person has chance 1/n, n people, so the answer is 1, for every n.

            **Coupon collector:** to see all n faces of a die, the k-th new face takes n/(n−k+1) expected rolls, so the total is n·(1 + 1/2 + … + 1/n). For a die that is 14.7 rolls.

            A classic twist: expected coin flips to see HH is 6, but HT is only 4. After an H, a failed HH attempt (HT) sends you back to the start, while a failed HT attempt (HH) still leaves you one H in hand.

            ### Random sampling
            **Fisher-Yates shuffle**, uniform over all n! orders:

            ```python
            import random
            def shuffle(a):
                for i in range(len(a) - 1, 0, -1):
                    j = random.randint(0, i)    # inclusive, only from the untouched part
                    a[i], a[j] = a[j], a[i]
            ```

            Picking `j` from the whole array every time gives nⁿ equally likely runs, which can't spread evenly over n! orders, so some orders come up more often.

            **Reservoir sampling** picks k items from a stream you see once, length unknown (a day's UPI transactions, a log file too big for memory):

            ```python
            def reservoir(stream, k):
                res = []
                for i, x in enumerate(stream):
                    if i < k:
                        res.append(x)
                    else:
                        j = random.randint(0, i)
                        if j < k:
                            res[j] = x
                return res
            ```

            Item i enters with probability k/(i+1) and survives each later step, and the product works out to exactly k/n for every item.

            ### Catalan numbers
            C₀..C₆ = 1, 1, 2, 5, 14, 42, 132. Formula C_n = C(2n, n)/(n+1), recurrence C_n = Σ C_j · C_(n−1−j). They count:

            - balanced strings of n pairs of brackets
            - structurally different BSTs with n keys
            - ways to triangulate a polygon with n+2 sides
            - monotone grid paths that never cross the diagonal

            If small answers come out 1, 2, 5, 14, suspect Catalan.

            Use it when: a problem says "how many ways", "probability", "expected", "random", or asks for a count modulo a prime.
        """),
        interview=[
            card("How do you answer many nCr mod p queries with n up to 10⁶?",
                 "Precompute fact[i] and inv_fact[i] in O(n): one Fermat inverse for fact[n], then walk down with inv_fact[i−1] = inv_fact[i]·i. Each query is fact[n]·inv_fact[r]·inv_fact[n−r] mod p, O(1).",
                 twists=["The modulus is 10⁹ (not prime). What still works?", "n is 10¹⁸ but p = 13. Which theorem helps?"]),
            card("How do you pick k random items from a stream whose length you don't know?",
                 "Reservoir sampling: keep the first k; for the i-th item (0-indexed), pick j uniformly in [0, i] and replace res[j] if j < k. Every item ends up chosen with probability k/n, in O(k) memory.",
                 twists=["Prove that the first item survives with probability k/n.", "How would you do it across 10 machines, each holding part of the stream?"]),
            card("What's wrong with shuffling by swapping each position with a random index from the whole array?",
                 "It produces nⁿ equally likely sequences, and nⁿ isn't divisible by n! for n ≥ 3, so some orders appear more often. Fisher-Yates picks j only from 0..i.",
                 twists=["For n = 3, how many swap sequences are there, and how many orders?"], trap=True),
            card("What is linearity of expectation and why is it useful?",
                 "E[X + Y] = E[X] + E[Y] always, even for dependent variables. Write a count as a sum of 0/1 indicators and add their probabilities; e.g. the expected number of fixed points in a random permutation is n · 1/n = 1.",
                 twists=["Expected number of coin flips to get HH vs HT. Why do they differ?"], trap=True),
            card("Where do Catalan numbers appear in interviews?",
                 "Counting balanced bracket strings, distinct BST shapes for n keys, polygon triangulations and paths that stay above the diagonal. C_n = C(2n, n)/(n+1); the sequence is 1, 1, 2, 5, 14, 42.",
                 twists=["How many distinct BSTs hold the keys 1..4?"]),
            card("State the pigeonhole principle and give a coding use.",
                 "More than n items in n boxes forces a box with two. An array of n+1 values in 1..n must contain a duplicate; among n+1 prefix sums mod n, two are equal, so some subarray sums to a multiple of n.",
                 twists=["What's the fewest socks you must pull from a drawer of 3 colours to guarantee a pair?"]),
        ],
        checks=[
            predict("""
                import math
                print(math.comb(5, 2), math.perm(5, 2))
                """, ["10 20", "20 10", "10 10", "20 20"], 0,
                    "Unordered pairs from 5: 10. Ordered pairs: 5·4 = 20."),
            predict("""
                row = [1]
                for _ in range(4):
                    row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
                print(row)
                """, ["[1, 4, 6, 4, 1]", "[1, 3, 3, 1]", "[1, 5, 10, 10, 5, 1]", "[1, 4, 4, 1]"], 0,
                    "Four steps from [1] give row 4 of Pascal's triangle: C(4, 0..4)."),
            predict("""
                MOD = 10**9 + 7
                N = 10
                fact = [1] * (N + 1)
                for i in range(1, N + 1):
                    fact[i] = fact[i - 1] * i % MOD
                inv = [1] * (N + 1)
                inv[N] = pow(fact[N], MOD - 2, MOD)
                for i in range(N, 0, -1):
                    inv[i - 1] = inv[i] * i % MOD
                print(fact[10] * inv[3] % MOD * inv[7] % MOD)
                """, ["120", "720", "3628800", "0"], 0,
                    "C(10, 3) = 120, computed with inverse factorials instead of division."),
            predict("""
                int n = 6;
                vector<long long> c(n, 0);
                c[0] = 1;
                for (int i = 1; i < n; i++)
                    for (int j = 0; j < i; j++) c[i] += c[j] * c[i - 1 - j];
                for (auto x : c) cout << x << " ";
                cout << "\\n";
                """, ["1 1 2 5 14 42", "1 2 3 4 5 6", "1 1 2 3 5 8", "1 2 5 14 42 132"], 0,
                    "Catalan recurrence: pick the root's left subtree size j, the right gets i−1−j.", lang="cpp"),
            predict("""
                int n = 50, k = 25;
                long r = 1;
                for (int i = 1; i <= k; i++) r = r * (n - k + i) / i;
                System.out.println(r);
                """, ["126410606437752", "Error: ArithmeticException", "0", "-126410606437752"], 0,
                    "After step i, r is C(n−k+i, i), so each division is exact and C(50, 25) fits in a `long`.", lang="java"),
            review("An AI wrote nCr mod p. Why does it give wrong answers for large n?", """
                MOD = 10**9 + 7
                fact = [1] * 200001
                for i in range(1, 200001):
                    fact[i] = fact[i - 1] * i % MOD

                def nCr(n, r):
                    return fact[n] // (fact[r] * fact[n - r]) % MOD
                """, ["Line 7: the factorials are already reduced, so integer division is meaningless; multiply by modular inverses",
                      "Line 4: should reduce only at the end", "Line 2: the table is too small", "Nothing is wrong"], 0,
                     "Once values are taken mod p, `//` no longer undoes multiplication. Use fact[n]·inv_fact[r]·inv_fact[n−r] mod p."),
            review("An AI wrote a shuffle for a quiz app's question order. What's the problem?", """
                import random
                def shuffle(qs):
                    n = len(qs)
                    for i in range(n):
                        j = random.randint(0, n - 1)
                        qs[i], qs[j] = qs[j], qs[i]
                """, ["Line 5: picking j from the whole list biases some orders; pick from 0..i (Fisher-Yates)",
                      "Line 5: randint excludes n − 1", "Line 6: the swap loses an element", "Nothing is wrong"], 0,
                     "nⁿ equally likely runs can't map evenly onto n! orders. Swap with an index from the not-yet-fixed part only."),
            concept("An array holds 101 integers, each between 1 and 100. Which is guaranteed?",
                    ["At least one value appears twice", "The array is sorted", "Every value from 1 to 100 appears", "The sum is 5050"], 0,
                    "101 items into 100 boxes: pigeonhole forces a repeat."),
            concept("You roll a fair die until a six shows. Expected number of rolls?",
                    ["6", "3.5", "5", "36"], 0,
                    "Each roll succeeds with p = 1/6, and the expected wait for a success is 1/p."),
            scenario("A payments team wants 1000 random transactions from today's stream for an audit. The stream is too big to store and its length isn't known until midnight. What do you use?",
                     ["Reservoir sampling with k = 1000", "Store everything, then shuffle", "Take the first 1000", "Take every 1000th transaction"], 0,
                     "Reservoir sampling keeps a uniform sample in O(k) memory without knowing n."),
            fill("Fill in the index so the Catalan DP prints `[1, 1, 2, 5, 14, 42]`.", """
                dp = [0] * 6
                dp[0] = 1
                for i in range(1, 6):
                    for j in range(i):
                        dp[i] += dp[j] * dp[____]
                print(dp)
                """, ["i - 1 - j", "i - j", "j - 1"], 0,
                 "With j nodes on the left and one root, the right side has i − 1 − j nodes.", expect="[1, 1, 2, 5, 14, 42]"),
            order("Put the lines in order: precompute factorials mod p, then print 10! mod p.", [
                "MOD = 10**9 + 7",
                "fact = [1] * 11",
                "for i in range(1, 11):",
                "    fact[i] = fact[i - 1] * i % MOD",
                "print(fact[10])",
            ], "Build each factorial from the previous one, reducing as you go.", expect="3628800"),
        ],
        hook=hook(
            "Picking a cricket XI is combinations (who plays); setting the batting order is permutations (who bats when). Reservoir sampling is a selector watching players walk past one at a time, swapping a squad spot with shrinking odds so everyone ends with the same chance.",
            "Order matters: permutation. It doesn't: combination. Mod p: inverse factorials.",
        ),
    ),
    topic(
        "algo-math-geometry", "Geometry and matrix tricks", "mastery", 2, 5, 28,
        covers=[
            "Points, squared distances and slopes, kept in integers",
            "Cross product, orientation and triangle or polygon area",
            "Points on a line, with gcd-reduced slope pairs (fractions) as hash keys",
            "Rectangle and interval overlap",
            "Matrix exponentiation for linear recurrences",
            "Spiral order, rotation and grid index maths",
        ],
        brief=md("""
            - Keep coordinates in **integers**. Compare **squared** distances, never `sqrt`, when you only need an order.
            - **Cross product** of AB and AC: `(bx−ax)(cy−ay) − (by−ay)(cx−ax)`. Positive: left turn (counter-clockwise). Negative: right turn. Zero: collinear.
            - Triangle area is |cross| / 2; the **shoelace** formula gives any simple polygon's area.
            - **Slopes as keys:** store `(dy/g, dx/g)` with g = gcd and a fixed sign, not a float. Floats collide and vertical lines divide by zero.
            - **Rectangles overlap** when `max(left) < min(right)` and `max(bottom) < min(top)`.
            - **Matrix power:** a k-term linear recurrence becomes a k×k matrix; the n-th term costs O(k³ log n).
            - **Rotate an n×n grid clockwise:** transpose, then reverse each row. Cell `(i, j)` goes to `(j, n−1−i)`.
            - **Trap:** using `<=` in overlap tests, so rectangles that only touch at an edge count as overlapping.
        """),
        deep=md("""
            ### Points and distances
            Coding-round geometry is mostly integer arithmetic. Squared distance `dx*dx + dy*dy` is exact and keeps the same order as the true distance, so "k closest points to the origin" never needs a square root. In C++ and Java, coordinates up to 10⁹ make `dx*dx` about 4·10¹⁸: use `long long` / `long`. Manhattan distance `|dx| + |dy|` suits grid moves; Chebyshev `max(|dx|, |dy|)` suits a king in chess.

            ### Cross product and orientation
            For points A, B, C:

            ```python
            def cross(a, b, c):
                return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            ```

            ```cpp
            long long cross(pair<long long,long long> a, pair<long long,long long> b, pair<long long,long long> c) {
                return (b.first - a.first) * (c.second - a.second) - (b.second - a.second) * (c.first - a.first);
            }
            ```

            ```java
            static long cross(long[] a, long[] b, long[] c) {
                return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
            }
            ```

            The sign answers "does the path A → B → C turn left?". From it you get:

            - **Collinearity:** cross is 0.
            - **Triangle area:** |cross| / 2, exact in integers if you keep it doubled.
            - **Polygon area (shoelace):** half the absolute sum of `x_i·y_(i+1) − x_(i+1)·y_i` around the polygon.
            - **Segment intersection:** segments AB and CD cross when C and D are on opposite sides of AB and A and B are on opposite sides of CD (handle zeros as collinear cases).
            - **Convex hull:** Andrew's monotone chain sorts points and keeps only left turns, O(n log n).

            ### Points on a line
            "Most points on one straight line" is the classic. Fix an anchor, compute the direction to every other point, and count equal directions in a hash map. The direction must be an exact key:

            ```python
            from math import gcd
            def direction(dx, dy):
                g = gcd(dx, dy)
                dx, dy = dx // g, dy // g
                if dx < 0 or (dx == 0 and dy < 0):   # one sign for both directions
                    dx, dy = -dx, -dy
                return (dx, dy)
            ```

            Floats fail twice: `dy / dx` crashes on vertical lines, and nearby slopes can round to the same double. The slopes 10⁹/(10⁹+1) and (10⁹+1)/(10⁹+2) are different numbers but equal as doubles. Also count duplicates of the anchor separately: they lie on every line through it. Total O(n²) time.

            ### Rectangle and interval overlap
            Two intervals [a1, a2) and [b1, b2) overlap when `max(a1, b1) < min(a2, b2)`. Rectangles are two intervals at once:

            ```python
            def overlap_area(r1, r2):          # (x1, y1, x2, y2), bottom-left and top-right
                w = min(r1[2], r2[2]) - max(r1[0], r2[0])
                h = min(r1[3], r2[3]) - max(r1[1], r2[1])
                return max(0, w) * max(0, h)
            ```

            Decide with the interviewer whether touching edges count; it flips `<` to `<=`. The union of two rectangles is area1 + area2 − overlap.

            ### Matrix exponentiation
            Fibonacci as a matrix: `[F(n+1), F(n)] = [[1, 1], [1, 0]] · [F(n), F(n−1)]`. So F(n) comes from the n-th power of a 2×2 matrix, computed with the same squaring loop as fast power: O(log n) matrix multiplications.

            ```python
            def mat_mult(A, B, m):
                return [[sum(A[i][k] * B[k][j] for k in range(len(B))) % m
                         for j in range(len(B[0]))] for i in range(len(A))]

            def mat_pow(M, e, m):
                R = [[int(i == j) for j in range(len(M))] for i in range(len(M))]   # identity
                while e:
                    if e & 1:
                        R = mat_mult(R, M, m)
                    M = mat_mult(M, M, m)
                    e >>= 1
                return R
            # F(n) mod m = mat_pow([[1, 1], [1, 0]], n, m)[0][1]
            ```

            Any recurrence `f(n) = c1·f(n−1) + … + ck·f(n−k)` uses a k×k matrix: O(k³ log n). Tribonacci for n = 10¹⁸ is a 3×3 matrix and about 60 squarings. The n-th power of a graph's adjacency matrix counts walks of length n between every pair of nodes.

            ### Spiral, rotation and index maths
            - **Flat index:** cell (r, c) in a grid with W columns is `r*W + c`; back again is `divmod(i, W)`. Handy for union-find on grids.
            - **Diagonals:** `r − c` is constant on one diagonal direction, `r + c` on the other (N-Queens checks).
            - **Rotate clockwise:** `new[j][n−1−i] = old[i][j]`. In place: transpose, then reverse each row. Counter-clockwise: transpose, then reverse each column.
            - **Spiral order:** keep four walls `top, bottom, left, right`; walk right, down, left, up, pulling a wall in after each side, and stop when the walls cross. Check `top <= bottom` and `left <= right` before the third and fourth sides or a single remaining row is printed twice.

            Use it when: points, lines, rectangles or grids appear, or a recurrence must be evaluated for n far beyond a loop's reach.
        """),
        interview=[
            card("How do you tell whether three points make a left turn, a right turn or are collinear?",
                 "Take the cross product of AB and AC: (bx−ax)(cy−ay) − (by−ay)(cx−ax). Positive means counter-clockwise (left), negative clockwise (right), zero collinear. It uses only integer arithmetic.",
                 twists=["How does the same formula give a triangle's area?", "Coordinates go up to 10⁹. Which type do you need in Java?"]),
            card("Find the maximum number of points on one line. How do you key the slopes?",
                 "For each anchor, reduce (dx, dy) by their gcd and fix the sign, then count equal pairs in a hash map; add duplicates of the anchor to every line. O(n²) time. Floats fail on vertical lines and on close slopes that round to the same double.",
                 twists=["Two points are identical. What happens in your code?", "Why is `dy / dx` as a dictionary key a bug even without vertical lines?"], trap=True),
            card("How do you check whether two axis-aligned rectangles overlap?",
                 "They overlap when max(left edges) < min(right edges) and max(bottom edges) < min(top edges). The overlap area is max(0, width) × max(0, height) of that intersection.",
                 twists=["Do rectangles that share only an edge overlap? How does your code change?"]),
            card("How would you compute the n-th Fibonacci number for n = 10¹⁸ modulo 10⁹+7?",
                 "Raise [[1, 1], [1, 0]] to the n-th power with exponentiation by squaring and read F(n) from the result: O(log n) 2×2 multiplications, each reduced mod p.",
                 twists=["f(n) = f(n−1) + 2·f(n−3). What matrix do you use and what's the cost?"]),
            card("How do you rotate an n×n matrix 90° clockwise in place?",
                 "Transpose it (swap a[i][j] with a[j][i] for j > i), then reverse each row. Each cell (i, j) ends at (j, n−1−i); O(n²) time, O(1) extra space.",
                 twists=["What about counter-clockwise, or a non-square matrix?"]),
        ],
        checks=[
            predict("""
                def cross(a, b, c):
                    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

                print(cross((0, 0), (4, 0), (0, 3)), cross((0, 0), (0, 3), (4, 0)), cross((0, 0), (1, 1), (5, 5)))
                """, ["12 -12 0", "-12 12 0", "12 12 0", "6 -6 0"], 0,
                    "Left turn is positive, right turn negative, collinear zero. 12 is twice the triangle's area of 6."),
            predict("""
                from fractions import Fraction
                a = 10**9
                print(a / (a + 1) == (a + 1) / (a + 2), Fraction(a, a + 1) == Fraction(a + 1, a + 2))
                """, ["True False", "False False", "True True", "False True"], 0,
                    "Two different slopes round to the same double. Exact fractions or gcd-reduced pairs keep them apart."),
            predict("""
                from math import gcd
                from collections import Counter

                def max_on_line(pts):
                    best = 0
                    for i, (x1, y1) in enumerate(pts):
                        dirs, same = Counter(), 0
                        for j, (x2, y2) in enumerate(pts):
                            if j == i:
                                continue
                            dx, dy = x2 - x1, y2 - y1
                            if dx == 0 and dy == 0:
                                same += 1
                                continue
                            g = gcd(dx, dy)
                            dx, dy = dx // g, dy // g
                            if dx < 0 or (dx == 0 and dy < 0):
                                dx, dy = -dx, -dy
                            dirs[(dx, dy)] += 1
                        best = max(best, 1 + same + max(dirs.values(), default=0))
                    return best

                print(max_on_line([(0, 0), (0, 5), (0, -3), (2, 2), (0, 0)]))
                """, ["4", "3", "5", "Error: ZeroDivisionError"], 0,
                    "The vertical line x = 0 holds (0,0) twice, (0,5) and (0,−3): 4 points. gcd handles dx = 0 without dividing by zero."),
            concept("Rectangles A = (0, 0)-(4, 3) and B = (2, 1)-(6, 5) are given as bottom-left and top-right corners. What is the area of their union?",
                    ["24: 12 + 16 − 4", "28: 12 + 16", "20: 16 + 4", "4: the overlap"], 0,
                    "The overlap is x 2..4 by y 1..3, a 2×2 square. Union = area A + area B − overlap."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                using M = array<array<long long, 2>, 2>;

                M mul(const M& a, const M& b) {
                    M c{};
                    for (int i = 0; i < 2; i++)
                        for (int j = 0; j < 2; j++)
                            for (int k = 0; k < 2; k++) c[i][j] += a[i][k] * b[k][j];
                    return c;
                }

                long long fib(long long n) {
                    M r{{{1, 0}, {0, 1}}}, m{{{1, 1}, {1, 0}}};
                    while (n) {
                        if (n & 1) r = mul(r, m);
                        m = mul(m, m);
                        n >>= 1;
                    }
                    return r[0][1];
                }

                int main() { cout << fib(10) << " " << fib(50) << "\\n"; }
                """, ["55 12586269025", "89 20365011074", "55 7778742049", "34 12586269025"], 0,
                    "The (0, 1) entry of [[1,1],[1,0]]ⁿ is F(n). Only about log₂ n squarings are needed.", lang="cpp"),
            predict("""
                int[][] a = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
                int n = a.length;
                for (int i = 0; i < n; i++)
                    for (int j = i + 1; j < n; j++) { int t = a[i][j]; a[i][j] = a[j][i]; a[j][i] = t; }
                for (int[] row : a)
                    for (int l = 0, r = n - 1; l < r; l++, r--) { int t = row[l]; row[l] = row[r]; row[r] = t; }
                System.out.println(Arrays.deepToString(a));
                """, ["[[7, 4, 1], [8, 5, 2], [9, 6, 3]]", "[[3, 6, 9], [2, 5, 8], [1, 4, 7]]", "[[1, 4, 7], [2, 5, 8], [3, 6, 9]]", "[[9, 8, 7], [6, 5, 4], [3, 2, 1]]"], 0,
                    "Transpose, then reverse each row: a clockwise rotation in place.", lang="java"),
            predict("""
                def spiral(g):
                    out = []
                    top, bottom, left, right = 0, len(g) - 1, 0, len(g[0]) - 1
                    while top <= bottom and left <= right:
                        out += [g[top][c] for c in range(left, right + 1)]
                        top += 1
                        out += [g[r][right] for r in range(top, bottom + 1)]
                        right -= 1
                        if top <= bottom:
                            out += [g[bottom][c] for c in range(right, left - 1, -1)]
                            bottom -= 1
                        if left <= right:
                            out += [g[r][left] for r in range(bottom, top - 1, -1)]
                            left += 1
                    return out

                print(spiral([[1, 2, 3], [4, 5, 6]]))
                """, ["[1, 2, 3, 6, 5, 4]", "[1, 2, 3, 6, 5, 4, 5]", "[1, 2, 3, 4, 5, 6]", "[1, 4, 5, 2, 3, 6]"], 0,
                    "Right along the top, down the right column, then back along the bottom. The wall checks stop a repeat."),
            review("An AI wrote this for 'do two meeting-room bookings on a floor plan overlap (positive area)?'. What's wrong?", """
                def overlaps(r1, r2):
                    # r = (x1, y1, x2, y2): bottom-left, top-right
                    return (max(r1[0], r2[0]) <= min(r1[2], r2[2]) and
                            max(r1[1], r2[1]) <= min(r1[3], r2[3]))
                """, ["Lines 3-4: `<=` makes rectangles that only touch at an edge count as overlapping; use `<`",
                      "Line 3: it should compare r1[0] with r2[2] only", "It needs sqrt for distances", "Nothing is wrong"], 0,
                     "Touching edges give zero width or height. For positive area the comparisons must be strict."),
            review("An AI wrote this helper for 'most points on a line'. What breaks?", """
                def slope_key(p, q):
                    dx = q[0] - p[0]
                    dy = q[1] - p[1]
                    return dy / dx
                """, ["Line 4: vertical lines divide by zero, and close slopes can collide as floats; use gcd-reduced (dy, dx)",
                      "Line 2: the subtraction order is reversed", "Line 4: it should return dx / dy", "Nothing is wrong"], 0,
                     "Exact integer keys avoid both the crash and the rounding collision."),
            scenario("A trading simulator needs f(n) = f(n−1) + f(n−2) + f(n−3) mod 10⁹+7 for n up to 10¹⁸. A loop is far too slow. What do you do?",
                     ["Build a 3×3 transition matrix and raise it to the power n by squaring", "Memoise the recursion", "Use floating-point Binet's formula", "Precompute all values into an array"], 0,
                     "A linear recurrence with k terms is a k×k matrix power: O(k³ log n), about 60 squarings here."),
            fill("Fill in the target cell so this rotates the grid clockwise and prints `[[3, 1], [4, 2]]`.", """
                g = [[1, 2], [3, 4]]
                n = len(g)
                new = [[0] * n for _ in range(n)]
                for i in range(n):
                    for j in range(n):
                        new[j][____] = g[i][j]
                print(new)
                """, ["n - 1 - i", "i", "n - 1 - j"], 0,
                 "Row i becomes column n−1−i: the first row ends up as the last column.", expect="[[3, 1], [4, 2]]"),
            order("Put the lines in order: a cross-product orientation test that prints `left`.", [
                "def turn(a, b, c):",
                "    v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])",
                "    return 'left' if v > 0 else 'right' if v < 0 else 'straight'",
                "print(turn((0, 0), (2, 0), (2, 2)))",
            ], "Compute the cross product once, then read its sign.", expect="left"),
        ],
        hook=hook(
            "The cross product is an auto-rickshaw driver at a junction: after going from A to B, is C to the left, to the right, or straight ahead? One multiplication-and-subtract tells you, no angles or square roots needed.",
            "Integers, not floats: cross for turns, squared distances, gcd pairs for slopes.",
        ),
    ),
    topic(
        "algo-math-numbers", "Integer and string-number problems", "interview", 3, 5, 26,
        covers=[
            "Reversing an integer with 32-bit overflow checks before they happen",
            "Palindrome numbers without converting to a string",
            "Base conversion, including bijective base 26 (spreadsheet column names)",
            "Adding and multiplying numbers stored as strings",
            "Roman numerals in both directions",
            "Fraction to recurring decimal by tracking remainders",
        ],
        brief=md("""
            - **Peel digits** with `x % 10` and `x // 10`; build with `r * 10 + d`.
            - **Reverse with overflow check:** test `rev > (INT_MAX − d) / 10` *before* multiplying. After the overflow it's too late (UB in C++, wrapped in Java).
            - **Palindrome number:** negatives aren't; reverse only the last half of the digits and compare.
            - **Base k:** repeat `divmod(n, k)` and read the remainders backwards. Spreadsheet columns are bijective: subtract 1 before each step (`28 → "AB"`).
            - **String add/multiply:** school method from the right with a carry. Multiply puts `a[i]·b[j]` into slot `i + j + 1`. O(n·m).
            - **Roman:** a smaller symbol before a larger one subtracts (`IV` = 4); write them greedily.
            - **Recurring decimal:** a repeated remainder starts the cycle.
            - **Trap:** `-7 // 2` in Python is −4 but `-7 / 2` in C++ and Java is −3. Work with absolute values and fix the sign once.
        """),
        deep=md("""
            ### Digits and signs
            Every problem here peels or builds digits. The catch is signs: Python floors (`-123 % 10 == 7`, `-123 // 10 == -13`) while C++ and Java truncate toward zero (`-123 % 10 == -3`). The safest habit in any language is to record the sign, work on the absolute value, and put the sign back at the end. In C++/Java, `abs(INT_MIN)` itself overflows, so widen to 64 bits first.

            ### Reverse an integer within 32 bits
            The problem: reverse the digits; if the result leaves [−2³¹, 2³¹−1], return 0. You must check **before** the step that would overflow:

            ```python
            def reverse(x):
                INT_MAX = 2**31 - 1
                sign = -1 if x < 0 else 1
                x, rev = abs(x), 0
                while x:
                    x, d = divmod(x, 10)
                    if rev > (INT_MAX - d) // 10:   # rev * 10 + d would exceed INT_MAX
                        return 0
                    rev = rev * 10 + d
                return sign * rev
            ```

            ```java
            static int reverse(int x) {
                int rev = 0;
                while (x != 0) {
                    int d = x % 10;            // negative when x is negative
                    x /= 10;
                    if (rev > Integer.MAX_VALUE / 10 || (rev == Integer.MAX_VALUE / 10 && d > 7)) return 0;
                    if (rev < Integer.MIN_VALUE / 10 || (rev == Integer.MIN_VALUE / 10 && d < -8)) return 0;
                    rev = rev * 10 + d;
                }
                return rev;
            }
            ```

            Python never overflows, so the interviewer wants to see you emulate the limit. In Java, `Math.addExact`/`multiplyExact` throw `ArithmeticException` on overflow, a clean alternative. Trailing zeros vanish: 120 → 21.

            ### Palindrome numbers
            Negative numbers aren't palindromes (the minus sign has no partner), and neither is any number ending in 0 except 0. Reverse only half the digits, which also avoids overflow:

            ```python
            def is_pal(x):
                if x < 0 or (x % 10 == 0 and x != 0):
                    return False
                half = 0
                while x > half:
                    half = half * 10 + x % 10
                    x //= 10
                return x == half or x == half // 10   # odd length: drop the middle digit
            ```

            ### Base conversion
            To write n in base k, collect `n % k` and divide by k until n is 0, then reverse. Going back, `value = value * k + digit` (Horner's rule). Python has shortcuts: `int("ff", 16)`, `format(255, "b")`, `bin`, `hex`, `oct`; Java has `Integer.toString(n, k)` and `Integer.parseInt(s, k)`.

            Spreadsheet columns (A..Z, AA..) are **bijective base 26**: there is no zero digit, so subtract 1 before each step.

            ```python
            def column(n):            # 1 -> A, 26 -> Z, 27 -> AA
                s = ""
                while n:
                    n, r = divmod(n - 1, 26)
                    s = chr(ord("A") + r) + s
                return s
            ```

            ### Numbers stored as strings
            Inputs with thousands of digits (or a rule against `BigInteger`) mean school arithmetic.

            ```python
            def add(a, b):
                i, j, carry, out = len(a) - 1, len(b) - 1, 0, []
                while i >= 0 or j >= 0 or carry:
                    s = carry + (int(a[i]) if i >= 0 else 0) + (int(b[j]) if j >= 0 else 0)
                    out.append(str(s % 10))
                    carry = s // 10
                    i, j = i - 1, j - 1
                return "".join(reversed(out))
            ```

            ```cpp
            std::string add(const std::string& a, const std::string& b) {
                int i = a.size() - 1, j = b.size() - 1, carry = 0;
                std::string out;
                while (i >= 0 || j >= 0 || carry) {
                    int s = carry + (i >= 0 ? a[i--] - '0' : 0) + (j >= 0 ? b[j--] - '0' : 0);
                    out.push_back('0' + s % 10);
                    carry = s / 10;
                }
                std::reverse(out.begin(), out.end());
                return out;
            }
            ```

            For **multiplication**, the product of an n-digit and an m-digit number has at most n + m digits. Digit `a[i]·b[j]` lands in slot `i + j + 1` of an array of n + m, with the carry going to slot `i + j`. Strip leading zeros at the end, and return `"0"` if either input is `"0"`. That's O(n·m); Karatsuba (O(n^1.585)) is what big-integer libraries use, and naming it is enough in most rounds. Python's own `int` switches to Karatsuba for large numbers.

            ### Roman numerals
            I 1, V 5, X 10, L 50, C 100, D 500, M 1000. A symbol smaller than the one after it subtracts: `MCMXCIV` = 1000 + 900 + 90 + 4 = 1994. Reading: add each value, but subtract it when the next value is bigger. Writing: go greedy over the 13 values `1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1`, appending a symbol while it fits. Standard form only goes to 3999.

            ### Fraction to recurring decimal
            Long division produces one digit per remainder. There are fewer than d possible non-zero remainders, so they must repeat, and the digits repeat from the first time the remainder was seen. Store `remainder → position` in a hash map:

            - 1/6 = `0.1(6)`, 2/3 = `0.(6)`, 4/333 = `0.(012)`, −50/8 = `-6.25`.
            - Get the sign from `(n < 0) != (d < 0)` and divide the absolute values; in C++/Java use 64-bit, because `abs(INT_MIN)` doesn't fit in 32 bits.
            - The repeating part is shorter than d digits.

            Use it when: a problem treats a number as a sequence of digits, a value is too big for built-in types, or a format (Roman, base k, decimal expansion) must be produced exactly.
        """),
        interview=[
            card("How do you reverse a 32-bit integer and return 0 on overflow, without using 64-bit types?",
                 "Peel digits with % and /, and before each `rev = rev * 10 + d` check that rev isn't above INT_MAX / 10 (or equal with d > 7), and the mirror check for negatives against INT_MIN / 10 with d < −8. The check must come before the multiply, since overflow is UB in C++ and wraps silently in Java.",
                 twists=["Why is `if (rev * 10 + d > INT_MAX)` useless as an overflow check?", "What does your code return for 1534236469?"], trap=True),
            card("Check whether an integer is a palindrome without converting it to a string.",
                 "Reject negatives and numbers ending in 0 (except 0). Reverse digits from the end into `half` until half ≥ the remaining x, then compare x with half, or with half // 10 for odd lengths. O(log n) time, no overflow risk.",
                 twists=["Why can't a negative number be a palindrome here?"]),
            card("How do you multiply two numbers given as strings of up to 10⁴ digits each?",
                 "School multiplication into an array of n + m digits: a[i]·b[j] adds to slot i + j + 1 and its carry to slot i + j. Then strip leading zeros. O(n·m); Karatsuba improves it to about O(n^1.585).",
                 twists=["What's the maximum number of digits in the product, and why?", "What do you return when one input is \"0\"?"]),
            card("Convert a column number to spreadsheet letters (1 → A, 27 → AA). What's the catch?",
                 "It's bijective base 26 with no zero digit, so subtract 1 before each divmod: 26 → Z, 27 → AA, 702 → ZZ. Plain base 26 would produce a nonexistent zero symbol.",
                 twists=["Convert \"AB\" back to a number. What formula do you use?"], trap=True),
            card("How do you find the repeating part of a fraction's decimal expansion?",
                 "Do long division and remember each remainder's position in a hash map. When a remainder repeats, the digits since its first position repeat forever; wrap them in brackets. At most d − 1 distinct non-zero remainders, so the cycle is shorter than d.",
                 twists=["What changes for negative inputs or −2³¹ / −1 in Java?"]),
            card("How do you convert a Roman numeral to an integer?",
                 "Scan left to right adding each symbol's value, but subtract it when the next symbol's value is larger (IV, IX, XL, XC, CD, CM). O(n).",
                 twists=["Write the other direction. Why does greedy over 13 values work?"]),
        ],
        checks=[
            predict("""
                def reverse(x):
                    INT_MAX = 2**31 - 1
                    sign = -1 if x < 0 else 1
                    x, rev = abs(x), 0
                    while x:
                        x, d = divmod(x, 10)
                        if rev > (INT_MAX - d) // 10:
                            return 0
                        rev = rev * 10 + d
                    return sign * rev

                print(reverse(123), reverse(-120), reverse(1534236469))
                """, ["321 -21 0", "321 -021 9646324351", "321 21 0", "321 -21 9646324351"], 0,
                    "Trailing zeros vanish, the sign is restored, and 9646324351 exceeds 2³¹ − 1, so the answer is 0."),
            predict("""
                def is_pal(x):
                    if x < 0 or (x % 10 == 0 and x != 0):
                        return False
                    half = 0
                    while x > half:
                        half = half * 10 + x % 10
                        x //= 10
                    return x == half or x == half // 10

                print(is_pal(121), is_pal(-121), is_pal(10), is_pal(1221))
                """, ["True False False True", "True True False True", "True False True True", "True False False False"], 0,
                    "Negatives and numbers ending in 0 fail early; 121 and 1221 match their reversed halves."),
            predict("""
                int[] cols = {1, 26, 28, 702};
                StringBuilder all = new StringBuilder();
                for (int n : cols) {
                    StringBuilder s = new StringBuilder();
                    while (n > 0) {
                        n--;
                        s.append((char) ('A' + n % 26));
                        n /= 26;
                    }
                    all.append(s.reverse()).append(' ');
                }
                System.out.println(all.toString().trim());
                """, ["A Z AB ZZ", "A Z AB AAA", "B A AC ZZ", "A AZ AB ZZ"], 0,
                    "Subtracting 1 before each step handles the missing zero digit of spreadsheet columns.", lang="java"),
            predict("""
                string a = "999", b = "1", out;
                int i = a.size() - 1, j = b.size() - 1, carry = 0;
                while (i >= 0 || j >= 0 || carry) {
                    int s = carry + (i >= 0 ? a[i--] - '0' : 0) + (j >= 0 ? b[j--] - '0' : 0);
                    out.push_back('0' + s % 10);
                    carry = s / 10;
                }
                reverse(out.begin(), out.end());
                cout << out << "\\n";
                """, ["1000", "000", "9910", "100"], 0,
                    "The `|| carry` in the loop condition writes the final carry as a new leading digit.", lang="cpp"),
            predict("""
                def mul(a, b):
                    if a == "0" or b == "0":
                        return "0"
                    r = [0] * (len(a) + len(b))
                    for i in range(len(a) - 1, -1, -1):
                        for j in range(len(b) - 1, -1, -1):
                            p = int(a[i]) * int(b[j]) + r[i + j + 1]
                            r[i + j + 1] = p % 10
                            r[i + j] += p // 10
                    return "".join(map(str, r)).lstrip("0")

                print(mul("123", "45"), mul("99", "99"))
                """, ["5535 9801", "05535 09801", "5535 981", "4920 9801"], 0,
                    "123 × 45 = 5535 and 99 × 99 = 9801. Leading zeros from the n + m slots are stripped."),
            predict("""
                def frac(n, d):
                    if n == 0:
                        return "0"
                    s = "-" if (n < 0) != (d < 0) else ""
                    n, d = abs(n), abs(d)
                    q, r = divmod(n, d)
                    s += str(q)
                    if r == 0:
                        return s
                    s += "."
                    seen, digits = {}, []
                    while r and r not in seen:
                        seen[r] = len(digits)
                        r *= 10
                        digits.append(str(r // d))
                        r %= d
                    if r:
                        k = seen[r]
                        return s + "".join(digits[:k]) + "(" + "".join(digits[k:]) + ")"
                    return s + "".join(digits)

                print(frac(1, 6), frac(-50, 8), frac(4, 333))
                """, ["0.1(6) -6.25 0.(012)", "0.(16) -6.25 0.(012)", "0.1(6) 6.25 0.(12)", "0.16 -6.25 0.012"], 0,
                    "The remainder 4 repeats after the first digit of 1/6, so only the 6 is bracketed."),
            review("An AI wrote this Java reverse. Why does the overflow check never fire?", """
                static int reverse(int x) {
                    int rev = 0;
                    while (x != 0) {
                        rev = rev * 10 + x % 10;
                        if (rev > Integer.MAX_VALUE || rev < Integer.MIN_VALUE) return 0;
                        x /= 10;
                    }
                    return rev;
                }
                """, ["Line 5: an int can never exceed its own limits; the wrap already happened on line 4, so check before multiplying",
                      "Line 4: `%` is wrong for negative x", "Line 6: should divide before the check", "Nothing is wrong"], 0,
                     "Java ints wrap silently, so the comparison is always false. Compare rev with MAX_VALUE / 10 (and MIN_VALUE / 10) before the multiply.", lang="java"),
            review("An AI wrote the sign logic for fraction-to-decimal. Which input gives the wrong sign?", """
                def sign_of(n, d):
                    return "-" if n < 0 or d < 0 else ""
                """, ["n = −1, d = −2: both negative, so the result is positive but it adds '-'",
                      "n = 1, d = 2", "n = −1, d = 2", "Nothing is wrong"], 0,
                     "The result is negative only when exactly one is negative: `(n < 0) != (d < 0)`. Also guard n = 0."),
            concept("Why must the decimal digits of n/d eventually repeat (or stop)?",
                    ["Each digit depends only on the current remainder, and there are fewer than d non-zero remainders",
                     "Floating point has limited precision", "Every fraction has period 6", "Because d is prime"], 0,
                    "Once a remainder repeats, so does every digit after it. That's why a remainder → position map finds the cycle."),
            scenario("A bank's interview task: add two account balances given as strings of up to 5000 digits in Java, without BigInteger. What do you do?",
                     ["Add digit by digit from the right with a carry, building the result in a StringBuilder", "Parse both with Long.parseLong",
                      "Convert to double and add", "Split into 18-digit chunks and use Integer"], 0,
                     "5000 digits overflow every primitive. School addition is O(n) and exact."),
            fill("Fill in the comparison so the Roman parser prints 1994.", """
                val = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
                s = "MCMXCIV"
                total = 0
                for i, ch in enumerate(s):
                    if i + 1 < len(s) and val[ch] ____ val[s[i + 1]]:
                        total -= val[ch]
                    else:
                        total += val[ch]
                print(total)
                """, ["<", ">", "=="], 0,
                 "A symbol subtracts only when a larger one follows it (CM, XC, IV).", expect="1994"),
            order("Put the lines in order: convert 2024 to Roman numerals (prints MMXXIV).", [
                "pairs = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]",
                "n, out = 2024, ''",
                "for v, sym in pairs:",
                "    while n >= v:",
                "        out += sym",
                "        n -= v",
                "print(out)",
            ], "Greedy: take the largest value that fits, as many times as it fits.", expect="MMXXIV"),
        ],
        hook=hook(
            "A school-exam answer sheet adds numbers digit by digit from the right with a little carry written above. The computer does exactly the same when numbers are too long to fit in a box, and it checks the box will hold the next digit before writing it.",
            "Peel digits with % and /, check overflow before the multiply, carry from the right.",
        ),
    ),
]


MEDIA = {
    "algo-math-number": [
        diagram(
            "Euclid on gcd(48, 18)",
            "Each step replaces (a, b) with (b, a mod b). The pair shrinks fast; when b hits 0, a is the GCD.",
            [
                box("s1", "(48, 18)", 0, 0, "48 mod 18 = 12", "name"),
                box("s2", "(18, 12)", 1, 0, "18 mod 12 = 6", "plain"),
                box("s3", "(12, 6)", 2, 0, "12 mod 6 = 0", "plain"),
                box("s4", "(6, 0)", 3, 0, "b is 0: stop", "accent"),
                box("ans", "gcd = 6", 3, 1, "lcm = 48 / 6 * 18 = 144", "object"),
            ],
            [arrow("s1", "s2"), arrow("s2", "s3"), arrow("s3", "s4"), arrow("s4", "ans")],
        ),
        diagram(
            "Fast power: 3^13 mod m",
            "13 is 1101 in binary. Square the base each step; multiply it in when the bit is 1. Four steps, not thirteen.",
            [
                box("b0", "bit 1: x 3", 0, 0, "result = 3", "accent"),
                box("b1", "bit 0: skip 3^2", 1, 0, "result = 3", "muted"),
                box("b2", "bit 1: x 3^4", 2, 0, "result = 3^5", "accent"),
                box("b3", "bit 1: x 3^8", 3, 0, "result = 3^13", "accent"),
                box("r", "O(log e) steps", 3, 1, "reduce mod m each time", "object"),
            ],
            [arrow("b0", "b1", "square"), arrow("b1", "b2", "square"), arrow("b2", "b3", "square"), arrow("b3", "r")],
        ),
    ],
    "algo-math-combinatorics": [
        diagram(
            "nCr mod p in O(1) per query",
            "One pass up builds factorials, one Fermat inverse, one pass down builds inverse factorials.",
            [
                box("f", "fact[i]", 0, 0, "fact[i-1] * i mod p", "name"),
                box("inv", "inv_fact[N]", 1, 0, "pow(fact[N], p-2, p)", "accent"),
                box("down", "inv_fact[i-1]", 2, 0, "inv_fact[i] * i mod p", "plain"),
                box("q", "nCr(n, r)", 2, 1, "fact[n]*inv[r]*inv[n-r]", "object"),
            ],
            [arrow("f", "inv"), arrow("inv", "down"), arrow("down", "q")],
        ),
    ],
    "algo-math-geometry": [
        diagram(
            "Cross product sign",
            "cross(A, B, C) = (B−A) × (C−A). The sign says which way the path A → B → C turns.",
            [
                box("in", "A, B, C", 0, 1, "integer points", "name"),
                box("pos", "cross > 0", 2, 0, "left turn (CCW)", "accent"),
                box("zero", "cross = 0", 2, 1, "collinear", "plain"),
                box("neg", "cross < 0", 2, 2, "right turn (CW)", "accent"),
                box("area", "|cross| / 2", 4, 1, "triangle area", "object"),
            ],
            [arrow("in", "pos"), arrow("in", "zero"), arrow("in", "neg"), arrow("zero", "area", dashed=True)],
        ),
        diagram(
            "Rotate clockwise in place",
            "Transpose swaps a[i][j] with a[j][i]; reversing each row then finishes the turn. Cell (i, j) ends at (j, n−1−i).",
            [
                box("a", "1 2 3 / 4 5 6 / 7 8 9", 0, 0, "original", "name"),
                box("t", "1 4 7 / 2 5 8 / 3 6 9", 2, 0, "after transpose", "plain"),
                box("r", "7 4 1 / 8 5 2 / 9 6 3", 4, 0, "after row reverse", "accent"),
            ],
            [arrow("a", "t", "transpose"), arrow("t", "r", "reverse rows")],
        ),
    ],
    "algo-math-numbers": [
        diagram(
            "1/6 by long division",
            "Track each remainder's position. When a remainder comes back, the digits since its first visit repeat: 0.1(6).",
            [
                box("r1", "remainder 1", 0, 0, "10 / 6 → digit 1", "name"),
                box("r4", "remainder 4", 1, 0, "40 / 6 → digit 6", "plain"),
                box("r4b", "remainder 4 again", 2, 0, "seen at position 1", "accent"),
                box("out", "0.1(6)", 2, 1, "bracket from position 1", "object"),
            ],
            [arrow("r1", "r4"), arrow("r4", "r4b"), arrow("r4b", "out")],
        ),
    ],
}
