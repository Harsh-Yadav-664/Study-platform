from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 10,
    "id": "cp-adv",
    "title": "Advanced techniques",
    "goal": "Recognise the heavier techniques that decide the top of a contest.",
}

# A full NTT program shared by a few checks (the body of main changes per check).
NTT_LIB = """
#include <bits/stdc++.h>
using namespace std;
const long long MOD = 998244353, G = 3;
long long power(long long b, long long e) {
    long long r = 1; b %= MOD;
    while (e) { if (e & 1) r = r * b % MOD; b = b * b % MOD; e >>= 1; }
    return r;
}
void ntt(vector<long long>& a, bool invert) {
    int n = a.size();
    for (int i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) swap(a[i], a[j]);
    }
    for (int len = 2; len <= n; len <<= 1) {
        long long w = power(G, (MOD - 1) / len);
        if (invert) w = power(w, MOD - 2);
        for (int i = 0; i < n; i += len) {
            long long wn = 1;
            for (int j = 0; j < len / 2; j++) {
                long long u = a[i + j], v = a[i + j + len / 2] * wn % MOD;
                a[i + j] = (u + v) % MOD;
                a[i + j + len / 2] = (u - v + MOD) % MOD;
                wn = wn * w % MOD;
            }
        }
    }
    if (invert) {
        long long inv = power(n, MOD - 2);
        for (auto& x : a) x = x * inv % MOD;
    }
}
"""

