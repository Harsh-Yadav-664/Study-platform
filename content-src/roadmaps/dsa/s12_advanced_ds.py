from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 12,
    "id": "algo-ads",
    "title": "Advanced data structures",
    "goal": "Use tries, range-query structures and design data structures in interviews.",
}

TOPICS = [
    topic(
        "algo-ads-trie", "Tries", "interview", 3, 5, 26,
        covers=[
            "Prefix tree structure: one edge per character, an end-of-word flag",
            "Insert, search and starts-with, each O(L) for a word of length L",
            "Word search II: one DFS over the grid guided by a trie of all words",
            "Autocomplete: walk to the prefix node, then collect or keep top-k per node",
            "Binary trie for maximum XOR, greedy from the highest bit",
            "Memory trade-offs: array vs hash-map children, radix trees, hash sets",
        ],
        brief=md("""
            - A **trie** (prefix tree) stores strings one character per edge. Each node has children and an **end flag** ("a word stops here"). "card" and "care" share `c-a-r`.
            - **insert**, **search** and **starts_with** all cost **O(L)** for a word of length L, no matter how many words are stored.
            - `search("car")` needs the end flag; `starts_with("car")` only needs the path to exist.
            - **Word search II:** put all words in a trie, then DFS the grid once, stopping as soon as the current path is not a prefix.
            - **Autocomplete:** walk to the prefix node, then collect below it, or keep top-k per node.
            - A **binary trie** of numbers' bits finds the maximum XOR pair in O(n · bits): at each bit, take the opposite branch.
            - Tries trade memory for speed; a node with 26 child pointers is mostly empty.
            - **Trap:** `search` that forgets the end flag says "car" exists when only "card" was inserted.
        """),
        deep=md("""
            ### The shape
            The root is empty. Each edge is one character, so a path from the root spells a prefix. A node also carries `end = True` when some inserted word finishes there. Inserting "car", "card", "care" and "dog" builds:

            ```
            root ─ c ─ a ─ r* ─ d*
                             └─ e*
                 └ d ─ o ─ g*          (* = end of a word)
            ```

            Nine nodes hold four words, because the shared prefix `car` is stored once.

            ### Insert, search, starts-with

            ```python
            class Trie:
                def __init__(self):
                    self.root = {}                     # char -> child dict; '$' marks a word end

                def insert(self, word):
                    node = self.root
                    for ch in word:
                        node = node.setdefault(ch, {})
                    node['$'] = True

                def _walk(self, s):
                    node = self.root
                    for ch in s:
                        if ch not in node:
                            return None
                        node = node[ch]
                    return node

                def search(self, word):
                    node = self._walk(word)
                    return node is not None and '$' in node

                def starts_with(self, prefix):
                    return self._walk(prefix) is not None
            ```

            ```cpp
            struct Trie {
                struct Node { int next[26]; bool end = false; Node() { std::fill(next, next + 26, -1); } };
                std::vector<Node> t{Node()};           // node 0 is the root; children are indices

                void insert(const std::string& w) {
                    int u = 0;
                    for (char ch : w) {
                        int c = ch - 'a';
                        if (t[u].next[c] == -1) { t[u].next[c] = (int)t.size(); t.emplace_back(); }
                        u = t[u].next[c];
                    }
                    t[u].end = true;
                }
                int walk(const std::string& s) const {
                    int u = 0;
                    for (char ch : s) { u = t[u].next[ch - 'a']; if (u == -1) return -1; }
                    return u;
                }
                bool search(const std::string& w) const { int u = walk(w); return u != -1 && t[u].end; }
                bool startsWith(const std::string& p) const { return walk(p) != -1; }
            };
            ```

            ```java
            class Trie {
                private static class Node { Node[] next = new Node[26]; boolean end; }
                private final Node root = new Node();

                void insert(String w) {
                    Node u = root;
                    for (char ch : w.toCharArray()) {
                        int c = ch - 'a';
                        if (u.next[c] == null) u.next[c] = new Node();
                        u = u.next[c];
                    }
                    u.end = true;
                }
                private Node walk(String s) {
                    Node u = root;
                    for (char ch : s.toCharArray()) { u = u.next[ch - 'a']; if (u == null) return null; }
                    return u;
                }
                boolean search(String w) { Node u = walk(w); return u != null && u.end; }
                boolean startsWith(String p) { return walk(p) != null; }
            }
            ```

            The C++ version keeps nodes in one vector and links them by index. That avoids thousands of small `new` calls and is the usual contest and HFT style.

            ### Word search II
            Given a letter grid and a list of words, report the words you can trace through adjacent cells without reusing a cell. Searching each word separately repeats the same DFS many times. Instead, build a trie of the words and run one DFS from every cell, carrying the current trie node. If the next letter isn't a child, stop: no word starts with this path. When you reach a node with a stored word, record it and **clear it** so it isn't reported twice. Removing childless nodes as words are found prunes later searches further. Mark the cell visited while you are inside it and restore it on the way back.

            ### Autocomplete
            Typing "ma" in a search bar on a grocery app: walk to the node for `m-a`, then DFS below it to list completions, usually in lexicographic order (visit children in sorted order). For a large catalogue, store at each node the top 5 completions by popularity, updated on insert. Each keystroke then costs O(prefix length) and needs no DFS.

            ### Binary trie for maximum XOR
            To find the largest `a ^ b` among n numbers, insert each number's bits from the highest (bit 30 for values below 2³¹) down to bit 0. For a query x, walk from the top: if x has bit b, prefer the child with the opposite bit, because a 1 in a higher position beats every combination of lower bits. Each insert and query is O(bits), so the whole answer is O(n · 31) instead of O(n²). The same structure answers "maximum XOR with a value at most m" or, with counts on nodes, "how many numbers give XOR below k".

            ### Memory trade-offs
            - An array of 26 children is fast but costs 26 pointers (208 bytes on a 64-bit machine) per node, mostly null. Fine for lowercase words; hopeless for Unicode.
            - A hash map per node is compact for sparse children but slower and has its own overhead (a Python dict is well over 50 bytes even when empty).
            - Worst case node count is the total length of all words. One million random 10-letter words can mean close to ten million nodes.
            - A **radix (compressed) trie** merges chains with one child into a single edge labelled by a string. Routers use this idea for IP prefixes.
            - If you only need exact lookups, a hash set of the words is simpler and smaller. Pick a trie when prefixes matter.

            Use it when: the problem says prefix, autocomplete, dictionary of words searched together, or "maximum XOR".
        """),
        interview=[
            card("What is the time complexity of inserting and searching in a trie?",
                 "O(L) for a word of length L, independent of how many words are stored. A hash set is also O(L) on average because hashing reads the whole string, but it can't answer prefix queries.",
                 twists=["A hash set lookup is 'O(1)'. Why isn't a trie slower in practice for exact lookups of long strings?"]),
            card("How do you solve word search II efficiently?",
                 "Build a trie of all words, DFS from each cell carrying the current trie node, stop when the next letter isn't a child, record and clear a word when you reach it, and mark cells visited during the DFS. This shares work across words with common prefixes.",
                 twists=["Why do we clear the word from the node after finding it?", "What would break if you forgot to restore the cell after backtracking?"]),
            card("How would you find the maximum XOR of any two numbers in an array?",
                 "Insert all numbers into a binary trie from the highest bit down. For each number, walk the trie greedily taking the opposite bit when that child exists. Track the best XOR. O(n · B) for B bits.",
                 twists=["Why greedy from the top bit and not from the bottom?"]),
            card("How do you make autocomplete fast for millions of items?",
                 "Store the top-k completions at each trie node (by popularity), so a keystroke costs O(prefix length). Updates refresh the lists along the inserted path.",
                 twists=["What's the memory cost, and when would you drop the trie for a sorted array plus binary search?"]),
            card("A trie uses too much memory. What are your options?",
                 "Use hash-map children instead of 26-wide arrays, compress single-child chains into a radix tree, store nodes in a flat array with integer indices, or switch to a sorted list with binary search if prefix queries are rare.",
                 twists=["Is a trie ever smaller than a hash set of the same words?"], trap=True),
        ],
        checks=[
            predict("""
                root = {}
                count = 1
                for w in ["car", "card", "care", "dog"]:
                    node = root
                    for ch in w:
                        if ch not in node:
                            node[ch] = {}
                            count += 1
                        node = node[ch]
                    node['$'] = True
                print(count)
                """, ["9", "14", "8", "4"], 0, "The root plus c-a-r, d, e and d-o-g: 1 + 3 + 1 + 1 + 3 = 9 nodes. Shared prefixes are stored once."),
            predict("""
                root = {}
                def insert(w):
                    node = root
                    for ch in w:
                        node = node.setdefault(ch, {})
                    node['$'] = True
                def walk(s):
                    node = root
                    for ch in s:
                        if ch not in node:
                            return None
                        node = node[ch]
                    return node
                insert("app"); insert("apple")
                print(walk("ap") is not None and '$' in walk("ap"), walk("ap") is not None, '$' in walk("app"))
                """, ["False True True", "True True True", "False False True", "False True False"], 0,
                    "\"ap\" is a prefix but no word ends there; \"app\" was inserted, so its node has the end mark."),
            concept("You insert 10⁵ words into a trie. How long does searching a word of length 12 take?",
                    ["O(12): one step per character", "O(10⁵)", "O(log 10⁵)", "O(12 · 10⁵)"], 0,
                    "A trie walk follows one edge per character. The number of stored words doesn't matter."),
            review("An AI wrote `search` for a dict-based trie. What's wrong?", """
                def search(root, word):
                    node = root
                    for ch in word:
                        if ch not in node:
                            return False
                        node = node[ch]
                    return True
                """, ["Line 7: it never checks the end mark, so after inserting 'card', search('car') is True",
                      "Line 4: should return True", "It is O(n²)", "Nothing is wrong"], 0,
                   "Reaching the node only proves a prefix exists. A full-word search must also check the end-of-word mark."),
            scenario("A quick-commerce app has 2 million product names and must show 5 suggestions on every keystroke within a few milliseconds. What do you build?",
                     ["A trie that stores the top 5 completions at each node", "A linear scan of all names per keystroke",
                      "A hash map from full name to product", "Sort the names on every keystroke"], 0,
                     "Precomputed top-k per node turns each keystroke into an O(prefix length) walk."),
            fill("Fill in the branch choice so the binary trie finds the maximum XOR (prints `13`).", """
                B = 4
                trie = {}
                nums = [5, 1, 7, 12]
                for x in nums:
                    node = trie
                    for i in range(B - 1, -1, -1):
                        node = node.setdefault((x >> i) & 1, {})
                best = 0
                for x in nums:
                    node, cur = trie, 0
                    for i in range(B - 1, -1, -1):
                        b = (x >> i) & 1
                        want = ____
                        if want in node:
                            cur |= (b ^ want) << i
                            node = node[want]
                        else:
                            node = node[b]
                    best = max(best, cur)
                print(best)
                """, ["1 - b", "b", "0", "1"], 0,
                 "Taking the opposite bit makes that XOR bit 1. 1 ^ 12 = 13 is the best pair.", expect="13"),
            predict("""
                std::vector<std::array<int, 26>> nxt(1);
                std::vector<int> cnt(1, 0);
                nxt[0].fill(-1);
                for (std::string w : {"upi", "upload", "uber", "ola"}) {
                    int u = 0;
                    for (char ch : w) {
                        int c = ch - 'a';
                        if (nxt[u][c] == -1) {
                            nxt[u][c] = (int)nxt.size();
                            nxt.emplace_back(); nxt.back().fill(-1);
                            cnt.push_back(0);
                        }
                        u = nxt[u][c];
                        cnt[u]++;
                    }
                }
                int u = 0;
                for (char ch : std::string("up")) u = nxt[u][ch - 'a'];
                std::cout << cnt[u] << " " << cnt[nxt[0]['u' - 'a']] << "\\n";
                """, ["2 3", "3 3", "2 4", "1 3"], 0,
                    "Each node counts the words passing through it: 'up' starts upi and upload, 'u' also starts uber.", lang="cpp"),
            concept("Why is a 26-wide child array a poor choice for a trie of Hindi and English product names?",
                    ["Unicode has far more than 26 characters, so the array can't index them or becomes huge and mostly empty",
                     "Arrays are slower than hash maps for lookups", "Tries can't store Unicode at all", "Arrays break the end-of-word flag"], 0,
                    "Fixed arrays suit small alphabets. For large or sparse alphabets use a hash map per node."),
            order("Put the trie insert in order.", [
                "def insert(root, word):",
                "    node = root",
                "    for ch in word:",
                "        node = node.setdefault(ch, {})",
                "    node['$'] = True",
                "    return root",
                "print(sorted(insert({}, 'go')['g']['o']))",
            ], "Walk or create one node per character, then mark the end after the loop.", expect="['$']"),
            predict("""
                class Node { Node[] next = new Node[26]; boolean end; }
                Node root = new Node();
                for (String w : new String[]{"irctc", "ir"}) {
                    Node u = root;
                    for (char ch : w.toCharArray()) {
                        if (u.next[ch - 'a'] == null) u.next[ch - 'a'] = new Node();
                        u = u.next[ch - 'a'];
                    }
                    u.end = true;
                }
                Node u = root;
                for (char ch : "irc".toCharArray()) u = u.next[ch - 'a'];
                Node v = root.next['i' - 'a'].next['r' - 'a'];
                System.out.println(u.end + " " + v.end);
                """, ["false true", "true true", "false false", "true false"], 0,
                    "\"ir\" was inserted, so its node is an end; \"irc\" is only a prefix of \"irctc\".", lang="java"),
            review("An AI wrote the DFS for word search II. What's the bug?", """
                def dfs(board, r, c, node, found):
                    ch = board[r][c]
                    if ch not in node:
                        return
                    node = node[ch]
                    if '$' in node:
                        found.add(node['$'])
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < len(board) and 0 <= nc < len(board[0]):
                            dfs(board, nr, nc, node, found)
                """, ["It never marks the cell visited, so a path can reuse the same letter", "Line 3 should return True",
                      "The bounds check is off by one", "Nothing is wrong"], 0,
                   "Set board[r][c] to a marker before recursing and restore it afterwards; otherwise 'aba' matches on a two-cell grid."),
            concept("Which problem does NOT need a trie?",
                    ["Check whether a word is in a fixed dictionary, with no prefix queries", "Count words that start with a given prefix",
                     "Find the maximum XOR of two numbers", "Find all dictionary words in a letter grid"], 0,
                    "Exact membership alone is simpler and smaller with a hash set."),
        ],
        hook=hook(
            "A dictionary's thumb index: to find 'cardamom' you open C, then CA, then CAR. Every word starting with CAR sits on the same few pages, so the prefix is shared, not repeated.",
            "One edge per character, an end flag per word; prefixes are walked, not searched.",
        ),
    ),
    topic(
        "algo-ads-range", "Segment trees and Fenwick trees", "mastery", 2, 6, 40,
        covers=[
            "Range queries with point updates: why prefix sums stop working",
            "Fenwick tree (binary indexed tree): i & -i, update and prefix query in O(log n)",
            "Segment tree, and lazy propagation for range updates",
            "Counting smaller numbers after self with a Fenwick tree over ranks",
            "Sparse tables for static range minimum in O(1) per query",
            "When a prefix sum (or difference array) is enough",
        ],
        brief=md("""
            - **No updates?** A **prefix sum** gives O(1) range sums. Offline range adds: a **difference array**.
            - Updates mixed with range queries make prefix sums O(n) per update; trees make both O(log n).
            - **Fenwick tree (BIT):** 1-indexed; `tree[i]` covers the `i & -i` values ending at i. `update` climbs with `i += i & -i`, `query` falls with `i -= i & -i`. Range sum = `query(r) - query(l-1)`.
            - **Segment tree:** each node stores one range's answer; any associative operation (sum, min, gcd). About 4n slots.
            - **Lazy propagation:** a range update parks a pending tag on covering nodes and pushes it down only when needed.
            - **Count smaller after self:** scan right to left; query smaller ranks, then add your rank.
            - **Sparse table:** O(n log n) build, O(1) range min/max, no updates.
            - **Trap:** a 0-indexed Fenwick loop `i += i & -i` from i = 0 never moves, because `0 & -0` is 0.
        """),
        deep=md("""
            ### The problem
            An array changes (point updates) and you're asked for sums, minimums or counts over ranges, up to 10⁵ times each. A prefix sum gives O(1) queries but O(n) updates; a plain array gives O(1) updates but O(n) queries. Both are O(n·q) overall, about 10¹⁰ steps. Fenwick and segment trees make both operations O(log n).

            | structure | build | point update | range query | range update | operations |
            |---|---|---|---|---|---|
            | prefix sum | O(n) | O(n) | O(1) | - | sum (invertible) |
            | difference array | O(n) | - | O(n) at the end | O(1) offline | add |
            | Fenwick tree | O(n log n) or O(n) | O(log n) | O(log n) | with a second BIT | sum, xor, counts |
            | segment tree | O(n) | O(log n) | O(log n) | O(log n) with lazy | any associative |
            | sparse table | O(n log n) | - | O(1) | - | idempotent: min, max, gcd |

            ### Fenwick tree
            `i & -i` is the lowest set bit of i (two's complement makes `-i` flip every bit above it). `tree[i]` stores the sum of the `i & -i` elements ending at index i: `tree[12]` covers 9..12, `tree[8]` covers 1..8. A prefix query hops down through disjoint blocks; an update climbs through every block containing i.

            ```python
            class BIT:
                def __init__(self, n):
                    self.t = [0] * (n + 1)          # 1-indexed
                def add(self, i, v):
                    while i < len(self.t):
                        self.t[i] += v
                        i += i & -i
                def prefix(self, i):                 # sum of positions 1..i
                    s = 0
                    while i > 0:
                        s += self.t[i]
                        i -= i & -i
                    return s
            ```

            ```cpp
            struct BIT {
                std::vector<long long> t;
                explicit BIT(int n) : t(n + 1, 0) {}
                void add(int i, long long v) { for (; i < (int)t.size(); i += i & -i) t[i] += v; }
                long long prefix(int i) const { long long s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
            };
            ```

            ```java
            class BIT {
                final long[] t;
                BIT(int n) { t = new long[n + 1]; }
                void add(int i, long v) { for (; i < t.length; i += i & -i) t[i] += v; }
                long prefix(int i) { long s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
            }
            ```

            Use `long long` / `long` for sums: 10⁵ values of 10⁹ overflow 32 bits.

            ### Counting smaller numbers after self
            For each position, how many later values are strictly smaller? Compress values to ranks 1..k, scan from the right, and for each value ask the BIT how many ranks below yours were already added, then add your own rank:

            ```python
            def smaller_after(nums):
                rank = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
                bit, out = BIT(len(rank)), []
                for x in reversed(nums):
                    out.append(bit.prefix(rank[x] - 1))
                    bit.add(rank[x], 1)
                return out[::-1]

            print(smaller_after([5, 2, 6, 1]))   # [2, 1, 1, 0]
            ```

            O(n log n). The same idea counts **inversions** (sum of the answers) and is an alternative to merge-sort counting.

            ### Segment tree and lazy propagation
            Node 1 covers the whole array; node v's children are 2v and 2v+1 covering the two halves. A query splits into O(log n) fully covered nodes. For **range add, range sum**, a fully covered node takes the update itself (`sum += x · length`) and remembers `add += x` instead of visiting its children. Before any later visit goes below that node, `push` hands the pending value to both children:

            ```python
            def apply(v, lo, hi, x):
                seg[v] += x * (hi - lo + 1)
                lazy[v] += x

            def push(v, lo, hi):
                if lazy[v]:
                    mid = (lo + hi) // 2
                    apply(2 * v, lo, mid, lazy[v])
                    apply(2 * v + 1, mid + 1, hi, lazy[v])
                    lazy[v] = 0

            def update(v, lo, hi, l, r, x):
                if r < lo or hi < l:
                    return
                if l <= lo and hi <= r:
                    apply(v, lo, hi, x)
                    return
                push(v, lo, hi)
                mid = (lo + hi) // 2
                update(2 * v, lo, mid, l, r, x)
                update(2 * v + 1, mid + 1, hi, l, r, x)
                seg[v] = seg[2 * v] + seg[2 * v + 1]
            ```

            The query has the same shape: return 0 outside, `seg[v]` when fully inside, otherwise push and recurse. Allocate `4n` slots: the tree's height is ⌈log₂ n⌉ + 1, and `4n` always fits it. A "range assign" lazy tag must override any pending add, so the order of combining tags matters; that is where most lazy bugs live.

            ### Sparse table for static range minimum
            `st[k][i]` is the minimum of the `2ᵏ` values starting at i, built from two halves of size `2ᵏ⁻¹`. A query [l, r] picks the largest `2ᵏ ≤ length` and takes the min of two blocks that overlap in the middle. Overlap is harmless for min, max and gcd (they are **idempotent**) but would double-count a sum, which is why sparse tables answer sums only in O(log n).

            ```python
            import math
            a = [4, 6, 1, 5, 7, 3]
            st = [a[:]]
            k = 1
            while (1 << k) <= len(a):
                prev = st[-1]
                st.append([min(prev[i], prev[i + (1 << (k - 1))]) for i in range(len(a) - (1 << k) + 1)])
                k += 1
            def rmq(l, r):
                k = (r - l + 1).bit_length() - 1
                return min(st[k][l], st[k][r - (1 << k) + 1])
            print(rmq(3, 5), rmq(0, 1))   # 3 4
            ```

            ### Choosing
            No updates and a sum: prefix sum. No updates and min/max: sparse table. Point updates and sums or counts: Fenwick (shortest code). Anything else, especially range updates or non-invertible operations like min: segment tree. In interviews, Fenwick is the one people expect you can write from memory; segment trees with lazy tags show up in quant and contest-style rounds.

            Use it when: the problem has many range queries mixed with updates, or asks "how many earlier/later elements are smaller/greater".
        """),
        interview=[
            card("When is a prefix sum enough, and when do you need a Fenwick or segment tree?",
                 "A prefix sum is enough when the array never changes: O(1) per range sum after an O(n) build. Once point updates mix with queries, each update would cost O(n), so you switch to a Fenwick or segment tree with O(log n) for both.",
                 twists=["All updates come before all queries. Do you still need a tree?"]),
            card("How does a Fenwick tree work?",
                 "It's a 1-indexed array where tree[i] holds the sum of the (i & -i) elements ending at i. A prefix query walks down with i -= i & -i, an update walks up with i += i & -i. Both are O(log n). Range sum is prefix(r) - prefix(l-1).",
                 twists=["Why must a Fenwick tree be 1-indexed?", "Can a Fenwick tree answer range minimum with arbitrary updates?"], trap=True),
            card("What is lazy propagation?",
                 "For range updates on a segment tree, a fully covered node absorbs the update and stores a pending tag instead of recursing. The tag is pushed to the children only when a later operation needs to go below that node, keeping range updates O(log n).",
                 twists=["What goes wrong if you forget to push before recursing in a query?"]),
            card("How do you count, for each element, the smaller elements to its right?",
                 "Coordinate-compress the values, scan from the right, query a Fenwick tree for the count of ranks below the current one, then add the current rank. O(n log n). Merge-sort counting also works.",
                 twists=["How does the answer change if you must count elements less than or equal?"]),
            card("Why can a sparse table answer range minimum in O(1) but not range sum?",
                 "The query covers the range with two power-of-two blocks that overlap. Min is idempotent, so counting the overlap twice doesn't change it; a sum would be wrong.",
                 twists=["Name another operation a sparse table handles in O(1)."]),
        ],
        checks=[
            predict("print(12 & -12, 8 & -8, 7 & -7, 6 & -6)", ["4 8 1 2", "12 8 7 6", "8 8 4 2", "4 0 1 2"], 0,
                    "i & -i isolates the lowest set bit: 12 is 1100₂, so 4."),
            predict("""
                class BIT:
                    def __init__(self, n):
                        self.t = [0] * (n + 1)
                    def add(self, i, v):
                        while i < len(self.t):
                            self.t[i] += v
                            i += i & -i
                    def prefix(self, i):
                        s = 0
                        while i > 0:
                            s += self.t[i]
                            i -= i & -i
                        return s

                runs = [4, 0, 6, 1, 4, 12]          # runs in overs 1..6
                b = BIT(6)
                for i, r in enumerate(runs, 1):
                    b.add(i, r)
                b.add(3, -6)                        # over 3 rescored to 0
                print(b.prefix(6), b.prefix(4) - b.prefix(1))
                """, ["21 1", "27 7", "21 7", "27 1"], 0,
                    "Total 27 drops to 21. Overs 2..4 are 0 + 0 + 1 = 1 after the correction."),
            concept("Why does a sparse table give O(1) range minimum but not O(1) range sum?",
                    ["The two blocks it combines overlap, which is harmless for min but double-counts a sum",
                     "Sums need more memory", "Sparse tables only store minimums", "Sum is not associative"], 0,
                    "min(x, x) = x, but x + x ≠ x. Overlap only works for idempotent operations."),
            review("An AI wrote a 0-indexed Fenwick update. What happens?", """
                def add(tree, i, v):        # i is 0-based
                    while i < len(tree):
                        tree[i] += v
                        i += i & -i
                """, ["Calling add(tree, 0, v) loops forever, because 0 & -0 is 0", "It skips the last element",
                      "It is O(n) per update", "Nothing is wrong"], 0,
                   "Fenwick index arithmetic relies on 1-based positions. Shift with i + 1, or use the 0-based variant i |= i + 1."),
            scenario("A cricket stats page stores runs per ball for a finished match and must answer thousands of 'runs between ball l and ball r' queries. What do you use?",
                     ["A prefix-sum array", "A segment tree with lazy propagation", "A Fenwick tree", "Sort the balls by runs"], 0,
                     "The data never changes, so prefix sums give O(1) queries with the least code."),
            scenario("A trading screen tracks the price at each of 10⁵ ticks; prices get corrected one at a time, and analysts ask for the lowest price in any window. What fits?",
                     ["A segment tree storing minimums", "A prefix-sum array", "A sparse table", "A Fenwick tree of sums"], 0,
                     "Minimum with point updates needs a segment tree: prefix sums can't do min, and sparse tables can't update."),
            fill("Fill in the query so the code counts strictly smaller values to the right (prints `[2, 2, 0, 1, 0]`).", """
                nums = [4, 4, 1, 7, 2]
                rank = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
                t = [0] * (len(rank) + 1)
                def add(i):
                    while i < len(t):
                        t[i] += 1
                        i += i & -i
                def prefix(i):
                    s = 0
                    while i > 0:
                        s += t[i]
                        i -= i & -i
                    return s
                out = []
                for x in reversed(nums):
                    out.append(prefix(____))
                    add(rank[x])
                print(out[::-1])
                """, ["rank[x] - 1", "rank[x]", "rank[x] + 1", "len(rank)"], 0,
                 "Ranks strictly below yours are 1..rank-1. Using rank[x] would also count equal values.", expect="[2, 2, 0, 1, 0]"),
            predict("""
                std::vector<int> a{4, 6, 1, 5, 7, 3};
                int n = a.size(), LOG = 1;
                while ((1 << LOG) <= n) LOG++;
                std::vector<std::vector<int>> st(LOG, std::vector<int>(n));
                st[0] = a;
                for (int k = 1; k < LOG; k++)
                    for (int i = 0; i + (1 << k) <= n; i++)
                        st[k][i] = std::min(st[k - 1][i], st[k - 1][i + (1 << (k - 1))]);
                auto rmq = [&](int l, int r) {
                    int k = std::__lg(r - l + 1);
                    return std::min(st[k][l], st[k][r - (1 << k) + 1]);
                };
                std::cout << rmq(3, 5) << " " << rmq(0, 1) << " " << rmq(1, 4) << "\\n";
                """, ["3 4 1", "5 4 1", "3 6 1", "3 4 5"], 0,
                    "[5, 7, 3] → 3, [4, 6] → 4, [6, 1, 5, 7] → 1, each from two overlapping power-of-two blocks.", lang="cpp"),
            concept("A segment tree does range add and range sum with lazy tags. What is the cost of one range update?",
                    ["O(log n)", "O(n)", "O(range length)", "O(1)"], 0,
                    "The update touches O(log n) fully covered nodes and their ancestors; tags defer the rest."),
            order("Put the Fenwick prefix query in order.", [
                "def prefix(t, i):",
                "    s = 0",
                "    while i > 0:",
                "        s += t[i]",
                "        i -= i & -i",
                "    return s",
                "print(prefix([0, 3, 5, 2, 10], 3))",
            ], "Start the sum, add the block at i, then drop the lowest set bit until i reaches 0. prefix(3) = t[3] + t[2] = 7.", expect="7"),
            predict("""
                long[] t = new long[9];
                int[] vals = {2, 1, 1, 3, 2, 3, 4, 5};
                for (int p = 1; p <= 8; p++)
                    for (int i = p; i <= 8; i += i & -i) t[i] += vals[p - 1];
                long s = 0;
                for (int i = 6; i > 0; i -= i & -i) s += t[i];
                System.out.println(s + " " + t[8]);
                """, ["12 21", "12 12", "21 21", "15 21"], 0,
                    "prefix(6) = 2+1+1+3+2+3 = 12, and t[8] covers all eight values: 21.", lang="java"),
            concept("Why do most segment tree implementations allocate 4n slots?",
                    ["The recursive layout's height is ⌈log₂ n⌉ + 1, and 4n always covers the largest index used", "Each node stores four values",
                     "It makes the tree balanced", "2n would overflow the recursion stack"], 0,
                    "For n not a power of two, indices can exceed 2n; 4n is a safe bound. An iterative bottom-up tree uses exactly 2n."),
        ],
        hook=hook(
            "A school's results office: instead of adding every student's marks each time someone asks, each clerk keeps the total for one block of roll numbers. Any range is a few clerks' totals, and a corrected mark tells only the clerks whose blocks hold it.",
            "Precompute block answers; a query or update touches only log n blocks.",
        ),
    ),
    topic(
        "algo-ads-design", "Design a data structure: LRU, LFU, randomized set", "interview", 3, 6, 38,
        covers=[
            "LRU cache with a hash map and a doubly linked list, O(1) get and put",
            "LFU cache with frequency buckets and a min-frequency pointer",
            "Insert, delete and get-random in O(1): array plus index map, swap with last",
            "Min stack and max stack (popMax needs an ordered structure or lazy deletion)",
            "Time-based key-value store: per-key timestamps and binary search",
            "Iterators: flatten a nested list, peeking iterator",
        ],
        brief=md("""
            - These rounds test **combining** structures so each operation hits a target cost.
            - **LRU cache:** hash map key → node plus a doubly linked list in recency order. `get` moves the node to the front; `put` evicts the back. O(1).
            - **LFU cache:** key → (value, freq), freq → ordered keys, and `min_freq`. Evict the oldest key in bucket `min_freq`; a new key sets `min_freq = 1`.
            - **Randomized set:** array plus value → index. Delete by swapping with the last element and popping; `random.choice` is O(1).
            - **Min stack:** store `(x, min so far)`. A **max stack** with `popMax` needs an ordered map or a heap with lazy deletion: O(log n).
            - **Time map:** key → list of (timestamp, value), appended in time order; `bisect` finds the latest at or before t.
            - **Iterators:** do the work in `has_next`; a peeking iterator caches one item.
            - **Trap:** forgetting that an LRU `get` counts as a use, so the wrong key is evicted.
        """),
        deep=md("""
            ### LRU cache
            Keep the most recently used key at the front of a doubly linked list and a hash map from key to its node. The list gives O(1) removal of any node you hold a pointer to (a singly linked list would need the previous node); the map finds that node in O(1).

            ```python
            class Node:
                __slots__ = ("key", "val", "prev", "next")
                def __init__(self, key=0, val=0):
                    self.key, self.val, self.prev, self.next = key, val, None, None

            class LRUCache:
                def __init__(self, cap):
                    self.cap, self.map = cap, {}
                    self.head, self.tail = Node(), Node()          # sentinels: no None checks
                    self.head.next, self.tail.prev = self.tail, self.head

                def _unlink(self, n):
                    n.prev.next, n.next.prev = n.next, n.prev

                def _push_front(self, n):
                    n.prev, n.next = self.head, self.head.next
                    self.head.next.prev = n
                    self.head.next = n

                def get(self, key):
                    if key not in self.map:
                        return -1
                    n = self.map[key]
                    self._unlink(n); self._push_front(n)            # a read is a use
                    return n.val

                def put(self, key, val):
                    if key in self.map:
                        self._unlink(self.map[key])
                    n = self.map[key] = Node(key, val)
                    self._push_front(n)
                    if len(self.map) > self.cap:
                        lru = self.tail.prev
                        self._unlink(lru)
                        del self.map[lru.key]                       # why nodes store the key
            ```

            ```cpp
            class LRUCache {
                int cap;
                std::list<std::pair<int, int>> items;               // front = most recent
                std::unordered_map<int, std::list<std::pair<int, int>>::iterator> pos;
            public:
                explicit LRUCache(int c) : cap(c) {}
                int get(int k) {
                    auto it = pos.find(k);
                    if (it == pos.end()) return -1;
                    items.splice(items.begin(), items, it->second);  // O(1) move, iterator stays valid
                    return it->second->second;
                }
                void put(int k, int v) {
                    if (auto it = pos.find(k); it != pos.end()) items.erase(it->second);
                    items.emplace_front(k, v);
                    pos[k] = items.begin();
                    if ((int)items.size() > cap) { pos.erase(items.back().first); items.pop_back(); }
                }
            };
            ```

            ```java
            class LRUCache extends LinkedHashMap<Integer, Integer> {
                private final int cap;
                LRUCache(int cap) { super(16, 0.75f, true); this.cap = cap; }   // true = access order
                int get(int k) { return getOrDefault(k, -1); }
                void put(int k, int v) { super.put(k, v); }
                @Override protected boolean removeEldestEntry(Map.Entry<Integer, Integer> e) { return size() > cap; }
            }
            ```

            Python's `OrderedDict` with `move_to_end` and `popitem(last=False)` and Java's access-ordered `LinkedHashMap` are fine in real code. In interviews, say you know them, then build the list yourself if asked.

            ### LFU cache
            Evict the key used the fewest times; break ties by least recent. Keep `key → [value, freq]`, `freq → OrderedDict of keys` (insertion order = recency), and `min_freq`. A `get` moves the key from bucket f to f + 1, and if bucket f was `min_freq` and is now empty, `min_freq` becomes f + 1. A new key goes to bucket 1 and sets `min_freq = 1`, after evicting `buckets[min_freq].popitem(last=False)` if full. Every step is O(1). Capacity 0 is the usual edge case: `put` must do nothing.

            ### Randomized set
            ```python
            import random
            class RandomizedSet:
                def __init__(self):
                    self.vals, self.idx = [], {}
                def insert(self, x):
                    if x in self.idx: return False
                    self.idx[x] = len(self.vals); self.vals.append(x); return True
                def remove(self, x):
                    if x not in self.idx: return False
                    i, last = self.idx[x], self.vals[-1]
                    self.vals[i], self.idx[last] = last, i      # move last into the hole
                    self.vals.pop(); del self.idx[x]; return True
                def get_random(self):
                    return random.choice(self.vals)
            ```

            Order matters in `remove`: update `idx[last]` before deleting `idx[x]`, so removing the last element itself still works. A hash set alone can't pick a uniform random element in O(1). With duplicates allowed, map each value to a set of indices.

            ### Min stack and max stack
            Push `(x, min(x, current_min))`; the top's second field is always the minimum, so `get_min` is O(1). A max stack is the same for `peek_max`, but `pop_max` must delete from the middle. Use a doubly linked list plus a `TreeMap<value, list of nodes>` (O(log n)), or a stack and a max-heap with lazy deletion by unique ids.

            ### Time-based key-value store
            `set(key, value, t)` with increasing t appends `(t, value)` to the key's list. `get(key, t)` returns the value with the largest timestamp ≤ t: `i = bisect_right(times, t) - 1`, empty string if `i < 0`. O(1) set, O(log n) get. Keep timestamps and values in parallel lists so `bisect` compares integers only.

            ### Iterators
            **Flatten a nested list** lazily: keep a stack of iterators; `has_next` pops exhausted ones and descends into sublists until an integer is on top (it must handle `[[]]`). **Peeking iterator:** keep the next element in a field, filled on construction and after each `next`; `peek` returns it without advancing. Both follow one rule: `has_next` may be called many times in a row and must not skip or consume anything.

            Use it when: the interviewer says "design a class" with costs per operation. Name the target cost for each method first, then pick the structures that hit it.
        """),
        interview=[
            card("Design an LRU cache with O(1) get and put.",
                 "Use a hash map from key to node and a doubly linked list ordered by recency. get moves the node to the front; put inserts at the front and, over capacity, removes the tail node and its map entry. Sentinel head and tail nodes remove edge cases.",
                 twists=["Why doubly linked and not singly linked?", "Why does each list node store its key as well as its value?"]),
            card("How does an O(1) LFU cache work?",
                 "Map key to value and frequency, map frequency to an insertion-ordered set of keys, and track min_freq. On access move the key up one bucket and bump min_freq if its old bucket emptied; on insert evict the oldest key in the min_freq bucket, then set min_freq to 1.",
                 twists=["Two keys have the same lowest frequency. Which one goes?"]),
            card("Design a set with insert, remove and getRandom all in O(1).",
                 "Keep values in an array and a map from value to index. Remove by moving the last element into the removed slot, updating its index, and popping. getRandom picks a random array index.",
                 twists=["What breaks if you delete idx[x] before updating idx[last] and x is the last element?"], trap=True),
            card("Design a stack that returns its minimum in O(1).",
                 "Store each element with the minimum at the time it was pushed, or keep a second stack of minimums. Popping restores the previous minimum automatically.",
                 twists=["Now add popMax for a max stack. Can it still be O(1)?"]),
            card("Design a store that returns a key's value as of time t.",
                 "Per key, append (timestamp, value) pairs; since timestamps increase, the list stays sorted. get does a binary search for the last timestamp ≤ t.",
                 twists=["Timestamps can now arrive out of order. What changes?"]),
        ],
        checks=[
            predict("""
                from collections import OrderedDict
                cache, cap = OrderedDict(), 2
                def get(k):
                    if k not in cache: return -1
                    cache.move_to_end(k); return cache[k]
                def put(k, v):
                    if k in cache: cache.move_to_end(k)
                    cache[k] = v
                    if len(cache) > cap: cache.popitem(last=False)
                put(1, 10); put(2, 20); get(1); put(3, 30)
                print(get(2), get(1), get(3))
                """, ["-1 10 30", "20 -1 30", "-1 -1 30", "20 10 30"], 0,
                    "get(1) made key 1 recent, so adding 3 evicts key 2."),
            predict("""
                vals, idx = [], {}
                def insert(x):
                    idx[x] = len(vals); vals.append(x)
                def remove(x):
                    i, last = idx[x], vals[-1]
                    vals[i], idx[last] = last, i
                    vals.pop(); del idx[x]
                for x in [7, 3, 9, 4]:
                    insert(x)
                remove(3); remove(4)
                print(vals, idx[9])
                """, ["[7, 9] 1", "[7, 9, 4] 1", "[7, 4] 2", "[7, 9] 2"], 0,
                    "Removing 3 moves 4 into slot 1; removing 4 then moves 9 there. 9 ends at index 1."),
            review("An AI wrote this LRU `get`. What's the bug?", """
                def get(self, key):
                    if key not in self.map:
                        return -1
                    return self.map[key].val
                """, ["A read doesn't move the node to the front, so a frequently read key can be evicted",
                      "It should raise KeyError", "It's O(n)", "Nothing is wrong"], 0,
                   "In LRU, a get is a use. Without moving the node, eviction order reflects only writes."),
            review("An AI wrote `remove` for an O(1) randomized set. Which call breaks it?", """
                def remove(self, x):
                    if x not in self.idx:
                        return False
                    i = self.idx.pop(x)
                    last = self.vals[-1]
                    self.vals[i] = last
                    self.idx[last] = i
                    self.vals.pop()
                    return True
                """, ["Removing the last element: idx[x] is popped then written back, leaving a stale entry",
                      "Removing the first element", "Removing from an empty set returns False", "Nothing is wrong"], 0,
                   "When x is the last value, last == x, so idx[x] is re-added pointing past the end. Update idx[last] first, then delete idx[x]."),
            concept("Why does an LRU cache use a doubly linked list rather than a singly linked one?",
                    ["To unlink a node in O(1) you need its previous node, which only a doubly linked list keeps",
                     "Singly linked lists can't store keys", "Doubly linked lists use less memory", "To iterate in both directions for get"], 0,
                    "The map hands you the node; removing it means fixing prev.next, which needs a prev pointer."),
            scenario("A rail-booking service must answer 'what was the fare for this train at time t?' from a log of fare changes with increasing timestamps. What structure fits?",
                     ["Per train, a list of (time, fare) and binary search for the last time ≤ t", "A hash map from (train, t) to fare",
                      "A min-heap of fares", "Re-scan the whole log per query"], 0,
                     "Appends keep each list sorted; bisect gives O(log n) lookups for any t, not just exact timestamps."),
            fill("Fill in the push so `get_min` is O(1) (prints `2 5`).", """
                st = []
                def push(x):
                    st.append((x, ____))
                def pop():
                    st.pop()
                def get_min():
                    return st[-1][1]
                push(5); push(2); push(8)
                a = get_min()
                pop(); pop()
                print(a, get_min())
                """, ["x if not st else min(x, st[-1][1])", "x", "min(x, st[0][0]) if st else x", "max(x, st[-1][1]) if st else x"], 0,
                 "Each entry stores the minimum of everything at or below it, so popping restores the old minimum.", expect="2 5"),
            predict("""
                std::list<std::pair<int, int>> items;
                std::unordered_map<int, std::list<std::pair<int, int>>::iterator> pos;
                auto put = [&](int k, int v) {
                    if (pos.count(k)) items.erase(pos[k]);
                    items.emplace_front(k, v);
                    pos[k] = items.begin();
                    if (items.size() > 2) { pos.erase(items.back().first); items.pop_back(); }
                };
                auto get = [&](int k) {
                    if (!pos.count(k)) return -1;
                    items.splice(items.begin(), items, pos[k]);
                    return pos[k]->second;
                };
                put(1, 100); put(2, 200);
                get(1);
                put(3, 300);
                std::cout << get(1) << " " << get(2) << " " << get(3) << "\\n";
                """, ["100 -1 300", "-1 200 300", "100 200 300", "-1 -1 300"], 0,
                    "splice moves key 1 to the front without invalidating its iterator, so key 2 is the one evicted.", lang="cpp"),
            predict("""
                Map<String, Integer> lru = new LinkedHashMap<>(16, 0.75f, true) {
                    @Override protected boolean removeEldestEntry(Map.Entry<String, Integer> e) { return size() > 2; }
                };
                lru.put("upi", 1); lru.put("card", 2);
                lru.get("upi");
                lru.put("cash", 3);
                System.out.println(lru.keySet());
                """, ["[upi, cash]", "[card, cash]", "[upi, card, cash]", "[cash, upi]"], 0,
                    "With accessOrder = true, get moves 'upi' to the end, so 'card' is the eldest and is removed.", lang="java"),
            concept("In an LFU cache, a brand-new key is inserted. What happens to min_freq?",
                    ["It becomes 1, because the new key has been used once", "It stays the same", "It increases by 1", "It becomes the new key's value"], 0,
                    "Nothing can have a lower count than a key that was just added."),
            order("Put the lazy nested-list flattener in order.", [
                "def flatten(xs):",
                "    for x in xs:",
                "        if isinstance(x, list):",
                "            yield from flatten(x)",
                "        else:",
                "            yield x",
                "print(list(flatten([1, [2, [3, []], 4], [[5]]])))",
            ], "Recurse into sublists with `yield from`, yield integers directly. Empty lists produce nothing.", expect="[1, 2, 3, 4, 5]"),
            predict("""
                from bisect import bisect_right
                times, vals = [], []
                for t, v in [(1, "₹500"), (4, "₹650"), (9, "₹800")]:
                    times.append(t); vals.append(v)
                def get(t):
                    i = bisect_right(times, t) - 1
                    return vals[i] if i >= 0 else "none"
                print(get(0), get(4), get(7), get(20))
                """, ["none ₹650 ₹650 ₹800", "none ₹500 ₹650 ₹800", "₹500 ₹650 ₹800 ₹800", "none ₹650 ₹800 ₹800"], 0,
                    "bisect_right finds the first timestamp after t; one step back is the latest at or before t."),
        ],
        hook=hook(
            "A chai stall's cup rack: a cup that was just used goes back at the front, and when the rack is full the cup at the far end, untouched longest, is the one taken away. The stall owner also remembers exactly where each cup sits, so nothing is searched.",
            "Map to find it, linked list to move it: every operation O(1).",
        ),
    ),
    topic(
        "algo-ads-bits", "Bit manipulation", "interview", 3, 5, 32,
        covers=[
            "AND, OR, XOR, NOT and shifts in Python, C++ and Java, and how they differ",
            "Single number and other XOR tricks",
            "Counting bits: Kernighan's trick, built-in popcount, the DP for 0..n",
            "Subsets as bitmasks, and iterating the submasks of a mask",
            "Power of two checks and the lowest set bit",
            "Gray code and bitmask DP over subsets",
        ],
        brief=md("""
            - `&` AND, `|` OR, `^` XOR, `~` NOT, `<<` `>>` shifts; `x ^ x` is 0.
            - **Python** ints are unbounded: `~5` is `-6`. **Java** `int` is 32-bit, `>>>` shifts in zeros, shift counts wrap mod 32. **C++:** shifting by the width or more is undefined; write `1LL << 40`.
            - **Single number:** XOR everything; pairs cancel.
            - `x & (x - 1)` clears the lowest set bit; `x & -x` keeps only it.
            - **Power of two:** `x > 0 and x & (x - 1) == 0`.
            - **Popcount:** `int.bit_count()`, `std::popcount`, `Integer.bitCount`; for 0..n, `bits[i] = bits[i >> 1] + (i & 1)`.
            - **Subsets as masks:** 0 to 2ⁿ − 1; bit i set means item i is in.
            - **Gray code:** `i ^ (i >> 1)`. **Bitmask DP** works for n ≤ 20.
            - **Trap:** in C++/Java `==` binds tighter than `&`: write `(x & (x - 1)) == 0`.
        """),
        deep=md("""
            ### The operators, language by language
            | | Python | C++ | Java |
            |---|---|---|---|
            | integer width | unbounded | fixed (`int` is 32-bit on mainstream platforms) | `int` 32, `long` 64 |
            | `~x` | `-x - 1` | flips all bits | flips all bits |
            | `>>` on negatives | floors (arithmetic) | arithmetic (defined since C++20) | arithmetic |
            | zero-fill right shift | mask first: `(x % 2**32) >> k` | use `unsigned` | `>>>` |
            | shift ≥ width | fine, grows | undefined behaviour | count taken mod 32 (mod 64 for `long`) |
            | popcount | `x.bit_count()` (3.10+) | `std::popcount(unsigned)` (C++20, `<bit>`) | `Integer.bitCount(x)` |

            Two classic surprises: in Java `1 << 32` is `1` (the count wraps to 0), and `long m = 1 << 40;` is `256`, because the shift happens in `int` before widening. Write `1L << 40`. In C++, `1 << 31` was undefined before C++14 and is negative after; prefer `1u << 31` or `1LL << 31`.

            ### XOR tricks
            XOR is associative and commutative, `a ^ a = 0` and `a ^ 0 = a`. So XOR-ing a list where every value appears twice except one leaves that one: O(n) time, O(1) space.

            ```python
            from functools import reduce
            print(reduce(lambda a, b: a ^ b, [4, 9, 4, 7, 9]))   # 7
            ```

            ```cpp
            int x = 0;
            for (int v : {4, 9, 4, 7, 9}) x ^= v;
            std::cout << x << "\\n";                              // 7
            ```

            ```java
            int x = 0;
            for (int v : new int[]{4, 9, 4, 7, 9}) x ^= v;
            System.out.println(x);                               // 7
            ```

            Variants interviewers reach for next:
            - **Two values appear once:** XOR all to get `a ^ b`; its lowest set bit `d = s & -s` differs between a and b. Split numbers by `v & d` and XOR each group.
            - **Every value appears three times except one:** count each bit position mod 3. In Python, convert a 32-bit result back to negative if bit 31 is set.
            - **Missing number in 0..n:** XOR the indices and the values together.
            - Swap without a temp (`a ^= b; b ^= a; a ^= b`) works but breaks when a and b are the same memory location; just use a temp.

            ### Counting bits
            **Kernighan:** `x &= x - 1` removes one set bit per step, so the loop runs popcount(x) times. For every number from 0 to n, reuse smaller answers: `bits[i] = bits[i >> 1] + (i & 1)`, O(n) total.

            ### Power of two and the lowest bit
            A power of two has exactly one set bit, so removing it gives 0: `x > 0 and (x & (x - 1)) == 0`. The `x > 0` matters: 0 passes the second test, and in Java the most negative int `-2³¹` has one set bit too. `x & -x` isolates the lowest set bit, the step size in a Fenwick tree.

            ### Subsets as bitmasks
            With n ≤ 20 items, every subset is a number from 0 to 2ⁿ − 1. Test membership with `mask >> i & 1`, add with `mask | 1 << i`, remove with `mask & ~(1 << i)`. To visit every **submask** of `m`, step `s = (s - 1) & m` down to 0; over all masks this totals O(3ⁿ), not O(4ⁿ).

            ```python
            m, s, subs = 0b1011, 0b1011, []
            while True:
                subs.append(s)
                if s == 0:
                    break
                s = (s - 1) & m
            print(subs)   # [11, 10, 9, 8, 3, 2, 1, 0]
            ```

            ### Gray code
            The n-bit **Gray code** orders all 2ⁿ values so neighbours differ in exactly one bit: `g = i ^ (i >> 1)`. For n = 3: 0, 1, 3, 2, 6, 7, 5, 4. Rotary encoders and Karnaugh maps use it, and it solves "list all states flipping one switch at a time".

            ### Bitmask DP
            When a problem asks for the best ordering or assignment of up to about 20 items, let the state be (set of items used, last item). Shortest route through every stop:

            ```python
            def shortest_tour(d):                         # d[i][j] = distance, start at 0
                n, INF = len(d), float('inf')
                dp = [[INF] * n for _ in range(1 << n)]
                dp[1][0] = 0
                for mask in range(1 << n):
                    for last in range(n):
                        if dp[mask][last] == INF:
                            continue
                        for nxt in range(n):
                            if not mask >> nxt & 1:
                                new = mask | 1 << nxt
                                dp[new][nxt] = min(dp[new][nxt], dp[mask][last] + d[last][nxt])
                return min(dp[-1][j] + d[j][0] for j in range(n))
            ```

            O(2ⁿ · n²) time: n = 15 is about 7·10⁶ steps, n = 20 about 4·10⁸ (fine in C++, slow in Python). The same pattern assigns n workers to n jobs, covers a set of skills with the fewest people, and counts Hamiltonian paths.

            Use it when: values appear in pairs, the input fits in a few bits, n ≤ 20 with subsets, or the problem says "flip", "toggle" or "XOR".
        """),
        interview=[
            card("Every element appears twice except one. Find it in O(n) time and O(1) space.",
                 "XOR all elements. Equal values cancel (a ^ a = 0) and order doesn't matter, so only the single value remains.",
                 twists=["Now two elements appear once. How do you separate them?", "Every element appears three times except one. Does XOR still work?"]),
            card("How do you check if a number is a power of two?",
                 "x > 0 and (x & (x - 1)) == 0, because a power of two has exactly one set bit and x - 1 flips it and everything below it.",
                 twists=["Why does `x & (x - 1) == 0` without brackets give wrong answers in Java or C++?"], trap=True),
            card("How do you count the set bits of every number from 0 to n in O(n)?",
                 "bits[i] = bits[i >> 1] + (i & 1): i has the bits of i/2 shifted left, plus its own lowest bit.",
                 twists=["What does Kernighan's `x &= x - 1` loop cost for one number?"]),
            card("What does `1 << 32` evaluate to in Java, and in C++?",
                 "In Java it's 1, because int shift counts are taken mod 32. In C++ shifting a 32-bit int by 32 is undefined behaviour. Use 1L << 32 or 1LL << 32.",
                 twists=["What does `long m = 1 << 40;` hold in Java?"], trap=True),
            card("When is bitmask DP the right tool?",
                 "When the state must remember which of a small set (n ≤ ~20) of items have been used, such as visiting every location or assigning tasks. The DP runs over 2ⁿ masks, usually times n or n².",
                 twists=["n = 40. What would you try instead?"]),
        ],
        checks=[
            predict("print(~5, -8 >> 1, 5 ^ 3, 6 & -6)", ["-6 -4 6 2", "-5 -4 6 2", "250 4 6 2", "-6 -3 6 4"], 0,
                    "~x is -x - 1 in Python; >> floors, so -8 >> 1 is -4; 101 ^ 011 = 110; 6 & -6 keeps the lowest set bit, 2."),
            predict("""
                System.out.println((1 << 32) + " " + (-8 >>> 28) + " " + (-8 >> 1) + " " + (1L << 40));
                """, ["1 15 -4 1099511627776", "0 15 -4 1099511627776", "1 -1 -4 256", "0 268435455 -4 1099511627776"], 0,
                    "int shift counts wrap mod 32, >>> fills zeros (0xFFFFFFF8 >>> 28 = 0xF), >> keeps the sign, and 1L shifts in 64 bits.", lang="java"),
            predict("""
                std::cout << std::popcount(13u) << " " << std::countr_zero(12u) << " " << (5 ^ (5 >> 1)) << "\\n";
                """, ["3 2 7", "3 2 5", "2 2 7", "3 3 7"], 0,
                    "13 is 1101 (three ones), 12 is 1100 (two trailing zeros), and the Gray code of 5 is 101 ^ 010 = 111.", lang="cpp"),
            concept("Why does XOR-ing every element find the one value that appears once when the rest appear twice?",
                    ["XOR is commutative and associative, a ^ a = 0 and a ^ 0 = a, so pairs cancel in any order",
                     "XOR sorts the numbers", "XOR adds the numbers without carry, which averages them", "It only works if pairs are adjacent"], 0,
                    "Order doesn't matter, so every pair cancels wherever it sits."),
            review("An AI wrote a power-of-two check in C++. What's wrong?", """
                bool isPow2(int x) {
                    return x & (x - 1) == 0;
                }
                """, ["`==` binds tighter than `&`, so it computes x & ((x - 1) == 0) and is true only for x = 1",
                      "It should use `|`", "It overflows for every x", "Nothing is wrong"], 0,
                   "Write `x > 0 && (x & (x - 1)) == 0`. The brackets fix precedence and x > 0 rejects 0 and negatives.", lang="cpp"),
            fill("Fill in the recurrence so it counts set bits for 0..8 (prints `[0, 1, 1, 2, 1, 2, 2, 3, 1]`).", """
                n = 8
                bits = [0] * (n + 1)
                for i in range(1, n + 1):
                    bits[i] = ____
                print(bits)
                """, ["bits[i >> 1] + (i & 1)", "bits[i - 1] + 1", "bits[i >> 1] + 1", "bits[i & (i - 1)]"], 0,
                 "i has the same bits as i // 2 plus its own last bit.", expect="[0, 1, 1, 2, 1, 2, 2, 3, 1]"),
            predict("""
                m, s, subs = 0b1011, 0b1011, []
                while True:
                    subs.append(s)
                    if s == 0:
                        break
                    s = (s - 1) & m
                print(len(subs), subs[:4])
                """, ["8 [11, 10, 9, 8]", "16 [11, 10, 9, 8]", "8 [11, 9, 3, 1]", "7 [11, 10, 9, 8]"], 0,
                    "A mask with 3 set bits has 2³ = 8 submasks, visited in decreasing order including 0."),
            scenario("A delivery rider must visit 14 shops in a lane and return, and you want the shortest route. What approach fits in time?",
                     ["Bitmask DP over (visited set, current shop): about 2¹⁴ · 14² steps", "Try all 14! orders",
                      "Always go to the nearest unvisited shop and call it optimal", "Sort shops by name"], 0,
                     "14! is about 8.7·10¹⁰; bitmask DP is about 3·10⁶ steps and exact. Nearest-neighbour is fast but not guaranteed optimal."),
            order("Put Kernighan's popcount in order.", [
                "def popcount(x):",
                "    count = 0",
                "    while x:",
                "        x &= x - 1",
                "        count += 1",
                "    return count",
                "print(popcount(0b101101))",
            ], "Each `x &= x - 1` clears one set bit; the loop runs once per 1-bit.", expect="4"),
            concept("XOR of all elements gives s = a ^ b for the two values that appear once. How do you split the rest into two groups?",
                    ["By whether each value has the bit s & -s set, since a and b differ there", "By sign", "By parity of the index", "By whether the value is greater than s"], 0,
                    "Any set bit of s differs between a and b; pairs still land in the same group and cancel."),
            predict("""
                print([i ^ (i >> 1) for i in range(8)])
                """, ["[0, 1, 3, 2, 6, 7, 5, 4]", "[0, 1, 2, 3, 4, 5, 6, 7]", "[0, 1, 3, 2, 7, 6, 4, 5]", "[0, 2, 3, 1, 6, 7, 5, 4]"], 0,
                    "The Gray code sequence: each neighbour differs from the last in exactly one bit."),
            review("An AI wrote this Java to build a 41-bit mask. What does it hold?", """
                long mask = 1 << 40;
                """, ["256: the shift runs in int, the count wraps to 8, then the result widens to long",
                      "2⁴⁰, as intended", "0, because the bit falls off", "It does not compile"], 0,
                   "Integer literals are int. Write `1L << 40` so the shift happens in 64 bits.", lang="java"),
        ],
        hook=hook(
            "A row of light switches in a hostel corridor: each switch is a bit. A whole floor's on/off state fits in one number, flipping one switch is XOR, and two people flipping the same switch leave it as it was.",
            "XOR cancels pairs; x & (x - 1) drops the lowest 1; a mask is a set.",
        ),
    ),
    topic(
        "algo-ads-ordered", "Ordered sets and maps in practice", "interview", 2, 5, 32,
        covers=[
            "TreeMap/TreeSet, std::map/set/multiset and sortedcontainers: balanced trees with O(log n) operations",
            "Floor, ceiling and range queries in each language",
            "Calendar booking problems: neighbour checks and a counted sweep map",
            "Sliding window median with ordered multisets (or two heaps with lazy deletion)",
            "Contains duplicate III: an ordered window, or buckets in O(n)",
            "What to do in Python without a built-in ordered set",
        ],
        brief=md("""
            - An **ordered set/map** keeps keys sorted under inserts and deletes: O(log n) each. Java `TreeMap`/`TreeSet`, C++ `std::map`/`set`/`multiset` (usually red-black trees).
            - Python has none built in. `sortedcontainers.SortedList` is third-party; otherwise use `bisect` on a list.
            - **Floor/ceiling:** Java `floorKey`, `ceilingKey`, `lowerKey`, `higherKey`; C++ member `lower_bound`, `upper_bound`, then `prev(it)`.
            - **Range:** Java `subMap`/`headMap`/`tailMap`; C++ iterate from `lower_bound(a)` to `upper_bound(b)`.
            - **Calendar booking:** check only the booking just before and just after the new start.
            - **Sliding window median:** two multisets (or heaps with lazy deletion), O(n log k).
            - **Values within t in a window of k:** ask the ordered window for `ceiling(x − t)` and compare with `x + t`.
            - **Trap:** C++ `std::lower_bound(s.begin(), s.end(), x)` on a `set` is O(n). Call `s.lower_bound(x)`.
        """),
        deep=md("""
            ### What they are
            A hash map answers "is x here?" in O(1) but knows nothing about order. An ordered map is a balanced binary search tree (red-black in Java and in the major C++ libraries), so every insert, delete and lookup is O(log n) and you can also ask "what is the nearest key below x?" or "give me all keys between a and b".

            | question | Java `TreeMap` / `TreeSet` | C++ `std::map` / `std::set` | Python |
            |---|---|---|---|
            | largest ≤ x | `floorKey(x)` (null if none) | `it = s.upper_bound(x)`, then `prev(it)` if not `begin()` | `a[bisect_right(a, x) - 1]` |
            | smallest ≥ x | `ceilingKey(x)` | `s.lower_bound(x)` | `a[bisect_left(a, x)]` |
            | strictly < x / > x | `lowerKey`, `higherKey` | `prev(s.lower_bound(x))`, `s.upper_bound(x)` | `bisect_left - 1`, `bisect_right` |
            | keys in [a, b] | `subMap(a, true, b, true)` | `lower_bound(a)` to `upper_bound(b)` | slice between two bisects |
            | min / max | `firstKey`, `lastKey` | `*s.begin()`, `*s.rbegin()` | `a[0]`, `a[-1]` |
            | duplicates | `TreeMap<value, count>` | `std::multiset` | the list allows them |

            Three gotchas:
            - Java's `floorKey` returns `null`, so `int f = map.floorKey(x);` throws `NullPointerException` when there is no floor. Keep it as `Integer` and test.
            - A `TreeSet` with a custom comparator treats `compare == 0` as "same element" and silently drops it. Break ties with a unique id.
            - C++ `multiset::erase(value)` removes **every** copy; `erase(s.find(value))` removes one.

            ### Calendar booking
            Accept a booking [start, end) only if it overlaps no existing one. Existing bookings don't overlap each other, so only two can clash: the one starting at or before `start` and the one starting after it.

            ```python
            from bisect import bisect_right, insort
            class Calendar:
                def __init__(self):
                    self.starts, self.ends = [], {}
                def book(self, s, e):
                    i = bisect_right(self.starts, s)
                    if i > 0 and self.ends[self.starts[i - 1]] > s:          # previous runs past s
                        return False
                    if i < len(self.starts) and self.starts[i] < e:          # next starts before e
                        return False
                    insort(self.starts, s); self.ends[s] = e
                    return True
            ```

            ```java
            TreeMap<Integer, Integer> cal = new TreeMap<>();                  // start -> end
            boolean book(int s, int e) {
                Integer prev = cal.floorKey(s), next = cal.ceilingKey(s);
                if (prev != null && cal.get(prev) > s) return false;
                if (next != null && next < e) return false;
                cal.put(s, e);
                return true;
            }
            ```

            When double bookings are allowed but triple ones are not (or you need the maximum overlap), keep a **counted sweep map**: `+1` at each start, `−1` at each end, and walk the keys in order summing. A running sum of 3 means a triple booking; undo the `+1/−1` and reject. That is O(n) per booking; a segment tree over compressed times brings it to O(log n).

            ### Sliding window median
            Keep the window in two multisets: `lo` (smaller half, may hold one extra) and `hi`. Each step inserts the new value, removes the value leaving the window, and rebalances by moving one extreme across. The median is `max(lo)`, or the average of `max(lo)` and `min(hi)` for even k.

            ```cpp
            std::vector<double> windowMedian(const std::vector<int>& a, int k) {
                std::multiset<int> lo, hi;
                std::vector<double> out;
                for (int i = 0; i < (int)a.size(); i++) {
                    if (lo.empty() || a[i] <= *lo.rbegin()) lo.insert(a[i]); else hi.insert(a[i]);
                    if (i >= k) {
                        auto it = lo.find(a[i - k]);
                        if (it != lo.end()) lo.erase(it); else hi.erase(hi.find(a[i - k]));
                    }
                    while (lo.size() > hi.size() + 1) { hi.insert(*lo.rbegin()); lo.erase(std::prev(lo.end())); }
                    while (hi.size() > lo.size()) { lo.insert(*hi.begin()); hi.erase(hi.begin()); }
                    if (i >= k - 1)
                        out.push_back(k % 2 ? *lo.rbegin() : ((double)*lo.rbegin() + *hi.begin()) / 2);
                }
                return out;
            }
            ```

            O(n log k). The `(double)` cast prevents `int` overflow when adding two large values. In Java, use two `TreeMap<Integer, Integer>` counters or `TreeSet`s of indices ordered by (value, index). In Python, two heaps with **lazy deletion** (remember values to drop and discard them when they reach the top) give the same bound.

            ### Contains duplicate III
            Is there a pair of indices at most k apart whose values differ by at most t? Keep the last k values in an ordered set. For each x, the closest candidate is `ceiling(x − t)`: if it exists and is ≤ x + t, answer yes. Then insert x and drop the value that left the window. O(n log k). Use 64-bit arithmetic for `x − t` and `x + t`.

            An O(n) alternative uses **buckets** of width t + 1: two values in the same bucket always qualify, so each bucket holds at most one value, and you check the bucket and its two neighbours. Bucket ids need floor division (`x // w` in Python, `Math.floorDiv` in Java), or negative values land in the wrong bucket.

            ### Python without an ordered set
            - `bisect.insort` on a list: O(log n) search but O(n) insert. The shift is a fast memory move, so it's fine up to about 10⁵ operations.
            - `sortedcontainers.SortedList` gives roughly O(log n) operations and is available on LeetCode, but not in the standard library or on many contest judges. Ask before relying on it.
            - `heapq` with lazy deletion covers min/max-style needs (window medians, scheduling).
            - For order statistics on known values, a Fenwick tree over compressed values gives rank and k-th smallest in O(log n).

            Use it when: you need the nearest key above or below, sorted iteration under updates, or a window whose min, max or median changes as items come and go.
        """),
        interview=[
            card("When would you choose a TreeMap over a HashMap?",
                 "When you need order: the nearest key below or above a value, keys in a range, or the min and max under updates. You pay O(log n) per operation instead of average O(1).",
                 twists=["Your HashMap solution needs 'the largest key ≤ x' once per query. What changes?"]),
            card("How do you check whether a new meeting overlaps any existing one?",
                 "Keep bookings in an ordered map from start to end. Only the booking with the greatest start ≤ new start and the one with the least start > new start can overlap; check those two. O(log n) per booking.",
                 twists=["Now double bookings are fine but triples aren't. What structure do you use?"]),
            card("How do you compute the median of every window of size k?",
                 "Maintain two balanced halves, as two multisets or two heaps with lazy deletion. Insert the new value, remove the outgoing one, rebalance so the lower half has the extra element, and read the median from the tops. O(n log k).",
                 twists=["Why is re-sorting each window too slow for n = 10⁵, k = 10⁴?"]),
            card("Find whether two indices at most k apart have values within t of each other.",
                 "Slide an ordered set of the last k values; for each x look up ceiling(x - t) and check it is ≤ x + t. O(n log k). Buckets of width t + 1 give O(n).",
                 twists=["Why must bucket ids use floor division for negative values?"]),
            card("Python has no TreeMap. What do you use in an interview?",
                 "bisect on a sorted list (O(n) inserts but fast in practice), heaps with lazy deletion for min/max needs, or sortedcontainers.SortedList if the platform has it. State the trade-off out loud.",
                 twists=["Is `bisect.insort` O(log n)?"], trap=True),
        ],
        checks=[
            predict("""
                TreeMap<Integer, String> slots = new TreeMap<>(Map.of(9, "standup", 11, "review", 14, "demo"));
                System.out.println(slots.floorKey(12) + " " + slots.ceilingKey(12) + " " + slots.headMap(11, true).keySet() + " " + slots.lowerKey(9));
                """, ["11 14 [9, 11] null", "11 14 [9] null", "9 14 [9, 11] null", "11 11 [9, 11] 9"], 0,
                    "floor(12) = 11, ceiling(12) = 14, headMap with inclusive = true keeps 11, and nothing is below 9.", lang="java"),
            predict("""
                std::multiset<int> ms{5, 3, 5, 5, 8};
                ms.erase(ms.find(5));
                std::cout << ms.size() << " ";
                ms.erase(5);
                std::cout << ms.size() << "\\n";
                """, ["4 2", "4 3", "2 2", "3 1"], 0,
                    "erase(iterator) removes one copy; erase(value) removes every remaining 5.", lang="cpp"),
            predict("""
                from bisect import bisect_left, bisect_right
                a = [10, 20, 20, 35, 50]
                def floor(x):
                    i = bisect_right(a, x) - 1
                    return a[i] if i >= 0 else None
                def ceiling(x):
                    i = bisect_left(a, x)
                    return a[i] if i < len(a) else None
                print(floor(20), floor(5), ceiling(21), ceiling(51))
                """, ["20 None 35 None", "10 None 35 None", "20 10 35 50", "20 None 20 None"], 0,
                    "bisect_right − 1 is the last value ≤ x; bisect_left is the first value ≥ x."),
            review("An AI wrote this C++ to find the first value ≥ x in a std::set of 10⁶ prices. What's the problem?", """
                auto it = std::lower_bound(prices.begin(), prices.end(), x);
                """, ["It's O(n): set iterators aren't random access, so std::lower_bound walks; use prices.lower_bound(x)",
                      "It returns the last value ≤ x", "It doesn't compile on a set", "Nothing is wrong"], 0,
                   "The free function needs random-access iterators for O(log n). The member function uses the tree.", lang="cpp"),
            review("An AI wrote this Java. Which input crashes it?", """
                TreeMap<Integer, Integer> cal = new TreeMap<>();
                boolean free(int s, int e) {
                    int prev = cal.floorKey(s);
                    return cal.get(prev) <= s;
                }
                """, ["Any s with no booking at or before it: floorKey returns null and unboxing throws NullPointerException",
                      "Any s larger than every key", "Equal start times", "Nothing crashes"], 0,
                   "Keep the result as Integer and check for null before using it.", lang="java"),
            concept("You need 'smallest key ≥ x' under inserts and deletes in Python on a judge without third-party packages. Which is reasonable?",
                    ["A sorted list with bisect, accepting O(n) inserts that are fast in practice", "A dict, because dicts are ordered",
                     "A set, because sets are sorted", "heapq, because it gives any ceiling in O(log n)"], 0,
                    "Dicts keep insertion order, not sorted order; sets have no order; a heap only exposes its minimum."),
            scenario("A coaching centre books classrooms in [start, end) slots and must reject any booking that overlaps an existing one, thousands of times a day. What do you store?",
                     ["An ordered map from start to end, checking only the neighbours of the new start", "A list scanned in full for every request",
                      "A hash set of start times", "A heap of end times"], 0,
                     "Non-overlapping bookings mean only the previous and next one can clash: two O(log n) lookups."),
            fill("Fill in the overlap test for half-open bookings (prints `[True, False, True, False]`).", """
                booked = []
                def book(s, e):
                    for bs, be in booked:
                        if ____:
                            return False
                    booked.append((s, e))
                    return True
                print([book(10, 20), book(15, 25), book(20, 30), book(5, 11)])
                """, ["bs < e and s < be", "bs <= e and s <= be", "bs < e or s < be", "s == bs"], 0,
                 "[a, b) and [c, d) overlap exactly when a < d and c < b. Touching at 20 is fine.", expect="[True, False, True, False]"),
            predict("""
                def near_dup(nums, k, t):
                    w, buckets = t + 1, {}
                    for i, x in enumerate(nums):
                        b = x // w
                        if b in buckets: return True
                        if b - 1 in buckets and x - buckets[b - 1] <= t: return True
                        if b + 1 in buckets and buckets[b + 1] - x <= t: return True
                        buckets[b] = x
                        if i >= k: del buckets[nums[i - k] // w]
                    return False
                print(near_dup([8, 1, 15, 5], 3, 3), near_dup([8, 1, 15, 5], 2, 3), near_dup([-2, 0], 1, 2))
                """, ["True False True", "True True True", "False False True", "True False False"], 0,
                    "With k = 3, 8 and 5 (indices 0 and 3, difference 3) qualify; with k = 2 no close pair is near enough. -2 and 0 land in neighbouring buckets (floor division) and differ by 2."),
            order("Put the sorted-window median in order (window size 3).", [
                "from bisect import insort, bisect_left; a, k, win, out = [5, 1, 4, 9, 2], 3, [], []",
                "for i, x in enumerate(a):",
                "    insort(win, x)",
                "    if i >= k:",
                "        win.pop(bisect_left(win, a[i - k]))",
                "    if i >= k - 1:",
                "        out.append(win[k // 2])",
                "print(out)",
            ], "Insert the new value, remove the one leaving, then read the middle once the window is full.", expect="[4, 4, 4]"),
            concept("Sliding window median with two multisets: what does each step cost for window size k?",
                    ["O(log k): one insert, one erase and a constant number of moves between halves", "O(k)", "O(k log k)", "O(1)"], 0,
                    "Each tree operation is O(log k), and rebalancing moves at most a couple of elements."),
            predict("""
                std::map<int, std::string> fare{{100, "sleeper"}, {250, "3A"}, {400, "2A"}};
                auto it = fare.upper_bound(300);
                std::cout << std::prev(it)->second << " " << it->second << " " << fare.lower_bound(250)->second << "\\n";
                """, ["3A 2A 3A", "2A 2A 3A", "3A 2A 2A", "sleeper 3A 3A"], 0,
                    "upper_bound(300) is the first key > 300 (400); prev gives the largest ≤ 300 (250). lower_bound(250) finds 250 itself.", lang="cpp"),
        ],
        hook=hook(
            "A railway timetable pinned on the platform wall: trains are listed by departure time, so 'the last train before 6 pm' and 'the next one after' are found by looking just above and below, never by reading the whole board.",
            "Need the neighbour of x, not just x? Use a sorted structure.",
        ),
    ),
]


