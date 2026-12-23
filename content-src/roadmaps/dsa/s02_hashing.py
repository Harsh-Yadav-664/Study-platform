from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 2,
    "id": "algo-hash",
    "title": "Hashing",
    "goal": "Use hash maps and sets to turn quadratic searches into linear ones.",
}

TOPICS = [
    topic(
        "algo-hash-basics", "Hash maps and hash sets", "core", 3, 4, 18,
        covers=[
            "How hashing gives average O(1)",
            "Collisions and worst cases",
            "Choosing keys: tuples, sorted strings, counts",
            "dict / unordered_map / HashMap in the three languages",
            "Counting with Counter, map[x]++, merge",
            "Iteration order differences",
            "Keys must be immutable and hash consistently with equality",
        ],
        brief=md("""
            - A hash map turns a key into an array index with a **hash function**, so insert, lookup and delete are **O(1) on average**.
            - **Collisions** (two keys, one slot) are normal. If most keys collide, operations become **O(n)**; Java 8+ trees a crowded bucket, giving O(log n) for `Comparable` keys.
            - The key is the trick: a tuple for coordinates, a sorted string for anagrams, a tuple of 26 counts for "same letters".
            - Keys must not change: Python rejects lists as keys; Java arrays hash by identity, so another array never matches.
            - Python `dict`/`set`, C++ `unordered_map`/`unordered_set`, Java `HashMap`/`HashSet`. Need sorted keys? `std::map`, `TreeMap` (O(log n)).
            - Count with `Counter(xs)`, `m[x]++` in C++, `map.merge(x, 1, Integer::sum)` in Java.
            - Python dicts keep insertion order; C++ and Java hash maps have no reliable order.
            - **Trap:** in C++, reading `m[k]` for a missing key inserts it. Use `find` or `contains` just to check.
        """),
        deep=md("""
            ### How a hash map finds things fast
            An array reaches element i instantly because it computes the address. A hash map does the same for any key:

            1. A **hash function** turns the key into a big integer.
            2. The table reduces it to a slot: `index = hash % capacity`.
            3. It jumps to that slot and compares the keys stored there with `==` (Python, C++) or `equals` (Java).

            If the hash spreads keys evenly and the table is never too full, each slot holds about one key, so insert, lookup and delete are **O(1) on average**. Hashing a string still reads every character, so a lookup with a key of length L costs O(L).

            ### Collisions and the worst case
            Different keys can land in the same slot: a **collision**. Tables either keep a small list per slot (chaining) or try the next free slot (probing). If many keys collide, one lookup compares against all of them: **O(n) worst case**, and a loop of n lookups becomes O(n²). This happens with a weak hash function or with input crafted to collide. Java 8+ turns a crowded bucket into a balanced tree, so its worst case is O(log n) for `Comparable` keys. In contests, hackers build tests that collide in C++'s `unordered_map`; a randomised custom hash or a plain `std::map` survives them. The design topic later in this stage shows the internals.

            ### Choosing the key
            Most hashing problems are solved by picking the right key.

            - **Coordinates or pairs:** a tuple `(r, c)` in Python. In C++, `std::map<std::pair<int,int>, int>` works, but `unordered_map` has no hash for `pair`, so encode it as `1LL * r * COLS + c` or write a hash. In Java use a `record Cell(int r, int c)`, `List.of(r, c)` or a packed `long`.
            - **Same letters in any order (anagrams):** the sorted string, or a tuple of 26 letter counts (O(L) instead of O(L log L)).
            - **Immutable only.** Python refuses lists (`TypeError: unhashable type`). Java accepts a `List` key but loses it if you mutate it later. Java arrays use identity, so `new int[]{1, 2}` never finds a different array with the same numbers.
            - Equal keys must hash equally. In Python `1`, `1.0` and `True` are equal, so they are one key.

            ### The three languages
            | | Python | C++ | Java |
            |---|---|---|---|
            | hash map | `dict` | `std::unordered_map` | `HashMap` |
            | hash set | `set` | `std::unordered_set` | `HashSet` |
            | sorted map, O(log n) | none built in | `std::map` | `TreeMap` |
            | read a missing key | `d[k]` raises `KeyError`; `d.get(k, 0)` | `m[k]` inserts a default | `get` returns `null` |
            | membership | `k in d` | `m.count(k)`, `m.contains(k)` (C++20) | `containsKey(k)` |

            In C++, `if (m[k] > 0)` inserts k with value 0 just by reading it, which grows the map and changes its size. Use `find` or `contains` to check.

            ### Counting
            ```python
            from collections import Counter
            c = Counter("banana")
            print(c.most_common(2))     # [('a', 3), ('n', 2)]
            ```

            ```cpp
            std::unordered_map<char, int> c;
            for (char ch : std::string("banana")) c[ch]++;   // a missing int starts at 0
            std::cout << c['a'] << "\\n";                     // 3
            ```

            ```java
            Map<Character, Integer> c = new HashMap<>();
            for (char ch : "banana".toCharArray()) c.merge(ch, 1, Integer::sum);
            System.out.println(c.get('a'));                   // 3
            ```

            In Java, `c.put(ch, c.get(ch) + 1)` throws `NullPointerException` for a new key, because `null` can't be unboxed. Compare two counts with `.equals` or `intValue()`, never `==`: `Integer` values above 127 are separate objects. When keys are only lowercase letters, an `int[26]` array is faster than any map.

            ### Iteration order
            - Python `dict` keeps insertion order (guaranteed since 3.7). A `set` has no promised order, and string hashes change between runs.
            - C++ `unordered_map` and Java `HashMap` have unspecified order that can change after a resize. Need sorted keys? `std::map` or `TreeMap`. Need insertion order in Java? `LinkedHashMap`.

            Never let an answer or a test depend on hash order.

            Use it when: a loop keeps asking "have I seen this?" or "how many times?". Spending O(n) memory on a map removes a whole factor of n.
        """),
        interview=[
            card("Why is a hash map lookup O(1) on average but O(n) in the worst case?",
                 "The hash function sends the key straight to one slot, and with a good hash and a bounded load factor each slot holds a constant number of keys on average. If many keys collide in one slot, a lookup must compare against all of them, which is O(n).",
                 twists=["Java 8 changed HashMap's worst case. To what, and how?",
                         "Your C++ solution with `unordered_map` gets TLE only on one hidden test. What might the test be doing?"]),
            card("Why can't a list be a key in a Python dict?",
                 "Keys must be hashable, and a list is mutable: if it changed after insertion its hash would change and the entry would be lost in the wrong slot. Use a tuple, or a frozenset when order doesn't matter.",
                 twists=["In Java a `List` can be a HashMap key. What breaks if you call `add` on it afterwards?",
                         "Why does `map.get(new int[]{1, 2})` return null in Java even after putting `new int[]{1, 2}`?"], trap=True),
            card("When would you use `std::map` or `TreeMap` instead of a hash map?",
                 "When you need keys in sorted order, the smallest or largest key, or the nearest key above or below a value (`lower_bound`, `floorKey`). They cost O(log n) per operation but have no bad hash worst case.",
                 twists=["Which one would you choose when a contest's tests may be built to break hashing?"]),
            card("How do you count frequencies in Python, C++ and Java, and what goes wrong?",
                 "`Counter(xs)`, `m[x]++` (a missing int starts at 0), and `map.merge(x, 1, Integer::sum)`. In Java `map.get(x) + 1` throws a NullPointerException for a new key, and comparing two counts with `==` compares Integer objects.",
                 twists=["`map.get(\"rohit\") == map.get(\"virat\")` both hold 1000. What prints, and why does it print true for 100?"], trap=True),
            card("What does `{1: 'a', 1.0: 'b', True: 'c'}` evaluate to in Python?",
                 "`{1: 'c'}`. The three keys are equal and hash the same, so they are one key: the first key object stays and the value is overwritten each time.",
                 twists=["Why must equal objects always have equal hashes?"], trap=True),
        ],
        checks=[
            predict("""
                from collections import Counter
                votes = ["dhoni", "kohli", "dhoni", "rohit", "kohli", "dhoni"]
                print(Counter(votes).most_common(2))
                """, ["[('dhoni', 3), ('kohli', 2)]", "[('dhoni', 3), ('rohit', 1)]", "{'dhoni': 3, 'kohli': 2}", "[3, 2]"], 0,
                    "`most_common(k)` returns (key, count) pairs, highest count first."),
            predict("""
                seats = {}
                seats[(4, 12)] = "booked"
                print(seats[(4, 12)])
                seats[[4, 13]] = "booked"
                """, ["booked\nError: TypeError", "booked", "booked\nError: KeyError", "Error: TypeError"], 0,
                    "A tuple is hashable and works as a key. A list is mutable, so using it as a key raises `TypeError: unhashable type`."),
            predict("""
                d = {1: "a", 1.0: "b", True: "c"}
                print(d)
                """, ["{1: 'c'}", "{1: 'a', 1.0: 'b', True: 'c'}", "{True: 'c'}", "{1: 'a'}"], 0,
                    "`1 == 1.0 == True` and they hash the same, so it is one key. The first key stays; the value is overwritten."),
            predict("""
                std::string s = "kirana";
                std::map<char, int> cnt;
                for (char ch : s) cnt[ch]++;
                for (auto [ch, k] : cnt) std::cout << ch << k;
                std::cout << "\\n";
                """, ["a2i1k1n1r1", "k1i1r1a2n1", "k1i1r1a1n1a1", "a2k1i1r1n1"], 0,
                    "`cnt[ch]++` starts a missing count at 0. `std::map` iterates in sorted key order.", lang="cpp"),
            predict("""
                Map<String, Integer> runs = new HashMap<>();
                runs.put("rohit", 1000);
                runs.put("virat", 1000);
                System.out.println(runs.get("rohit").equals(runs.get("virat")));
                System.out.println(runs.get("rohit") == runs.get("virat"));
                """, ["true\nfalse", "true\ntrue", "false\nfalse", "Error: NullPointerException"], 0,
                    "`==` compares Integer objects. Only -128..127 are cached and shared; 1000 is boxed into two different objects.", lang="java"),
            predict("""
                Map<int[], String> a = new HashMap<>();
                a.put(new int[]{1, 2}, "seat");
                System.out.println(a.get(new int[]{1, 2}));
                Map<List<Integer>, String> b = new HashMap<>();
                b.put(List.of(1, 2), "seat");
                System.out.println(b.get(List.of(1, 2)));
                """, ["null\nseat", "seat\nseat", "null\nnull", "Error: CompileError"], 0,
                    "Arrays use identity for `equals` and `hashCode`, so a new array never matches. `List` compares by content.", lang="java"),
            review("An AI wrote this to count UPI transactions per merchant. What's wrong?", """
                Map<String, Integer> perMerchant = new HashMap<>();
                for (String m : merchants) {
                    perMerchant.put(m, perMerchant.get(m) + 1);
                }
                """, ["Line 3: `get` returns null for a new merchant, and unboxing it throws NullPointerException",
                      "Line 1: HashMap can't hold String keys", "Line 2: the loop should use an index", "Nothing is wrong"], 0,
                    "Use `perMerchant.merge(m, 1, Integer::sum)` or `getOrDefault(m, 0) + 1`.", lang="java"),
            review("An AI wrote this C++ check for whether a roll number has a result. What's the problem?", """
                std::unordered_map<int, int> marks;
                // ... filled from the results file ...
                int lookup(int roll) {
                    if (marks[roll] > 0) return marks[roll];
                    return -1;
                }
                """, ["Line 4: `marks[roll]` inserts a 0 entry for every missing roll number, growing the map",
                      "Line 1: unordered_map can't have int keys", "Line 4: `>` can't compare map values", "Nothing is wrong"], 0,
                    "`operator[]` creates missing keys. Use `auto it = marks.find(roll)` or `marks.contains(roll)` (C++20). A real 0 mark is also reported as missing.", lang="cpp"),
            concept("Which container guarantees iteration in insertion order?", ["Python `dict` and Java `LinkedHashMap`", "C++ `unordered_map`", "Java `HashMap`", "Python `set`"], 0,
                    "Python dicts keep insertion order since 3.7; Java needs `LinkedHashMap`. Hash maps in C++ and Java promise no order."),
            scenario("Your contest solution uses `unordered_map<long long, int>` and passes everything except one hacked test, where it gets TLE at n = 2·10⁵. What do you do?",
                     ["Use a randomised custom hash (or `std::map`), since the test was built to make keys collide", "Switch to `int` keys",
                      "Call `reserve` with a smaller size", "Add more `#pragma` optimisations"], 0,
                     "Crafted keys can all land in one bucket, making each operation O(n). A seeded hash, or an O(log n) tree map, defeats that."),
            fill("Fill in the key so anagrams fall into one group (prints `2`).", """
                groups = {}
                for w in ["dosa", "soda", "idli"]:
                    key = ____
                    groups.setdefault(key, []).append(w)
                print(len(groups))
                """, ["''.join(sorted(w))", "w", "len(w)", "w[0]"], 0,
                 "The sorted letters are the same for every anagram. Length puts all three 4-letter words together; `w[0]` separates dosa and soda.", expect="2"),
            order("Put the lines in order to count words and print `{'chai': 2, 'samosa': 1}`.", [
                "counts = {}",
                "for w in ['chai', 'samosa', 'chai']:",
                "    counts[w] = counts.get(w, 0) + 1",
                "print(counts)",
            ], "`get(w, 0)` supplies 0 for a new word; dicts print in insertion order.", expect="{'chai': 2, 'samosa': 1}"),
        ],
        docs="https://docs.python.org/3/library/stdtypes.html#mapping-types-dict",
        hook=hook(
            "A hash map is a railway parcel office with numbered shelves. The clerk works out the shelf number from your receipt and walks straight to it. If the formula sends half the city's parcels to shelf 7, the clerk is back to searching a pile.",
            "Pick the right key, keep it unchangeable, and expect O(1) only on average.",
        ),
    ),
    topic(
        "algo-hash-patterns", "Hashing patterns: two sum, grouping, seen-before", "core", 3, 5, 25,
        covers=[
            "Two sum with a complement map",
            "Grouping anagrams with a canonical key",
            "Longest consecutive sequence with a set",
            "First unique character: count, then scan",
            "Subarrays with a given sum or XOR (prefix map)",
            "Detecting duplicates within k distance",
        ],
        brief=md("""
            - **Two sum:** for each x, look up `target - x` in a map of value → index, *then* store x. One pass, O(n).
            - **Group anagrams:** map a canonical key (sorted word, or 26 letter counts) to a list of words.
            - **Longest consecutive run:** put the numbers in a set and only start counting at x when `x - 1` is missing. O(n) total.
            - **First unique:** count everything in one pass, then scan again for the first count of 1.
            - **Subarray sum = k:** keep counts of prefix sums seen; at each step add `count[prefix - k]`. Start with `{0: 1}`. Works with negative numbers, unlike a sliding window. For XOR, look up `prefix ^ k`.
            - **Duplicate within k:** remember each value's last index and compare `i - last[x] <= k`.
            - **Trap:** in two sum, storing x before checking lets an element pair with itself.
        """),
        deep=md("""
            Every pattern here replaces an inner search loop with one hash lookup. The skill is spotting what to store.

            ### 1. Complement lookup (two sum)
            A shopper has a ₹500 voucher and wants two items that use it exactly. For each price p, the question is "have I already seen 500 − p?"

            ```python
            def pick_two(prices, budget):
                seen = {}                         # price -> index
                for i, p in enumerate(prices):
                    if budget - p in seen:        # check first...
                        return seen[budget - p], i
                    seen[p] = i                   # ...then store
                return None
            ```

            Checking before storing means `[250, 250]` works and a single 250 never pairs with itself. Variants: to **count** pairs, add `count[budget - p]` instead of returning; for pairs with **difference** d, look up `p - d` and `p + d`; if the array is **sorted**, two pointers give O(1) extra space.

            ### 2. Canonical key (group anagrams)
            Words are anagrams when their sorted letters match, so the sorted word is the key.

            ```python
            from collections import defaultdict
            def group(words):
                g = defaultdict(list)
                for w in words:
                    g["".join(sorted(w))].append(w)
                return list(g.values())
            ```

            That is O(n · L log L). A tuple of 26 counts as the key makes it O(n · L). The same idea groups other "same up to rearrangement" things: phone numbers with spaces removed, island shapes stored as offsets from their first cell, strings that are shifts of each other (key = the gaps between letters).

            ### 3. Only start at the start (longest consecutive)
            Given unsorted roll numbers, find the longest run like 41, 42, 43.

            ```python
            def longest_run(nums):
                s = set(nums)
                best = 0
                for x in s:
                    if x - 1 not in s:            # x starts a run
                        y = x
                        while y + 1 in s:
                            y += 1
                        best = max(best, y - x + 1)
                return best
            ```

            The `while` looks nested, but it only runs from run starts, so each number is stepped over once in total: O(n). Without the `x - 1` check, a run of n numbers costs O(n²). Sorting also works in O(n log n).

            ### 4. Count, then scan (first unique)
            Find the first character in a booking code that appears exactly once: build a `Counter` in one pass, then walk the string again and return the first index with count 1. Two passes, O(n). For a live stream, keep the counts plus a queue of candidates and pop from the front while its count is above 1.

            ### 5. Prefix sum + hash map (subarray sum = k)
            The sum of `a[i..j]` is `P[j+1] - P[i]`, where P is the running prefix sum. A subarray ending here sums to k exactly when an earlier prefix equals `pre - k`, so count how often each prefix value has appeared.

            ```python
            def count_k(a, k):
                seen = {0: 1}                     # the empty prefix
                pre = ans = 0
                for x in a:
                    pre += x
                    ans += seen.get(pre - k, 0)
                    seen[pre] = seen.get(pre, 0) + 1
                return ans
            ```

            ```cpp
            long long countK(const std::vector<int>& a, long long k) {
                std::unordered_map<long long, long long> seen{{0, 1}};
                long long pre = 0, ans = 0;
                for (int x : a) {
                    pre += x;
                    auto it = seen.find(pre - k);
                    if (it != seen.end()) ans += it->second;
                    seen[pre]++;
                }
                return ans;
            }
            ```

            ```java
            static long countK(int[] a, long k) {
                Map<Long, Long> seen = new HashMap<>();
                seen.put(0L, 1L);
                long pre = 0, ans = 0;
                for (int x : a) {
                    pre += x;
                    ans += seen.getOrDefault(pre - k, 0L);
                    seen.merge(pre, 1L, Long::sum);
                }
                return ans;
            }
            ```

            `{0: 1}` stands for the empty prefix, so subarrays starting at index 0 are counted. A sliding window fails here when values can be negative, because extending the window can make the sum smaller. Related problems:

            - **Longest** subarray with sum k: store the **first** index of each prefix and never overwrite it.
            - Sum **divisible by** m: key on `pre % m`. In C++ and Java `%` can be negative, so use `((pre % m) + m) % m`.
            - Equal 0s and 1s: turn 0 into −1 and look for sum 0.
            - **XOR equals k:** XOR is its own inverse, so look up `pre ^ k`.

            ### 6. Last-seen index (duplicates within k)
            Did the same transaction ID repeat within k positions? Keep `last[x] = i` and check `i - last[x] <= k` before updating. Alternatively keep a set of the last k IDs and remove the one that falls out. If the question becomes "values within t of each other", put values in buckets of width t + 1 or use an ordered set.

            Use it when: a brute force has an inner loop that searches for a partner, a duplicate, or an earlier prefix. Ask what that inner loop is looking for, and store exactly that.
        """),
        interview=[
            card("Solve two sum in one pass. Why check the map before inserting the current number?",
                 "Walk the array with a map of value → index; for each x, if `target - x` is in the map return both indices, otherwise store x. Checking first stops an element from pairing with itself and still handles two equal values. O(n) time, O(n) space.",
                 twists=["Return the number of pairs instead, with duplicates allowed. What changes?",
                         "The input is sorted and memory is tight. What do you use instead?"]),
            card("Count subarrays whose sum is exactly k when values can be negative.",
                 "Use prefix sums with a hash map counting how often each prefix has appeared, starting with {0: 1}. At each element add `count[pre - k]`, then record pre. O(n). A sliding window doesn't work because with negatives the sum isn't monotonic as the window grows.",
                 twists=["Why does the map start with {0: 1}? What answer do you get without it for `[3]`, k = 3?",
                         "Now find the longest such subarray. What do you store instead of a count?"], trap=True),
            card("How is longest consecutive sequence O(n) when there is a while loop inside a for loop?",
                 "Only numbers whose predecessor is missing start the inner loop, so each number is stepped over once across all runs. Total work is O(n) with a hash set.",
                 twists=["What happens to the running time if you drop the `x - 1 not in s` check?"]),
            card("How do you group anagrams, and what does it cost?",
                 "Map each word to a canonical key, the sorted word (O(L log L)) or a tuple of 26 counts (O(L)), and append the word to that key's list. Total O(n · L log L) or O(n · L).",
                 twists=["Why is the sum of character codes a bad key?"]),
            card("Detect whether any value repeats within k positions.",
                 "Keep each value's last index in a map and check `i - last[x] <= k` before updating it, or keep a sliding set of the last k values. O(n) time, O(min(n, k)) space for the set version.",
                 twists=["Now values only need to be within t of each other, not equal. What structure helps?"]),
        ],
        checks=[
            predict("""
                def pick_two(prices, budget):
                    seen = {}
                    for i, p in enumerate(prices):
                        if budget - p in seen:
                            return seen[budget - p], i
                        seen[p] = i
                    return None

                print(pick_two([120, 250, 380, 250], 500))
                print(pick_two([300, 150], 500))
                """, ["(0, 2)\nNone", "(1, 3)\nNone", "(0, 2)\n(0, 1)", "(2, 0)\nNone"], 0,
                    "380 finds 120 at index 0 before the second 250 is reached. 300 + 150 is not 500."),
            predict("""
                from collections import defaultdict
                g = defaultdict(list)
                for w in ["listen", "silent", "tinsel", "dahi", "hadi", "chai"]:
                    g["".join(sorted(w))].append(w)
                print(list(g.values()))
                """, ["[['listen', 'silent', 'tinsel'], ['dahi', 'hadi'], ['chai']]",
                      "[['listen', 'silent', 'tinsel'], ['dahi', 'hadi', 'chai']]",
                      "[['listen'], ['silent'], ['tinsel'], ['dahi'], ['hadi'], ['chai']]",
                      "[['chai'], ['dahi', 'hadi'], ['listen', 'silent', 'tinsel']]"], 0,
                    "Same sorted letters, same key. Groups come out in the order their first word appeared."),
            predict("""
                def longest_run(nums):
                    s = set(nums)
                    best = 0
                    for x in s:
                        if x - 1 not in s:
                            y = x
                            while y + 1 in s:
                                y += 1
                            best = max(best, y - x + 1)
                    return best

                print(longest_run([43, 7, 41, 100, 42, 8, 42, 44]))
                """, ["4", "5", "2", "8"], 0, "41, 42, 43, 44 is the longest run; the duplicate 42 collapses in the set."),
            predict("""
                def count_k(a, k):
                    seen = {0: 1}
                    pre = ans = 0
                    for x in a:
                        pre += x
                        ans += seen.get(pre - k, 0)
                        seen[pre] = seen.get(pre, 0) + 1
                    return ans

                print(count_k([2, -1, 3, 1, -2, 3], 3))
                """, ["4", "2", "3", "5"], 0,
                    "The subarrays are [3], [-1, 3, 1], [2, -1, 3, 1, -2] and the final [3]. Negative values are fine."),
            predict("""
                int[] a = {5, 3, 6, 1, 7};
                int k = 6;
                Map<Integer, Integer> seen = new HashMap<>();
                seen.put(0, 1);
                int x = 0, ans = 0;
                for (int v : a) {
                    x ^= v;
                    ans += seen.getOrDefault(x ^ k, 0);
                    seen.merge(x, 1, Integer::sum);
                }
                System.out.println(ans);
                """, ["4", "2", "1", "0"], 0,
                    "Same idea as prefix sums: a subarray's XOR is `P[j] ^ P[i]`, so look up `x ^ k`.", lang="java"),
            predict("""
                std::vector<int> ids{5, 1, 7, 5, 9, 1};
                auto nearDup = [&](int k) {
                    std::unordered_map<int, int> last;
                    for (int i = 0; i < (int)ids.size(); i++) {
                        auto it = last.find(ids[i]);
                        if (it != last.end() && i - it->second <= k) return true;
                        last[ids[i]] = i;
                    }
                    return false;
                };
                std::cout << nearDup(2) << " " << nearDup(3) << "\\n";
                """, ["0 1", "1 1", "0 0", "1 0"], 0,
                    "The 5s are 3 apart and the 1s are 4 apart, so only k = 3 finds a repeat.", lang="cpp"),
            review("An AI wrote this to count stretches of days with net gain exactly k. What's wrong?", """
                def count_target_days(gains, k):
                    seen = {}
                    pre = ans = 0
                    for g in gains:
                        pre += g
                        ans += seen.get(pre - k, 0)
                        seen[pre] = seen.get(pre, 0) + 1
                    return ans
                """, ["Line 2: it must start as {0: 1}, or stretches starting on day 0 are missed",
                      "Line 6: it should look up `pre + k`", "Line 7: it must store `pre` before adding to `ans`", "Nothing is wrong"], 0,
                    "The empty prefix (sum 0) has to be counted once. Storing before looking up would wrongly count empty stretches when k = 0."),
            review("An AI wrote this longest-streak function for 10⁵ attendance days. Why does it time out?", """
                def longest_streak(days):
                    s = set(days)
                    best = 0
                    for x in s:
                        y = x
                        while y + 1 in s:
                            y += 1
                        best = max(best, y - x + 1)
                    return best
                """, ["Lines 4-7: it walks forward from every day, not only from run starts, so one long run costs O(n²)",
                      "Line 2: a set loses the order, so the answer is wrong", "Line 8: off by one, it should be `y - x`",
                      "Nothing is wrong; it's O(n)"], 0,
                    "Add `if x - 1 not in s:` so only the first day of each run starts the inner loop."),
            fill("Fill in the condition so it prints the index of the first character that appears once (5).", """
                from collections import Counter
                s = "nainital"
                c = Counter(s)
                for i, ch in enumerate(s):
                    if ____:
                        print(i)
                        break
                """, ["c[ch] == 1", "c[ch] > 1", "ch not in s[:i]", "c[ch] == 0"], 0,
                 "n, a and i each appear twice; t at index 5 is the first with count 1.", expect="5"),
            scenario("A kirana shop logs daily profit or loss (negative on bad days) for 10⁵ days. The owner asks how many stretches of consecutive days made exactly ₹1000 net. A teammate proposes a sliding window. What do you say?",
                     ["Use prefix sums with a hash map of counts; a window can't decide when to shrink if values can be negative",
                      "The sliding window is fine because the total is positive", "Sort the days first, then use two pointers",
                      "Check every pair of days; 10⁵ is small"], 0,
                     "With negatives, growing the window can lower the sum. Prefix sums with a map count all stretches in O(n)."),
            concept("To find the LONGEST subarray with sum k, what should the map store for each prefix sum?",
                    ["The first index where that prefix appeared, never overwritten", "The last index where it appeared",
                     "How many times it appeared", "The prefix sum itself"], 0,
                    "Length is `i - first[pre - k]`; the earliest start gives the longest subarray."),
            order("Put the lines in order: `near_dup` reports whether a value repeats within k positions, printing `False True`.", [
                "def near_dup(ids, k):",
                "    last = {}",
                "    for i, x in enumerate(ids):",
                "        if x in last and i - last[x] <= k:",
                "            return True",
                "        last[x] = i",
                "    return False",
                "print(near_dup([7, 3, 9, 7], 2), near_dup([7, 3, 7], 2))",
            ], "Check the last index before updating it; return False only after the whole loop.", expect="False True"),
        ],
        hook=hook(
            "At a wedding, you don't walk round asking every guest whether they are your cousin's plus-one. You keep a guest book: when someone arrives you check who they're looking for, then write their own name in.",
            "Ask what the inner loop is searching for, and keep exactly that in a map.",
        ),
    ),
    topic(
        "algo-hash-design", "Designing a hash map", "interview", 2, 5, 30,
        covers=[
            "Hash functions and buckets",
            "Separate chaining vs open addressing",
            "Load factor and resizing",
            "Deletion with tombstones",
            "Implementing a hash map from scratch",
            "Why bad hashes make O(1) into O(n)",
            "The equals/hashCode (__eq__/__hash__) contract",
        ],
        brief=md("""
            - A hash table is an array of **buckets**: `index = hash(key) % capacity`, or `hash & (capacity - 1)` when capacity is a power of two.
            - **Separate chaining:** each bucket holds a list of entries (Java `HashMap`, C++ `unordered_map`). **Open addressing:** one entry per slot, and a collision probes the next slots (Python `dict` and `set`, Swiss tables).
            - **Load factor** = entries / buckets. Past a limit (Java 0.75, C++ 1.0, Python dict about 2/3) the table roughly doubles and **rehashes** every key: O(n) once, amortised O(1).
            - Deleting from open addressing leaves a **tombstone** so probe chains stay unbroken.
            - From scratch: a bucket array, `put`/`get`/`remove`, and a resize when it gets too full.
            - A bad or attacked hash puts everything in one bucket, so each operation becomes O(n).
            - Equal keys must have equal hashes.
            - **Trap:** overriding `equals` without `hashCode` (or `__eq__` without `__hash__`) silently breaks lookups.
        """),
        deep=md("""
            ### Buckets and the hash function
            A good hash function is deterministic, fast, and sends similar keys far apart. The bucket is `h % m`, or `h & (m - 1)` for a power-of-two capacity; that keeps only low bits, so Java's `HashMap` first mixes in the high ones (`h ^ (h >>> 16)`). The one rule a hash must obey: **if a equals b, hash(a) equals hash(b)**. The reverse need not hold; that is what collisions are. In Java, override `equals` and `hashCode` together (records do both for you). In Python, defining `__eq__` sets `__hash__` to `None`, so the class becomes unhashable until you add `__hash__`. Hash only fields that never change while the object is a key.

            ### Separate chaining vs open addressing
            | | Separate chaining | Open addressing |
            |---|---|---|
            | layout | bucket → list of nodes | one flat array of slots |
            | collision | append to the bucket's list | probe: next slot, quadratic step, or a second hash |
            | delete | unlink the node | leave a tombstone |
            | load factor | can approach or pass 1 | must stay well below 1 |
            | memory and cache | a node per entry, pointer chasing | compact, cache friendly |
            | used by | Java `HashMap`, C++ `unordered_map` | Python `dict`/`set`, Abseil `flat_hash_map`, Rust `HashMap` |

            Java turns a bucket of 8+ entries into a red-black tree (once the table has 64+ buckets). Linear probing forms clusters; Python's dict probes in a sequence that mixes in higher hash bits.

            ### Load factor and resizing
            The load factor α = n / m is the average bucket length, and a lookup costs O(1 + α). Past a limit the table allocates about twice the buckets and reinserts every entry, since each index depends on m. One resize is O(n), but doubling makes it amortised O(1), as with a dynamic array. It is also why hash map order changes after a resize. If you know n, pre-size: `m.reserve(n)` in C++, `HashMap.newHashMap(n)` in Java 19+.

            ### Deletion with tombstones
            Keys A, B and C all hash to slot 3 under linear probing, so they sit in slots 3, 4 and 5. Empty slot 4 to delete B, and a lookup for C stops there and wrongly answers "not found". So deletion writes a **tombstone**: lookups skip it, inserts may reuse it. Tombstones still lengthen probes, so count them in the load and drop them on resize.

            ### From scratch (separate chaining)
            ```python
            class HashMap:
                def __init__(self, capacity=8):
                    self.buckets = [[] for _ in range(capacity)]
                    self.size = 0

                def _bucket(self, key):
                    return self.buckets[hash(key) % len(self.buckets)]

                def put(self, key, value):
                    b = self._bucket(key)
                    for i, (k, _) in enumerate(b):
                        if k == key:
                            b[i] = (key, value)          # existing key: update
                            return
                    b.append((key, value))
                    self.size += 1
                    if self.size > 0.75 * len(self.buckets):
                        self._resize()

                def get(self, key, default=None):
                    for k, v in self._bucket(key):
                        if k == key:
                            return v
                    return default

                def remove(self, key):
                    b = self._bucket(key)
                    for i, (k, _) in enumerate(b):
                        if k == key:
                            b.pop(i)
                            self.size -= 1
                            return True
                    return False

                def _resize(self):
                    old = self.buckets
                    self.buckets = [[] for _ in range(2 * len(old))]
                    for b in old:
                        for k, v in b:
                            self._bucket(k).append((k, v))   # new index: capacity changed
            ```

            ```cpp
            template <class K, class V>
            class HashMap {
                using Bucket = std::list<std::pair<K, V>>;
                std::vector<Bucket> buckets_ = std::vector<Bucket>(8);
                std::size_t size_ = 0;

                Bucket& bucket(const K& k) { return buckets_[std::hash<K>{}(k) % buckets_.size()]; }

                void rehash() {
                    std::vector<Bucket> old(buckets_.size() * 2);
                    std::swap(old, buckets_);                    // buckets_ is now the bigger, empty table
                    for (auto& b : old)
                        for (auto& p : b) bucket(p.first).push_back(p);
                }

            public:
                void put(const K& k, const V& v) {
                    for (auto& [key, val] : bucket(k))
                        if (key == k) { val = v; return; }
                    bucket(k).push_back({k, v});
                    if (++size_ > buckets_.size() * 3 / 4) rehash();
                }
                V* get(const K& k) {
                    for (auto& [key, val] : bucket(k))
                        if (key == k) return &val;
                    return nullptr;
                }
                // remove(k): find k in bucket(k), erase it, --size_
            };
            ```

            ```java
            class MyHashMap<K, V> {
                private static class Node<K, V> {
                    final K key;
                    V val;
                    Node<K, V> next;
                    Node(K key, V val, Node<K, V> next) { this.key = key; this.val = val; this.next = next; }
                }

                private Node<K, V>[] table = newTable(8);
                private int size;

                @SuppressWarnings("unchecked")
                private static <K, V> Node<K, V>[] newTable(int n) { return (Node<K, V>[]) new Node[n]; }

                private static int index(Object key, int n) { return (key.hashCode() & 0x7fffffff) % n; }

                public void put(K key, V val) {
                    int i = index(key, table.length);
                    for (Node<K, V> e = table[i]; e != null; e = e.next)
                        if (e.key.equals(key)) { e.val = val; return; }
                    table[i] = new Node<>(key, val, table[i]);
                    if (++size > table.length * 3 / 4) resize();
                }

                public V get(K key) {
                    for (Node<K, V> e = table[index(key, table.length)]; e != null; e = e.next)
                        if (e.key.equals(key)) return e.val;
                    return null;
                }

                public boolean remove(K key) {
                    int i = index(key, table.length);
                    for (Node<K, V> e = table[i], prev = null; e != null; prev = e, e = e.next)
                        if (e.key.equals(key)) {
                            if (prev == null) table[i] = e.next; else prev.next = e.next;
                            size--;
                            return true;
                        }
                    return false;
                }

                private void resize() {
                    Node<K, V>[] old = table;
                    table = newTable(old.length * 2);
                    for (Node<K, V> head : old)
                        for (Node<K, V> e = head; e != null; e = e.next) {
                            int i = index(e.key, table.length);
                            table[i] = new Node<>(e.key, e.val, table[i]);
                        }
                }
            }
            ```

            Java's `hashCode` can be negative and `%` keeps the sign, hence `& 0x7fffffff`; `Math.abs(Integer.MIN_VALUE)` is still negative. Next steps to mention: null keys, iterators, thread safety (`ConcurrentHashMap`).

            ### Why bad hashes make O(1) into O(n)
            - `hashCode() { return 42; }` is *correct*, since equal keys hash equally, but every key shares one bucket, so each operation scans all n entries.
            - Summing character codes makes every anagram collide and bunches short strings into a small range. Java's `String.hashCode` multiplies by 31 per character so order matters.
            - **Hash flooding:** in 2011, researchers showed that one web request with thousands of crafted colliding form keys could keep a server busy for minutes, in many languages. Fixes: Python randomises string hashes per process (default since 3.3) and uses SipHash (3.4); Java 8 added tree bins; frameworks cap parameter counts. Contest coders seed a custom hash for the same reason.

            Use it when: an interviewer asks you to build a map without the library, or a "fast" map is mysteriously slow.
        """),
        interview=[
            card("Design a hash map from scratch. What are the parts?",
                 "An array of buckets, a hash function reduced to an index, a collision strategy (chaining or open addressing), and a resize that roughly doubles the array and rehashes once the load factor passes a limit. `put` updates an existing key or appends; `get` and `remove` search only the key's bucket.",
                 twists=["How would your design change to allow null keys?",
                         "Two threads call `put` at the same time on your map. What can go wrong?"]),
            card("Compare separate chaining and open addressing. Which do Java and Python use?",
                 "Chaining keeps a list per bucket, tolerates high load and deletes easily, at the cost of a node per entry. Open addressing stores entries in the array and probes for a free slot: compact and cache friendly, but it needs a lower load factor and tombstones for deletion. Java's HashMap chains; Python's dict uses open addressing.",
                 twists=["Why must an open-addressing table resize earlier than a chaining one?"]),
            card("What is the load factor, and what happens when it is exceeded?",
                 "Entries divided by buckets, the average bucket length. Past the threshold (0.75 in Java) the table allocates about twice the buckets and reinserts every entry with its new index. A resize is O(n), but doubling makes inserts amortised O(1).",
                 twists=["Why double the capacity instead of adding 10 buckets?",
                         "Why can iteration order change after a resize?"]),
            card("Why can't open addressing just empty a slot on delete?",
                 "Lookups stop at the first empty slot, so emptying a slot in the middle of a probe chain hides every key placed after it. Deletion marks the slot as a tombstone that lookups skip and inserts may reuse.",
                 twists=["What happens if tombstones are never cleaned up?"], trap=True),
            card("You override `equals` but not `hashCode` in Java. What happens?",
                 "Two equal objects usually get different identity hashes, land in different buckets, and the map never compares them, so `contains` returns false and duplicates pile up in a HashSet. Equal objects must have equal hash codes.",
                 twists=["The Python version: a class defines `__eq__` only. What does `{obj}` do?",
                         "`hashCode` returns 42 for every object. Correct or broken?"], trap=True),
            card("How can an attacker or a bad hash make a hash map slow?",
                 "If many keys share one bucket, every operation scans them: O(n) each, O(n²) for n inserts. Attackers craft colliding keys (hash flooding); the defences are keyed or randomised hashes like SipHash, tree bins in Java 8+, and limits on input size.",
                 twists=["Why does Python print a different `hash('upi')` each time you restart it?"]),
        ],
        checks=[
            predict("""
                class Seat:
                    def __init__(self, coach, no):
                        self.coach, self.no = coach, no
                    def __eq__(self, other):
                        return (self.coach, self.no) == (other.coach, other.no)

                print(Seat("S1", 12) == Seat("S1", 12))
                booked = {Seat("S1", 12)}
                """, ["True\nError: TypeError", "True", "False", "True\nError: KeyError"], 0,
                    "Defining `__eq__` without `__hash__` sets `__hash__` to None, so instances can't go in a set or be dict keys."),
            predict("""
                class Box:
                    def __init__(self, v):
                        self.v = v
                    def __hash__(self):
                        return hash(self.v)
                    def __eq__(self, other):
                        return self.v == other.v

                b = Box(1)
                s = {b}
                b.v = 2
                print(Box(2) in s, Box(1) in s, b in s)
                """, ["False False False", "True False True", "False True False", "True True True"], 0,
                    "b was filed under hash(1). Searching by hash(2) looks in another slot; searching by hash(1) finds b but `==` now fails. Never mutate a key."),
            predict("""
                import java.util.*;

                public class Main {
                    public static void main(String[] args) {
                        Set<Pnr> s = new HashSet<>();
                        s.add(new Pnr("4521"));
                        s.add(new Pnr("4521"));
                        s.add(new Pnr("8890"));
                        System.out.println(s.size() + " " + s.contains(new Pnr("8890")));
                    }
                }

                class Pnr {
                    final String code;
                    Pnr(String code) { this.code = code; }
                    @Override public boolean equals(Object o) { return o instanceof Pnr p && p.code.equals(code); }
                    @Override public int hashCode() { return 42; }
                }
                """, ["2 true", "3 true", "2 false", "1 true"], 0,
                    "A constant hash is legal: equal objects still hash equally, so results are right. It is just slow, since every key shares one bucket.", lang="java"),
            predict("""
                std::unordered_map<int, int> m;
                std::cout << m.max_load_factor() << "\\n";
                m.reserve(1000);
                std::cout << (m.bucket_count() >= 1000) << "\\n";
                for (int i = 0; i < 1000; i++) m[i] = i;
                std::cout << (m.load_factor() <= m.max_load_factor()) << "\\n";
                """, ["1\n1\n1", "0.75\n1\n1", "1\n0\n1", "0.75\n0\n0"], 0,
                    "C++'s default max load factor is 1.0. `reserve(n)` makes room for n elements without rehashing.", lang="cpp"),
            predict("""
                #include <bits/stdc++.h>

                template <class K, class V>
                class HashMap {
                    using Bucket = std::list<std::pair<K, V>>;
                    std::vector<Bucket> buckets_ = std::vector<Bucket>(8);
                    std::size_t size_ = 0;

                    Bucket& bucket(const K& k) { return buckets_[std::hash<K>{}(k) % buckets_.size()]; }

                    void rehash() {
                        std::vector<Bucket> old(buckets_.size() * 2);
                        std::swap(old, buckets_);                    // buckets_ is now the bigger, empty table
                        for (auto& b : old)
                            for (auto& p : b) bucket(p.first).push_back(p);
                    }

                public:
                    void put(const K& k, const V& v) {
                        for (auto& [key, val] : bucket(k))
                            if (key == k) { val = v; return; }
                        bucket(k).push_back({k, v});
                        if (++size_ > buckets_.size() * 3 / 4) rehash();
                    }
                    V* get(const K& k) {
                        for (auto& [key, val] : bucket(k))
                            if (key == k) return &val;
                        return nullptr;
                    }
                    bool remove(const K& k) {
                        Bucket& b = bucket(k);
                        for (auto it = b.begin(); it != b.end(); ++it)
                            if (it->first == k) { b.erase(it); --size_; return true; }
                        return false;
                    }
                    std::size_t size() const { return size_; }
                    std::size_t buckets() const { return buckets_.size(); }
                };

                int main() {
                    HashMap<std::string, int> fare;
                    for (int i = 0; i < 10; i++) fare.put("stn" + std::to_string(i), i * 10);
                    fare.put("stn3", 99);
                    fare.remove("stn0");
                    std::cout << *fare.get("stn3") << " " << (fare.get("stn0") == nullptr) << " "
                              << fare.size() << " " << fare.buckets() << "\\n";
                }
                """, ["99 1 9 16", "99 0 9 16", "30 1 9 8", "99 1 10 16"], 0,
                    "The 7th insert passes 8 · 3/4 = 6 entries and doubles the table to 16. `put` on an existing key updates it, and `remove` drops stn0.", lang="cpp"),
            review("An AI wrote this open-addressing set. After some deletions, `contains` returns False for keys that were added. Which line causes it?", """
                class ProbeSet:
                    def __init__(self, cap=8):
                        self.slots = [None] * cap
                    def _find(self, key):
                        i = hash(key) % len(self.slots)
                        while self.slots[i] is not None and self.slots[i] != key:
                            i = (i + 1) % len(self.slots)
                        return i
                    def add(self, key):
                        self.slots[self._find(key)] = key
                    def contains(self, key):
                        return self.slots[self._find(key)] == key
                    def discard(self, key):
                        i = self._find(key)
                        if self.slots[i] == key:
                            self.slots[i] = None
                """, ["Line 16: emptying the slot breaks the probe chain; it should write a tombstone",
                      "Line 5: `%` can return a negative index", "Line 7: probing should step by 2",
                      "Line 12: it should compare with `is`"], 0,
                    "A lookup stops at the first None. Keys that probed past the deleted slot become unreachable. Mark it DELETED instead and let `_find` skip it."),
            review("An AI wrote this string hash for a custom Java map of station codes. What's the main problem?", """
                int hash(String s) {
                    int h = 0;
                    for (char c : s.toCharArray()) h += c;
                    return h;
                }
                """, ["Line 3: adding codes ignores order, so anagrams collide and short strings bunch into a small range",
                      "Line 3: int overflow throws an exception", "Line 2: h must start at 1", "Nothing is wrong"], 0,
                    "`NDLS` and `SLDN` get the same hash. Java's own String.hashCode computes `h = 31 * h + c`, so position matters. Overflow just wraps in Java.", lang="java"),
            concept("A Java `HashMap` is created with the defaults (capacity 16, load factor 0.75). When does it first resize?",
                    ["When the 13th entry is added, growing to 32 buckets", "When all 16 buckets are used", "When the 16th entry is added, growing to 17",
                     "Never; it chains forever"], 0,
                    "The threshold is 16 × 0.75 = 12 entries; going past it doubles the table and rehashes."),
            concept("Which statement about Python's `dict` is true?",
                    ["It uses open addressing in one array and resizes before it is about two thirds full", "It uses a linked list per bucket like Java",
                     "It is a balanced tree, so keys come out sorted", "It never resizes"], 0,
                    "CPython's dict probes within one table (plus a compact entries array that keeps insertion order) and grows early to keep probes short."),
            scenario("Your Java API server pins a CPU at 100% whenever one client sends a form with 50,000 oddly named fields. Each request is small. What is most likely happening?",
                     ["Hash flooding: the field names were crafted to collide, so building the parameter map is O(n²); cap the field count and use a keyed hash",
                      "The JSON library is single-threaded", "Garbage collection is too frequent", "The network card is overloaded"], 0,
                     "Colliding keys turn every insert into a scan of one bucket. Limits on parameters and randomised or keyed hashing are the standard defences."),
            fill("Fill in the index so it is always valid, even for negative hash codes (prints `true`).", """
                int n = 7;
                int[] hashes = {15, -15, Integer.MIN_VALUE};
                boolean ok = true;
                for (int h : hashes) {
                    int i = ____ % n;
                    if (i < 0 || i >= n) ok = false;
                }
                System.out.println(ok);
                """, ["(h & 0x7fffffff)", "h", "Math.abs(h)", "-h"], 0,
                 "Masking clears the sign bit. `%` keeps a negative sign, and `Math.abs(Integer.MIN_VALUE)` overflows back to a negative number.", expect="true", lang="java"),
            order("Put the resize steps in order (prints `4 3`).", [
                "old = [[('a', 1)], [('b', 2), ('c', 3)]]",
                "new = [[] for _ in range(2 * len(old))]",
                "for bucket in old:",
                "    for k, v in bucket:",
                "        new[hash(k) % len(new)].append((k, v))",
                "print(len(new), sum(len(b) for b in new))",
            ], "Allocate the bigger table, then reinsert every entry with an index computed from the new size.", expect="4 3"),
        ],
        hook=hook(
            "A hostel mess sorts letters into pigeonholes by room number. When too many students share each hole, the warden builds a wall twice as big and re-sorts every letter, since the holes now mean different rooms. Pulling a letter out of a queue of 'see next hole' notes breaks the chain unless you leave a 'moved' card behind.",
            "Hash to a bucket, keep the load low, rehash when growing, and tombstone deletions in open addressing.",
        ),
    ),
]

