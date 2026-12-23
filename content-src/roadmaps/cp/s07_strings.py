from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 7,
    "id": "cp-strings",
    "title": "String algorithms",
    "goal": "Match, hash and index strings with the contest-standard algorithms.",
}

TOPICS = [
    topic(
        "cp-str-prefix-z", "Prefix function, Z-function and KMP", "interview", 3, 6, 35,
        covers=[
            "The prefix function: longest proper border of every prefix, in O(n)",
            "KMP matching, with or without a separator",
            "Z-function, the Z-box, and its uses",
            "Periods and borders: smallest period is n − π[n−1]",
            "Counting occurrences of a pattern, and of every prefix",
            "Automaton from the prefix function for O(1) transitions",
        ],
        brief=md("""
            - A **border** is a proper prefix that is also a suffix (`aba` in `abacaba`).
            - **Prefix function** `π[i]`: longest border of `s[0..i]` (`aabaaab` → `0 1 0 1 2 2 3`). O(n): on a mismatch, fall back with `k = π[k−1]`.
            - **KMP**: π of the pattern, then scan the text with the same fallback; `k == |p|` means a match ends here. O(n + m), overlaps included.
            - **Z-function** `z[i]`: longest common prefix of `s` and `s[i..]`. Also O(n), using the window `[l, r)` that matched furthest right.
            - **Periods**: the smallest is `n − π[n−1]`; `s` is a whole repetition only if `n % p == 0`. The chain `π[n−1], π[π[n−1]−1], …` lists every border.
            - An **automaton** `aut[state][c]` makes each step O(1) worst case, for DP over strings.
            - **Trap:** in the `p + '#' + t` trick, the separator must not occur in `p` or `t`, or matches cross the join.
        """),
        deep=md("""
            ### The prefix function
            `π[i]` is the length of the longest proper prefix of `s[0..i]` that is also its suffix. If the border of `s[0..i−1]` has length `k`, the next one can only be `k + 1` (when `s[i] == s[k]`) or the extension of a **shorter** border. The shorter borders are exactly `π[k−1]`, `π[π[k−1]−1]`, … so we walk that chain.

            ```cpp
            vector<int> prefix_function(const string& s) {
                int n = s.size();
                vector<int> pi(n);
                for (int i = 1; i < n; i++) {
                    int k = pi[i - 1];
                    while (k > 0 && s[i] != s[k]) k = pi[k - 1];
                    if (s[i] == s[k]) k++;
                    pi[i] = k;
                }
                return pi;
            }
            // "abacaba" -> 0 0 1 0 1 2 3
            ```

            Why O(n): `k` grows by at most 1 per step, and each `while` iteration shrinks it. Total shrinking can't exceed total growing, so the loop does at most 2n steps overall.

            ### KMP matching
            Two ways. The concatenation trick computes π of `p + '#' + t` and reports every position where π equals `|p|`. It is short but needs a character in neither string. The direct scan needs no separator:

            ```cpp
            vector<int> find_all(const string& p, const string& t) {
                vector<int> pi = prefix_function(p), res;
                int k = 0;
                for (int i = 0; i < (int)t.size(); i++) {
                    while (k > 0 && t[i] != p[k]) k = pi[k - 1];
                    if (t[i] == p[k]) k++;
                    if (k == (int)p.size()) { res.push_back(i - k + 1); k = pi[k - 1]; }
                }
                return res;   // start indices, overlapping matches included
            }
            ```

            After a full match, `k = pi[k − 1]` keeps the overlap, so `aba` in `abababa` is found 3 times.

            ### Z-function
            `z[i]` = length of the longest common prefix of `s` and `s[i..]` (`z[0]` is usually set to 0 or n by convention). Keep the segment `[l, r)` that matched furthest right. Inside it, `s[i..r)` equals `s[i−l..r−l)`, so `z[i]` starts at `min(r − i, z[i − l])` and only extends past `r` by direct comparison. `r` only moves right, so it's O(n).

            ```cpp
            vector<int> z_function(const string& s) {
                int n = s.size();
                vector<int> z(n);
                for (int i = 1, l = 0, r = 0; i < n; i++) {
                    if (i < r) z[i] = min(r - i, z[i - l]);
                    while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
                    if (i + z[i] > r) l = i, r = i + z[i];
                }
                return z;
            }
            ```

            Z is the more natural tool for questions about **where a prefix reappears**: matching (`z[i] ≥ |p|` in `p + '#' + t`), "longest prefix of p at each position of t", or checking periods (`p` is a period if `p + z[p] == n`). π and Z carry the same information and each can be converted to the other in O(n); use whichever makes your reasoning shorter.

            ### Periods and borders
            `p` is a period (`s[i] == s[i + p]` for all valid i) exactly when `n − p` is a border length. So the smallest period is `n − π[n−1]`, and the set of all periods is `n − b` for every border `b` on the chain. `abcabcab` has smallest period 3 but isn't a power of `abc`, because 8 % 3 ≠ 0. Classic uses: "is this string `x` repeated k times?", "shortest string whose infinite repetition contains s", rotation checks (`b` is a rotation of `a` when lengths match and `b` occurs in `a + a`).

            ### Counting occurrences of every prefix
            `cnt[len]` = how many times the prefix of length `len` occurs in `s`. Each position contributes its longest border, then counts flow down the chain:

            ```cpp
            vector<int> cnt(n + 1);
            for (int i = 0; i < n; i++) cnt[pi[i]]++;
            for (int len = n; len > 0; len--) cnt[pi[len - 1]] += cnt[len];
            for (int len = 1; len <= n; len++) cnt[len]++;   // the prefix itself
            ```

            Run it on `p + '#' + t` and keep only the positions inside `t` to count prefixes of `p` inside `t`.

            ### The prefix-function automaton
            When you must feed characters one at a time with **worst-case** O(1) per step (a DP over string length, or a text given implicitly), precompute `aut[k][c]`: the new matched length after reading `c` with `k` characters matched.

            ```cpp
            // s over 'a'..'z', states 0..n
            for (int k = 0; k <= n; k++)
                for (int c = 0; c < 26; c++)
                    if (k < n && s[k] == 'a' + c) aut[k][c] = k + 1;
                    else aut[k][c] = k ? aut[pi[k - 1]][c] : 0;
            ```

            O(n·Σ) memory. Typical problem: count strings of length L over 26 letters that **don't** contain a banned word: `dp[len][state]`, never entering state n.

            ### Edge cases
            Empty pattern (define the answer yourself), pattern longer than text, all-equal strings like `aaaa` (worst case for naive matching, fine for KMP), and the separator clash.

            Use it when: exact matching of one pattern, periods and repetitions, borders, or any "prefix that is also a suffix" question.
        """),
        interview=[
            card("What does the prefix function store, and why is it computed in linear time?",
                 "`π[i]` is the length of the longest proper prefix of `s[0..i]` that is also its suffix. The current border grows by at most 1 per character and every fallback shrinks it, so the total number of fallbacks is at most n.",
                 twists=["The inner `while` can run many times for one i. Why isn't the whole thing O(n²)?",
                         "What would break if the fallback were `k = pi[k]` instead of `k = pi[k - 1]`?"]),
            card("How does KMP avoid re-checking characters after a mismatch?",
                 "It never moves backwards in the text. After a mismatch it shifts the pattern so that the longest border of the matched part lines up, which π gives directly, so each text character is compared O(1) times amortised.",
                 twists=["After a full match, why set `k = pi[k-1]` instead of 0?"]),
            card("Given a string, decide whether it is some shorter string repeated two or more times.",
                 "Compute π, let `p = n − π[n−1]`. The answer is yes exactly when `p < n` and `n % p == 0`. An equivalent trick: s is a repetition iff s occurs in `(s + s)` with the first and last characters removed.",
                 twists=["`abcabcab` has period 3. Is it a repetition of `abc`?",
                         "List every period of `abaabaab`, not just the smallest."], trap=True),
            card("When would you prefer the Z-function over the prefix function?",
                 "When the question is about how long the prefix matches at each position: longest prefix of p starting at each index of t, string compression, or 'for each i, compare s with s[i..]'. Both are O(n) and interconvertible; Z is the direct fit for those.",
                 twists=["How do you get z from π (or the reverse) without recomputing from the string?"]),
            card("Count strings of length L over 26 letters that don't contain a pattern p. (Quant/CP favourite.)",
                 "Build the KMP automaton of p. `dp[len][state]` counts ways to be in each matched-length state; transitions use `aut[state][c]` and skip state |p|. Answer is the sum of `dp[L][*]`. O(L·|p|·26), or matrix power for huge L.",
                 twists=["L is 10¹⁸. What changes?"]),
            card("Is `b` a rotation of `a`?",
                 "Yes iff `|a| == |b|` and `b` occurs in `a + a`. Use KMP, so it's O(n).",
                 twists=["What's wrong with just checking that `b` occurs in `a + a`?"], trap=True),
        ],
        checks=[
            predict("""
                string s = "abacaba";
                int n = s.size();
                vector<int> pi(n);
                for (int i = 1; i < n; i++) {
                    int k = pi[i - 1];
                    while (k > 0 && s[i] != s[k]) k = pi[k - 1];
                    if (s[i] == s[k]) k++;
                    pi[i] = k;
                }
                for (int x : pi) cout << x << " ";
                cout << "\\n";
                """, ["0 0 1 0 1 2 3", "0 1 0 1 0 1 0", "1 0 1 0 1 2 3", "0 0 1 0 1 1 3"], 0,
                    "Each entry is the longest border of the prefix ending there; the full string has border `aba`."),
            predict("""
                string s = "abcabcab";
                int n = s.size();
                vector<int> pi(n);
                for (int i = 1; i < n; i++) {
                    int k = pi[i - 1];
                    while (k > 0 && s[i] != s[k]) k = pi[k - 1];
                    if (s[i] == s[k]) k++;
                    pi[i] = k;
                }
                int p = n - pi[n - 1];
                cout << p << " " << (n % p == 0 ? "repeat" : "no") << "\\n";
                """, ["3 no", "3 repeat", "5 no", "8 no"], 0,
                    "The longest border is `abcab` (5), so the period is 8 − 5 = 3, but 8 isn't a multiple of 3."),
            predict("""
                string s = "aaabaab";
                int n = s.size();
                vector<int> z(n);
                for (int i = 1, l = 0, r = 0; i < n; i++) {
                    if (i < r) z[i] = min(r - i, z[i - l]);
                    while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
                    if (i + z[i] > r) l = i, r = i + z[i];
                }
                for (int x : z) cout << x << " ";
                cout << "\\n";
                """, ["0 2 1 0 2 1 0", "0 2 1 0 3 1 0", "7 2 1 0 2 1 0", "0 1 1 0 2 1 0"], 0,
                    "z[i] compares s with s[i..]: `aabaab` shares `aa`, `aab` shares `aa`, and so on. Here z[0] stays 0."),
            predict("""
                string p = "aba", t = "abababa";
                int m = p.size();
                vector<int> pi(m);
                for (int i = 1; i < m; i++) {
                    int k = pi[i - 1];
                    while (k > 0 && p[i] != p[k]) k = pi[k - 1];
                    if (p[i] == p[k]) k++;
                    pi[i] = k;
                }
                int k = 0, cnt = 0;
                for (char c : t) {
                    while (k > 0 && c != p[k]) k = pi[k - 1];
                    if (c == p[k]) k++;
                    if (k == m) { cnt++; k = pi[k - 1]; }
                }
                cout << cnt << "\\n";
                """, ["3", "2", "4", "1"], 0,
                    "Matches start at 0, 2 and 4. Falling back to π after a full match keeps the overlap."),
            predict("""
                string s = "abacaba";
                vector<int> pi = {0, 0, 1, 0, 1, 2, 3};
                for (int k = pi.back(); k > 0; k = pi[k - 1]) cout << k << " ";
                cout << "\\n";
                """, ["3 1", "3", "3 2 1", "1 3"], 0,
                    "The border chain: `aba` (3), then the longest border of `aba`, which is `a` (1)."),
            concept("What is `π[i]` in the prefix function?", [
                "Length of the longest proper prefix of s[0..i] that is also a suffix of it",
                "Length of the longest common prefix of s and s[i..]",
                "Number of times s[i] occurs before i",
                "Index of the previous occurrence of s[i]",
            ], 0, "That's the definition; the second option is the Z-function."),
            review("An AI wrote this to find a pattern in a text. It passes `aab` in `xaabx` but misses `aab` in `aaab`. Why?", """
                int j = 0;
                for (int i = 0; i < (int)t.size(); i++) {
                    if (t[i] == p[j]) j++;
                    else j = (t[i] == p[0]) ? 1 : 0;
                    if (j == (int)p.size()) { cout << i - j + 1 << "\\n"; j = 0; }
                }
                """, [
                    "Line 4: on a mismatch it throws away the matched part instead of falling back along the border chain",
                    "Line 3: comparison should use p[j + 1]",
                    "Line 5: the start index should be i - j",
                    "Nothing is wrong",
                ], 0,
                    "In `aaab`, after `aa` the third `a` mismatches `b`; the matched `aa` still ends with the prefix `aa`, but the code keeps only one `a`. KMP falls back with π instead."),
            review("An AI counts matches with the concatenation trick on user chat messages. What can go wrong?", """
                string s = p + "#" + t;
                vector<int> pi = prefix_function(s);
                int cnt = 0;
                for (int i = p.size() + 1; i < (int)s.size(); i++)
                    if (pi[i] == (int)p.size()) cnt++;
                """, [
                    "Line 1: messages can contain '#', so a border can cross the separator and π can exceed |p|",
                    "Line 4: the loop should start at 0",
                    "Line 5: should be pi[i] > p.size()",
                    "Nothing is wrong",
                ], 0,
                    "With arbitrary input, pick a separator outside the alphabet (like a char value that can't appear) or use the direct KMP scan, which needs none."),
            scenario("IRCTC wants to check whether a 10⁶-character train code `b` is a cyclic shift of code `a`. Fastest correct approach?", [
                "Check |a| == |b|, then run KMP for b in a + a",
                "Try all n rotations and compare each",
                "Sort both strings and compare",
                "Check that b occurs in a + a, no length check needed",
            ], 0, "a + a contains every rotation of a as a substring. Without the length check, any substring of a would pass."),
            fill("Fill in the fallback so the prefix function is correct (prints `0 1 0 1 2 2 3`).", """
                string s = "aabaaab";
                int n = s.size();
                vector<int> pi(n);
                for (int i = 1; i < n; i++) {
                    int k = pi[i - 1];
                    while (k > 0 && s[i] != s[k]) k = ____;
                    if (s[i] == s[k]) k++;
                    pi[i] = k;
                }
                for (int x : pi) cout << x << " ";
                """, ["pi[k - 1]", "0", "k - 1", "k / 2"], 0,
                    "The next shorter border of a border of length k has length π[k−1]."),
            order("Put the Z-function loop body in order (prints `0 3 2 1 0`).", [
                "string s = \"aaaab\"; int n = s.size(); vector<int> z(n);",
                "for (int i = 1, l = 0, r = 0; i < n; i++) {",
                "    if (i < r) z[i] = min(r - i, z[i - l]);",
                "    while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;",
                "    if (i + z[i] > r) l = i, r = i + z[i];",
                "}",
                "for (int x : z) cout << x << ' ';",
            ], "Reuse the Z-box, extend by direct comparison, then move the box if it reached further.", expect="0 3 2 1 0"),
            concept("You need to count strings of length 50 over a-z that never contain `abab`. Which tool fits?", [
                "DP over the KMP automaton of `abab`",
                "Z-function of `abab`",
                "Generate all strings and run KMP on each",
                "String hashing",
            ], 0, "The automaton gives the next matched length for each character, so dp[len][state] counts strings while never reaching state 4."),
        ],
        hook=hook(
            "Reading a long cricket commentary for the phrase 'six six six': when a word breaks the run, you don't restart from scratch, you remember the last part you already heard that still fits the start of the phrase.",
            "On a mismatch, fall back to the longest border: k = π[k−1].",
        ),
    ),
    topic(
        "cp-str-hashing", "String hashing", "interview", 3, 6, 35,
        covers=[
            "Polynomial hashing and choosing the base and modulus",
            "Double hashing and the 2⁶¹−1 modulus",
            "Comparing substrings in O(1) with prefix hashes",
            "Longest common substring with binary search",
            "Palindromes with forward and backward hashes",
            "Anti-hash cases: natural overflow, Thue–Morse, fixed bases, the birthday bound",
        ],
        brief=md("""
            - **Polynomial hash**: `h(s) = s[0]·B^(n−1) + … + s[n−1]` mod M. Prefix hashes `h[i+1] = h[i]·B + s[i]` give any substring as `h[r] − h[l]·B^(r−l)` in **O(1)**.
            - Pick M a large prime (10⁹+7, or **2⁶¹−1** with a 128-bit multiply) and a **random** base at runtime.
            - Two distinct strings of length n collide with probability at most about n/M for a random base. But comparing k hashes against each other gives about k²/(2M) collisions (**birthday bound**): 10⁵ hashes mod 10⁹+7 already collide.
            - **Double hashing**: two (base, mod) pairs, compared as a pair.
            - Hashing turns many problems into "binary search on length, check with a hash set": longest common substring in O(n log n).
            - Palindrome test: forward hash of `s[l..r)` equals the hash of the same part in reversed `s`.
            - **Trap:** `unsigned long long` overflow (mod 2⁶⁴) is broken for every base by Thue–Morse strings; never use it where tests can be hacked.
        """),
        deep=md("""
            ### The hash and its prefix form
            Treat the string as digits in base B and reduce mod M. Store prefix hashes and powers once, in O(n):

            ```cpp
            const unsigned long long MOD = (1ULL << 61) - 1;
            unsigned long long mulmod(unsigned long long a, unsigned long long b) {
                __uint128_t c = (__uint128_t)a * b;
                unsigned long long r = (unsigned long long)(c & MOD) + (unsigned long long)(c >> 61);
                return r >= MOD ? r - MOD : r;          // 2^61 ≡ 1 (mod 2^61 − 1)
            }
            struct Hasher {
                vector<unsigned long long> h, pw;         // h[i] = hash of s[0..i)
                Hasher(const string& s, unsigned long long B) : h(s.size() + 1), pw(s.size() + 1, 1) {
                    for (size_t i = 0; i < s.size(); i++) {
                        h[i + 1] = (mulmod(h[i], B) + (unsigned char)s[i]) % MOD;
                        pw[i + 1] = mulmod(pw[i], B);
                    }
                }
                unsigned long long get(int l, int r) const {   // s[l..r)
                    return (h[r] + MOD - mulmod(h[l], pw[r - l])) % MOD;
                }
            };
            ```

            Choose the base with `mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());` and a value in `[256, MOD − 1)`. A base fixed in your code can be attacked by anyone who reads it (Codeforces hacks do exactly that).

            Character values must be non-zero. If `a` maps to 0, then `a`, `aa` and `aaa` all hash to 0, which breaks any set that mixes lengths. Using the raw `char` code (97 for `a`) avoids it.

            ### How likely is a collision?
            For a fixed pair of different strings of length n and a uniformly random base, the difference of their hashes is a nonzero polynomial of degree < n in B, which has fewer than n roots mod a prime. So one comparison fails with probability under n/M.

            The danger is **many** comparisons. Putting k hashes in a set compares all pairs implicitly; the expected number of colliding pairs is about k²/(2M).

            | modulus | k = 10⁵ | k = 10⁶ |
            |---|---|---|
            | 10⁹+7 | about 5 collisions | about 500 |
            | two 10⁹-size primes | about 5·10⁻⁹ | about 5·10⁻⁷ |
            | 2⁶¹−1 | about 2·10⁻⁹ | about 2·10⁻⁷ |

            That's why "count distinct substrings with a hash set" fails with a single 32-bit-sized modulus. **Double hashing** (two independent pairs) or one 61-bit modulus fixes it. 2⁶¹−1 is usually faster than two mods.

            ### Anti-hash tests
            - **Mod 2⁶⁴** (letting `unsigned long long` overflow): the Thue–Morse string of length 2¹¹ and its complement have equal hashes for every odd base, and an even base fails on long runs of one character. Fast, and always hackable.
            - **Fixed base and fixed prime**: a birthday attack (generate random strings until two collide) breaks 10⁹+7 after a few tens of thousands of random strings.
            - Random base plus large prime is safe in practice.

            ### Patterns that hashing unlocks
            **Longest common substring of a and b.** If a common substring of length L exists, one of length L−1 does too, so binary search on L. For each L, put all L-length hashes of `a` in a set (or sorted vector) and look up those of `b`. That's O((n+m) log²) with sorting per step, or O((n+m) log) with a hash table.

            **Palindromes.** Build hashes of `s` and of `rs = reverse(s)`. The reverse of `s[l..r)` is `rs[n−r..n−l)`, so `s[l..r)` is a palindrome iff the two hashes match. Combined with binary search on radius, this finds the longest palindrome around each centre in O(n log n): slower than Manacher but easier to adapt.

            **Lexicographic comparison of two substrings** in O(log n): binary search the longest common prefix by hash, then compare the next character. This is how you sort substrings or suffixes when you don't have a suffix array.

            **Rabin–Karp**: rolling hash over a window of length m to find a pattern; with many patterns of the **same** length, put their hashes in a set and scan once.

            ### Edge cases
            Off-by-one in `get(l, r)` (half-open is easiest), forgetting `+ MOD` before `%` (C++ `%` keeps the sign of a negative left side), and powers array too short.

            Use it when: you need O(1) substring equality inside another algorithm (binary search, DP, sorting substrings) and a deterministic structure would be heavier to write. Prefer KMP/Z when one exact match is all you need: no probability at all.
        """),
        interview=[
            card("How do you compare two substrings for equality in O(1)?",
                 "Precompute prefix hashes `h[i+1] = h[i]·B + s[i]` and powers of B mod M. The hash of `s[l..r)` is `h[r] − h[l]·B^(r−l)` mod M; compare the two values (with a strong modulus or a double hash).",
                 twists=["Your `get` sometimes returns a negative number. Why, and what does it break?"]),
            card("Why is 10⁹+7 alone not enough when you count distinct substrings with a hash set?",
                 "Birthday bound: with k hashes, expected collisions are about k²/(2M). For k = 10⁶ and M ≈ 10⁹ that's hundreds of collisions, so the count is too low. Use 2⁶¹−1 or two independent moduli.",
                 twists=["Each individual comparison fails with probability under n/M. Why isn't that the right number here?"], trap=True),
            card("What's wrong with hashing modulo 2⁶⁴ via unsigned overflow?",
                 "The ring isn't a field, and Thue–Morse strings of length 2¹¹ collide with their complement for every odd base (even bases fail on runs of one character). Any hackable contest can break it deterministically.",
                 twists=["Your 2⁶⁴ hash passed all tests at an ICPC regional. Was it correct?"], trap=True),
            card("Find the longest substring that appears in both of two strings of length 2·10⁵.",
                 "Binary search on the length L (monotone: a common substring of length L has a common substring of length L−1). For each L, store a's L-length hashes in a sorted vector and look up b's. O(n log² n) with sorting, or use a suffix automaton for O(n).",
                 twists=["Now the substring must appear in all k given strings. What changes?"]),
            card("How can hashing check whether `s[l..r)` is a palindrome?",
                 "Hash s and its reverse. The reverse of `s[l..r)` sits at `rs[n−r..n−l)`; the substring is a palindrome iff both hashes are equal.",
                 twists=["Why might you still choose Manacher instead?"]),
        ],
        checks=[
            predict("""
                const long long M = 1000000007, B = 131;
                string s = "abcab";
                int n = s.size();
                vector<long long> h(n + 1), pw(n + 1, 1);
                for (int i = 0; i < n; i++) {
                    h[i + 1] = (h[i] * B + s[i]) % M;
                    pw[i + 1] = pw[i] * B % M;
                }
                auto get = [&](int l, int r) { return ((h[r] - h[l] * pw[r - l]) % M + M) % M; };
                cout << (get(0, 2) == get(3, 5)) << " " << (get(0, 2) == get(1, 3)) << "\\n";
                """, ["1 0", "0 0", "1 1", "0 1"], 0,
                    "`ab` at 0 and at 3 match; `ab` and `bc` don't."),
            predict("""
                int len = 2048;
                string a(len, 'a'), b(len, 'a');
                for (int i = 0; i < len; i++) {
                    a[i] = 'a' + __builtin_popcount(i) % 2;
                    b[i] = (a[i] == 'a') ? 'b' : 'a';
                }
                unsigned long long ha = 0, hb = 0, B = 131;
                for (char c : a) ha = ha * B + c;
                for (char c : b) hb = hb * B + c;
                cout << (ha == hb) << " " << (a == b) << "\\n";
                """, ["1 0", "0 0", "1 1", "0 1"], 0,
                    "The Thue–Morse string and its complement collide modulo 2⁶⁴ for any odd base: different strings, equal hashes."),
            predict("""
                const long long M = 1000000007, B = 131;
                string s = "abacabad", rs(s.rbegin(), s.rend());
                int n = s.size();
                vector<long long> h(n + 1), g(n + 1), pw(n + 1, 1);
                for (int i = 0; i < n; i++) {
                    h[i + 1] = (h[i] * B + s[i]) % M;
                    g[i + 1] = (g[i] * B + rs[i]) % M;
                    pw[i + 1] = pw[i] * B % M;
                }
                auto get = [&](vector<long long>& v, int l, int r) { return ((v[r] - v[l] * pw[r - l]) % M + M) % M; };
                auto pal = [&](int l, int r) { return get(h, l, r) == get(g, n - r, n - l); };
                cout << pal(0, 7) << " " << pal(1, 4) << "\\n";
                """, ["1 0", "0 1", "1 1", "0 0"], 0,
                    "`abacaba` reads the same backwards; `bac` doesn't. The reverse of s[l..r) is rs[n−r..n−l)."),
            predict("""
                const long long M = 1000000007, B = 131;
                string a = "kirana", b = "piranha";
                auto hashes = [&](const string& s, int L) {
                    vector<long long> out;
                    long long h = 0, p = 1;
                    for (int i = 0; i < L; i++) p = p * B % M;
                    for (int i = 0; i < (int)s.size(); i++) {
                        h = (h * B + s[i]) % M;
                        if (i >= L) h = ((h - s[i - L] * p) % M + M) % M;
                        if (i >= L - 1) out.push_back(h);
                    }
                    return out;
                };
                int lo = 0, hi = min(a.size(), b.size());
                while (lo < hi) {
                    int mid = (lo + hi + 1) / 2;
                    auto ha = hashes(a, mid), hb = hashes(b, mid);
                    set<long long> sa(ha.begin(), ha.end());
                    bool ok = false;
                    for (long long x : hb) ok |= sa.count(x) > 0;
                    if (ok) lo = mid; else hi = mid - 1;
                }
                cout << lo << "\\n";
                """, ["4", "3", "5", "6"], 0,
                    "`iran` is the longest common substring; binary search on the length finds it with rolling hashes."),
            concept("You insert the hashes of 10⁶ substrings into a set, using one modulus near 10⁹. About how many false collisions should you expect?", [
                "Hundreds", "Almost surely none", "Exactly one", "About 10⁶"], 0,
                    "Birthday bound: k²/(2M) = 10¹²/(2·10⁹) = 500. Use 2⁶¹−1 or double hashing."),
            concept("Why map characters to non-zero values in a polynomial hash?", [
                "With a = 0, strings like `a`, `aa`, `aaa` all hash to 0",
                "Zero values make the hash negative",
                "The modulus must be larger than 26",
                "It makes the hash faster",
            ], 0, "Leading zero digits don't change the value, so different-length strings collide."),
            review("An AI submitted this hash on Codeforces. It passed system tests but got hacked. Why?", """
                using ull = unsigned long long;
                const ull B = 911382323;
                vector<ull> h(n + 1), pw(n + 1, 1);
                for (int i = 0; i < n; i++) {
                    h[i + 1] = h[i] * B + s[i];
                    pw[i + 1] = pw[i] * B;
                }
                """, [
                    "Lines 5-6: arithmetic mod 2⁶⁴ is broken by Thue–Morse strings for any odd base",
                    "Line 2: the base must be smaller than 256",
                    "Line 3: pw needs size n + 2",
                    "Nothing is wrong",
                ], 0,
                    "Natural overflow hashing has a known deterministic counter-test. Use a large prime modulus with a random base."),
            review("An AI wrote substring hash comparison. Two equal substrings sometimes compare unequal. Why?", """
                const long long M = 1000000007;
                long long get(int l, int r) {
                    return (h[r] - h[l] * pw[r - l] % M) % M;
                }
                """, [
                    "Line 3: the result can be negative; add M before the final % M",
                    "Line 3: pw[r - l] should be pw[r]",
                    "Line 1: M must be a power of two",
                    "Nothing is wrong",
                ], 0,
                    "C++ `%` keeps the sign of the left side, so the same substring can come out as x or x − M."),
            scenario("A Flipkart search team must find the longest product-title fragment shared by two 2·10⁵-character strings, in a contest-style OA with 2 seconds. Best fit?", [
                "Binary search on length, rolling-hash sets, strong modulus",
                "Compare every pair of substrings directly",
                "KMP of each prefix of a against b",
                "Sort both strings' characters",
            ], 0, "The length is monotone, and each check is linear with hashing: O(n log n) overall (a suffix automaton also works)."),
            fill("Fill in so `get(l, r)` returns the hash of s[l..r) (prints `1`: `ab` at 0 equals `ab` at 3).", """
                const long long M = 1000000007, B = 131;
                string s = "abcab";
                int n = s.size();
                vector<long long> h(n + 1), pw(n + 1, 1);
                for (int i = 0; i < n; i++) { h[i + 1] = (h[i] * B + s[i]) % M; pw[i + 1] = pw[i] * B % M; }
                auto get = [&](int l, int r) { return ((h[r] - h[l] * ____ % M) % M + M) % M; };
                cout << (get(0, 2) == get(3, 5)) << "\\n";
                """, ["pw[r - l]", "pw[r]", "pw[l]", "pw[r - l - 1]"], 0,
                    "Shift the prefix h[l] left by the substring length r − l before subtracting.", expect="1"),
            order("Put the prefix-hash build in order (prints the hash of `ab` twice, so `1`).", [
                "const long long M = 1000000007, B = 131; string s = \"abab\"; int n = s.size();",
                "vector<long long> h(n + 1), pw(n + 1, 1);",
                "for (int i = 0; i < n; i++) h[i + 1] = (h[i] * B + s[i]) % M, pw[i + 1] = pw[i] * B % M;",
                "long long x = ((h[2] - h[0] * pw[2]) % M + M) % M, y = ((h[4] - h[2] * pw[2]) % M + M) % M;",
                "cout << (x == y) << \"\\n\";",
            ], "Declare, allocate, fill prefixes and powers, take two substring hashes, compare.", expect="1"),
            concept("Which choice makes a polynomial hash hardest to hack in an open-hack contest?", [
                "A large prime modulus with a base chosen at random at runtime",
                "The modulus 2⁶⁴ with a large odd base",
                "The modulus 10⁹+7 with base 31 written in the code",
                "Summing character codes",
            ], 0, "Attackers can read fixed parameters; a runtime-random base over a big prime field leaves them nothing to target."),
        ],
        hook=hook(
            "A hash is a fingerprint at a kirana store's billing desk: comparing two receipts' totals is instant, and different receipts almost never share a total, unless a crook designs one that does.",
            "Big prime, random base, and remember the birthday bound.",
        ),
    ),
    topic(
        "cp-str-palindromes", "Manacher and palindromic trees", "mastery", 2, 6, 40,
        covers=[
            "Manacher in O(n), with the #-transformed string",
            "Counting palindromic substrings (the answer needs long long)",
            "Eertree (palindromic tree): distinct palindromes and their counts",
            "Palindrome partitioning: minimum cuts and counting splits",
            "Hashing and expand-around-centre as simpler alternatives",
            "Edge cases with even lengths and centres between characters",
        ],
        brief=md("""
            - Every palindrome has a **centre**: a character (odd length) or a gap between two (even length). Insert `#` between characters (`#a#b#b#a#`) and every palindrome becomes odd.
            - **Manacher** finds, for every centre, the longest palindrome around it in **O(n)**. It reuses the mirror of the rightmost palindrome found so far, just like the Z-box.
            - In the `#` string, the radius `d[i]` gives a palindrome of length `d[i] − 1` in s. The number of palindromic substrings is `Σ d[i] / 2`, up to n(n+1)/2: use `long long`.
            - A string of length n has at most **n distinct** palindromic substrings. The **eertree** stores one node per distinct palindrome, with suffix links, in O(n).
            - Minimum palindrome cuts: O(n²) DP with a palindrome table is enough for n ≤ 5000.
            - Simpler options: expand around each centre (O(n²)), or hashing plus binary search on the radius (O(n log n)).
            - **Trap:** checking only odd centres silently misses `abba`.
        """),
        deep=md("""
            ### Manacher
            Transform `s` into `t = #s₀#s₁#…#`. Let `d[i]` be the radius in t: `t[i−d+1 .. i+d−1]` is a palindrome. Keep `[l, r]`, the palindrome that reaches furthest right. If `i ≤ r`, its mirror `j = l + r − i` already knows a radius, and inside `[l, r]` the picture is symmetric, so `d[i]` starts at `min(d[j], r − i + 1)` and is extended by direct comparison. `r` only moves right, so the total work is O(n).

            ```cpp
            vector<int> manacher(const string& s) {
                string t = "#";
                for (char c : s) { t += c; t += '#'; }
                int n = t.size();
                vector<int> d(n);
                for (int i = 0, l = 0, r = -1; i < n; i++) {
                    int k = (i > r) ? 1 : min(d[l + r - i], r - i + 1);
                    while (i - k >= 0 && i + k < n && t[i - k] == t[i + k]) k++;
                    d[i] = k;
                    if (i + k - 1 > r) l = i - k + 1, r = i + k - 1;
                }
                return d;
            }
            ```

            Reading the result:
            - longest palindrome centred at `i` has length `d[i] − 1` in s, and starts at `(i − d[i] + 1) / 2`;
            - centres at letters (odd i) are odd palindromes, centres at `#` (even i) are even ones;
            - the number of palindromic substrings with that centre is `d[i] / 2`, so the total is `Σ d[i] / 2`.

            For "aaa", `t = #a#a#a#`, `d = 1 2 3 4 3 2 1`, and the count is 0+1+1+2+1+1+0 = 6. Some people write two arrays (`d1` odd, `d2` even) instead of transforming; same idea, more index care.

            ### The eertree (palindromic tree)
            Key fact: adding one character to a string creates **at most one** new distinct palindrome, the longest palindromic suffix of the new string. So there are at most n distinct palindromes, and we can store them as nodes. Each node has a length, a **suffix link** (its longest proper palindromic suffix) and children: from node X, the edge `c` leads to `cXc`. Two roots make the edge cases vanish: length −1 (so `c` + root gives the single letter `c`) and length 0 (the empty palindrome).

            ```cpp
            struct Eertree {
                struct Node { int len, link; array<int, 26> next{}; long long cnt = 0; };
                vector<Node> t{{-1, 0}, {0, 0}};
                string s;
                int last = 1;
                int fit(int v, int i) {                 // walk links until s[i-len-1] == s[i]
                    while (i - t[v].len - 1 < 0 || s[i - t[v].len - 1] != s[i]) v = t[v].link;
                    return v;
                }
                void add(char ch) {
                    s += ch;
                    int i = s.size() - 1, c = ch - 'a', cur = fit(last, i);
                    if (!t[cur].next[c]) {
                        int link = t[cur].len == -1 ? 1 : t[fit(t[cur].link, i)].next[c];
                        t.push_back({t[cur].len + 2, link});
                        t[cur].next[c] = t.size() - 1;
                    }
                    last = t[cur].next[c];
                    t[last].cnt++;
                }
            };
            ```

            The −1 root ends every walk, since `s[i − (−1) − 1]` is `s[i]` itself. Distinct palindromes are `t.size() − 2`. To count occurrences of each one, process nodes from newest to oldest and add `cnt` to the suffix link's `cnt`: every occurrence of a palindrome is also an occurrence of its palindromic suffixes. Amortised O(n) time, O(n·Σ) memory (use a map for big alphabets).

            ### Palindrome partitioning
            Minimum cuts so every piece is a palindrome: build `pal[i][j]` (expand around every centre, O(n²)), then `cut[j] = min(cut[i − 1] + 1)` over palindromic `s[i..j]`. Counting partitions is the same DP with sums. For n up to 10⁵ or more, the eertree's **series links** (palindromic suffix lengths form O(log n) arithmetic progressions) give O(n log n); that's a known hard technique, rare outside high-rated rounds.

            ### Simpler alternatives
            | method | time | when |
            |---|---|---|
            | expand around each of 2n−1 centres | O(n²) | n ≤ 5000, interviews |
            | hashing + binary search on radius | O(n log n) | when you already have hashes, or need extra conditions |
            | Manacher | O(n) | n up to 10⁶-10⁷ |
            | eertree | O(n) | distinct palindromes, counts per palindrome |

            In interviews ("longest palindromic substring", "count palindromic substrings"), expand-around-centre is the expected first answer; Manacher is the follow-up for "can you do it in linear time?".

            ### Edge cases
            Even-length palindromes, a string of one repeated letter (count is n(n+1)/2, overflowing int at n ≈ 65 536), length 1, and index conversion from t back to s.

            Use it when: a problem talks about palindromic substrings in bulk: longest at each centre, how many, which distinct ones, or splitting into palindromes.
        """),
        interview=[
            card("Find the longest palindromic substring. Start simple, then improve.",
                 "Expand around each of the 2n−1 centres (letters and gaps) for O(n²) time and O(1) space. Manacher makes it O(n) by starting each centre's radius from its mirror inside the rightmost palindrome.",
                 twists=["Your expand-around-centre solution fails on `cbbd`. What did you forget?"]),
            card("Why is Manacher linear when the inner loop can run many times?",
                 "Each successful extension past the current right edge r moves r right, and r never moves left, so total extensions are O(n). Extensions inside [l, r] are skipped by the mirror value.",
                 twists=["What would break if you started k at d[mirror] without the min with r − i + 1?"]),
            card("At most how many distinct palindromic substrings can a string of length n have?",
                 "n. Each new character adds at most one new distinct palindrome: the longest palindromic suffix. Any shorter new palindromic suffix would be a mirror image inside it and so appeared earlier.",
                 twists=["Does that mean there are at most n palindromic substrings in total?"], trap=True),
            card("What are the two roots of an eertree for?",
                 "The length −1 root makes `c` + root = the single letter `c`, and the length 0 root (empty string) parents even palindromes `cc`. They let one insertion routine handle every case and guarantee that walking suffix links ends.",
                 twists=["What is the suffix link of a single-letter palindrome?"]),
            card("Count palindromic substrings of a string of length 10⁶.",
                 "Manacher, then sum d[i]/2 over the transformed string, in a 64-bit integer: the count can reach n(n+1)/2 ≈ 5·10¹¹.",
                 twists=["Why does int overflow here even though n fits in int easily?"], trap=True),
        ],
        checks=[
            predict("""
                string s = "xabbaxcd", t = "#";
                for (char c : s) { t += c; t += '#'; }
                int n = t.size(), best = 0;
                vector<int> d(n);
                for (int i = 0, l = 0, r = -1; i < n; i++) {
                    int k = (i > r) ? 1 : min(d[l + r - i], r - i + 1);
                    while (i - k >= 0 && i + k < n && t[i - k] == t[i + k]) k++;
                    d[i] = k;
                    if (i + k - 1 > r) l = i - k + 1, r = i + k - 1;
                    best = max(best, k - 1);
                }
                cout << best << "\\n";
                """, ["6", "4", "5", "13"], 0,
                    "`xabbax` is an even palindrome centred between the two b's; the # trick makes it a radius-7 palindrome in t."),
            predict("""
                string s = "aabaa", t = "#";
                for (char c : s) { t += c; t += '#'; }
                int n = t.size();
                vector<int> d(n);
                long long total = 0;
                for (int i = 0, l = 0, r = -1; i < n; i++) {
                    int k = (i > r) ? 1 : min(d[l + r - i], r - i + 1);
                    while (i - k >= 0 && i + k < n && t[i - k] == t[i + k]) k++;
                    d[i] = k;
                    if (i + k - 1 > r) l = i - k + 1, r = i + k - 1;
                    total += k / 2;
                }
                cout << total << "\\n";
                """, ["9", "7", "5", "15"], 0,
                    "Five single letters, `aa` twice, `aba` and `aabaa`: 9. Each centre contributes d[i]/2."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct Eertree {
                    struct Node { int len, link; array<int, 26> next{}; };
                    vector<Node> t{{-1, 0}, {0, 0}};
                    string s;
                    int last = 1;
                    int fit(int v, int i) {
                        while (i - t[v].len - 1 < 0 || s[i - t[v].len - 1] != s[i]) v = t[v].link;
                        return v;
                    }
                    void add(char ch) {
                        s += ch;
                        int i = s.size() - 1, c = ch - 'a', cur = fit(last, i);
                        if (!t[cur].next[c]) {
                            int link = t[cur].len == -1 ? 1 : t[fit(t[cur].link, i)].next[c];
                            t.push_back({t[cur].len + 2, link});
                            t[cur].next[c] = t.size() - 1;
                        }
                        last = t[cur].next[c];
                    }
                };
                int main() {
                    Eertree e;
                    for (char c : string("abacaba")) e.add(c);
                    cout << e.t.size() - 2 << "\\n";
                }
                """, ["7", "11", "9", "4"], 0,
                    "Distinct palindromes: a, b, c, aba, aca, bacab, abacaba. The eertree has one node per distinct palindrome plus the two roots."),
            predict("""
                string s = "aabcb";
                int n = s.size();
                vector<vector<bool>> pal(n, vector<bool>(n));
                for (int i = n - 1; i >= 0; i--)
                    for (int j = i; j < n; j++)
                        pal[i][j] = s[i] == s[j] && (j - i < 2 || pal[i + 1][j - 1]);
                vector<int> cut(n);
                for (int j = 0; j < n; j++) {
                    cut[j] = j;
                    for (int i = 0; i <= j; i++)
                        if (pal[i][j]) cut[j] = min(cut[j], i == 0 ? 0 : cut[i - 1] + 1);
                }
                cout << cut[n - 1] << "\\n";
                """, ["1", "2", "0", "3"], 0, "`aa | bcb`: one cut."),
            concept("In Manacher on `#s₀#s₁#…#`, the radius at position i is d[i]. What is the length of that palindrome in the original s?", [
                "d[i] − 1", "d[i]", "2·d[i] − 1", "d[i] / 2"], 0,
                    "The palindrome in t has length 2·d[i] − 1, and d[i] of those characters are #, leaving d[i] − 1 real letters."),
            concept("Which statement about palindromic substrings of a string of length n is true?", [
                "There are at most n distinct ones, but up to n(n+1)/2 occurrences",
                "There are at most n occurrences in total",
                "There can be n² distinct ones",
                "Distinct ones are at most n/2",
            ], 0, "Each new character adds at most one new distinct palindrome; a string of one letter has n(n+1)/2 occurrences."),
            review("An AI wrote `longest palindrome` for an interview. It returns 1 for `abba`. Why?", """
                int best = 0;
                for (int c = 0; c < n; c++) {
                    int l = c, r = c;
                    while (l >= 0 && r < n && s[l] == s[r]) l--, r++;
                    best = max(best, r - l - 1);
                }
                """, [
                    "Lines 2-3: only letter centres are tried; even palindromes need l = c, r = c + 1 too",
                    "Line 4: should be s[l] != s[r]",
                    "Line 5: length is r - l + 1",
                    "Nothing is wrong",
                ], 0,
                    "`abba` has its centre between the two b's. Try both centres for every c, or use the # transformation."),
            review("An AI counts how often each distinct palindrome occurs with an eertree. Counts for short palindromes come out too small. Why?", """
                // after adding every character:
                //   t[last].cnt++ was done once per position
                for (int v = 2; v < (int)t.size(); v++)
                    cout << t[v].len << " occurs " << t[v].cnt << "\\n";
                """, [
                    "It never pushes counts down suffix links (newest node to oldest), so palindromic suffixes are missed",
                    "Line 3: the loop must start at 0",
                    "cnt must be incremented on the suffix link instead of last",
                    "Nothing is wrong",
                ], 0,
                    "Each position only credits its longest palindromic suffix. Adding cnt[v] into cnt[link[v]] from the newest node back fixes it."),
            scenario("A Codeforces problem gives n = 10⁶ and asks how many substrings are palindromes. Your expand-around-centre code TLEs on `aaaa…a`. What now?", [
                "Manacher in O(n), summing in long long",
                "Same code with fast I/O",
                "Hash every substring into a set",
                "Use an eertree and print the number of nodes",
            ], 0, "All-same strings make expansion quadratic. Manacher is linear; the eertree's node count gives only distinct palindromes."),
            fill("Fill in the length conversion so this prints the longest palindrome in `noonmadam` (prints `5`).", """
                string s = "noonmadam", t = "#";
                for (char c : s) { t += c; t += '#'; }
                int n = t.size(), best = 0;
                vector<int> d(n);
                for (int i = 0, l = 0, r = -1; i < n; i++) {
                    int k = (i > r) ? 1 : min(d[l + r - i], r - i + 1);
                    while (i - k >= 0 && i + k < n && t[i - k] == t[i + k]) k++;
                    d[i] = k;
                    if (i + k - 1 > r) l = i - k + 1, r = i + k - 1;
                    best = max(best, ____);
                }
                cout << best << "\\n";
                """, ["d[i] - 1", "d[i]", "2 * d[i] - 1", "d[i] / 2"], 0,
                    "Radius d in the # string covers d − 1 letters of s; `madam` gives d = 6.", expect="5"),
            order("Put the steps of a palindrome-heavy solution in order (prints them).", [
                "vector<string> steps;",
                "steps.push_back(\"insert # between letters\");",
                "steps.push_back(\"run Manacher for radii\");",
                "steps.push_back(\"convert radius to length\");",
                "steps.push_back(\"sum d[i]/2 in long long\");",
                "for (auto& x : steps) cout << x << (&x == &steps.back() ? \"\\n\" : \", \");",
            ], "Transform first, compute radii, then read lengths and counts from them.",
                  expect="insert # between letters, run Manacher for radii, convert radius to length, sum d[i]/2 in long long"),
            concept("Why does Manacher insert `#` between characters?", [
                "So even-length palindromes get a centre and one loop handles both parities",
                "To avoid going out of bounds",
                "To make the string length a power of two",
                "Because # is smaller than every letter",
            ], 0, "Every palindrome in the # string has odd length, centred on a letter or a #."),
        ],
        hook=hook(
            "A palindrome is a rangoli: one centre, and each ring out mirrors the other side. Manacher reads a new rangoli's inner rings from the reflection of a bigger one it already measured.",
            "Inside the rightmost palindrome, start from your mirror's radius.",
        ),
    ),
    topic(
        "cp-str-trie-aho", "Tries and Aho-Corasick", "interview", 3, 6, 35,
        covers=[
            "Tries for prefixes: insert, prefix counts, lexicographic order",
            "Binary trie for XOR queries (max XOR pair, subarray XOR)",
            "Aho-Corasick for many patterns in one pass",
            "Failure (suffix) links and output accumulation",
            "DP on the automaton: counting strings that avoid or contain patterns",
            "Memory layouts: arrays vs maps, node counts, sizing",
        ],
        brief=md("""
            - A **trie** has one node per distinct prefix. Insert and look up in O(length); a counter per node answers "how many words start with this prefix".
            - A **binary trie** stores numbers from the top bit. For max `x ^ y`, walk to the opposite bit at each level: O(30) per query.
            - **Aho-Corasick** = trie of all patterns + **failure links** (longest proper suffix that is also a trie node). One pass finds every occurrence: O(text + total pattern length · Σ).
            - Fill missing edges with `go[v][c] = go[link[v]][c]` during BFS, and add `out[link[v]]` into `out[v]` so a node knows every pattern ending there.
            - Run **DP over the automaton** to count strings of length L that avoid all banned words.
            - **Memory:** `int go[N][26]` costs 104 bytes per node. Size N to total pattern length + 1.
            - **Trap:** forgetting output links. In text `upi`, the patterns `pi` and `i` also end at the last character.
        """),
        deep=md("""
            ### Trie basics
            ```cpp
            const int N = 200005;              // total characters + 1
            int nxt[N][26], pass[N], ends[N], nodes = 1;   // node 0 is the root
            void insert(const string& w) {
                int v = 0;
                for (char ch : w) {
                    int c = ch - 'a';
                    if (!nxt[v][c]) nxt[v][c] = nodes++;
                    v = nxt[v][c];
                    pass[v]++;                 // words passing through this prefix
                }
                ends[v]++;
            }
            ```

            `pass[v]` answers "how many words start with this prefix", `ends[v]` "how many equal it". A DFS visiting children in order `a`…`z` lists words in lexicographic order, which is how "k-th smallest string" and autocomplete problems are solved. Deleting is just decrementing counters.

            ### Binary trie and XOR
            Insert each number from bit 29 (or 30, or 62) down to 0. To maximise `x ^ y` over stored y, at each level try the child with the opposite bit; if it exists, that bit of the answer is 1.

            ```cpp
            int ch[N * 31][2], cnt = 1;
            void add(int x) {
                int v = 0;
                for (int b = 29; b >= 0; b--) {
                    int bit = x >> b & 1;
                    if (!ch[v][bit]) ch[v][bit] = cnt++;
                    v = ch[v][bit];
                }
            }
            int best(int x) {
                int v = 0, res = 0;
                for (int b = 29; b >= 0; b--) {
                    int want = (x >> b & 1) ^ 1;
                    if (ch[v][want]) res |= 1 << b, v = ch[v][want];
                    else v = ch[v][want ^ 1];
                }
                return res;
            }
            ```

            Greedy from the top bit is correct because bit b is worth more than all lower bits together. Uses: max XOR pair (query before insert), max XOR subarray (insert prefix XORs, starting with 0), "count pairs with `x ^ y < k`" (store counts per node and walk along k's bits), and offline queries with deletions (counts instead of existence).

            ### Aho-Corasick
            Build the trie of all patterns, then BFS from the root. For a node u reached from v by c, its failure link is where the parent's link goes on c. Missing edges are filled the same way, which turns the trie into a full automaton:

            ```cpp
            struct AhoCorasick {
                vector<array<int, 26>> go{{}};
                vector<int> link{0}, out{0};
                void insert(const string& p) {
                    int v = 0;
                    for (char ch : p) {
                        int c = ch - 'a';
                        if (!go[v][c]) { go[v][c] = go.size(); go.push_back({}); link.push_back(0); out.push_back(0); }
                        v = go[v][c];
                    }
                    out[v]++;
                }
                void build() {
                    queue<int> q;
                    for (int c = 0; c < 26; c++) if (go[0][c]) q.push(go[0][c]);
                    while (!q.empty()) {
                        int v = q.front(); q.pop();
                        out[v] += out[link[v]];          // patterns that are suffixes of this node
                        for (int c = 0; c < 26; c++) {
                            int u = go[v][c];
                            if (u) link[u] = go[link[v]][c], q.push(u);
                            else go[v][c] = go[link[v]][c];
                        }
                    }
                }
            };
            ```

            BFS order matters: a link always points to a shallower node, which is already finished. Matching is then `v = go[v][c]; total += out[v];` per character.

            Need **per-pattern** counts instead of a total? Add 1 to a visit counter at each node you reach, then push the counters up the failure links in reverse BFS order (deepest first), and read the counter at each pattern's end node. Need the actual positions? Follow **dictionary links** (the nearest terminal node on the link chain) so you only walk through real matches.

            ### DP on the automaton
            Count strings of length L over 26 letters containing **none** of the banned words: mark node v bad if `out[v] > 0` (after build, that includes suffix patterns). Then `dp[len + 1][go[v][c]] += dp[len][v]` for good targets only. O(L · nodes · 26); for huge L, use matrix exponentiation over the nodes. "Contains at least one" is the total 26^L minus "contains none".

            ### Memory layouts
            | layout | per node | good for |
            |---|---|---|
            | `int go[N][26]` | 104 bytes | lowercase, total length ≤ ~10⁶ |
            | `int ch[N][2]` binary trie | 8 bytes | n numbers × 31 levels |
            | `map<char,int>` per node | ~48+ bytes per edge, slow | large alphabets |
            | sorted edge lists | small | static tries, memory-tight |

            A binary trie for 2·10⁵ numbers with 30 bits has up to 6·10⁶ nodes (48 MB with two ints each). With many test cases, reset only the nodes you created.

            Use it when: many strings share prefixes (dictionary, autocomplete), XOR-maximising queries, or many patterns must be found in one text.
        """),
        interview=[
            card("Design autocomplete: given a prefix, return how many stored words start with it.",
                 "A trie with a counter on each node, incremented on insert for every node along the word. A query walks the prefix in O(|prefix|) and returns the counter, or 0 if a character is missing.",
                 twists=["Now return the top 3 words by popularity. What do you store per node?"]),
            card("Find the maximum XOR of any two numbers in an array of 10⁵ values.",
                 "Insert numbers into a binary trie from the highest bit. For each number, query before inserting it: at each bit go to the opposite child when it exists. O(n · bits).",
                 twists=["Why must you go from the highest bit, not the lowest?",
                         "Maximum XOR of a subarray instead?"]),
            card("What is a failure link in Aho-Corasick?",
                 "For a trie node representing string w, it points to the node for the longest proper suffix of w that is also a prefix of some pattern. It's KMP's π, generalised to a set of patterns.",
                 twists=["Why must failure links be computed in BFS order?"]),
            card("Why can a naive Aho-Corasick miss matches?",
                 "If it only checks whether the current node ends a pattern, it misses patterns that are proper suffixes of the current node's string. Accumulate outputs along failure links (or follow dictionary links).",
                 twists=["Patterns `upi` and `pi`, text `upi`: how many matches?"], trap=True),
            card("10⁵ banned words, total length 10⁶, scan a stream of chat messages. Approach and memory?",
                 "One Aho-Corasick automaton over all words, then each message costs O(its length). With `int[26]` transitions, 10⁶ nodes take about 104 MB; use a compact layout if the limit is tight.",
                 twists=["Why not run KMP once per banned word?"]),
        ],
        checks=[
            predict("""
                vector<array<int, 26>> nxt(1);
                vector<int> pass(1);
                auto insert = [&](const string& w) {
                    int v = 0;
                    for (char ch : w) {
                        int c = ch - 'a';
                        if (!nxt[v][c]) { nxt[v][c] = nxt.size(); nxt.push_back({}); pass.push_back(0); }
                        v = nxt[v][c];
                        pass[v]++;
                    }
                };
                auto count = [&](const string& p) {
                    int v = 0;
                    for (char ch : p) { v = nxt[v][ch - 'a']; if (!v) return 0; }
                    return pass[v];
                };
                for (string w : {"ram", "raman", "rahul", "ravi", "sita"}) insert(w);
                cout << count("ra") << " " << count("ram") << " " << count("x") << "\\n";
                """, ["4 2 0", "4 1 0", "5 2 0", "3 2 0"], 0,
                    "Four names start with `ra`, two with `ram` (ram and raman), none with `x`."),
            predict("""
                vector<array<int, 2>> ch(1);
                auto add = [&](int x) {
                    int v = 0;
                    for (int b = 4; b >= 0; b--) {
                        int bit = x >> b & 1;
                        if (!ch[v][bit]) { ch[v][bit] = ch.size(); ch.push_back({}); }
                        v = ch[v][bit];
                    }
                };
                auto best = [&](int x) {
                    int v = 0, res = 0;
                    for (int b = 4; b >= 0; b--) {
                        int want = (x >> b & 1) ^ 1;
                        if (ch[v][want]) { res |= 1 << b; v = ch[v][want]; }
                        else v = ch[v][want ^ 1];
                    }
                    return res;
                };
                int ans = 0;
                vector<int> a{6, 9, 12, 17};
                add(a[0]);
                for (int i = 1; i < (int)a.size(); i++) { ans = max(ans, best(a[i])); add(a[i]); }
                cout << ans << "\\n";
                """, ["29", "24", "31", "23"], 0,
                    "12 ^ 17 = 01100 ^ 10001 = 11101 = 29, the largest pair. Querying before inserting avoids pairing a number with itself."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct AC {
                    vector<array<int, 26>> go{{}};
                    vector<int> link{0}, out{0};
                    void insert(const string& p) {
                        int v = 0;
                        for (char ch : p) {
                            int c = ch - 'a';
                            if (!go[v][c]) { go[v][c] = go.size(); go.push_back({}); link.push_back(0); out.push_back(0); }
                            v = go[v][c];
                        }
                        out[v]++;
                    }
                    void build() {
                        queue<int> q;
                        for (int c = 0; c < 26; c++) if (go[0][c]) q.push(go[0][c]);
                        while (!q.empty()) {
                            int v = q.front(); q.pop();
                            out[v] += out[link[v]];
                            for (int c = 0; c < 26; c++) {
                                int u = go[v][c];
                                if (u) { link[u] = go[link[v]][c]; q.push(u); }
                                else go[v][c] = go[link[v]][c];
                            }
                        }
                    }
                };
                int main() {
                    AC ac;
                    for (string p : {"upi", "pi", "i"}) ac.insert(p);
                    ac.build();
                    int v = 0, total = 0;
                    for (char c : string("upipi")) { v = ac.go[v][c - 'a']; total += ac.out[v]; }
                    cout << total << "\\n";
                }
                """, ["5", "3", "4", "2"], 0,
                    "`upi` once, `pi` twice, `i` twice. Output accumulation along links counts patterns that end as suffixes."),
            concept("In Aho-Corasick, the failure link of the node for string w points to…", [
                "the node for the longest proper suffix of w that is a prefix of some pattern",
                "the parent of w in the trie",
                "the root, always",
                "the node for the longest pattern that is a prefix of w",
            ], 0, "It's the prefix function idea for a whole set of patterns."),
            concept("Patterns over a-z have total length 10⁶. Roughly how much memory does `int go[N][26]` need?", [
                "About 104 MB", "About 4 MB", "About 26 MB", "About 1 GB"], 0,
                    "10⁶ nodes × 26 × 4 bytes ≈ 104 MB. Check that against the memory limit before choosing the layout."),
            review("An AI wrote Aho-Corasick for a profanity filter. It misses `pi` inside `upi`. Why?", """
                // build(): links computed in BFS, missing edges filled
                //          with go[v][c] = go[link[v]][c]
                int v = 0, hits = 0;
                for (char c : text) {
                    v = go[v][c - 'a'];
                    if (isEnd[v]) hits++;
                }
                """, [
                    "Line 6: it only checks the current node; patterns that are suffixes of it need out[] summed along failure links",
                    "Line 5: should reset v to 0 when a character is missing",
                    "Line 2: missing edges should go to the root",
                    "Nothing is wrong",
                ], 0,
                    "At the end of `upi` the automaton sits at node `upi`, where `pi` and `i` also end. Accumulate outputs (or follow dictionary links)."),
            review("An AI's binary trie for max XOR returns wrong answers. Why?", """
                void add(int x) {
                    int v = 0;
                    for (int b = 0; b < 30; b++) {
                        int bit = x >> b & 1;
                        if (!ch[v][bit]) ch[v][bit] = cnt++;
                        v = ch[v][bit];
                    }
                }
                // query walks b = 0..29 the same way, preferring the opposite bit
                """, [
                    "Line 3: bits go lowest first, so the greedy choice doesn't maximise the value; go from bit 29 down",
                    "Line 4: should be x << b",
                    "Line 5: cnt should start at 0",
                    "Nothing is wrong",
                ], 0,
                    "A high bit outweighs all lower ones together, so the greedy must decide the highest bit first."),
            scenario("A Paytm chat service must flag any of 10⁵ banned words in each message, total traffic 10⁸ characters a day. Best approach?", [
                "One Aho-Corasick automaton built once; scan each message in linear time",
                "KMP for every banned word on every message",
                "A hash set of words; split messages by spaces only",
                "A regex alternation of all words, recompiled per message",
            ], 0, "Aho-Corasick finds every word, even inside other words or without spaces, in one pass. Splitting on spaces misses glued text."),
            scenario("Given an array, find the maximum XOR of any subarray (n = 10⁵, values < 2³⁰).", [
                "Insert prefix XORs (starting with 0) into a binary trie and query each prefix",
                "Try all O(n²) subarrays",
                "Sort the array and XOR neighbours",
                "Kadane's algorithm with XOR instead of +",
            ], 0, "XOR of a[l..r] is P[r+1] ^ P[l], so it's a max-XOR-pair problem over prefix values."),
            fill("Fill in how a missing edge is completed during the BFS (prints `3`: ab, bc, ab in `abcab`).", """
                vector<array<int, 26>> go(1);
                vector<int> link(1), out(1);
                for (string p : {"ab", "bc"}) {
                    int v = 0;
                    for (char ch : p) {
                        int c = ch - 'a';
                        if (!go[v][c]) { go[v][c] = go.size(); go.push_back({}); link.push_back(0); out.push_back(0); }
                        v = go[v][c];
                    }
                    out[v]++;
                }
                queue<int> q;
                for (int c = 0; c < 26; c++) if (go[0][c]) q.push(go[0][c]);
                while (!q.empty()) {
                    int v = q.front(); q.pop();
                    out[v] += out[link[v]];
                    for (int c = 0; c < 26; c++) {
                        int u = go[v][c];
                        if (u) { link[u] = go[link[v]][c]; q.push(u); }
                        else go[v][c] = ____;
                    }
                }
                int v = 0, total = 0;
                for (char c : string("abcab")) { v = go[v][c - 'a']; total += out[v]; }
                cout << total << "\\n";
                """, ["go[link[v]][c]", "0", "go[0][c]", "link[v]"], 0,
                    "From `ab`, reading `c` must land on `bc` via the link `b`. Jumping to the root loses that.", expect="3"),
            order("Put the trie insertion in order (prints `2`: two words pass through `ka`).", [
                "vector<array<int, 26>> nxt(1); vector<int> pass(1);",
                "for (string w : {\"kab\", \"kam\", \"jo\"})",
                "    for (int i = 0, v = 0; i < (int)w.size(); i++) {",
                "        int c = w[i] - 'a';",
                "        if (!nxt[v][c]) { nxt[v][c] = nxt.size(); nxt.push_back({}); pass.push_back(0); }",
                "        v = nxt[v][c]; pass[v]++;",
                "    }",
                "cout << pass[nxt[nxt[0]['k' - 'a']]['a' - 'a']] << \"\\n\";",
            ], "Create the root, loop over words, walk or create each child, count passes, then query.", expect="2"),
            concept("You want the number of length-20 strings over a-z that contain none of 50 banned words. Which state space fits?", [
                "dp[length][Aho-Corasick node], skipping nodes where a word ends (including via links)",
                "dp[length][last character]",
                "dp[length][number of banned words seen]",
                "A hash set of all 26²⁰ strings",
            ], 0, "The automaton node captures exactly the suffix that could still grow into a banned word."),
        ],
        hook=hook(
            "A trie is a railway map from one junction: every word is a route, and routes sharing a start share the same track. Failure links are diversion boards: when the track ends, they send you to the longest route you are already partly on.",
            "Trie for prefixes, binary trie for XOR, links for many patterns.",
        ),
    ),
    topic(
        "cp-str-suffix", "Suffix arrays and suffix automata", "mastery", 2, 8, 45,
        covers=[
            "Suffix array in O(n log n) by prefix doubling with counting sort",
            "LCP array with Kasai's algorithm in O(n)",
            "Distinct substrings: n(n+1)/2 − Σ LCP, or Σ (len − len(link)) in the automaton",
            "Suffix automaton construction: states, suffix links, clones",
            "Counting occurrences with the automaton (endpos sizes)",
            "Choosing between suffix array, suffix automaton, hashing and Z/KMP",
        ],
        brief=md("""
            - The **suffix array** lists suffix start indices in sorted order: `abaab` → `2 3 0 4 1` (`aab`, `ab`, `abaab`, `b`, `baab`).
            - **O(n log n)** build: sort cyclic shifts of `s + '$'` by their first 1, 2, 4, … characters, using previous ranks as pairs and counting sort.
            - **LCP array** (`lcp[i]`: common prefix of sorted neighbours i and i+1) in O(n) with **Kasai**: in text order, the LCP drops by at most 1 per step.
            - Distinct substrings = `n(n+1)/2 − Σ lcp`: every substring is a prefix of a suffix, and neighbours share `lcp` of them.
            - The **suffix automaton** is the smallest DFA of all substrings: at most `2n − 1` states, built online in O(n). Distinct substrings = `Σ (len[v] − len[link[v]])`.
            - Occurrences of a pattern: push counts up suffix links, then read its state.
            - **Trap:** sorting `substr` copies is O(n² log n) time and O(n²) memory.
        """),
        deep=md("""
            ### Suffix array by prefix doubling
            Append a sentinel `$` smaller than every letter and sort **cyclic shifts**. After round k, every shift is ranked by its first 2ᵏ characters. A shift of length 2h is the pair (rank of first h, rank of next h), and since the second halves are already sorted, one stable counting sort on the first half does the round: O(n) per round, log n rounds.

            ```cpp
            vector<int> suffix_array(string s) {
                s += '$';
                int n = s.size(), classes = 1;
                vector<int> p(n), c(n), pn(n), cn(n), cnt(max(256, n));
                for (char ch : s) cnt[(unsigned char)ch]++;
                for (int i = 1; i < 256; i++) cnt[i] += cnt[i - 1];
                for (int i = 0; i < n; i++) p[--cnt[(unsigned char)s[i]]] = i;
                for (int i = 1; i < n; i++) c[p[i]] = s[p[i]] != s[p[i - 1]] ? ++classes - 1 : classes - 1;
                for (int h = 1; h < n && classes < n; h <<= 1) {
                    for (int i = 0; i < n; i++) pn[i] = (p[i] - h + n) % n;   // sorted by second half
                    fill(cnt.begin(), cnt.begin() + classes, 0);
                    for (int x : pn) cnt[c[x]]++;
                    for (int i = 1; i < classes; i++) cnt[i] += cnt[i - 1];
                    for (int i = n - 1; i >= 0; i--) p[--cnt[c[pn[i]]]] = pn[i];
                    cn[p[0]] = 0, classes = 1;
                    for (int i = 1; i < n; i++) {
                        bool diff = c[p[i]] != c[p[i - 1]] || c[(p[i] + h) % n] != c[(p[i - 1] + h) % n];
                        cn[p[i]] = diff ? classes++ : classes - 1;
                    }
                    swap(c, cn);
                }
                p.erase(p.begin());            // the '$' suffix comes first
                return p;
            }
            ```

            The simpler `sort` with a pair comparator is O(n log² n) and fine for n ≤ 2·10⁵ in most problems. Linear-time constructions (SA-IS, DC3) exist but are rarely worth writing in a contest.

            ### LCP with Kasai
            ```cpp
            vector<int> kasai(const string& s, const vector<int>& sa) {
                int n = s.size();
                vector<int> rank(n), lcp(max(n - 1, 0));
                for (int i = 0; i < n; i++) rank[sa[i]] = i;
                for (int i = 0, k = 0; i < n; i++) {
                    if (rank[i] == n - 1) { k = 0; continue; }
                    int j = sa[rank[i] + 1];
                    while (i + k < n && j + k < n && s[i + k] == s[j + k]) k++;
                    lcp[rank[i]] = k;
                    if (k) k--;
                }
                return lcp;
            }
            ```

            Why `k` only drops by 1: if suffix i shares k characters with its sorted neighbour, then suffix i+1 shares at least k−1 with some suffix sorted after it, so its next neighbour shares at least that. Total increments are at most 2n.

            With SA + LCP + a sparse table for range minimum, the LCP of **any** two suffixes is a range minimum in O(1). That answers: longest repeated substring (max of lcp), longest common substring of a and b (build on `a + '#' + b`, take max lcp between neighbours from different halves), k-th distinct substring in lexicographic order, and pattern search by binary search over SA in O(m log n).

            ### Suffix automaton
            A state groups substrings with the same **endpos** set (the set of end positions of their occurrences). Each state stores `len` (longest string in it), a suffix `link` (the state of the longest suffix with a different endpos set), and transitions. Adding character c:

            ```cpp
            struct SAM {
                struct St { int len, link; array<int, 26> nxt{}; };
                vector<St> st{{0, -1}};
                vector<long long> occ{0};
                int last = 0;
                void extend(char ch) {
                    int c = ch - 'a', cur = st.size(), p = last;
                    st.push_back({st[last].len + 1, 0}); occ.push_back(1);
                    while (p != -1 && !st[p].nxt[c]) st[p].nxt[c] = cur, p = st[p].link;
                    if (p != -1) {
                        int q = st[p].nxt[c];
                        if (st[p].len + 1 == st[q].len) st[cur].link = q;
                        else {
                            int cl = st.size();
                            St copy = st[q];
                            copy.len = st[p].len + 1;
                            st.push_back(copy); occ.push_back(0);          // clones own no end position
                            while (p != -1 && st[p].nxt[c] == q) st[p].nxt[c] = cl, p = st[p].link;
                            st[q].link = st[cur].link = cl;
                        }
                    }
                    last = cur;
                }
            };
            ```

            State 0 is the root and is never a transition target, so `0` safely means "no edge". The automaton has at most 2n−1 states and 3n−4 transitions, and construction is amortised O(n).

            **Distinct substrings**: each state v holds `len[v] − len[link[v]]` different strings, so sum that over v ≠ 0. **Occurrences**: sort states by `len` descending (counting sort), add `occ[v]` into `occ[link[v]]`; then walk a pattern from the root and read `occ` at the state you end in (0 if an edge is missing). **Longest common substring** of s and t: build on s, feed t, and on a missing edge follow links, tracking the current matched length.

            ### Choosing
            | need | best fit |
            |---|---|
            | one pattern, one text | KMP or Z |
            | O(1) substring equality inside other logic | hashing |
            | sorted order, k-th substring, LCP of any two suffixes | suffix array + LCP |
            | many "does P occur / how often" queries, online text | suffix automaton |
            | distinct substrings | either; the automaton is shorter to write |

            Use it when: problems ask about **all** substrings at once: counts, distinct ones, lexicographic order, repeats, or many queries against one fixed text.
        """),
        interview=[
            card("How do you count distinct substrings of a string of length 10⁵?",
                 "Suffix array + LCP: answer is n(n+1)/2 − Σ lcp, because every substring is a prefix of some suffix and adjacent sorted suffixes share exactly lcp prefixes. Or a suffix automaton: Σ (len[v] − len[link[v]]).",
                 twists=["Why is a hash set of all substrings not acceptable here?"]),
            card("Why is Kasai's algorithm linear?",
                 "Processing suffixes in text order, the matched length k drops by at most 1 from suffix i to i+1, and never exceeds n, so the total number of increments is at most 2n.",
                 twists=["What changes in the complexity if you reset k to 0 for every suffix?"]),
            card("How many states can a suffix automaton have, and why does that matter?",
                 "At most 2n − 1 states (and 3n − 4 transitions). Memory is linear, so even with 26-wide arrays a 10⁶-character string fits if you size arrays to 2n.",
                 twists=["Which strings reach the 2n − 1 bound?"]),
            card("Find the longest substring that occurs at least twice.",
                 "Build SA and LCP; the answer is the maximum lcp value (and its suffix position gives the string). With a suffix automaton: the longest `len` of a state whose occurrence count is at least 2.",
                 twists=["Occurrences must not overlap. Does max lcp still work?"], trap=True),
            card("You need the k-th lexicographically smallest distinct substring. Which structure?",
                 "Suffix array + LCP: walk sorted suffixes; suffix sa[i] contributes `n − sa[i] − lcp[i−1]` new substrings in sorted order, so you can skip whole suffixes until k falls inside one. The automaton works too, using path counts.",
                 twists=["Now count each occurrence separately (not distinct). What changes?"]),
        ],
        checks=[
            predict("""
                string s = "abaab";
                int n = s.size();
                vector<int> sa(n);
                iota(sa.begin(), sa.end(), 0);
                sort(sa.begin(), sa.end(), [&](int a, int b) { return s.compare(a, n, s, b, n) < 0; });
                for (int x : sa) cout << x << " ";
                cout << "\\n";
                """, ["2 3 0 4 1", "0 1 2 3 4", "2 0 3 4 1", "4 1 3 0 2"], 0,
                    "Sorted suffixes: aab, ab, abaab, b, baab. (This sort is O(n² log n); fine for a demo only.)"),
            predict("""
                string s = "abaab";
                vector<int> sa{2, 3, 0, 4, 1};
                int n = s.size();
                vector<int> rank(n), lcp(n - 1);
                for (int i = 0; i < n; i++) rank[sa[i]] = i;
                for (int i = 0, k = 0; i < n; i++) {
                    if (rank[i] == n - 1) { k = 0; continue; }
                    int j = sa[rank[i] + 1];
                    while (i + k < n && j + k < n && s[i + k] == s[j + k]) k++;
                    lcp[rank[i]] = k;
                    if (k) k--;
                }
                long long distinct = 1LL * n * (n + 1) / 2;
                for (int x : lcp) { cout << x << " "; distinct -= x; }
                cout << "| " << distinct << "\\n";
                """, ["1 2 0 1 | 11", "1 2 0 1 | 15", "0 1 2 0 | 12", "1 1 0 1 | 12"], 0,
                    "aab/ab share 1, ab/abaab 2, abaab/b 0, b/baab 1. 15 substrings minus 4 repeats = 11 distinct."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct SAM {
                    struct St { int len, link; array<int, 26> nxt{}; };
                    vector<St> st{{0, -1}};
                    vector<long long> occ{0};
                    int last = 0;
                    void extend(char ch) {
                        int c = ch - 'a', cur = st.size(), p = last;
                        st.push_back({st[last].len + 1, 0}); occ.push_back(1);
                        while (p != -1 && !st[p].nxt[c]) st[p].nxt[c] = cur, p = st[p].link;
                        if (p != -1) {
                            int q = st[p].nxt[c];
                            if (st[p].len + 1 == st[q].len) st[cur].link = q;
                            else {
                                int cl = st.size();
                                St copy = st[q];
                                copy.len = st[p].len + 1;
                                st.push_back(copy); occ.push_back(0);
                                while (p != -1 && st[p].nxt[c] == q) st[p].nxt[c] = cl, p = st[p].link;
                                st[q].link = st[cur].link = cl;
                            }
                        }
                        last = cur;
                    }
                };
                int main() {
                    SAM a;
                    for (char c : string("abcbc")) a.extend(c);
                    long long distinct = 0;
                    for (int v = 1; v < (int)a.st.size(); v++) distinct += a.st[v].len - a.st[a.st[v].link].len;
                    cout << distinct << "\\n";
                }
                """, ["12", "15", "11", "13"], 0,
                    "15 substrings, but `b`, `c` and `bc` each repeat once: 12 distinct. Each state contributes len − len(link)."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct SAM {
                    struct St { int len, link; array<int, 26> nxt{}; };
                    vector<St> st{{0, -1}};
                    vector<long long> occ{0};
                    int last = 0;
                    void extend(char ch) {
                        int c = ch - 'a', cur = st.size(), p = last;
                        st.push_back({st[last].len + 1, 0}); occ.push_back(1);
                        while (p != -1 && !st[p].nxt[c]) st[p].nxt[c] = cur, p = st[p].link;
                        if (p != -1) {
                            int q = st[p].nxt[c];
                            if (st[p].len + 1 == st[q].len) st[cur].link = q;
                            else {
                                int cl = st.size();
                                St copy = st[q];
                                copy.len = st[p].len + 1;
                                st.push_back(copy); occ.push_back(0);
                                while (p != -1 && st[p].nxt[c] == q) st[p].nxt[c] = cl, p = st[p].link;
                                st[q].link = st[cur].link = cl;
                            }
                        }
                        last = cur;
                    }
                    long long count(const string& p) {
                        int v = 0;
                        for (char ch : p) if (!(v = st[v].nxt[ch - 'a'])) return 0;
                        return occ[v];
                    }
                };
                int main() {
                    SAM a;
                    for (char c : string("abcbc")) a.extend(c);
                    vector<int> order(a.st.size());
                    iota(order.begin(), order.end(), 0);
                    sort(order.begin(), order.end(), [&](int x, int y) { return a.st[x].len > a.st[y].len; });
                    for (int v : order) if (v) a.occ[a.st[v].link] += a.occ[v];
                    cout << a.count("bc") << " " << a.count("cb") << " " << a.count("ca") << "\\n";
                }
                """, ["2 1 0", "1 1 0", "2 2 0", "2 1 1"], 0,
                    "Push each state's count up its suffix link, longest states first. `bc` ends at positions 2 and 4."),
            concept("A suffix automaton for a string of length n has at most how many states?", [
                "2n − 1", "n", "n(n+1)/2", "26n"], 0,
                    "Each extension adds one state and at most one clone; the bound 2n − 1 is tight (for example `abbb…b`)."),
            concept("Given SA and LCP of a string of length n, the number of distinct substrings is…", [
                "n(n+1)/2 − Σ lcp", "n − Σ lcp", "Σ lcp", "n(n+1)/2 + Σ lcp"], 0,
                    "Suffix sa[i] has n − sa[i] prefixes, of which lcp[i−1] already appeared in the previous suffix."),
            review("An AI builds a suffix array for n = 2·10⁵ and gets TLE and MLE. Why?", """
                vector<pair<string, int>> suf;
                for (int i = 0; i < n; i++) suf.push_back({s.substr(i), i});
                sort(suf.begin(), suf.end());
                """, [
                    "Line 2: copying every suffix is O(n²) memory, and comparing them makes the sort O(n² log n)",
                    "Line 3: sort is unstable, so equal suffixes swap",
                    "Line 1: the pair should be (int, string)",
                    "Nothing is wrong",
                ], 0,
                    "Total suffix length is n(n+1)/2 ≈ 2·10¹⁰ characters. Use prefix doubling on ranks instead."),
            review("An AI wrote this LCP routine. It's correct but times out on `aaaa…a` with n = 2·10⁵. Why?", """
                for (int i = 0; i < n; i++) {
                    if (rank[i] == n - 1) continue;
                    int j = sa[rank[i] + 1], k = 0;
                    while (i + k < n && j + k < n && s[i + k] == s[j + k]) k++;
                    lcp[rank[i]] = k;
                }
                """, [
                    "Line 3: k restarts at 0 for every suffix; Kasai carries k − 1 over, which makes it O(n)",
                    "Line 2: should break instead of continue",
                    "Line 4: should compare s[i] and s[j] only",
                    "Nothing is wrong",
                ], 0,
                    "On a run of one letter the LCPs are n−1, n−2, …, so recomputing each from scratch is quadratic."),
            scenario("An exam portal stores one 10⁶-character answer key and gets 10⁵ queries: 'how many times does this snippet occur?'. Best structure?", [
                "Suffix automaton of the key with occurrence counts, each query O(|snippet|)",
                "KMP from scratch for each query",
                "A hash set of all substrings of the key",
                "Sorting the queries",
            ], 0, "Build once in O(n); each query walks the automaton. (SA + binary search, O(m log n) per query, also works.)"),
            fill("Fill in so this counts distinct substrings of `abaab` from its SA and LCP (prints `11`).", """
                int n = 5;
                vector<int> sa{2, 3, 0, 4, 1}, lcp{1, 2, 0, 1};
                long long total = 0;
                for (int i = 0; i < n; i++) total += (n - sa[i]) - (i ? ____ : 0);
                cout << total << "\\n";
                """, ["lcp[i - 1]", "lcp[i - 1] * 2", "sa[i - 1]", "0"], 0,
                    "Suffix sa[i] adds its n − sa[i] prefixes, minus the lcp[i−1] it shares with the previous sorted suffix.", expect="11"),
            order("Put the plan for 'longest common substring of a and b' with a suffix array in order (prints the steps).", [
                "vector<string> steps;",
                "steps.push_back(\"join a + '#' + b\");",
                "steps.push_back(\"build the suffix array\");",
                "steps.push_back(\"build LCP with Kasai\");",
                "steps.push_back(\"max lcp of neighbours from different halves\");",
                "for (auto& x : steps) cout << x << (&x == &steps.back() ? \"\\n\" : \", \");",
            ], "Join with a separator, sort suffixes, compute neighbour LCPs, keep only pairs that straddle the separator.",
                  expect="join a + '#' + b, build the suffix array, build LCP with Kasai, max lcp of neighbours from different halves"),
            concept("Which task is the suffix array clearly better at than the suffix automaton?", [
                "Listing substrings in lexicographic order and LCP of any two suffixes",
                "Adding characters to the end of the text online",
                "Counting distinct substrings",
                "Checking whether a pattern occurs",
            ], 0, "The SA is literally the sorted order of suffixes; with LCP and range minimum it answers comparisons directly."),
        ],
        hook=hook(
            "A suffix array is the index at the back of a textbook: every suffix sorted like an index entry, so any word is a quick binary search away. The suffix automaton is a railway timetable where each station already knows every route that can still continue from it.",
            "Sort suffixes for order; build the automaton for counting.",
        ),
    ),
    topic(
        "cp-str-basics", "String basics for contests", "core", 3, 5, 25,
        covers=[
            "Frequency arrays and counting: cnt[26], anagrams, prefix counts per letter",
            "Lexicographic order and its tricks: prefixes, ASCII case, numbers as strings, concatenation order",
            "Palindromes by two pointers",
            "Substrings vs subsequences: counts, is-subsequence in O(n + m)",
            "String to number and back: stoi/stoll pitfalls, manual parsing, char arithmetic",
            "Building answers greedily character by character (smallest feasible choice, monotonic stack)",
        ],
        brief=md("""
            - Count with `int cnt[26]{}` and `cnt[c - 'a']++`; anagrams have equal arrays. Range counts use `pre[i + 1][c]`.
            - `string` compares **lexicographically**: first differing character decides, and a prefix is smaller (`"ab" < "abc"`). In ASCII, `'Z' < 'a'` and `"10" < "9"`.
            - Largest number from pieces: sort with `a + b > b + a`.
            - Palindrome check: two pointers `i = 0, j = n − 1` moving inward.
            - A **substring** is contiguous (n(n+1)/2 of them); a **subsequence** keeps order but may skip (up to 2ⁿ). Is-subsequence is a greedy two-pointer scan.
            - `stoi` throws `std::invalid_argument` or `std::out_of_range`; parse by hand with `x = x * 10 + (c - '0')`. Huge numbers stay strings.
            - **Smallest answer**: fill positions left to right, choosing the smallest character that still lets the rest be completed.
            - **Trap:** comparing numeric strings with `<`: `"100" < "99"` is true. Compare lengths first.
        """),
        deep=md("""
            ### Frequency arrays
            Most easy string problems are counting problems in disguise.

            ```cpp
            auto freq = [](const string& s) {
                array<int, 26> cnt{};
                for (char c : s) cnt[c - 'a']++;
                return cnt;
            };
            bool anagram = freq("kirana") == freq("arnika");   // true
            ```

            Sliding windows keep a count array and a "how many letters match" counter, updating both as the window moves (anagram occurrences of p in t in O(n)). For many range queries ("how many `a` in s[l..r]?"), store `pre[i + 1][c]` for all 26 letters: 26(n+1) ints, O(1) per query. Mind the character set: use 26 for lowercase, 52 or 128 or 256 when the statement allows more, and never index by a raw `char` that might be negative.

            ### Lexicographic order
            `std::string` compares character by character; the first difference decides, and if one is a prefix of the other, the shorter is smaller. Consequences worth knowing:

            - ASCII puts digits < uppercase < lowercase, so `"Zoo" < "apple"`. Lowercase everything first if case shouldn't matter.
            - `"10" < "9"` and `"100" < "99"`. Numbers stored as strings (roll numbers, 10⁵-digit integers) compare by **length first**, then lexicographically, once leading zeros are handled.
            - "Largest number made by concatenating pieces": sort with `a + b > b + a`. This comparator is a valid strict weak ordering; plain descending order is wrong when one piece is a prefix of another (`"30"` vs `"3"`).
            - Lexicographically smallest rotation: compare candidates inside `s + s` (O(n²) naive; Booth's or Duval's algorithm gives O(n)).

            ### Palindromes by two pointers
            ```cpp
            bool is_pal(const string& s) {
                for (int i = 0, j = (int)s.size() - 1; i < j; i++, j--)
                    if (s[i] != s[j]) return false;
                return true;
            }
            ```

            Variants: "palindrome after deleting at most one character" (on the first mismatch, try skipping either side), "minimum changes to make a palindrome" (count mismatched pairs), and "can the letters be rearranged into a palindrome" (at most one letter with an odd count).

            ### Substrings vs subsequences
            A string of n distinct characters has n(n+1)/2 non-empty substrings but 2ⁿ − 1 non-empty subsequences. If a problem says subsequence, brute force over substrings is not even correct, let alone fast. Checking whether `p` is a subsequence of `t` is greedy: walk `t` and advance a pointer in `p` whenever characters match; matching as early as possible never hurts. Counting how many times `p` appears as a subsequence is a DP: `dp[j] += dp[j − 1]` when `t[i] == p[j − 1]`, going j downward, in `long long` or mod.

            ### Numbers and strings
            - `stoi("42abc")` returns 42 (it stops at the first non-digit); `stoi("abc")` throws `invalid_argument`; `stoi("99999999999")` throws `out_of_range`. Use `stoll` for 64-bit.
            - Manual parsing is faster and safer when you control the format: `long long x = 0; for (char c : s) x = x * 10 + (c - '0');`.
            - `to_string(x)` goes back; digit `d` becomes a character with `char('0' + d)`.
            - Values beyond 10¹⁸ stay strings: add, compare and take mod digit by digit (`r = (r * 10 + d) % m` gives a huge number mod m).

            ### Greedy, character by character
            To build the lexicographically smallest valid answer, decide position 0 first, then 1, and so on. At each position try characters from smallest upward and keep the first one for which the **rest can still be completed**. That feasibility check is usually a quick count. Examples:

            - Smallest palindrome from a multiset of letters: put half of each count in sorted order, then the single odd letter (if any), then the mirror.
            - Delete k characters to make the string as small as possible: a **monotonic stack**. While the last kept character is bigger than the current one and deletions remain, pop it.

            ```cpp
            string remove_k(const string& s, int k) {
                string st;
                for (char c : s) {
                    while (k && !st.empty() && st.back() > c) st.pop_back(), k--;
                    st.push_back(c);
                }
                st.resize(st.size() - k);    // leftover deletions come off the end
                return st;
            }
            // remove_k("1121", 1) == "111"
            ```

            Use it when: always. These are the first two problems of most Div. 2 and Div. 3 rounds and the first question of many online assessments.
        """),
        interview=[
            card("Check whether two strings are anagrams in O(n).",
                 "Count characters in a 26-sized (or 256-sized) array for one string, subtract for the other, and check all zeros. Sorting both works too but is O(n log n).",
                 twists=["Now find every position in t where an anagram of p starts.",
                         "The strings contain Unicode emoji. What breaks in the array version?"]),
            card("Why is `\"100\" < \"99\"` true, and how do you compare numbers stored as strings?",
                 "String comparison is lexicographic: '1' < '9' decides at the first character. For numeric order, strip leading zeros, compare lengths, and only for equal lengths compare lexicographically.",
                 twists=["How would you sort 10⁵ numbers that each have up to 10⁴ digits?"], trap=True),
            card("Arrange numbers to form the largest concatenation.",
                 "Sort as strings with the comparator `a + b > b + a`, then join (and print 0 if the result starts with 0). Plain descending string order fails when one piece is a prefix of another: it puts `30` before `3` and gets 303 instead of 330.",
                 twists=["Prove the comparator is transitive, or at least explain why sorting with it is valid."]),
            card("What's the difference between a substring and a subsequence, and how do you test `p` is a subsequence of `t`?",
                 "A substring is contiguous; a subsequence keeps order but may skip characters. Test with two pointers: walk t, advance in p on each match; p is a subsequence iff the pointer reaches its end. O(|t|).",
                 twists=["Now 10⁵ different p's are queried against one t. How do you speed it up?"]),
            card("Delete k digits from a number string to make it as small as possible.",
                 "Monotonic stack: for each digit, pop larger digits from the end while deletions remain, then push. Remove leftover deletions from the end and strip leading zeros. O(n).",
                 twists=["Why is it safe to delete greedily from the left?"]),
        ],
        checks=[
            predict("""
                auto freq = [](const string& s) {
                    array<int, 26> cnt{};
                    for (char c : s) cnt[c - 'a']++;
                    return cnt;
                };
                cout << (freq("kirana") == freq("arnika")) << " " << (freq("upi") == freq("pip")) << "\\n";
                """, ["1 0", "0 0", "1 1", "0 1"], 0,
                    "Same letters with the same counts make anagrams; `upi` and `pip` differ in their counts."),
            predict("""
                cout << (string("10") < "9") << (string("ab") < "abc") << (string("Zoo") < "apple") << "\\n";
                """, ["111", "011", "101", "000"], 0,
                    "'1' < '9'; a prefix is smaller; uppercase letters come before lowercase in ASCII."),
            predict("""
                vector<string> a{"5", "98", "56", "9"};
                sort(a.begin(), a.end(), [](const string& x, const string& y) { return x + y > y + x; });
                string res;
                for (auto& x : a) res += x;
                cout << res << "\\n";
                """, ["998565", "989565", "998556", "985695"], 0,
                    "`9` before `98` (998 > 989), and `56` before `5` (565 > 556)."),
            predict("""
                auto sub = [](const string& p, const string& t) {
                    size_t j = 0;
                    for (char c : t) if (j < p.size() && p[j] == c) j++;
                    return j == p.size();
                };
                cout << sub("upi", "unified payments interface") << " " << sub("pay", "upi app") << "\\n";
                """, ["1 0", "1 1", "0 0", "0 1"], 0,
                    "u, p, i appear in order in the first; `upi app` has no `y`."),
            predict("""
                cout << stoi("42abc") << " ";
                try {
                    cout << stoi("99999999999") << "\\n";
                } catch (const out_of_range&) {
                    cout << "range\\n";
                }
                """, ["42 range", "Error: std::invalid_argument", "42 99999999999", "Error: std::out_of_range"], 0,
                    "stoi stops at the first non-digit, and throws out_of_range when the value doesn't fit in int."),
            predict("""
                char c = '7';
                int d = c - '0';
                cout << d * 2 << " " << char('a' + 2) << " " << to_string(d) + "0" << "\\n";
                """, ["14 c 70", "110 c 70", "14 99 70", "14 c 7"], 0,
                    "Subtract '0' for a digit's value, add to 'a' for a letter, and to_string goes back to text."),
            concept("A string has 20 distinct characters. How many non-empty subsequences does it have?", [
                "2²⁰ − 1", "210", "20!", "400"], 0,
                    "Each character is in or out, minus the empty choice. Substrings would be 20·21/2 = 210."),
            review("An AI wrote this palindrome check. It fails on `abca` style inputs and reads out of range. Why?", """
                bool is_pal(const string& s) {
                    int n = s.size();
                    for (int i = 0; i < n; i++)
                        if (s[i] != s[n - i]) return false;
                    return true;
                }
                """, [
                    "Line 4: the mirror of i is n - 1 - i; s[n - i] is off by one (and s[n] at i = 0)",
                    "Line 3: the loop must go to n / 2 to be correct",
                    "Line 2: n should be size_t",
                    "Nothing is wrong",
                ], 0,
                    "With s[n − i] every comparison is shifted; looping to n/2 only halves the work, it doesn't fix the index."),
            review("An AI sorts exam roll numbers (stored as strings, no leading zeros, up to 30 digits) in numeric order. What's wrong?", """
                vector<string> rolls = read_rolls();
                sort(rolls.begin(), rolls.end());
                """, [
                    "Line 2: lexicographic order puts \"100\" before \"99\"; compare by length first, then by text",
                    "Line 2: sort is unstable for strings",
                    "Line 1: strings can't hold 30 digits",
                    "Nothing is wrong",
                ], 0,
                    "Use a comparator: `a.size() != b.size() ? a.size() < b.size() : a < b`. stoll can't help with 30 digits."),
            scenario("A contest gives a string of length 2·10⁵ and 2·10⁵ queries: how many times does letter c appear in s[l..r]? Your loop per query TLEs. Fix?", [
                "Precompute prefix counts for all 26 letters; each query is one subtraction",
                "Sort the string once",
                "Use a set of positions and count by iteration",
                "Read input with scanf",
            ], 0, "26·(n+1) ints of prefix counts turn each query into O(1)."),
            fill("Fill in the stack condition so this deletes k characters to make the smallest string (prints `111`).", """
                string s = "1121", st;
                int k = 1;
                for (char c : s) {
                    while (k && !st.empty() && st.back() ____ c) { st.pop_back(); k--; }
                    st.push_back(c);
                }
                st.resize(st.size() - k);
                cout << st << "\\n";
                """, [">", ">=", "<", "=="], 0,
                    "Only pop a strictly larger character; popping an equal one wastes a deletion."),
            order("Put the two-pointer palindrome check in order (prints `1 0`).", [
                "auto pal = [](const string& s) {",
                "    for (int i = 0, j = (int)s.size() - 1; i < j; i++, j--)",
                "        if (s[i] != s[j]) return false;",
                "    return true;",
                "};",
                "cout << pal(\"malayalam\") << \" \" << pal(\"kannad\") << \"\\n\";",
            ], "Start the lambda, move both pointers inward, stop at a mismatch, otherwise succeed.", expect="1 0"),
        ],
        hook=hook(
            "A string is a queue at a ration shop: a substring is a block of people standing together, a subsequence is anyone you pick while keeping their order, and a frequency array is the shopkeeper's tally of how many of each item went out.",
            "Count first, compare carefully, build the answer left to right.",
        ),
    ),
]

MEDIA = {
    "cp-str-prefix-z": [
        diagram(
            "The border chain of abacaba",
            "π of the whole string gives its longest border; π of that border gives the next shorter one. Walking this chain is exactly what KMP does on a mismatch.",
            [
                box("s", "abacaba", 0, 1, "n = 7", "object"),
                box("b3", "aba", 1, 1, "π[6] = 3", "name"),
                box("b1", "a", 2, 1, "π[2] = 1", "name"),
                box("b0", "empty", 3, 1, "π[0] = 0, stop", "muted"),
                box("per", "period 7 − 3 = 4", 1, 2, "abac repeated, cut short", "accent"),
            ],
            [arrow("s", "b3", "longest border"), arrow("b3", "b1", "k = π[k−1]"), arrow("b1", "b0"),
             arrow("b3", "per", None, True)],
        ),
    ],
    "cp-str-palindromes": [
        diagram(
            "Manacher reuses the mirror",
            "Inside the rightmost palindrome [l, r], position i mirrors j = l + r − i. Start i's radius at min(d[j], r − i + 1) and only compare characters beyond r.",
            [
                box("l", "l", 0, 0, "left edge", "muted"),
                box("j", "j = l + r − i", 1, 0, "radius already known", "name"),
                box("c", "centre", 2, 0, "of the rightmost one", "object"),
                box("i", "i", 3, 0, "new centre", "name"),
                box("r", "r", 4, 0, "right edge", "muted"),
                box("ext", "extend past r", 3, 1, "r only moves right", "accent"),
            ],
            [arrow("j", "i", "copy radius", True), arrow("c", "j"), arrow("c", "i"), arrow("i", "ext")],
        ),
    ],
    "cp-str-trie-aho": [
        diagram(
            "Aho-Corasick for upi, pi, i",
            "Solid arrows are trie edges; dashed arrows are failure links to the longest proper suffix that is also in the trie. Ending at upi also ends pi and i.",
            [
                box("root", "root", 0, 1, None, "muted"),
                box("u", "u", 1, 0, None, "plain"),
                box("up", "up", 2, 0, None, "plain"),
                box("upi", "upi", 3, 0, "pattern", "accent"),
                box("p", "p", 1, 1, None, "plain"),
                box("pi", "pi", 2, 1, "pattern", "accent"),
                box("i", "i", 1, 2, "pattern", "accent"),
            ],
            [arrow("root", "u"), arrow("u", "up"), arrow("up", "upi"), arrow("root", "p"), arrow("p", "pi"),
             arrow("root", "i"), arrow("upi", "pi", "link", True), arrow("pi", "i", "link", True),
             arrow("up", "p", "link", True)],
        ),
    ],
    "cp-str-suffix": [
        diagram(
            "Suffix array and LCP of abaab",
            "Suffixes in sorted order, with the common prefix each shares with the one above. 15 substrings minus 1 + 2 + 0 + 1 repeats leaves 11 distinct.",
            [
                box("s2", "2: aab", 0, 0, None, "object"),
                box("s3", "3: ab", 0, 1, "lcp 1", "object"),
                box("s0", "0: abaab", 0, 2, "lcp 2", "object"),
                box("s4", "4: b", 0, 3, "lcp 0", "object"),
                box("s1", "1: baab", 0, 4, "lcp 1", "object"),
                box("ans", "distinct = 15 − 4", 2, 2, "= 11", "accent"),
            ],
            [arrow("s2", "s3"), arrow("s3", "s0"), arrow("s0", "s4"), arrow("s4", "s1"),
             arrow("s0", "ans", "sum of lcp", True)],
        ),
    ],
}