MEDIA = {
    "algo-ads-trie": [
        diagram(
            "A trie holding car, card, care and dog",
            "One edge per character. Starred nodes end a word. The prefix c-a-r is stored once and shared by three words.",
            [
                box("root", "root", 0, 1, "empty", "muted"),
                box("c", "c", 1, 0, None, "plain"),
                box("a", "a", 2, 0, None, "plain"),
                box("r", "r *", 3, 0, "end: car", "accent"),
                box("d1", "d *", 4, 0, "end: card", "accent"),
                box("e", "e *", 4, 1, "end: care", "accent"),
                box("d2", "d", 1, 2, None, "plain"),
                box("o", "o", 2, 2, None, "plain"),
                box("g", "g *", 3, 2, "end: dog", "accent"),
            ],
            [
                arrow("root", "c"), arrow("c", "a"), arrow("a", "r"), arrow("r", "d1"), arrow("r", "e"),
                arrow("root", "d2"), arrow("d2", "o"), arrow("o", "g"),
            ],
        ),
    ],
    "algo-ads-range": [
        diagram(
            "A segment tree over [5, 2, 7, 1]",
            "Each node stores the sum of its range. A query for [1, 3] uses the leaf for index 1 and the node for [2, 3]: 2 + 8 = 10.",
            [
                box("all", "[0, 3] = 15", 2, 0, "node 1", "name"),
                box("left", "[0, 1] = 7", 1, 1, "node 2", "plain"),
                box("right", "[2, 3] = 8", 3, 1, "node 3, used", "accent"),
                box("a0", "a[0] = 5", 0, 2, None, "object"),
                box("a1", "a[1] = 2", 1, 2, "used", "accent"),
                box("a2", "a[2] = 7", 3, 2, None, "object"),
                box("a3", "a[3] = 1", 4, 2, None, "object"),
            ],
            [
                arrow("all", "left"), arrow("all", "right"),
                arrow("left", "a0"), arrow("left", "a1"), arrow("right", "a2"), arrow("right", "a3"),
            ],
        ),
    ],
    "algo-ads-design": [
        diagram(
            "LRU cache: hash map plus doubly linked list",
            "The map jumps straight to a node; the list keeps recency order. get moves a node behind head; put over capacity removes the node before tail.",
            [
                box("map", "hash map", 2, 0, "key → node", "name"),
                box("head", "head", 0, 1, "sentinel", "muted"),
                box("n3", "key 3", 1, 1, "most recent", "accent"),
                box("n1", "key 1", 2, 1, None, "object"),
                box("n2", "key 2", 3, 1, "least recent: evict", "object"),
                box("tail", "tail", 4, 1, "sentinel", "muted"),
            ],
            [
                arrow("head", "n3"), arrow("n3", "n1"), arrow("n1", "n2"), arrow("n2", "tail"),
                arrow("map", "n3", None, True), arrow("map", "n1", None, True), arrow("map", "n2", None, True),
            ],
        ),
    ],
    "algo-ads-ordered": [
        diagram(
            "Floor and ceiling in an ordered map",
            "Keys 9, 11 and 14 sit in a balanced tree. For x = 12 the search path passes both neighbours: floor is 11, ceiling is 14, each in O(log n).",
            [
                box("k11", "11", 2, 0, "root", "object"),
                box("k9", "9", 1, 1, None, "object"),
                box("k14", "14", 3, 1, None, "object"),
                box("x", "x = 12", 2, 2, "query", "name"),
            ],
            [
                arrow("k11", "k9"), arrow("k11", "k14"),
                arrow("x", "k11", "floor", True), arrow("x", "k14", "ceiling", True),
            ],
        ),
    ],
}