MEDIA = {
    "algo-hash-basics": [
        diagram(
            "From key to bucket",
            "The hash picks one bucket, so a lookup compares against only the few keys stored there. Many keys in one bucket is what makes it slow.",
            [
                box("k", "key", 0, 0, "PNR 4521", "name"),
                box("h", "hash function", 1, 0, "hash(key)", "plain"),
                box("i", "index", 2, 0, "hash % 8 = 5", "plain"),
                box("b", "bucket 5", 3, 0, "compare keys with ==", "accent"),
                box("r", "value", 4, 0, "found in O(1) average", "object"),
                box("c", "collision", 3, 1, "two keys, one bucket", "muted"),
            ],
            [arrow("k", "h"), arrow("h", "i"), arrow("i", "b"), arrow("b", "r"), arrow("b", "c", "sometimes", dashed=True)],
        ),
    ],
    "algo-hash-patterns": [
        diagram(
            "Prefix sum + map: one step",
            "Each element asks how many earlier prefixes equal pre minus k, then records its own prefix. One pass, O(n).",
            [
                box("init", "seen = {0: 1}", 0, 1, "the empty prefix", "object"),
                box("x", "read x", 0, 0, "next element", "name"),
                box("p", "pre += x", 1, 0, "running sum", "plain"),
                box("q", "look up pre - k", 2, 0, "ans += seen[pre - k]", "accent"),
                box("s", "record pre", 3, 0, "seen[pre] += 1", "plain"),
            ],
            [arrow("init", "x"), arrow("x", "p"), arrow("p", "q"), arrow("q", "s"), arrow("s", "x", "next x", dashed=True)],
        ),
    ],
    "algo-hash-design": [
        diagram(
            "Chaining vs open addressing",
            "A, B and C all hash to slot 3. Chaining hangs them off one bucket; open addressing puts them in the next free slots.",
            [
                box("cl", "chaining", 0, 0, "Java, C++", "name"),
                box("ca", "slot 3: A", 1, 0, None, "object"),
                box("cb", "B", 2, 0, "same bucket", "object"),
                box("cc", "C", 3, 0, "same bucket", "object"),
                box("ol", "open addressing", 0, 1, "Python dict, set", "name"),
                box("oa", "slot 3: A", 1, 1, None, "object"),
                box("ob", "slot 4: B", 2, 1, "probed once", "object"),
                box("oc", "slot 5: C", 3, 1, "probed twice", "object"),
            ],
            [arrow("cl", "ca"), arrow("ca", "cb"), arrow("cb", "cc"), arrow("ol", "oa"),
             arrow("oa", "ob", "probe", dashed=True), arrow("ob", "oc", "probe", dashed=True)],
        ),
        diagram(
            "Why deletion leaves a tombstone",
            "After deleting B, a lookup for C starts at slot 3. An empty slot 4 stops it too early; a tombstone tells it to keep going.",
            [
                box("w", "emptied", 0, 0, "wrong", "muted"),
                box("w3", "slot 3: A", 1, 0, None, "object"),
                box("w4", "slot 4: empty", 2, 0, "lookup stops here", "muted"),
                box("w5", "slot 5: C", 3, 0, "never reached", "muted"),
                box("t", "tombstone", 0, 1, "right", "name"),
                box("t3", "slot 3: A", 1, 1, None, "object"),
                box("t4", "slot 4: deleted", 2, 1, "skip and continue", "plain"),
                box("t5", "slot 5: C", 3, 1, "found", "accent"),
            ],
            [arrow("w", "w3"), arrow("w3", "w4"), arrow("t", "t3"), arrow("t3", "t4"), arrow("t4", "t5")],
        ),
    ],
}