TOPICS = [
    # ------------------------------------------------------------------ FFT / NTT
    topic(
        "cp-adv-fft", "FFT and NTT for polynomial multiplication", "mastery", 1, 5, 35,
        covers=[
            "Multiplying polynomials fast: convolution in O(n log n) instead of O(n²)",
            "FFT with complex numbers and precision limits",
            "NTT modulo 998244353 (exact, no rounding)",
            "Counting sums of pairs with one convolution",
            "Convolution in combinatorics (products of generating functions)",
            "Big-number multiplication with digits as coefficients",
            "Padding to a power of two at least n + m - 1",
        ],
        brief=md("""
            - Multiplying two polynomials (or **convolving** two arrays) means `c[k] = Σ a[i]·b[k-i]`. Done directly it's O(n·m).
            - **FFT** does it in O(n log n): evaluate both at the n-th roots of unity, multiply the values pointwise, then interpolate back with the inverse transform.
            - FFT on `complex<double>` rounds: results are exact only while coefficients stay below about 10¹⁴-10¹⁵. Round with `llround`.
            - **NTT** is the same algorithm in integers mod **998244353** = 119·2²³ + 1 (primitive root 3): exact, and lengths up to 2²³ work.
            - **Pair sums:** put the count of each value in an array and square it; `c[s]` counts ordered pairs with sum s.
            - Generating functions multiply by convolution: dice totals, coin combinations, choosing from several groups.
            - **Big numbers:** digits are coefficients; convolve, then carry.
            - **Trap:** the transform length must be a power of two **≥ n + m - 1**, or the result wraps around.
        """),
        deep=md("""
            ### The idea
            A polynomial of degree below n is fixed by its values at n points. If you know A and B at the same 2n points, the product's values are just `A(x)·B(x)` at each point: O(n) work. The hard parts are evaluating and interpolating quickly. FFT picks the points to be the **roots of unity** ω⁰, ω¹, …, ωⁿ⁻¹ with ω = e^(2πi/n), n a power of two. Split A into even and odd coefficients:

            A(x) = A_even(x²) + x · A_odd(x²)

            Squaring the n roots of unity gives only n/2 distinct values (the n/2-th roots), so both halves are evaluated recursively on half as many points. T(n) = 2T(n/2) + O(n) = **O(n log n)**. The inverse transform is the same algorithm with ω⁻¹, then divide by n.

            ### NTT: the contest default
            Many problems ask for answers mod **998244353**. That prime is 119·2²³ + 1, so the integers mod p contain a 2ᵏ-th root of unity for every k ≤ 23 (powers of the primitive root 3). Replace complex numbers by modular ones and everything is exact:

            ```cpp
            const long long MOD = 998244353, G = 3;
            // power(b, e) is fast modular exponentiation
            void ntt(vector<long long>& a, bool invert) {
                int n = a.size();
                for (int i = 1, j = 0; i < n; i++) {        // bit-reversal permutation
                    int bit = n >> 1;
                    for (; j & bit; bit >>= 1) j ^= bit;
                    j ^= bit;
                    if (i < j) swap(a[i], a[j]);
                }
                for (int len = 2; len <= n; len <<= 1) {    // butterflies
                    long long w = power(G, (MOD - 1) / len);
                    if (invert) w = power(w, MOD - 2);
                    for (int i = 0; i < n; i += len) {
                        long long wn = 1;
                        for (int j = 0; j < len / 2; j++) {
                            long long u = a[i + j], v = a[i + j + len / 2] * wn % MOD;
                            a[i + j] = (u + v) % MOD;
                            a[i + j + len / 2] = (u - v + MOD) % MOD;
                            wn = wn * w % MOD;
                        }
                    }
                }
                if (invert) {
                    long long inv = power(n, MOD - 2);
                    for (auto& x : a) x = x * inv % MOD;
                }
            }
            vector<long long> multiply(vector<long long> a, vector<long long> b) {
                int need = a.size() + b.size() - 1, n = 1;
                while (n < need) n <<= 1;                   // pad: no wrap-around
                a.resize(n); b.resize(n);
                ntt(a, false); ntt(b, false);
                for (int i = 0; i < n; i++) a[i] = a[i] * b[i] % MOD;
                ntt(a, true);
                a.resize(need);
                return a;
            }
            // multiply({1, 2, 3}, {4, 5, 6}) -> 4 13 28 27 18
            ```

            The transform is **cyclic**: with length n, index k and k + n land in the same slot. Padding to at least n + m - 1 keeps every product coefficient in its own slot.

            ### FFT with doubles
            Same code with `complex<double>`, ω = `polar(1.0, 2 * M_PI / len)` (negated angle for the inverse) and `llround` at the end. A double has 53 bits of mantissa, and errors grow with n and the size of values. Safe rule of thumb: result coefficients up to about 10¹⁴. For larger values or an arbitrary modulus such as 10⁹ + 7, either split each number into two 15-bit halves (several FFTs, combine) or run NTT under three NTT primes and join them with CRT.

            ### What convolution solves
            - **Sums of pairs:** values up to 10⁵ in an array of 10⁵. `cnt[v]` = how many times v appears; `cnt * cnt` at index s counts ordered pairs (i, j), including i = j, with `a[i] + a[j] = s`. Subtract the i = j cases and halve for unordered pairs of different indices. O(V log V) instead of O(n²).
            - **Generating functions:** the ways to make each total with two dice are the coefficients of (x + x² + … + x⁶)²; choosing one item from each of several groups is a product of their polynomials. Multiplying many small polynomials? Combine them like a tournament (smallest pairs first, or divide and conquer) to stay near O(N log² N).
            - **Big integers:** 12 × 34 is (2 + 1x)(4 + 3x) with x = 10, digits stored lowest first: [8, 10, 3] → carry → 408. Two 10⁵-digit numbers multiply in milliseconds.
            - **Matching with wildcards** and "for every shift, how many positions agree" are convolutions of 0/1 indicator arrays (reverse one of them).

            ### Edge cases
            - An empty input: `need` becomes 0 or negative. Handle it before calling `multiply`.
            - NTT lengths above 2²³ don't exist mod 998244353.
            - Results are mod p. If the true count can exceed p and you need it exactly, NTT alone is the wrong tool.

            Use it when: a convolution sits inside the problem (pair sums, polynomial products, counting by total) and n·m is far too big for a double loop.
        """),
        interview=[
            card("How does FFT multiply two polynomials in O(n log n)?",
                 "It evaluates both at the n-th roots of unity with a divide-and-conquer transform (even and odd coefficients, T(n) = 2T(n/2) + O(n)), multiplies the values pointwise, and runs the inverse transform to get coefficients back.",
                 twists=["Why do roots of unity make the recursion work, when any n points would also determine the polynomial?",
                         "What's the recurrence, and where does the n log n come from?"]),
            card("Why is 998244353 so common in problems with convolutions?",
                 "It is 119·2²³ + 1, so the multiplicative group mod p has order divisible by 2²³ and contains 2ᵏ-th roots of unity for k ≤ 23. That makes NTT possible for lengths up to about 8·10⁶, exactly and without floating point.",
                 twists=["Could you run NTT modulo 10⁹ + 7 directly? What would you do instead?"], trap=True),
            card("What precision problems does FFT with doubles have?",
                 "Coefficients come back as doubles with rounding error that grows with the length and the size of the values. Past roughly 10¹⁴-10¹⁵ in the result, llround can give the wrong integer. Split values into smaller pieces or use NTT with CRT.",
                 twists=["Values up to 10⁹ and n = 10⁵: is a plain double FFT safe for the exact product?"]),
            card("How would you count, for every s, the number of pairs with a[i] + a[j] = s, values ≤ 10⁵?",
                 "Build cnt[v], convolve cnt with itself to get ordered pairs including i = j, subtract cnt[s/2] when s is even, and halve. O(V log V) with V the value range.",
                 twists=["Now count triples a[i] + a[j] + a[k] = s with distinct indices. What changes?"]),
            card("What goes wrong if the transform length is smaller than n + m - 1?",
                 "The transform is cyclic, so high coefficients wrap around and are added into low ones. The answer looks plausible but is wrong.",
                 twists=["Your product of two length-4 arrays used length 4. Which coefficients are corrupted?"]),
        ],
        checks=[
            predict("""
                vector<int> a{1, 2}, b{3, 1}, c(3, 0);
                for (int i = 0; i < 2; i++)
                    for (int j = 0; j < 2; j++) c[i + j] += a[i] * b[j];
                for (int x : c) cout << x << " ";
                cout << "\\n";
                """, ["3 7 2", "3 2 7", "4 3", "3 6 2"], 0,
                    "(1 + 2x)(3 + x) = 3 + 7x + 2x². This O(n·m) loop is the convolution FFT speeds up."),
            predict(NTT_LIB + md("""
                int main() {
                    vector<long long> a{1, 2, 3}, b{4, 5, 6};
                    int need = 5, n = 8;
                    a.resize(n); b.resize(n);
                    ntt(a, false); ntt(b, false);
                    for (int i = 0; i < n; i++) a[i] = a[i] * b[i] % MOD;
                    ntt(a, true);
                    for (int i = 0; i < need; i++) cout << a[i] << " ";
                    cout << "\\n";
                }
                """), ["4 13 28 27 18", "4 10 18", "32 27 18", "4 13 28 27 18 0 0 0"], 0,
                    "(1 + 2x + 3x²)(4 + 5x + 6x²) = 4 + 13x + 28x² + 27x³ + 18x⁴. NTT gives it exactly."),
            fill("Fill in the padding so the product isn't corrupted by wrap-around (prints `4 13 28 27 18`).", NTT_LIB + md("""
                int main() {
                    vector<long long> a{1, 2, 3}, b{4, 5, 6};
                    int need = a.size() + b.size() - 1, n = 1;
                    while (n < ____) n <<= 1;
                    a.resize(n); b.resize(n);
                    ntt(a, false); ntt(b, false);
                    for (int i = 0; i < n; i++) a[i] = a[i] * b[i] % MOD;
                    ntt(a, true);
                    for (int i = 0; i < need; i++) cout << a[i] << " ";
                    cout << "\\n";
                }
                """), ["need", "(int)a.size()", "(int)b.size() - 1", "1"], 0,
                 "The length must be a power of two at least n + m - 1. With length 4 the x⁴ term wraps onto x⁰.",
                 expect="4 13 28 27 18"),
            predict("""
                vector<long long> cnt(5, 0);
                for (int v : {1, 2, 2}) cnt[v]++;
                vector<long long> c(9, 0);
                for (int i = 0; i < 5; i++)
                    for (int j = 0; j < 5; j++) c[i + j] += cnt[i] * cnt[j];
                for (int s = 2; s <= 4; s++) {
                    long long same = (s % 2 == 0) ? cnt[s / 2] : 0;
                    cout << (c[s] - same) / 2 << " ";
                }
                cout << "\\n";
                """, ["0 2 1", "1 4 4", "0 2 2", "1 2 1"], 0,
                    "c[s] counts ordered pairs including i = j. Removing the i = j cases and halving leaves unordered pairs of different indices: none for 2, two for 3, one (the two 2s) for 4."),
            predict("""
                vector<int> die(7, 0);
                for (int f = 1; f <= 6; f++) die[f] = 1;
                vector<int> two(13, 0);
                for (int i = 0; i <= 6; i++)
                    for (int j = 0; j <= 6; j++) two[i + j] += die[i] * die[j];
                cout << two[7] << " " << two[12] << "\\n";
                """, ["6 1", "7 1", "6 2", "1 6"], 0,
                    "Squaring the generating function x + … + x⁶ gives the number of ways to roll each total with two dice."),
            predict("""
                vector<int> x{2, 1}, y{4, 3};               // 12 and 34, lowest digit first
                vector<int> c(4, 0);
                for (int i = 0; i < 2; i++)
                    for (int j = 0; j < 2; j++) c[i + j] += x[i] * y[j];
                for (int i = 0; i + 1 < (int)c.size(); i++) { c[i + 1] += c[i] / 10; c[i] %= 10; }
                while (c.size() > 1 && c.back() == 0) c.pop_back();
                for (int i = (int)c.size() - 1; i >= 0; i--) cout << c[i];
                cout << "\\n";
                """, ["408", "8103", "3108", "418"], 0,
                    "Convolving digits gives [8, 10, 3]; carrying gives 8, 0, 4 from the lowest digit, printed as 408."),
            concept("Why is the transform length a power of two in the usual FFT/NTT code?",
                    ["The even/odd split halves the size at every level", "Doubles can only store powers of two",
                     "998244353 is a power of two", "It isn't needed; any length works with the same code"], 0,
                    "Radix-2 FFT splits into halves recursively, so the size must keep dividing by 2."),
            concept("What is the longest NTT length possible modulo 998244353?",
                    ["2²³", "2³⁰", "998244352", "10⁶ exactly"], 0,
                    "p - 1 = 119·2²³, so roots of unity exist only for orders dividing it: powers of two up to 2²³."),
            review("An AI multiplies two arrays of 2·10⁵ values, each up to 10⁹, with a double FFT and prints exact coefficients. What's wrong?", """
                vector<complex<double>> fa(a.begin(), a.end()), fb(b.begin(), b.end());
                int n = 1;
                while (n < (int)(a.size() + b.size() - 1)) n <<= 1;
                fa.resize(n); fb.resize(n);
                fft(fa, false); fft(fb, false);
                for (int i = 0; i < n; i++) fa[i] *= fb[i];
                fft(fa, true);
                for (int i = 0; i < n; i++) res[i] = llround(fa[i].real());
                """, ["Coefficients reach about 2·10²³, far past double precision; split values or use NTT + CRT",
                      "Line 3: the length should be a.size() only", "Line 8: llround should be a plain (int) cast",
                      "Nothing is wrong"], 0,
                     "A product coefficient can be n·10¹⁸. A double keeps about 15-16 significant digits, so the low digits are noise."),
            review("An AI's FFT returns coefficients like 6.9999999998 and the answers are sometimes off by one. Which line?", """
                fft(fa, true);
                vector<long long> res(need);
                for (int i = 0; i < need; i++)
                    res[i] = (long long)fa[i].real();
                """, ["Line 4: the cast truncates 6.9999… to 6; use llround", "Line 2: res must be a double vector",
                      "Line 1: the inverse transform should be skipped", "Nothing is wrong"], 0,
                     "Floating results land just below or above the integer. Round to nearest, never truncate."),
            scenario("A problem needs the full product of two polynomials with coefficients mod 10⁹ + 7, length 10⁵. What's a correct plan?",
                     ["Run NTT under three NTT-friendly primes and combine each coefficient with CRT (or split values for a double FFT)",
                      "Run NTT directly modulo 10⁹ + 7", "Use a double FFT on the raw values", "Use the O(n²) loop; 10¹⁰ is fine"], 0,
                     "10⁹ + 7 - 1 has only one factor of 2, so NTT can't run there. The true coefficients are below 10²³; three primes multiply past that, so CRT recovers them exactly before reducing mod 10⁹ + 7."),
            order("Put the steps of NTT multiplication in order.", [
                "int n = 1; while (n < need) n <<= 1;",
                "a.resize(n); b.resize(n);",
                "ntt(a, false); ntt(b, false);",
                "for (int i = 0; i < n; i++) a[i] = a[i] * b[i] % MOD;",
                "ntt(a, true);",
                "a.resize(need);",
            ], "Pad, transform both, multiply pointwise, transform back, then trim to the real length."),
        ],
        hook=hook(
            "Multiplying polynomials term by term is every guest at a wedding shaking hands with every guest of the other family. FFT lines both families up at the same special spots, one handshake per spot, then turns the result back into a guest list.",
            "Evaluate at roots of unity, multiply pointwise, transform back. Pad to n + m - 1.",
        ),
    ),
    # ------------------------------------------------------------------ randomised
    topic(
        "cp-adv-randomised", "Randomised algorithms and hashing tricks", "mastery", 2, 5, 30,
        covers=[
            "Random shuffles to beat adversarial inputs and hacks",
            "Randomised pivot and treaps (random priorities keep the tree balanced)",
            "Probabilistic checks: Freivalds' matrix check",
            "Random sampling for majority and frequent elements",
            "mt19937 seeded from time, not rand() or a fixed seed",
            "Expected vs worst-case running time; Las Vegas vs Monte Carlo",
            "Random hashing of sets and multisets; anti-hash-safe unordered_map",
        ],
        brief=md("""
            - Tests and hackers target fixed strategies: sorted input for a first-element pivot, crafted keys for `unordered_map`. Random choices take that away.
            - **Shuffle** or pick a **random pivot**: expected O(n log n) on every input.
            - A **treap** is a BST whose nodes also carry random priorities kept in heap order; its expected depth is O(log n).
            - **Freivalds:** check `A·B == C` by comparing `A(Br)` with `Cr` for a random 0/1 vector r: O(n²) per try, wrong with probability ≤ 1/2, so 20 tries leave ≤ 2⁻²⁰.
            - A random pick hits a majority element (> n/2) with probability > 1/2: pick, count, repeat.
            - Use `mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());`. `rand()` can stop at 32767 (Windows judges).
            - Give each value a random 64-bit number and **add** them: equal sums mean equal multisets, with tiny error.
            - **Trap:** a fixed seed is public once your code is visible; a hacker can build a test against it.
        """),
        deep=md("""
            ### Why randomness helps in contests
            A deterministic algorithm has a fixed worst case, and on Codeforces other people read your code and craft tests to hit it. If your choices depend on coins the hacker can't see, no single input is bad for you; only bad luck is, and you can make bad luck astronomically rare.

            Two families:
            - **Las Vegas:** always correct, running time is random. Quicksort with a random pivot, treaps, shuffling before an incremental algorithm.
            - **Monte Carlo:** fixed running time, small chance of a wrong answer. Freivalds, random-sample majority, Miller-Rabin with random bases, hashing.

            "Expected O(n log n)" here means averaged over *your* random choices, for every possible input. That's stronger than "average case", which averages over inputs and can be beaten by a chosen input.

            ### A safe random source
            ```cpp
            mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());
            long long pick(long long lo, long long hi) { return lo + rng() % (hi - lo + 1); }  // tiny bias, fine in contests
            shuffle(a.begin(), a.end(), rng);
            ```

            `rand()` is weak: on Windows-based judges `RAND_MAX` is 32767, so `rand() % n` never reaches indices above 32767. `random_shuffle` was removed in C++17.

            ### Anti-hash tests and a custom hash
            `unordered_map<long long, int>` uses identity-like hashing for integers, so a test full of multiples of the bucket count makes every key collide and each operation O(n). Mix keys with **splitmix64** and a time-based offset:

            ```cpp
            struct SafeHash {
                static uint64_t mix(uint64_t x) {
                    x += 0x9e3779b97f4a7c15ULL;
                    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
                    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
                    return x ^ (x >> 31);
                }
                size_t operator()(uint64_t x) const {
                    static const uint64_t seed = chrono::steady_clock::now().time_since_epoch().count();
                    return mix(x + seed);
                }
            };
            unordered_map<long long, int, SafeHash> freq;
            ```

            ### Treaps
            Each node has a key (BST order) and a random priority (heap order). The shape is exactly that of a BST built by inserting keys in random order, so the expected depth is O(log n) whatever order the keys arrive in. Two operations do everything: `split(t, k)` into keys < k and ≥ k, and `merge(a, b)` when all of a is below all of b. Insert is split, then merge twice. An **implicit treap** uses subtree sizes instead of keys, giving an array with O(log n) insert-at-position, erase and range reverse.

            ### Freivalds' check
            Multiplying n × n matrices costs O(n³), checking costs O(n²): pick a random 0/1 vector r and compare A(Br) with Cr. If AB ≠ C, at least half of all r expose the difference. Twenty rounds give a false "equal" with probability at most 2⁻²⁰. The same pattern (compare random projections) checks polynomial identities and big products quickly.

            ### Sampling
            - **Majority (> n/2):** pick a random index, count that value in O(n). Each try succeeds with probability > 1/2; 30 tries fail with probability < 10⁻⁹. Boyer-Moore voting does it deterministically for a whole array, but sampling also works for **range** queries: pick a random position in [l, r] and count with binary search on that value's sorted list of positions.
            - **Frequent elements** (appearing in at least a fraction f): sample about c/f positions and check each candidate.

            ### Hashing sets and multisets
            Give every value v a random 64-bit `h[v]`. The **sum** of `h` over a range doesn't depend on order, so two ranges with the same sum are almost surely the same multiset; prefix sums answer each query in O(1). **XOR** works for sets and for parity questions ("does every value occur an even number of times?"), but cancels duplicates, so it can't tell {1, 1} from {}.

            ### Edge cases
            - With a fixed seed (even a "random-looking" one), the program is deterministic and hackable.
            - Seeding inside a loop with the clock gives the same seed many times. Seed once.
            - Monte Carlo error compounds over many queries: 10⁵ queries each wrong with 2⁻²⁰ is still about 10%. Use 64-bit hashes or more rounds.

            Use it when: an approach is fast "unless the input is unlucky", a check is much cheaper than the computation, or you need a hash nobody can attack.
        """),
        interview=[
            card("What is the difference between a Las Vegas and a Monte Carlo algorithm?",
                 "Las Vegas is always correct with a random running time (randomised quicksort, treaps). Monte Carlo has a bounded running time but may be wrong with small probability (Freivalds, random sampling, hashing).",
                 twists=["Can you turn a Monte Carlo algorithm into a Las Vegas one? When?"]),
            card("Why does random pivot selection give expected O(n log n) for every input?",
                 "Each pair of elements is compared only if one of them is the first pivot chosen from the range between them, which happens with probability 2/(gap + 1). Summing over pairs gives about 2n ln n comparisons, whatever the input order.",
                 twists=["Your quicksort uses the middle element as pivot. Is it safe against hacks?"], trap=True),
            card("How do you check A·B = C for n = 1000 matrices without multiplying?",
                 "Freivalds: pick a random 0/1 vector r, compute Br, then A(Br) and Cr, each O(n²). If they differ, C is wrong; if equal for k random vectors, C is wrong with probability at most 2⁻ᵏ.",
                 twists=["Why can't a single fixed vector like all ones be trusted?"]),
            card("Why is a treap balanced in expectation?",
                 "With random priorities in heap order, the tree has the same shape as a BST built by inserting the keys in random order, whose expected depth is O(log n). The input order no longer matters.",
                 twists=["What breaks if every node gets the same priority?"]),
            card("How do you defend `unordered_map` against anti-hash tests?",
                 "Use a custom hash that mixes the key with splitmix64 plus a seed taken from the clock at run time, so a hacker can't predict which keys collide. Alternatively use `map` or sort and binary search.",
                 twists=["Does calling `reserve` on the map fix the attack?"], trap=True),
        ],
        checks=[
            predict("""
                mt19937 a, b(5489);
                cout << (a() == b()) << "\\n";
                """, ["1", "0", "Error: CompileError", "5489"], 0,
                    "A default-constructed mt19937 uses the seed 5489, so both produce the same sequence. Deterministic generators are hackable."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                mt19937 rng(2024);
                struct Node { int key; unsigned pri; Node *l = nullptr, *r = nullptr; Node(int k) : key(k), pri(rng()) {} };
                void split(Node* t, int k, Node*& a, Node*& b) {
                    if (!t) { a = b = nullptr; return; }
                    if (t->key < k) { split(t->r, k, t->r, b); a = t; }
                    else { split(t->l, k, a, t->l); b = t; }
                }
                Node* merge(Node* a, Node* b) {
                    if (!a || !b) return a ? a : b;
                    if (a->pri > b->pri) { a->r = merge(a->r, b); return a; }
                    b->l = merge(a, b->l); return b;
                }
                void insert(Node*& root, int k) { Node *a, *b; split(root, k, a, b); root = merge(merge(a, new Node(k)), b); }
                void print(Node* t) { if (!t) return; print(t->l); cout << t->key << " "; print(t->r); }
                int main() {
                    Node* root = nullptr;
                    for (int k : {5, 1, 8, 3}) insert(root, k);
                    print(root);
                    cout << "\\n";
                }
                """, ["1 3 5 8", "5 1 8 3", "8 5 3 1", "It depends on the seed"], 0,
                    "Priorities decide the shape, never the order: an in-order walk of any BST, treap included, is sorted."),
            predict("""
                mt19937 rng(7);
                vector<int> a{4, 4, 1, 4, 2, 4, 4};
                int cand = a[rng() % a.size()];
                int cnt = count(a.begin(), a.end(), cand);
                cout << (2 * cnt > (int)a.size() ? "majority " + to_string(cand) : string("try again")) << "\\n";
                """, ["majority 4", "try again", "majority 1", "majority 2"], 0,
                    "4 fills 5 of 7 slots, so most random picks land on it; the count confirms it. A wrong pick only means 'try again', never a wrong answer."),
            predict("""
                vector<vector<long long>> A{{1, 2}, {3, 4}}, B{{5, 6}, {7, 8}}, C{{19, 22}, {43, 51}};
                mt19937 rng(1);
                bool ok = true;
                for (int t = 0; t < 20 && ok; t++) {
                    vector<long long> r(2), Br(2, 0), ABr(2, 0), Cr(2, 0);
                    for (auto& x : r) x = rng() % 2;
                    for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) Br[i] += B[i][j] * r[j];
                    for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) ABr[i] += A[i][j] * Br[j];
                    for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) Cr[i] += C[i][j] * r[j];
                    if (ABr != Cr) ok = false;
                }
                cout << (ok ? "probably equal" : "not equal") << "\\n";
                """, ["not equal", "probably equal", "Error: CompileError", "equal"], 0,
                    "The true product has 50 in the corner, not 51. Any r with r[1] = 1 exposes it, and that happens within a few tries."),
            fill("Fill in so equal sums mean equal multisets (prints `10`: [3,1,2] matches [2,3,1] but not [1,2,5]).", """
                mt19937_64 rng(99);
                vector<unsigned long long> h(10);
                for (auto& x : h) x = rng();
                vector<int> a{3, 1, 2, 5, 2, 3, 1};
                auto sig = [&](int l, int r) { unsigned long long s = 0; for (int i = l; i <= r; i++) s ____ h[a[i]]; return s; };
                cout << (sig(0, 2) == sig(4, 6)) << (sig(0, 2) == sig(1, 3)) << "\\n";
                """, ["+=", "*=", "=", "&="], 0,
                 "Adding random values is order-independent and keeps duplicates. Starting from 0, `*=` and `&=` always give 0; `=` keeps only the last element.",
                 expect="10"),
            concept("Which of these is a Monte Carlo algorithm (fixed time, may be wrong)?",
                    ["Freivalds' check of a matrix product", "Quicksort with a random pivot", "Inserting into a treap", "Shuffling, then running a correct greedy"], 0,
                    "Freivalds can wrongly say 'equal'. The others always give the right answer; only their running time is random."),
            concept("XOR of random 64-bit values per element is used as a range signature. What can it NOT detect?",
                    ["A value added twice: {1, 1} looks like the empty set", "A different order of the same elements", "A missing element that appears once", "Any change at all"], 0,
                    "x ^ x = 0, so pairs cancel. Use a sum (mod 2⁶⁴) when counts matter."),
            review("An AI wrote this quicksort for a contest where n = 2·10⁵. It gets TLE on one test. Why?", """
                void qs(vector<int>& a, int l, int r) {
                    if (l >= r) return;
                    int p = a[l], i = l;
                    for (int j = l + 1; j <= r; j++) if (a[j] < p) swap(a[++i], a[j]);
                    swap(a[l], a[i]);
                    qs(a, l, i - 1); qs(a, i + 1, r);
                }
                """, ["Line 3: the first element as pivot makes sorted or all-equal input O(n²)", "Line 4: the swap is O(n)",
                      "Line 6: recursion is always too deep for 2·10⁵", "Nothing is wrong"], 0,
                     "Sorted input gives one-sided splits. Pick a random pivot, and use three-way partitioning or std::sort for many equal keys."),
            review("An AI's solution picks random indices from an array of up to 10⁶ elements. It fails on Codeforces only for large n. Why?", """
                srand(time(0));
                for (int t = 0; t < 30; t++) {
                    int i = rand() % n;
                    if (2 * countOf(a[i]) > n) { cout << a[i] << "\\n"; return; }
                }
                cout << -1 << "\\n";
                """, ["Line 3: RAND_MAX can be 32767, so indices above it are never picked", "Line 1: srand must be called inside the loop",
                      "Line 2: 30 tries are far too few", "Nothing is wrong"], 0,
                     "On Windows-based judges rand() returns at most 32767. Use mt19937 seeded from the clock."),
            scenario("Your solution used `unordered_map<long long, int>` and passed pretests, then failed system testing with TLE on a hack. Best fix?",
                     ["A custom hash (splitmix64 mixed with a clock-based seed)", "Call reserve(1 << 20) before inserting",
                      "Switch to unordered_map<int, int>", "Add #pragma GCC optimize(\"O3\")"], 0,
                     "Reserve changes the bucket count but crafted keys can still target it. Only an unpredictable hash removes the attack."),
            scenario("You hash 10⁵ range queries with a 32-bit random sum, each with collision chance about 2⁻³². A friend says that's 'basically never wrong'. Is that right?",
                     ["Yes for one comparison, but use 64 bits when there are many queries or many pairs to compare", "No, random hashing is always wrong eventually",
                      "Yes, collisions are impossible with random values", "No, you must use XOR instead"], 0,
                     "Collision chances add up over comparisons, and comparing many items pairwise grows like a birthday problem. 64 bits keeps the total tiny."),
            order("Put the lines in order: check a random candidate for majority (prints `majority 4`).", [
                "mt19937 rng(7); vector<int> a{4, 4, 1, 4, 2, 4, 4};",
                "int cand = a[rng() % a.size()];",
                "int cnt = count(a.begin(), a.end(), cand);",
                "cout << (2 * cnt > (int)a.size() ? \"majority \" + to_string(cand) : string(\"try again\")) << \"\\n\";",
            ], "Set up, pick a random candidate, count it, then confirm.", expect="majority 4"),
        ],
        hook=hook(
            "A pickpocket who knows your route waits at your usual corner. Take a random route every day and no corner is worth waiting at. Random pivots and seeds do that to hackers.",
            "Randomise what an attacker could predict; check cheaply and repeat to shrink the error.",
        ),
    ),
    # ------------------------------------------------------------------ offline
    topic(
        "cp-adv-offline", "Offline processing and divide and conquer on queries", "mastery", 2, 5, 32,
        covers=[
            "Sorting queries and answering them in a convenient order, then printing in input order",
            "CDQ divide and conquer over time",
            "Offline DSU tricks: sorting edges and queries by weight, DSU with rollback",
            "Processing in reverse: turn deletions into insertions",
            "Time-split segment trees (offline dynamic connectivity)",
            "When online is required (queries encoded with the last answer, interactive)",
        ],
        brief=md("""
            - **Offline:** read every query first, answer in the easiest order, store each answer at its original index.
            - **Sort queries** and sweep: "how many values ≤ x" becomes a moving pointer; "values ≤ x in [l, r]" becomes Fenwick inserts in increasing order.
            - **Reverse:** DSU merges but can't split. If edges are only deleted, start from the final graph and add them back, last first.
            - **Threshold DSU:** "u to v using edges of weight ≤ w?" Sort edges and queries by weight; union as w grows.
            - **CDQ:** split operations by time, solve each half, then sweep once for left-half updates affecting right-half queries. 3D dominance in O(n log² n).
            - **Segment tree over time:** an edge alive during [l, r) goes into O(log T) nodes; DFS with a **rollback DSU** answers connectivity at each time.
            - **Trap:** if each query is decoded with the previous answer, you can't read ahead: the problem is forced online.
        """),
        deep=md("""
            ### The offline mindset
            Online algorithms must answer query i before seeing query i + 1. Most contest problems give all queries up front, so that restriction is self-imposed. Read them, tag each with its index, reorder freely, write `ans[idx]`, and print in input order at the end.

            ```cpp
            vector<int> a{5, 1, 4, 2, 8}, qs{3, 0, 8, 4};        // query: how many a[i] <= x?
            vector<int> idx(qs.size());
            iota(idx.begin(), idx.end(), 0);
            sort(a.begin(), a.end());
            sort(idx.begin(), idx.end(), [&](int i, int j) { return qs[i] < qs[j]; });
            vector<int> ans(qs.size());
            int p = 0;
            for (int i : idx) {
                while (p < (int)a.size() && a[p] <= qs[i]) p++;   // pointer only moves forward
                ans[i] = p;
            }
            // ans = 2 0 5 3, in input order
            ```

            The same sweep with a Fenwick tree answers "count values ≤ x inside [l, r]": sort values and queries by x, insert positions of values as x grows, and each query is a range sum. O((n + q) log n), no persistent structure needed.

            ### Process in reverse
            DSU merges sets in near-constant time but cannot undo a merge. When a problem only removes edges (roads closing, friendships ending) and asks for components after each removal, run time backwards: build the DSU from the edges that are never removed, then walk the removals from last to first, recording the answer and adding the edge back. Every deletion has become an insertion.

            ### Threshold queries with DSU
            "Can u reach v using only pipes of capacity ≥ c?" or "only roads of toll ≤ w?" Sort edges by weight and queries by threshold, union edges as the threshold passes them (as in Kruskal), and answer each query with two `find` calls. This is also how you build a **Kruskal reconstruction tree** when queries must stay online.

            ### DSU with rollback
            Union by size **without path compression** keeps every `find` O(log n) and changes exactly one parent per union. Push that change on a stack; to undo, pop and restore. Path compression rewrites many parents that you didn't record, so rollback breaks with it.

            ### CDQ divide and conquer
            Operations come in time order: updates ("add a point (x, y)") and queries ("how many points with x' ≤ x and y' ≤ y were added before me?"). CDQ splits the time range in half, solves each half recursively, then handles only the cross effect: updates from the left half on queries from the right half. Inside that step time no longer matters, so sort both by x and sweep with a Fenwick tree on y. Each level costs O(n log n), giving **O(n log² n)** for 3D partial order (time, x, y). The simplest instance is counting inversions with merge sort:

            ```cpp
            long long cdq(vector<int>& a, int l, int r) {      // pairs i < j with a[i] > a[j], in [l, r)
                if (r - l < 2) return 0;
                int m = (l + r) / 2;
                long long res = cdq(a, l, m) + cdq(a, m, r);   // inside each half
                vector<int> merged;
                for (int i = l, j = m; i < m || j < r;) {
                    if (j == r || (i < m && a[i] <= a[j])) merged.push_back(a[i++]);
                    else { res += m - i; merged.push_back(a[j++]); }  // cross pairs
                }
                copy(merged.begin(), merged.end(), a.begin() + l);
                return res;
            }
            ```

            ### Segment tree over time
            Edges are added **and** removed, with connectivity queries in between. Each edge is alive on an interval of query times [l, r). Put the edge into the O(log q) segment-tree nodes covering that interval. DFS the tree: on entering a node, union its edges in a rollback DSU; at a leaf, answer that time's query; on leaving, roll back. Total O((n + q) log q log n). The same trick works for any structure that supports undo but not delete (linear basis for XOR, bipartiteness checks with parity DSU).

            ### When online is required
            - The input says "the real query is x ⊕ last": you can't know query i + 1 until you've answered i.
            - Interactive problems.
            - Real systems answering requests as they arrive.

            Then you need online tools: persistent segment trees, wavelet trees, link-cut trees, or a Kruskal reconstruction tree. Spotting that a problem is *not* forced online often saves an hour.

            Use it when: queries are known in advance and some order (by value, by threshold, backwards in time) makes each one cheap.
        """),
        interview=[
            card("What does it mean to answer queries offline, and why does it help?",
                 "You read every query before answering, reorder them for convenience (by value, threshold or time) and store each answer at its original index. Monotone orders let pointers and simple structures replace heavy online ones.",
                 twists=["What input format makes offline impossible?"]),
            card("How do you handle edge deletions with a DSU?",
                 "If there are only deletions, process them in reverse: start with the edges never deleted, then add deleted edges back from last to first, recording answers along the way. With mixed adds and deletes, use a segment tree over time with a rollback DSU.",
                 twists=["Why can't DSU just 'un-union' two sets?"]),
            card("Why can't you use path compression in a DSU that supports rollback?",
                 "Path compression changes the parents of many nodes during a find, and those changes aren't recorded. Union by size alone changes one parent per union, which a stack can undo; finds stay O(log n).",
                 twists=["What's the complexity of find in a rollback DSU?"], trap=True),
            card("Explain CDQ divide and conquer.",
                 "Split operations by time, solve both halves recursively, then compute only the effect of left-half updates on right-half queries, where time order no longer matters, usually with a sort plus a Fenwick sweep. That gives O(n log² n) for 3D dominance counting.",
                 twists=["Counting inversions with merge sort is CDQ in disguise. Which part is the 'cross' step?"]),
            card("How would you answer 'is u connected to v using edges of weight ≤ w' for many queries?",
                 "Offline: sort edges and queries by weight, add edges to a DSU as the threshold rises, answer each query with find. Online: build a Kruskal reconstruction tree and use LCA.",
                 twists=["The thresholds are given xor-ed with the previous answer. What now?"]),
        ],
        checks=[
            predict("""
                vector<int> a{5, 1, 4, 2, 8}, qs{3, 0, 8, 4};
                vector<int> idx(qs.size());
                iota(idx.begin(), idx.end(), 0);
                sort(a.begin(), a.end());
                sort(idx.begin(), idx.end(), [&](int i, int j) { return qs[i] < qs[j]; });
                vector<int> ans(qs.size());
                int p = 0;
                for (int i : idx) {
                    while (p < (int)a.size() && a[p] <= qs[i]) p++;
                    ans[i] = p;
                }
                for (int x : ans) cout << x << " ";
                cout << "\\n";
                """, ["2 0 5 3", "0 2 3 5", "2 0 4 3", "5 3 2 0"], 0,
                    "Queries are handled in increasing x but answers are stored at their original index, so the output follows the input order."),
            fill("Fill in the sweep condition: count values ≤ x (prints `2 0 5 3`).", """
                vector<int> a{5, 1, 4, 2, 8}, qs{3, 0, 8, 4};
                vector<int> idx(qs.size());
                iota(idx.begin(), idx.end(), 0);
                sort(a.begin(), a.end());
                sort(idx.begin(), idx.end(), [&](int i, int j) { return qs[i] < qs[j]; });
                vector<int> ans(qs.size());
                int p = 0;
                for (int i : idx) {
                    while (p < (int)a.size() && a[p] ____ qs[i]) p++;
                    ans[i] = p;
                }
                for (int x : ans) cout << x << " ";
                cout << "\\n";
                """, ["<=", "<", ">=", "!="], 0,
                 "`<` would count values strictly below x (8 and 4 come out one short).", expect="2 0 5 3"),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct DSU {
                    vector<int> p; int comps;
                    DSU(int n) : p(n), comps(n) { iota(p.begin(), p.end(), 0); }
                    int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
                    void unite(int a, int b) { a = find(a); b = find(b); if (a != b) { p[a] = b; comps--; } }
                };
                int main() {
                    vector<pair<int, int>> edges{{0, 1}, {1, 2}, {2, 3}, {0, 3}};   // a cycle on 4 nodes
                    vector<int> del{1, 3, 0};                                       // edges removed in this order
                    vector<bool> gone(edges.size(), false);
                    for (int e : del) gone[e] = true;
                    DSU d(4);
                    for (int e = 0; e < 4; e++) if (!gone[e]) d.unite(edges[e].first, edges[e].second);
                    vector<int> ans(del.size());
                    for (int k = (int)del.size() - 1; k >= 0; k--) {
                        ans[k] = d.comps;                                  // components after the k-th removal
                        d.unite(edges[del[k]].first, edges[del[k]].second);
                    }
                    for (int x : ans) cout << x << " ";
                    cout << "\\n";
                }
                """, ["1 2 3", "3 2 1", "1 1 2", "2 3 4"], 0,
                    "Removing 1-2 leaves the cycle connected (1), removing 0-3 splits it (2), removing 0-1 isolates node 0 (3). Reverse order turned removals into unions."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                long long cdq(vector<int>& a, int l, int r) {
                    if (r - l < 2) return 0;
                    int m = (l + r) / 2;
                    long long res = cdq(a, l, m) + cdq(a, m, r);
                    vector<int> merged;
                    for (int i = l, j = m; i < m || j < r;) {
                        if (j == r || (i < m && a[i] <= a[j])) merged.push_back(a[i++]);
                        else { res += m - i; merged.push_back(a[j++]); }
                    }
                    copy(merged.begin(), merged.end(), a.begin() + l);
                    return res;
                }
                int main() {
                    vector<int> a{3, 1, 2, 5, 4};
                    cout << cdq(a, 0, a.size()) << "\\n";
                }
                """, ["3", "2", "4", "10"], 0,
                    "The inversions are (3,1), (3,2) and (5,4). Each is counted at the level where its two elements fall into different halves."),
            concept("What is the usual complexity of CDQ divide and conquer for 3D dominance counting (time, x, y)?",
                    ["O(n log² n)", "O(n log n)", "O(n²)", "O(n √n)"], 0,
                    "log n levels of recursion, each doing an O(n log n) sort-and-Fenwick sweep."),
            concept("Why can a plain DSU not support deleting an edge?",
                    ["A union forgets which edge joined the sets, and other edges may also connect them", "DSU arrays are read-only",
                     "Deleting is possible in O(1) with path compression", "Find would become O(n²)"], 0,
                    "After merging, the structure only knows 'same set', not why. Hence reverse processing or rollback."),
            concept("Edges arrive and you must answer 'are u and v connected using edges of weight ≤ w?' for 10⁵ offline queries. Best approach?",
                    ["Sort edges and queries by weight; union edges as the threshold grows", "Run BFS per query",
                     "Floyd-Warshall on the whole graph", "Binary search on w with a fresh DSU per step for each query"], 0,
                    "One Kruskal-style sweep answers every query in near O((m + q) α(n)) after sorting."),
            review("An AI answers sorted queries offline, but the output is wrong although every answer is computed correctly. Which line?", """
                sort(qs.begin(), qs.end());                 // qs: vector<pair<int,int>> of (x, original index)
                int p = 0;
                for (auto [x, id] : qs) {
                    while (p < n && a[p] <= x) p++;
                    cout << p << " ";
                }
                """, ["Line 5: answers come out in sorted order; store ans[id] = p and print in input order", "Line 1: sorting pairs is undefined",
                      "Line 4: p should restart at 0 for every query", "Nothing is wrong"], 0,
                     "The whole point of keeping the index is to put answers back in the input's order."),
            review("An AI wrote a DSU with rollback for a segment tree over time. Rollbacks leave the structure broken. Why?", """
                vector<int> par, sz;
                vector<pair<int, int>> history;              // (child root, old size of new root)
                int find(int x) { return par[x] == x ? x : par[x] = find(par[x]); }
                void unite(int a, int b) {
                    a = find(a); b = find(b);
                    if (a == b) return;
                    if (sz[a] > sz[b]) swap(a, b);
                    history.push_back({a, sz[b]});
                    par[a] = b; sz[b] += sz[a];
                }
                """, ["Line 3: path compression changes parents that history never records", "Line 7: union by size is wrong here",
                      "Line 8: history should store b, not a", "Nothing is wrong"], 0,
                     "Drop path compression (`return par[x] == x ? x : find(par[x]);`). Union by size alone keeps find at O(log n) and every change undoable."),
            scenario("A problem says: 'the k-th query's real parameters are the given ones xor-ed with the answer to query k - 1.' Your plan was to sort queries. What now?",
                     ["The problem is forced online; use an online structure such as a persistent segment tree", "Sort them anyway; xor doesn't change order",
                      "Answer all queries with last = 0", "Read the input backwards"], 0,
                     "You can't decode query k until you've answered k - 1, which is exactly what this format is designed to enforce."),
            scenario("A city's road network loses one road per day for 10⁵ days and you must report the number of connected regions each day. Roads are never rebuilt.",
                     ["Start from the final network and add the roads back in reverse, recording components with a DSU",
                      "Run BFS from scratch each day", "Use a DSU and delete edges directly", "Use Dijkstra each day"], 0,
                     "Only deletions means reverse processing works; each day becomes one union, O(α(n))."),
            order("Put the lines in order: answer 'how many values ≤ x' offline (prints `2 0 5 3`).", [
                "vector<int> a{5, 1, 4, 2, 8}, qs{3, 0, 8, 4}, idx(4), ans(4); int p = 0;",
                "iota(idx.begin(), idx.end(), 0); sort(a.begin(), a.end());",
                "sort(idx.begin(), idx.end(), [&](int i, int j) { return qs[i] < qs[j]; });",
                "for (int i : idx) { while (p < 5 && a[p] <= qs[i]) p++; ans[i] = p; }",
                "for (int x : ans) cout << x << \" \";",
                "cout << \"\\n\";",
            ], "Declare, number the queries, sort them by x, sweep once, then print in input order.", expect="2 0 5 3"),
        ],
        hook=hook(
            "A teacher checking 60 answer sheets doesn't grade them in the order students handed them in. She sorts by section, grades in one smooth pass, then hands each sheet back to its owner.",
            "Read all queries, answer in the easiest order, print in the input order.",
        ),
    ),
    # ------------------------------------------------------------------ interactive
    topic(
        "cp-adv-interactive", "Interactive problems", "interview", 2, 4, 25,
        covers=[
            "The protocol: print a query, flush, read the reply, print the final answer",
            "Flushing output (endl, flush, fflush) and why cin.tie(nullptr) matters",
            "Query limits and binary search: ⌈log₂ n⌉ queries",
            "Adaptive interactors that pick the worst consistent answer",
            "Testing interactive solutions locally (a fake judge, pipes)",
            "Common verdicts: Idleness limit exceeded, WA on too many queries, reading -1",
            "Examples: guess the number, find the hidden element or peak, min and max in 3n/2 comparisons",
        ],
        brief=md("""
            - In an **interactive** problem a judge program (the **interactor**) talks to yours: print a query like `? 50`, read the reply, finally print `! 37`.
            - **Flush after every query**: `cout << "? " << x << endl;` or `<< "\\n" << flush`. The fast-I/O line `cin.tie(nullptr)` removes the automatic flush before reads.
            - The query limit is the hint: 30 queries for n ≤ 10⁹ means binary search, since ⌈log₂ 10⁹⌉ = 30.
            - An **adaptive** interactor doesn't fix the hidden answer; it replies to force your worst case.
            - Test locally with a fake `ask()` that plays the judge; assert the query count fits.
            - **Idleness limit exceeded**: you didn't flush, or you're waiting for input that never comes. If the judge sends `-1`, exit at once.
            - Interview "API" questions (`compare(i, j)`, `isBroken(version)`) are interactive problems: count the calls.
            - **Trap:** debug prints on `cout` are read by the interactor as queries. Use `cerr`.
        """),
        deep=md("""
            ### How it works
            Your program's output is the interactor's input and the other way round. A typical exchange for "guess a number in [1, 100]":

            ```text
            you:   ? 50          judge: >      (your guess is too big)
            you:   ? 25          judge: <
            you:   ? 37          judge: =
            you:   ! 37
            ```

            Nothing reaches the judge until your output buffer is flushed. If you print a query and then wait to read the reply without flushing, both programs wait for each other until the time limit: **Idleness limit exceeded** on Codeforces, TLE elsewhere.

            ```cpp
            int ask(int x) {
                cout << "? " << x << endl;          // endl flushes
                string r;
                cin >> r;
                if (r == "-1") exit(0);             // judge says you broke a rule
                return r == "<" ? -1 : r == ">" ? 1 : 0;
            }
            ```

            By default `cin` is tied to `cout`, so reading flushes `cout` first. The usual template line `cin.tie(nullptr)` removes that, so flush yourself: `endl`, `cout << flush`, or `fflush(stdout)` after `printf`. In ordinary problems `endl` is slow; in interactive ones it's required (the number of queries is small anyway).

            ### Read the limit first
            The query limit tells you the algorithm:
            - ⌈log₂ n⌉ queries: binary search over the answer or position.
            - n + small: one query per element, maybe with a clever order.
            - ⌈3n/2⌉ - 2 comparisons: min and max together (compare pairs, then the smaller with the current min and the larger with the current max).
            - 2·log n or log₃ n: ternary-style splits or two binary searches.

            Count exactly. ⌈log₂ 10⁶⌉ = 20, so a limit of 20 leaves no spare query for a "check" at the end; print the answer without asking about it.

            ### Find the hidden element
            Classic shapes:
            - **Guess the number:** binary search on the replies.
            - **Peak of a mountain array** (values rise then fall, you can read a[i] at a cost): compare a[m] with a[m + 1]; if rising, the peak is right of m. About 2·log₂ n reads.
            - **Hidden index with "is it ≤ k?" queries:** binary search on k.
            - **Hidden permutation from sums or comparisons:** spend n - 1 queries on differences to a fixed element, then fix the offset.

            ### Adaptive interactors
            Some interactors keep the hidden value undecided and always pick the reply that leaves the most candidates consistent with everything said so far. Any strategy that works "on average" fails against them; one that's optimal in the **worst case** (like binary search) still fits. Randomised strategies are fine only if their guarantee doesn't depend on the hidden value being random.

            ### Testing locally
            1. Wrap the I/O in one function `ask(x)`. Under `#ifdef LOCAL`, make it compute the reply from a hidden value instead of reading `cin`, and count calls.
            2. Loop over many hidden values (and an adaptive version if the problem allows one) and assert the count never exceeds the limit.
            3. For the real protocol, run your solution against a small judge program with a named pipe: `mkfifo io; ./judge < io | ./sol > io`.

            ### Verdicts you'll see
            - **Idleness limit exceeded:** missing flush, or reading more replies than the judge sends.
            - **Wrong answer:** wrong final answer, too many queries, or a malformed query (wrong format, value out of range).
            - **Reading -1:** the interactor noticed a mistake. Exit immediately; continuing can turn a clear WA into a confusing verdict.
            - Debug output on `cout` corrupts the conversation; print it to `cerr`, which the judge ignores.

            Use it when: the statement says "interaction" or "this is an interactive problem", or an interview gives you an API to call instead of the data itself.
        """),
        interview=[
            card("Why must you flush in interactive problems?",
                 "Output sits in a buffer until it's flushed. The interactor can't answer a query it hasn't received, so both programs wait and you get Idleness limit exceeded. Flush after every query with endl, flush or fflush.",
                 twists=["Your solution works locally in a terminal but gets Idleness limit on the judge. What changed?",
                         "Your template has cin.tie(nullptr). Why does that matter here and nowhere else?"]),
            card("You can ask whether the hidden number is ≥ x, at most 30 times, n ≤ 10⁹. Strategy?",
                 "Binary search: each answer halves the candidates, and ⌈log₂ 10⁹⌉ = 30, so it fits exactly. Don't waste a query confirming the final value.",
                 twists=["The limit is 29. Is any strategy guaranteed to work?"], trap=True),
            card("What is an adaptive interactor?",
                 "One that doesn't fix the hidden answer in advance but chooses each reply to keep as many possibilities alive as possible. It turns your worst case into your actual case.",
                 twists=["Your randomised solution uses few queries on average. Is it safe against an adaptive judge?"]),
            card("Find both the minimum and the maximum of n elements using as few comparisons as possible.",
                 "Compare elements in pairs, then compare the smaller of each pair with the current minimum and the larger with the current maximum: 3 comparisons per 2 elements, ⌈3n/2⌉ - 2 in total instead of 2n - 2.",
                 twists=["Why is ⌈3n/2⌉ - 2 a lower bound, not just a good upper bound?"]),
            card("How do you test an interactive solution before submitting?",
                 "Put all I/O in one ask function, swap in a local fake judge that computes replies from a hidden value and counts queries, loop over many hidden values and assert the limit holds. For the real protocol, connect it to a judge program with a pipe.",
                 twists=["What would a fake judge for an adaptive problem need to do differently?"]),
        ],
        checks=[
            predict("""
                int hidden = 37, queries = 0;
                auto ask = [&](int x) { queries++; return x < hidden ? '<' : x > hidden ? '>' : '='; };
                int lo = 1, hi = 100;
                while (true) {
                    int mid = (lo + hi) / 2;
                    char r = ask(mid);
                    if (r == '=') { cout << mid << " " << queries << "\\n"; break; }
                    if (r == '<') lo = mid + 1; else hi = mid - 1;
                }
                """, ["37 3", "37 7", "37 6", "50 1"], 0,
                    "Queries 50, 25, 37. The fake ask() plays the judge, which is how you test locally."),
            predict("""
                int clo = 1, chi = 100, queries = 0;      // the adaptive judge's consistent range
                auto ask = [&](int x) {
                    queries++;
                    if (clo == chi && clo == x) return '=';
                    int below = max(0, min(chi, x - 1) - clo + 1), above = max(0, chi - max(clo, x + 1) + 1);
                    if (below >= above) { chi = min(chi, x - 1); return '>'; }
                    clo = max(clo, x + 1); return '<';
                };
                int lo = 1, hi = 100;
                while (true) {
                    int mid = (lo + hi) / 2;
                    char r = ask(mid);
                    if (r == '=') break;
                    if (r == '<') lo = mid + 1; else hi = mid - 1;
                }
                cout << queries << "\\n";
                """, ["7", "1", "3", "100"], 0,
                    "The adaptive judge always keeps the bigger side alive, forcing binary search to its worst case: ⌈log₂ 100⌉ = 7. Still within a limit of 7."),
            predict("""
                int q = 0;
                long long n = 1000000000;
                while ((1LL << q) < n) q++;
                cout << q << "\\n";
                """, ["30", "29", "31", "9"], 0, "2³⁰ ≈ 1.07·10⁹ is the first power of two ≥ 10⁹, so binary search needs 30 queries."),
            predict("""
                vector<int> a{3, 9, 1, 7, 4, 8, 2, 6};
                int cmp = 0;
                auto lt = [&](int i, int j) { cmp++; return a[i] < a[j]; };
                int mn = 0, mx = 1;
                if (lt(1, 0)) swap(mn, mx);
                for (int i = 2; i + 1 < (int)a.size(); i += 2) {
                    int s = i, b = i + 1;
                    if (lt(b, s)) swap(s, b);
                    if (lt(s, mn)) mn = s;
                    if (lt(mx, b)) mx = b;
                }
                cout << a[mn] << " " << a[mx] << " " << cmp << "\\n";
                """, ["1 9 10", "1 9 14", "1 9 8", "3 9 10"], 0,
                    "Pairs cost 3 comparisons per 2 elements: 1 + 3·3 = 10 = 3·8/2 - 2, instead of 2·(8 - 1) = 14."),
            predict("""
                vector<int> a{1, 4, 6, 9, 7, 5, 2};      // rises, then falls
                int reads = 0;
                auto get = [&](int i) { reads++; return a[i]; };
                int lo = 0, hi = (int)a.size() - 1;
                while (lo < hi) {
                    int m = (lo + hi) / 2;
                    if (get(m) < get(m + 1)) lo = m + 1; else hi = m;
                }
                cout << lo << " " << reads << "\\n";
                """, ["3 6", "3 7", "6 3", "4 6"], 0,
                    "Each step compares a[m] with a[m + 1] (2 reads) and keeps the side that still rises. Three steps find the peak at index 3."),
            fill("Fill in the update so binary search finds 99 within the 20-query cap (prints `99 6`).", """
                int hidden = 99, queries = 0;
                auto ask = [&](int x) { queries++; return x < hidden ? '<' : x > hidden ? '>' : '='; };
                int lo = 1, hi = 100;
                bool found = false;
                for (int it = 0; it < 20 && !found; it++) {
                    int mid = (lo + hi) / 2;
                    char r = ask(mid);
                    if (r == '=') { cout << mid << " " << queries << "\\n"; found = true; }
                    else if (r == '<') lo = ____;
                    else hi = mid - 1;
                }
                if (!found) cout << "not found\\n";
                """, ["mid + 1", "mid", "mid - 1", "hi"], 0,
                 "mid is known to be too small, so the next range starts at mid + 1. `mid` wastes queries and `mid - 1` can loop on the same guess.",
                 expect="99 6"),
            concept("Your template has `ios::sync_with_stdio(false); cin.tie(nullptr);`. What must you add in an interactive problem?",
                    ["A flush after every query (endl or cout << flush)", "Nothing; reading cin flushes cout anyway", "A call to cin.sync() before each read", "Remove '\\n' from the output"], 0,
                    "cin.tie(nullptr) is exactly what stops cin from flushing cout before a read."),
            review("An AI's interactive solution gets 'Idleness limit exceeded' on test 1. Which line is the problem?", """
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int lo = 1, hi = n;
                while (lo < hi) {
                    int mid = (lo + hi) / 2;
                    cout << "? " << mid << "\\n";
                    string r; cin >> r;
                    if (r == ">=") lo = mid; else hi = mid - 1;
                }
                """, ["Line 6: the query is never flushed, so the judge never sees it", "Line 5: mid should be computed with long long",
                      "Line 7: the reply should be read with getline", "Nothing is wrong"], 0,
                     "With cin untied, the query stays in the buffer while the program waits for a reply. (Line 5 also needs `(lo + hi + 1) / 2` because of `lo = mid`: a second bug worth spotting.)"),
            review("An AI added debugging to its interactive solution and now gets Wrong Answer immediately. Why?", """
                int ask(int x) {
                    cout << "asking " << x << endl;
                    cout << "? " << x << endl;
                    int r; cin >> r;
                    return r;
                }
                """, ["Line 2: debug text on cout is sent to the interactor as a malformed query; use cerr", "Line 3: endl is too slow",
                      "Line 4: the reply must be read as a string", "Nothing is wrong"], 0,
                     "stdout is the conversation with the judge. Diagnostics go to stderr."),
            review("The interactor replies -1 when a query is invalid. An AI's loop ignores it. What's the risk?", """
                for (int i = 0; i < 30; i++) {
                    cout << "? " << guess << endl;
                    int r; cin >> r;
                    if (r == 0) { cout << "! " << guess << endl; return 0; }
                    guess += (r > 0 ? step : -step); step /= 2;
                }
                """, ["After -1 it keeps querying a judge that stopped, giving an Idleness or confusing verdict instead of a clear WA",
                      "Line 2: endl must be '\\n' here", "Line 1: 30 iterations is always too many", "Nothing is wrong"], 0,
                     "Treat -1 as 'stop now': exit(0) so the verdict points at the real mistake."),
            scenario("A take-home gives you a function `bool isFaulty(int build)` that is expensive to call; builds 1..n are fine up to some point and faulty after it. n = 10⁹. What do you do?",
                     ["Binary search for the first faulty build: about 30 calls", "Call it for every build from 1 to n",
                      "Call it on random builds until one is faulty", "Cache all n results first, then search"], 0,
                     "It's an interactive problem in an API's clothes: a monotone yes/no predicate means binary search."),
            order("Put the lines in order: a local fake judge and binary search (prints `37 3`).", [
                "int hidden = 37, queries = 0, lo = 1, hi = 100;",
                "auto ask = [&](int x) { queries++; return x < hidden ? '<' : x > hidden ? '>' : '='; };",
                "while (true) {",
                "    int mid = (lo + hi) / 2; char r = ask(mid);",
                "    if (r == '=') { cout << mid << \" \" << queries << \"\\n\"; break; }",
                "    else if (r == '<') lo = mid + 1; else hi = mid - 1;",
                "}",
            ], "Set up the hidden value, define the fake ask, then loop: query the middle, stop on '=', otherwise shrink the range.", expect="37 3"),
        ],
        hook=hook(
            "An interactive problem is a phone call with an examiner. You ask one question, wait for the answer, then ask the next. Mumbling into a phone that isn't connected (no flush) gets you silence until time runs out.",
            "Query, flush, read, repeat. Count your questions against the limit.",
        ),
    ),
    # ------------------------------------------------------------------ heuristic
    topic(
        "cp-adv-heuristic", "Heuristic contests: greedy plus local search", "mastery", 1, 5, 30,
        covers=[
            "Scoring-based problems: no single right answer, score per test",
            "Greedy starting solutions",
            "Hill climbing and simulated annealing (acceptance exp(-Δ/T), cooling schedule)",
            "Beam search for step-by-step decisions",
            "Time management in short and long contests (check the clock, leave a margin)",
            "AtCoder Heuristic Contest style, local testers and fast score deltas",
        ],
        brief=md("""
            - **Heuristic** contests set NP-hard problems (routing, packing, scheduling). Every valid output scores; better outputs score more.
            - Start with a fast valid **greedy** and submit it early.
            - **Hill climbing:** make a small random change (a move); keep it if the score isn't worse, else undo. It gets stuck in **local optima**.
            - **Simulated annealing:** also accept a worse move with probability `exp(-Δ/T)` as the temperature T falls. Early it explores; late it polishes.
            - **Beam search:** build the answer step by step, keeping the best W partial answers.
            - Compute a move's score **change** in O(1), not a full rescore: more iterations, better results.
            - Loop until a time budget (say 1.8 s of 2 s) on `chrono::steady_clock`.
            - **AtCoder Heuristic Contest** (AHC): 4-hour and 1-2 week rounds, with a tester and visualiser provided.
            - **Trap:** using the whole time limit for search leaves no time to print the answer: TLE scores zero.
        """),
        deep=md("""
            ### What changes in a heuristic contest
            There's no "Accepted". Each test gets a score (total distance saved, items packed, penalty avoided), and your rank is the sum, often relative to the best submission on each test. The problems are too hard to solve exactly, so the game is: a valid answer fast, then steady improvement, measured carefully. AtCoder Heuristic Contest is the main venue today; Topcoder Marathon Matches and Google's former Hash Code were earlier homes for the style. The same skills (cheap evaluation, search under a time budget) are used in real scheduling, routing and some trading systems.

            ### Step 1: a greedy baseline
            Build any valid solution quickly: assign each job to the least loaded machine, visit the nearest unvisited city, place the biggest item first. Submit it in the first half hour so you're on the board.

            ```cpp
            vector<int> w{8, 7, 6, 5, 4};               // split into two groups with close sums
            int a = 0, b = 0;
            for (int x : w) (a <= b ? a : b) += x;      // largest first into the lighter group
            // a = 17, b = 13: difference 4, but 8 + 7 = 6 + 5 + 4 is perfect
            ```

            ### Step 2: local search
            Define a **neighbourhood**: small changes such as moving one item, swapping two, or reversing a segment of a tour (2-opt). Hill climbing tries random moves and keeps those that don't hurt. On the example above, single moves from the 17/13 split all make things worse, so hill climbing stays at 4: a local optimum.

            ### Simulated annealing
            Accept a move that worsens the score by Δ with probability exp(-Δ/T). At high T almost everything is accepted; as T falls toward 0 only improvements survive.

            ```cpp
            mt19937 rng(1);
            int cur = diff(), best = cur;
            for (int it = 0; it < ITERS; it++) {
                double T = T0 * pow(T1 / T0, (double)it / ITERS);   // geometric cooling
                int i = rng() % n;
                side[i] ^= 1;                                       // the move
                int nxt = diff();                                   // ideally an O(1) delta
                double u = rng() / 4294967296.0;                    // uniform in [0, 1)
                if (nxt <= cur || u < exp((cur - nxt) / T)) cur = nxt;
                else side[i] ^= 1;                                  // undo
                best = min(best, cur);                              // keep the best state too
            }
            ```

            Tuning tips: set T0 to the size of a typical bad move's Δ, so early on such moves are accepted often; set T1 so that by the end almost none are. Drive progress by elapsed time rather than iterations in the real contest. Save the best state, not only the final one.

            ### Make each move cheap
            The number of iterations decides the quality. Recomputing a tour's full length after a 2-opt move is O(n); the change is just four edges, O(1). Keep running totals, update them on a move, and roll back on rejection. This often matters more than the cleverness of the search.

            ### Beam search
            When the answer is a sequence of decisions (moves in a puzzle, the order of jobs), expand every partial answer in the beam by each possible next step, score them with an evaluation function, and keep the best W. Cost is about steps × W × branching × evaluation. Remove duplicate states (a hash of the state) so the beam doesn't fill with copies, and add a little lookahead or diversity if it keeps converging on one family.

            ### Time management
            ```cpp
            auto start = chrono::steady_clock::now();
            auto elapsed = [&] { return chrono::duration<double>(chrono::steady_clock::now() - start).count(); };
            for (int it = 0; ; it++) {
                if ((it & 255) == 0 && elapsed() > 1.8) break;     // check the clock every 256 moves
                // ... one move ...
            }
            ```

            Leave a margin for output and for slower judge machines. In a long contest, build a **local tester**: run many seeds in parallel, record the average (or relative) score, and keep a change only if it improves the average, not one lucky test. Use the official visualiser to see where your solution is bad.

            Use it when: the problem says "score", "minimise the penalty" or "the better your output, the more points", or a real task is an optimisation with no exact fast algorithm.
        """),
        interview=[
            card("What is the difference between hill climbing and simulated annealing?",
                 "Hill climbing only accepts moves that don't make the score worse, so it stops at the first local optimum. Simulated annealing also accepts worse moves with probability exp(-Δ/T) and lowers T over time, so it can escape local optima early and settle down later.",
                 twists=["What happens to simulated annealing if T stays very high the whole time? And if it starts near 0?"]),
            card("How do you choose the starting and final temperatures?",
                 "Look at the typical Δ of a bad move. T0 should accept such moves fairly often (exp(-Δ/T0) around 0.3-0.5); T1 should make them almost never accepted. Cool geometrically between them, driven by elapsed time.",
                 twists=["Your score improves when you double the iterations but not when you change T0. What does that suggest?"]),
            card("What is beam search, and when would you use it instead of annealing?",
                 "Build the answer step by step, keeping the W best partial answers by an evaluation function at each step. It suits problems that are naturally a sequence of decisions, where a full solution can't be changed by small local moves easily.",
                 twists=["Your beam fills with near-identical states. How do you fix it?"]),
            card("Why does computing the score delta matter so much?",
                 "Search quality grows with the number of moves tried in the time limit. If a move changes a few parts of the solution, update the score from those parts in O(1) instead of recomputing O(n), which can mean 100x more iterations.",
                 twists=["For a 2-opt move on a tour, which edges change?"]),
            card("Your annealing runs until exactly the 2-second limit, then prints. What goes wrong?",
                 "Printing and cleanup take time and judge machines vary, so it can exceed the limit and score zero. Stop at a margin (for example 1.8 s) and check the clock every few hundred iterations to keep the overhead small.",
                 twists=["Why not check the clock on every iteration?"], trap=True),
        ],
        checks=[
            predict("""
                vector<int> w{8, 7, 6, 5, 4};
                int a = 0, b = 0;
                for (int x : w) (a <= b ? a : b) += x;
                cout << a << " " << b << "\\n";
                """, ["17 13", "15 15", "18 12", "13 17"], 0,
                    "Each value goes to the lighter group: 8 to a, 7 and 6 to b, then 5 and 4 to a, giving 17 vs 13. A perfect 15/15 split exists, so greedy is only a start."),
            predict("""
                vector<int> w{8, 7, 6, 5, 4};
                vector<int> side(5, 0);
                auto diff = [&]() { int s = 0; for (int i = 0; i < 5; i++) s += side[i] ? w[i] : -w[i]; return abs(s); };
                mt19937 rng(1);
                int cur = diff();
                for (int it = 0; it < 200; it++) {
                    int i = rng() % 5;
                    side[i] ^= 1;
                    int nxt = diff();
                    if (nxt <= cur) cur = nxt; else side[i] ^= 1;
                }
                cout << cur << "\\n";
                """, ["4", "0", "30", "2"], 0,
                    "Hill climbing reaches a split where every single move makes things worse, and stops there, though 0 is possible."),
            predict("""
                vector<int> w{8, 7, 6, 5, 4};
                vector<int> side(5, 0);
                auto diff = [&]() { int s = 0; for (int i = 0; i < 5; i++) s += side[i] ? w[i] : -w[i]; return abs(s); };
                mt19937 rng(1);
                int cur = diff(), best = cur;
                for (int it = 0; it < 2000; it++) {
                    double T = 10.0 * pow(0.01 / 10.0, it / 2000.0);
                    int i = rng() % 5;
                    side[i] ^= 1;
                    int nxt = diff();
                    double u = rng() / 4294967296.0;
                    if (nxt <= cur || u < exp((cur - nxt) / T)) cur = nxt; else side[i] ^= 1;
                    best = min(best, cur);
                }
                cout << best << "\\n";
                """, ["0", "4", "30", "2"], 0,
                    "Accepting some worse moves while T is high lets the search climb out of the 4 trap and find the perfect 15/15 split."),
            predict("""
                cout << fixed << setprecision(3) << exp(-10.0 / 10.0) << " " << exp(-10.0 / 1.0) << "\\n";
                """, ["0.368 0.000", "0.368 0.368", "1.000 0.000", "0.100 0.010"], 0,
                    "A move that is 10 worse is accepted 37% of the time at T = 10, and almost never (4.5·10⁻⁵) at T = 1."),
            predict("""
                double T0 = 100, T1 = 1, progress = 0.5;
                cout << fixed << setprecision(1) << T0 * pow(T1 / T0, progress) << "\\n";
                """, ["10.0", "50.5", "50.0", "1.0"], 0,
                    "Geometric cooling: halfway between 100 and 1 on a log scale is 10, not the arithmetic midpoint."),
            fill("Fill in the acceptance test for a minimisation problem (worse moves accepted with probability exp(-Δ/T)).", """
                int nxt = diff();
                double u = rng() / 4294967296.0;
                if (nxt <= cur || u < exp(____ / T)) cur = nxt;
                else undo();
                """, ["(cur - nxt)", "(nxt - cur)", "cur", "nxt"], 0,
                 "For a worse move nxt > cur, so cur - nxt is negative and exp gives a probability below 1. With nxt - cur every move would be accepted."),
            concept("Why does simulated annealing sometimes accept a move that makes the score worse?",
                    ["To escape local optima while the temperature is high", "Because the random generator is biased",
                     "To finish faster", "It never does; that would be a bug"], 0,
                    "Accepting some bad moves lets the search cross 'hills' to reach better regions. As T falls, it stops doing so."),
            concept("A beam search runs 1000 steps with width 200 and 8 choices per state, and each evaluation is O(1). About how many evaluations is that?",
                    ["1.6·10⁶", "1.6·10⁹", "8²⁰⁰", "2·10⁵"], 0,
                    "steps × width × branching = 1000 × 200 × 8. That's why beam width is the knob you tune to the time limit."),
            review("An AI's simulated annealing for a minimisation problem wanders randomly and ends worse than its greedy start. Which line is wrong?", """
                for (int it = 0; it < iters; it++) {
                    double T = T0 * pow(T1 / T0, (double)it / iters);
                    Move m = randomMove();
                    long long d = delta(m);                 // new score minus old score
                    if (d <= 0 || rnd01() < exp(d / T)) apply(m);
                }
                """, ["Line 5: exp(d / T) is ≥ 1 for worse moves, so every move is accepted; use exp(-d / T)", "Line 2: cooling must be linear",
                      "Line 3: moves must be chosen greedily, not randomly", "Nothing is wrong"], 0,
                     "For d > 0, exp(d/T) > 1 always beats a uniform number, turning the search into a random walk."),
            review("An AI's heuristic solution gets TLE on several tests although its search loop checks the time. Why?", """
                auto start = chrono::steady_clock::now();
                while (chrono::duration<double>(chrono::steady_clock::now() - start).count() < 2.0) {
                    improve();
                }
                printAnswer();                               // time limit: 2 seconds
                """, ["Line 2: it searches until the full limit, leaving no time for output and start-up; stop at about 1.8 s",
                      "Line 1: steady_clock can't measure seconds", "Line 3: improve() must be recursive", "Nothing is wrong"], 0,
                     "Reading input, printing and machine differences all eat into the limit. Leave a margin."),
            scenario("A 4-hour AtCoder Heuristic Contest starts. What's the best first hour?",
                     ["Read the problem and tester, submit a simple valid greedy, then set up local scoring over many seeds",
                      "Write a full simulated annealing before submitting anything", "Search for an exact polynomial algorithm",
                      "Wait for others' scores to decide the approach"], 0,
                     "A valid early score guards against disasters, and a local tester makes every later change measurable."),
            order("Put the simulated-annealing loop in order.", [
                "while (elapsed() < LIMIT) {",
                "    double T = T0 * pow(T1 / T0, elapsed() / LIMIT); Move m = randomMove();",
                "    long long d = delta(m);",
                "    if (d <= 0 || rnd01() < exp(-d / T)) apply(m);",
                "    if (score < bestScore) { bestScore = score; saveBest(); }",
                "}",
                "printBest();",
            ], "Loop until the time budget: temperature and a proposed move, its score change, accept or reject, remember the best state; print the best after the loop."),
        ],
        hook=hook(
            "Annealing is how a blacksmith treats steel: heat it so the atoms move freely, then cool it slowly so they settle into a strong pattern. Cool too fast and it freezes in a weak, brittle shape: a local optimum.",
            "Greedy first, then many cheap moves; accept some bad ones early, almost none late.",
        ),
    ),
]

MEDIA = {
    "cp-adv-fft": [
        diagram(
            "Multiplying with NTT",
            "Transform both padded coefficient arrays, multiply value by value, and transform back. The two transforms and the inverse cost O(n log n); the multiply is O(n).",
            [
                box("a", "A coefficients", 0, 0, "padded to 2^k ≥ n + m - 1", "name"),
                box("b", "B coefficients", 0, 2, "padded to the same length", "name"),
                box("fa", "A at roots of unity", 1, 0, "ntt(a)", "plain"),
                box("fb", "B at roots of unity", 1, 2, "ntt(b)", "plain"),
                box("mul", "pointwise multiply", 2, 1, "O(n)", "accent"),
                box("inv", "inverse NTT", 3, 1, "then multiply by 1/n", "plain"),
                box("c", "C = A · B", 4, 1, "trim to n + m - 1 terms", "object"),
            ],
            [arrow("a", "fa", "O(n log n)"), arrow("b", "fb", "O(n log n)"), arrow("fa", "mul"), arrow("fb", "mul"),
             arrow("mul", "inv"), arrow("inv", "c", "O(n log n)")],
        ),
    ],
    "cp-adv-offline": [
        diagram(
            "Deletions become insertions when you run time backwards",
            "Top row: the problem removes edges from a 4-cycle. Bottom row: the solution starts from the final graph in a DSU and adds the edges back, recording the same answers in reverse.",
            [
                box("g", "full 4-cycle", 0, 0, "edges 0-1 1-2 2-3 0-3", "muted"),
                box("d1", "remove 1-2", 1, 0, "1 component", "plain"),
                box("d2", "remove 0-3", 2, 0, "2 components", "plain"),
                box("d3", "remove 0-1", 3, 0, "3 components", "plain"),
                box("r3", "DSU: edge 2-3 only", 3, 2, "record 3", "accent"),
                box("r2", "add 0-1 back", 2, 2, "record 2", "accent"),
                box("r1", "add 0-3 back", 1, 2, "record 1", "accent"),
            ],
            [arrow("g", "d1"), arrow("d1", "d2"), arrow("d2", "d3"), arrow("d3", "r3", "same graph", dashed=True),
             arrow("r3", "r2", "unite"), arrow("r2", "r1", "unite")],
        ),
    ],
    "cp-adv-interactive": [
        diagram(
            "A guess-the-number conversation",
            "Every query is printed and flushed before your program waits for the reply. The adaptive version of this judge would pick each reply to keep the most numbers possible.",
            [
                box("s1", "you: ? 50", 0, 0, "flush", "name"),
                box("j1", "judge: >", 1, 0, "too big", "object"),
                box("s2", "you: ? 25", 2, 0, "flush", "name"),
                box("j2", "judge: <", 3, 0, "too small", "object"),
                box("s3", "you: ? 37", 4, 0, "flush", "name"),
                box("j3", "judge: =", 4, 1, "found", "object"),
                box("s4", "you: ! 37", 3, 1, "3 queries, limit 7", "accent"),
            ],
            [arrow("s1", "j1"), arrow("j1", "s2"), arrow("s2", "j2"), arrow("j2", "s3"), arrow("s3", "j3"), arrow("j3", "s4")],
        ),
    ],
    "cp-adv-heuristic": [
        diagram(
            "One loop of simulated annealing",
            "Start from a greedy answer, then repeat cheap moves until the time budget runs out. Worse moves are sometimes kept while T is high; the best state seen is what you print.",
            [
                box("g", "greedy start", 0, 1, "valid answer fast", "name"),
                box("m", "propose a move", 1, 1, "flip, swap, 2-opt", "plain"),
                box("d", "score change Δ", 2, 1, "O(1) if possible", "plain"),
                box("acc", "accept?", 3, 1, "Δ ≤ 0 or u < exp(-Δ/T)", "accent"),
                box("keep", "keep it", 4, 0, "update best", "plain"),
                box("undo", "undo it", 4, 2, None, "plain"),
                box("cool", "lower T", 2, 3, "by elapsed time", "muted"),
                box("out", "print best", 0, 3, "at about 90% of limit", "object"),
            ],
            [arrow("g", "m"), arrow("m", "d"), arrow("d", "acc"), arrow("acc", "keep", "yes"), arrow("acc", "undo", "no"),
             arrow("keep", "cool"), arrow("undo", "cool"), arrow("cool", "m", "repeat", dashed=True), arrow("cool", "out", "time up")],
        ),
    ],
}
