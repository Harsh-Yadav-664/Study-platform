"""Hashing and string problems: letter counts, grouping, seen-before sets and a minimum window."""
from __future__ import annotations

import random
import string
import textwrap

from plib import code, problem

_JAVA_IO = r"""
static BufferedReader br = new BufferedReader(new InputStreamReader(System.in), 1 << 16);
static StringTokenizer st;

static String next() throws IOException {
    while (st == null || !st.hasMoreTokens()) {
        String line = br.readLine();
        if (line == null) return null;
        st = new StringTokenizer(line);
    }
    return st.nextToken();
}

static int nextInt() throws IOException {
    return Integer.parseInt(next());
}

static long nextLong() throws IOException {
    return Long.parseLong(next());
}
"""


def _py(func: str, main: str) -> str:
    """Leading import lines of the function block move up next to `import sys`."""
    lines = code(func).split("\n")
    head = ["import sys"]
    while lines and lines[0].startswith(("import ", "from ")):
        head.append(lines.pop(0))
    while lines and not lines[0].strip():
        lines.pop(0)
    return "\n".join(head) + "\n\n\n" + "\n".join(lines) + "\n\n" + code(main) + "\n\nmain()\n"


def _cpp(func: str, main: str) -> str:
    return "#include <bits/stdc++.h>\nusing namespace std;\n\n" + code(func) + "\n" + code(main)


def _java(func: str, main: str) -> str:
    body = code(func) + "\n" + code(_JAVA_IO) + "\n" + code(main)
    return "import java.io.*;\nimport java.util.*;\n\npublic class Main {\n" + textwrap.indent(body, "    ") + "}\n"


def _progs(py: tuple[str, str, str], cpp: tuple[str, str, str], java: tuple[str, str, str]) -> dict:
    """Each argument is (stub function, solved function, main). Returns starter and solution programs."""
    out: dict = {"starter": {}, "solution": {}}
    for lang, (stub, sol, main), wrap in (("python", py, _py), ("cpp", cpp, _cpp), ("java", java, _java)):
        out["starter"][lang] = wrap(stub, main)
        out["solution"][lang] = wrap(sol, main)
    return out


def _word(rnd: random.Random, n: int, letters: str = string.ascii_lowercase) -> str:
    return "".join(rnd.choice(letters) for _ in range(n))


# ---------- big tests (fixed seeds) ----------

def _big_anagram_check():
    rnd = random.Random(201)
    a = _word(rnd, 100_000)
    b = list(a)
    rnd.shuffle(b)
    c = list(b)
    c[rnd.randrange(len(c))] = "z" if c[0] != "z" else "y"
    return [f"{a}\n{''.join(b)}", f"{a}\n{''.join(c)}"]


def _big_groups():
    rnd = random.Random(202)
    bases = [_word(rnd, rnd.randint(3, 9), "abcdefgh") for _ in range(3000)]
    words = []
    for _ in range(20_000):
        w = list(rnd.choice(bases))
        rnd.shuffle(w)
        words.append("".join(w))
    return [f"{len(words)}\n" + " ".join(words)]


def _big_stream():
    rnd = random.Random(203)
    s1 = _word(rnd, 100_000)
    s2 = "".join(c * 2 for c in string.ascii_lowercase) * 1900 + "".join(rnd.choice("xyz") for _ in range(1200))
    return [s1, s2[:100_000]]


def _big_consecutive():
    rnd = random.Random(204)
    vals = list(range(-500_000, -500_000 + 9000)) + rnd.sample(range(-10**7, 10**7), 21_000)
    rnd.shuffle(vals)
    return [f"{len(vals)}\n" + " ".join(map(str, vals))]


def _big_iso():
    rnd = random.Random(205)
    a = _word(rnd, 100_000)
    perm = list(string.ascii_lowercase)
    rnd.shuffle(perm)
    b = a.translate(str.maketrans(string.ascii_lowercase, "".join(perm)))
    c = b[:-1] + ("a" if b[-1] != "a" else "b")
    return [f"{a}\n{b}", f"{a}\n{c}"]


def _big_copies():
    rnd = random.Random(206)
    return [f"{_word(rnd, 150_000)}\n{_word(rnd, 60, 'aeioubcd')}", f"{'ab' * 70_000}\n{'ba' * 30_000}"]


def _big_topk():
    rnd = random.Random(207)
    vocab = [_word(rnd, rnd.randint(2, 6)) for _ in range(4000)]
    words = [vocab[min(int(rnd.expovariate(0.002)), 3999)] for _ in range(40_000)]
    return [f"{len(words)} 25\n" + " ".join(words)]


def _big_palin():
    rnd = random.Random(208)
    return [_word(rnd, 100_000, string.ascii_letters), "q" * 99_999]


def _big_window():
    rnd = random.Random(209)
    s1 = _word(rnd, 100_000, "abcdefghij")
    t1 = _word(rnd, 40, "abcdefghij")
    s2 = "a" * 99_000 + _word(rnd, 1000, "bcdefgh")
    t2 = "aaah"
    return [f"{s1}\n{t1}", f"{s2}\n{t2}"]


def _big_rle():
    rnd = random.Random(210)
    runs = 25_000
    counts = [rnd.randint(1, 99_999) for _ in range(runs)]
    enc = "".join(rnd.choice(string.ascii_lowercase) + str(c) for c in counts)
    total = sum(counts)
    q = 10_000
    pos = [rnd.randint(1, total) for _ in range(q - 2)] + [1, total]
    return [f"{enc}\n{q}\n" + " ".join(map(str, pos))]


PROBLEMS = [
    problem(
        id="same-letters-reshuffled",
        title="Same letters, reshuffled?",
        difficulty="easy",
        track="dsa",
        patterns=["hashing", "strings", "counting"],
        related=["algo-hash-basics", "algo-str-basics"],
        statement="""
            Two friends play a word game: one writes a word, the other scrambles its letters and writes a second
            word. Given both words, decide whether the second uses **exactly the same letters, the same number of
            times**, as the first (an anagram). Print `YES` or `NO`.
        """,
        input_format="Two lines, each with one word of lowercase English letters.",
        output_format="Print `YES` if the words are anagrams of each other, otherwise `NO`.",
        constraints=["1 ≤ length of each word ≤ 10^5", "only letters a-z"],
        hints=[
            "Different lengths settle it at once. Otherwise, what has to match between the two words?",
            "Every letter must appear the same number of times in both. Count them.",
            "One array of 26 counters is enough: add 1 for each letter of the first word, subtract 1 for the second, then check that all counters are 0.",
        ],
        approach="""
            Two words are anagrams exactly when every letter occurs **the same number of times** in both. With only
            26 possible letters, a fixed array of 26 counters works as a tiny hash map: increment for each letter of
            the first word, decrement for each letter of the second, and the words match if every counter ends at 0.

            Check the lengths first: if they differ the answer is `NO`, and when they're equal, a zero total in every
            counter can only mean equal counts.

            **O(n) time, O(1) extra space** (26 counters, whatever the length). Sorting both words and comparing also
            works but costs O(n log n). For general Unicode text, replace the array with a hash map from character to
            count; the idea is the same. A common trap is comparing only the *sets* of letters: `aab` and `abb` have
            the same set but are not anagrams.
        """,
        complexity="O(n) time, O(1) extra space",
        **_progs(
            py=(
                r"""
                def same_letters(a: str, b: str) -> bool:
                    # Return True if b uses exactly the same letters as a, the same number of times.
                    return False
                """,
                r"""
                def same_letters(a: str, b: str) -> bool:
                    if len(a) != len(b):
                        return False
                    count = [0] * 26
                    for ch in a:
                        count[ord(ch) - 97] += 1
                    for ch in b:
                        count[ord(ch) - 97] -= 1
                    return not any(count)
                """,
                r"""
                def main() -> None:
                    a, b = sys.stdin.read().split()[:2]
                    print("YES" if same_letters(a, b) else "NO")
                """,
            ),
            cpp=(
                r"""
                // Return true if b uses exactly the same letters as a, the same number of times.
                bool sameLetters(const string& a, const string& b) {
                    return false;
                }
                """,
                r"""
                bool sameLetters(const string& a, const string& b) {
                    if (a.size() != b.size()) return false;
                    array<int, 26> count{};
                    for (char c : a) count[c - 'a']++;
                    for (char c : b) count[c - 'a']--;
                    for (int x : count)
                        if (x != 0) return false;
                    return true;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string a, b;
                    cin >> a >> b;
                    cout << (sameLetters(a, b) ? "YES" : "NO") << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return true if b uses exactly the same letters as a, the same number of times.
                static boolean sameLetters(String a, String b) {
                    return false;
                }
                """,
                r"""
                static boolean sameLetters(String a, String b) {
                    if (a.length() != b.length()) return false;
                    int[] count = new int[26];
                    for (int i = 0; i < a.length(); i++) {
                        count[a.charAt(i) - 'a']++;
                        count[b.charAt(i) - 'a']--;
                    }
                    for (int x : count)
                        if (x != 0) return false;
                    return true;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    String a = next(), b = next();
                    System.out.println(sameLetters(a, b) ? "YES" : "NO");
                }
                """,
            ),
        ),
        tests=[
            "silent\nlisten",
            "aab\nabb",
            "a\na",
            "a\nb",
            "abc\nabcd",
            "racecar\ncarrace",
            "zzzzzz\nzzzzzz",
            "dormitory\ndirtyroom",
            "aabbcc\nabcabd",
        ],
        big=_big_anagram_check,
    ),
    problem(
        id="anagram-families-grouped",
        title="Group words into anagram families",
        difficulty="medium",
        track="dsa",
        patterns=["hashing", "strings", "sorting"],
        related=["algo-hash-patterns"],
        statement="""
            A puzzle magazine has a pile of `n` words and wants to print them as **anagram families**: words with
            exactly the same letters (same counts) belong to one family. The same word may appear more than once in
            the pile; keep every copy.

            So that every solver gets the same page, print the families in a fixed order: inside a family, words in
            dictionary order; families ordered by their first (smallest) word.
        """,
        input_format="The first line has `n`. The next tokens are the `n` words (lowercase letters), separated by spaces or newlines.",
        output_format="""
            Print the number of families on the first line. Then print one family per line: its words separated by
            spaces, in the order described above.
        """,
        constraints=["1 ≤ n ≤ 2·10^4", "1 ≤ word length ≤ 20", "only letters a-z"],
        hints=[
            "Two words are in the same family exactly when they share some *signature* that ignores letter order. What could that be?",
            "Sorting a word's letters gives a signature: `tea`, `eat` and `ate` all become `aet`. Use it as a hash map key.",
            "Map signature → list of words. Afterwards sort each list, then sort the lists by their first word.",
        ],
        approach="""
            Give every word a **canonical key** that is equal for all anagrams and different otherwise. The simplest
            key is the word with its letters sorted (`listen` → `eilnst`). Another is the 26 letter counts written out
            as a string, which avoids the sort and costs O(L) per word. Put each word into a hash map under its key;
            each map value is then one family.

            Why it's correct: two words are anagrams exactly when their sorted letters are identical, so the key
            groups precisely the families.

            The canonical output needs two sorts: each family's words, then the families by their first word. Two
            families can't share a first word, since that word would then have both keys.

            **O(n · L log L)** to build keys, plus sorting the output, about O(n log n · L) in total. Traps: printing
            families in hash-map order (it isn't stable across languages), and dropping repeated words.
        """,
        complexity="O(n·L log L + n log n·L) time, O(n·L) space",
        **_progs(
            py=(
                r"""
                def anagram_families(words: list[str]) -> list[list[str]]:
                    # Return the families: each sorted, and the list ordered by each family's first word.
                    return []
                """,
                r"""
                def anagram_families(words: list[str]) -> list[list[str]]:
                    groups: dict[str, list[str]] = {}
                    for w in words:
                        groups.setdefault("".join(sorted(w)), []).append(w)
                    families = [sorted(g) for g in groups.values()]
                    families.sort(key=lambda g: g[0])
                    return families
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    families = anagram_families(data[1 : 1 + n])
                    out = [str(len(families))] + [" ".join(g) for g in families]
                    print("\n".join(out))
                """,
            ),
            cpp=(
                r"""
                // Return the families: each sorted, and the list ordered by each family's first word.
                vector<vector<string>> anagramFamilies(const vector<string>& words) {
                    return {};
                }
                """,
                r"""
                vector<vector<string>> anagramFamilies(const vector<string>& words) {
                    unordered_map<string, vector<string>> groups;
                    for (const string& w : words) {
                        string key = w;
                        sort(key.begin(), key.end());
                        groups[key].push_back(w);
                    }
                    vector<vector<string>> families;
                    for (auto& [key, g] : groups) {
                        sort(g.begin(), g.end());
                        families.push_back(move(g));
                    }
                    sort(families.begin(), families.end(), [](const auto& x, const auto& y) { return x[0] < y[0]; });
                    return families;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<string> words(n);
                    for (auto& w : words) cin >> w;
                    vector<vector<string>> families = anagramFamilies(words);
                    cout << families.size() << '\n';
                    for (const auto& g : families) {
                        for (size_t i = 0; i < g.size(); i++) cout << g[i] << (i + 1 < g.size() ? ' ' : '\n');
                    }
                }
                """,
            ),
            java=(
                r"""
                // Return the families: each sorted, and the list ordered by each family's first word.
                static List<List<String>> anagramFamilies(String[] words) {
                    return new ArrayList<>();
                }
                """,
                r"""
                static List<List<String>> anagramFamilies(String[] words) {
                    HashMap<String, List<String>> groups = new HashMap<>();
                    for (String w : words) {
                        char[] key = w.toCharArray();
                        Arrays.sort(key);
                        groups.computeIfAbsent(new String(key), k -> new ArrayList<>()).add(w);
                    }
                    List<List<String>> families = new ArrayList<>();
                    for (List<String> g : groups.values()) {
                        Collections.sort(g);
                        families.add(g);
                    }
                    families.sort((x, y) -> x.get(0).compareTo(y.get(0)));
                    return families;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    String[] words = new String[n];
                    for (int i = 0; i < n; i++) words[i] = next();
                    List<List<String>> families = anagramFamilies(words);
                    StringBuilder sb = new StringBuilder();
                    sb.append(families.size()).append('\n');
                    for (List<String> g : families) sb.append(String.join(" ", g)).append('\n');
                    System.out.print(sb);
                }
                """,
            ),
        ),
        tests=[
            "7\nmeat team tame mate seat east teas",
            "5\nloop pool polo loop lop",
            "1\nz",
            "4\nab ba ab ba",
            "3\nabc def ghi",
            "6\nnight thing ghint a a b",
            "5\nstressed desserts dessert tressed rested",
            "4\naabb abab bbaa abba",
        ],
        big=_big_groups,
    ),
    problem(
        id="first-unique-letter-live",
        title="First unrepeated letter, live",
        difficulty="medium",
        track="dsa",
        patterns=["hashing", "strings", "queue"],
        related=["algo-hash-patterns", "algo-sq-basics"],
        statement="""
            A radio quiz reads out a string of letters one at a time. After **each** letter, the scoreboard must show
            the **earliest letter so far that has appeared exactly once**. If every letter heard so far has
            repeated, it shows `#`.

            Print the scoreboard after every letter, as one string with one character per step.
        """,
        input_format="One line with a string `s` of lowercase English letters.",
        output_format="Print one string of length `|s|`: the character shown after each step (`#` if none).",
        constraints=["1 ≤ |s| ≤ 10^5", "only letters a-z"],
        hints=[
            "Scanning the whole prefix after every letter is O(n²). What do you need to remember so each step is cheap?",
            "Keep a count for each letter, and the letters in the order they first arrived. Once a letter's count passes 1, it can never be the answer again.",
            "Use a queue: push each new letter, then pop from the front while the front letter's count is more than 1. The front (if any) is the answer.",
        ],
        approach="""
            Keep `count[c]` for every letter and a **queue** of letters in arrival order. When a letter arrives,
            increase its count and push it. Then, while the letter at the front has a count above 1, pop it: it has
            repeated, and counts never go down, so it can never be the answer again. The front of the queue is now
            the earliest letter seen exactly once, or the queue is empty and the answer is `#`.

            Why it's correct: the queue keeps arrival order, and we only remove letters that are permanently out.
            Letters behind the front may also be repeated, but they're removed once they reach the front, which is
            the only place we look.

            Each letter is pushed once and popped at most once, so the work is **O(n) amortised**, with O(n) queue
            space (O(26) if you push only first arrivals). Trap: recomputing from scratch at every step, which is
            quadratic and too slow for `10^5` letters.
        """,
        complexity="O(n) amortised time, O(n) space",
        **_progs(
            py=(
                r"""
                def live_board(s: str) -> str:
                    # Return a string whose i-th character is the earliest letter seen exactly once in s[0..i], or '#'.
                    return ""
                """,
                r"""
                from collections import deque


                def live_board(s: str) -> str:
                    count = [0] * 26
                    queue: deque[int] = deque()
                    out = []
                    for ch in s:
                        c = ord(ch) - 97
                        count[c] += 1
                        if count[c] == 1:
                            queue.append(c)
                        while queue and count[queue[0]] > 1:
                            queue.popleft()
                        out.append(chr(queue[0] + 97) if queue else "#")
                    return "".join(out)
                """,
                r"""
                def main() -> None:
                    s = sys.stdin.read().split()[0]
                    print(live_board(s))
                """,
            ),
            cpp=(
                r"""
                // Return a string whose i-th character is the earliest letter seen exactly once in s[0..i], or '#'.
                string liveBoard(const string& s) {
                    return "";
                }
                """,
                r"""
                string liveBoard(const string& s) {
                    array<int, 26> count{};
                    deque<int> q;
                    string out;
                    out.reserve(s.size());
                    for (char ch : s) {
                        int c = ch - 'a';
                        if (++count[c] == 1) q.push_back(c);
                        while (!q.empty() && count[q.front()] > 1) q.pop_front();
                        out += q.empty() ? '#' : char('a' + q.front());
                    }
                    return out;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string s;
                    cin >> s;
                    cout << liveBoard(s) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return a string whose i-th character is the earliest letter seen exactly once in s[0..i], or '#'.
                static String liveBoard(String s) {
                    return "";
                }
                """,
                r"""
                static String liveBoard(String s) {
                    int[] count = new int[26];
                    ArrayDeque<Integer> q = new ArrayDeque<>();
                    StringBuilder out = new StringBuilder(s.length());
                    for (int i = 0; i < s.length(); i++) {
                        int c = s.charAt(i) - 'a';
                        if (++count[c] == 1) q.addLast(c);
                        while (!q.isEmpty() && count[q.peekFirst()] > 1) q.pollFirst();
                        out.append(q.isEmpty() ? '#' : (char) ('a' + q.peekFirst()));
                    }
                    return out.toString();
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    System.out.println(liveBoard(next()));
                }
                """,
            ),
        ),
        tests=[
            "aabcbd",
            "xyxyzz",
            "q",
            "pp",
            "abcabc",
            "zzzzza",
            "mississippi",
            "abcdefedcba",
            "kolkata",
        ],
        big=_big_stream,
    ),
    problem(
        id="longest-run-of-roll-numbers",
        title="Longest run of consecutive roll numbers",
        difficulty="medium",
        track="dsa",
        patterns=["hashing", "arrays"],
        related=["algo-hash-patterns"],
        statement="""
            Students hand in exam sheets in random order, each marked with a roll number (some numbers are negative
            after a database migration, and some sheets are duplicates). The teacher wants the length of the
            **longest run of consecutive roll numbers** present, like `41, 42, 43, 44`.

            Print that length in O(n) expected time; sorting is not needed.
        """,
        input_format="The first line has `n`. The second line has `n` integers.",
        output_format="Print the length of the longest set of consecutive integers present.",
        constraints=["1 ≤ n ≤ 10^5", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Sorting solves it in O(n log n). To beat that, put every value in a hash set so \"is x present?\" costs O(1).",
            "Starting a count from every value repeats work. Which values are the only sensible places to *start* counting a run?",
            "Only start at `x` when `x - 1` is not in the set. Then walk `x + 1, x + 2, …` while they're present.",
        ],
        approach="""
            Put all values into a **hash set**, which also removes duplicates. A run of consecutive numbers has
            exactly one start: a value `x` whose `x − 1` is missing. For each such start, walk upwards
            (`x + 1, x + 2, …`) while the next number is in the set, and keep the longest run you find.

            Why it's fast: each value is visited once by the outer loop, and the inner walk only runs from starts,
            so every value is stepped over **at most once in total** by the walks. That gives **O(n) expected time
            and O(n) space**.

            Sorting and counting adjacent steps also works in O(n log n); then remember to skip duplicates rather
            than breaking the run on them.

            Trap: walking from *every* value instead of only from starts, which is O(n²) on input like
            `1, 2, …, n`. Duplicates must not count twice: `5 5 6` has a longest run of 2.
        """,
        complexity="O(n) expected time, O(n) space",
        **_progs(
            py=(
                r"""
                def longest_run(values: list[int]) -> int:
                    # Return the length of the longest run x, x+1, ..., x+k-1 with every number present.
                    return 0
                """,
                r"""
                def longest_run(values: list[int]) -> int:
                    present = set(values)
                    best = 0
                    for x in present:
                        if x - 1 not in present:
                            y = x
                            while y + 1 in present:
                                y += 1
                            best = max(best, y - x + 1)
                    return best
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    values = [int(x) for x in data[1 : 1 + n]]
                    print(longest_run(values))
                """,
            ),
            cpp=(
                r"""
                // Return the length of the longest run x, x+1, ..., x+k-1 with every number present.
                int longestRun(const vector<long long>& values) {
                    return 0;
                }
                """,
                r"""
                int longestRun(const vector<long long>& values) {
                    unordered_set<long long> present(values.begin(), values.end());
                    int best = 0;
                    for (long long x : present) {
                        if (present.count(x - 1)) continue;
                        long long y = x;
                        while (present.count(y + 1)) y++;
                        best = max(best, (int)(y - x + 1));
                    }
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> values(n);
                    for (auto& x : values) cin >> x;
                    cout << longestRun(values) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the length of the longest run x, x+1, ..., x+k-1 with every number present.
                static int longestRun(long[] values) {
                    return 0;
                }
                """,
                r"""
                static int longestRun(long[] values) {
                    HashSet<Long> present = new HashSet<>();
                    for (long v : values) present.add(v);
                    int best = 0;
                    for (long x : present) {
                        if (present.contains(x - 1)) continue;
                        long y = x;
                        while (present.contains(y + 1)) y++;
                        best = Math.max(best, (int) (y - x + 1));
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] values = new long[n];
                    for (int i = 0; i < n; i++) values[i] = nextLong();
                    System.out.println(longestRun(values));
                }
                """,
            ),
        ),
        tests=[
            "8\n43 10 41 44 11 42 90 12",
            "5\n5 5 6 6 5",
            "1\n-7",
            "4\n10 20 30 40",
            "6\n-2 -1 0 1 2 -3",
            "7\n1000000000 999999999 -1000000000 -999999999 0 1 3",
            "9\n9 1 8 2 7 3 6 4 5",
            "6\n3 3 3 3 3 3",
            "10\n100 4 200 1 3 2 101 102 103 104",
        ],
        big=_big_consecutive,
    ),
    problem(
        id="same-shape-letter-codes",
        title="Same pattern, different letters",
        difficulty="easy",
        track="dsa",
        patterns=["hashing", "strings"],
        related=["algo-hash-basics", "algo-str-basics"],
        statement="""
            A spy uses a simple code: every letter of a message is replaced by another letter, the same letter is
            always replaced the same way, and **two different letters never get the same replacement** (a letter may
            also stay as itself).

            Given an original word `a` and a coded word `b` of the same length, decide whether `b` could be a coded
            version of `a`. Print `YES` or `NO`.
        """,
        input_format="Two lines: the word `a` and the word `b`, both lowercase, of equal length.",
        output_format="Print `YES` if a one-to-one letter replacement turns `a` into `b`, otherwise `NO`.",
        constraints=["1 ≤ |a| = |b| ≤ 10^5", "only letters a-z"],
        hints=[
            "Walk both words together. The first time you see a letter of `a`, it fixes what that letter must become.",
            "A map from `a`-letters to `b`-letters catches \"same letter, two replacements\". What catches \"two letters, same replacement\"?",
            "Keep two maps, `a → b` and `b → a`, and check both directions at every position.",
        ],
        approach="""
            The code must be a **one-to-one mapping** between letters. Walk the two words side by side. At position
            `i` with letters `x = a[i]` and `y = b[i]`: if `x` already maps somewhere other than `y`, the same letter
            would need two replacements, so the answer is `NO`. If `y` is already the image of some other letter,
            two letters would share a replacement, also `NO`. Otherwise record `x → y` and `y → x`.

            Why both maps: `ab` → `cc` passes a forward-only check (`a→c`, `b→c`) but isn't one-to-one. The reverse
            map catches that.

            With 26 letters the maps are two small arrays, so the check is **O(n) time, O(1) space**. An equivalent
            trick compares, for every position, the index where each word's letter *first* appeared: the words have
            the same "shape" exactly when those sequences match.

            Trap: checking only one direction, which accepts codes where two letters collapse into one.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def same_shape(a: str, b: str) -> bool:
                    # Return True if a one-to-one letter replacement turns a into b.
                    return False
                """,
                r"""
                def same_shape(a: str, b: str) -> bool:
                    fwd: dict[str, str] = {}
                    back: dict[str, str] = {}
                    for x, y in zip(a, b):
                        if fwd.setdefault(x, y) != y or back.setdefault(y, x) != x:
                            return False
                    return True
                """,
                r"""
                def main() -> None:
                    a, b = sys.stdin.read().split()[:2]
                    print("YES" if same_shape(a, b) else "NO")
                """,
            ),
            cpp=(
                r"""
                // Return true if a one-to-one letter replacement turns a into b.
                bool sameShape(const string& a, const string& b) {
                    return false;
                }
                """,
                r"""
                bool sameShape(const string& a, const string& b) {
                    array<int, 26> fwd, back;
                    fwd.fill(-1);
                    back.fill(-1);
                    for (size_t i = 0; i < a.size(); i++) {
                        int x = a[i] - 'a', y = b[i] - 'a';
                        if (fwd[x] == -1 && back[y] == -1) {
                            fwd[x] = y;
                            back[y] = x;
                        } else if (fwd[x] != y || back[y] != x) {
                            return false;
                        }
                    }
                    return true;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string a, b;
                    cin >> a >> b;
                    cout << (sameShape(a, b) ? "YES" : "NO") << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return true if a one-to-one letter replacement turns a into b.
                static boolean sameShape(String a, String b) {
                    return false;
                }
                """,
                r"""
                static boolean sameShape(String a, String b) {
                    int[] fwd = new int[26], back = new int[26];
                    Arrays.fill(fwd, -1);
                    Arrays.fill(back, -1);
                    for (int i = 0; i < a.length(); i++) {
                        int x = a.charAt(i) - 'a', y = b.charAt(i) - 'a';
                        if (fwd[x] == -1 && back[y] == -1) {
                            fwd[x] = y;
                            back[y] = x;
                        } else if (fwd[x] != y || back[y] != x) {
                            return false;
                        }
                    }
                    return true;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    String a = next(), b = next();
                    System.out.println(sameShape(a, b) ? "YES" : "NO");
                }
                """,
            ),
        ),
        tests=[
            "kitten\nsiwwef",
            "ab\ncc",
            "a\nz",
            "aa\nab",
            "abcd\nabcd",
            "abab\nbaba",
            "abba\nxyyz",
            "banana\nlopopo",
            "hello\nmettu",
        ],
        big=_big_iso,
    ),
    problem(
        id="note-copies-from-clippings",
        title="How many notes from the clippings?",
        difficulty="easy",
        track="dsa",
        patterns=["hashing", "strings", "counting"],
        related=["algo-hash-basics"],
        statement="""
            For a class project, Meera cuts single letters out of old newspapers. She has a pile of clippings (one
            letter each) and wants to paste the same short note on as many posters as possible. Each clipping can be
            used only once.

            Given the letters in the pile and the note, print the **largest number of complete copies** of the note
            she can make (possibly `0`).
        """,
        input_format="Two lines: the pile of letters, then the note. Both are lowercase words with no spaces.",
        output_format="Print one integer: the maximum number of full copies of the note.",
        constraints=["1 ≤ pile length ≤ 2·10^5", "1 ≤ note length ≤ 10^5", "only letters a-z"],
        hints=[
            "Only the number of each letter matters, not where it sits in the pile.",
            "If the note needs `need[c]` copies of letter `c` and the pile has `have[c]`, how many notes can letter `c` alone support?",
            "Answer = the minimum of `have[c] // need[c]` over the letters the note uses.",
        ],
        approach="""
            Positions don't matter, only **counts**. Count each letter in the pile (`have`) and in the note (`need`)
            with two arrays of 26. Letter `c` alone allows `have[c] // need[c]` copies, and every letter of the note
            must be available for every copy, so the answer is the **minimum of that ratio** over all letters with
            `need[c] > 0`.

            The yes/no version of this problem (can you make the note once?) is the special case "answer ≥ 1":
            check `have[c] ≥ need[c]` for every letter.

            **O(P + N) time, O(1) space** for the 26 counters. Traps: dividing by zero for letters the note doesn't
            use (skip them), and trying to "cut out" letters one at a time with string deletions, which is slow and
            easy to get wrong.
        """,
        complexity="O(P + N) time, O(1) space",
        **_progs(
            py=(
                r"""
                def note_copies(pile: str, note: str) -> int:
                    # Return how many complete copies of note can be made from the letters in pile.
                    return 0
                """,
                r"""
                def note_copies(pile: str, note: str) -> int:
                    have = [0] * 26
                    need = [0] * 26
                    for ch in pile:
                        have[ord(ch) - 97] += 1
                    for ch in note:
                        need[ord(ch) - 97] += 1
                    return min(have[c] // need[c] for c in range(26) if need[c])
                """,
                r"""
                def main() -> None:
                    pile, note = sys.stdin.read().split()[:2]
                    print(note_copies(pile, note))
                """,
            ),
            cpp=(
                r"""
                // Return how many complete copies of note can be made from the letters in pile.
                long long noteCopies(const string& pile, const string& note) {
                    return 0;
                }
                """,
                r"""
                long long noteCopies(const string& pile, const string& note) {
                    array<long long, 26> have{}, need{};
                    for (char c : pile) have[c - 'a']++;
                    for (char c : note) need[c - 'a']++;
                    long long best = LLONG_MAX;
                    for (int c = 0; c < 26; c++)
                        if (need[c] > 0) best = min(best, have[c] / need[c]);
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string pile, note;
                    cin >> pile >> note;
                    cout << noteCopies(pile, note) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return how many complete copies of note can be made from the letters in pile.
                static long noteCopies(String pile, String note) {
                    return 0;
                }
                """,
                r"""
                static long noteCopies(String pile, String note) {
                    long[] have = new long[26], need = new long[26];
                    for (int i = 0; i < pile.length(); i++) have[pile.charAt(i) - 'a']++;
                    for (int i = 0; i < note.length(); i++) need[note.charAt(i) - 'a']++;
                    long best = Long.MAX_VALUE;
                    for (int c = 0; c < 26; c++)
                        if (need[c] > 0) best = Math.min(best, have[c] / need[c]);
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    String pile = next(), note = next();
                    System.out.println(noteCopies(pile, note));
                }
                """,
            ),
        ),
        tests=[
            "hpleloelhhlo\nhello",
            "abcdef\ngift",
            "a\na",
            "aaaaaaa\naa",
            "zz\nzzz",
            "nnaaabbb\nbanana",
            "thequickbrownfoxjumpsoverthelazydog\nthe",
            "xyzxyzxyzxyz\nzyx",
        ],
        big=_big_copies,
    ),
    problem(
        id="most-said-words-top-k",
        title="The k most used words",
        difficulty="medium",
        track="dsa",
        patterns=["hashing", "sorting", "heap", "strings"],
        related=["algo-hash-patterns", "algo-heap-patterns"],
        statement="""
            A speech-writing coach records every word a student says in a practice talk and wants the student's
            **`k` most used words**. Words used more often come first; words used equally often are listed in
            dictionary order.

            There are always at least `k` different words. Print the `k` words.
        """,
        input_format="The first line has `n` and `k`. The next tokens are the `n` words (lowercase letters).",
        output_format="Print the `k` words on one line, most used first, ties in dictionary order.",
        constraints=["1 ≤ n ≤ 10^5", "1 ≤ k ≤ number of distinct words", "1 ≤ word length ≤ 15"],
        hints=[
            "First you need each word's count. Which structure gives you that in one pass?",
            "Then order the distinct words by a pair: count (higher first), then the word itself (smaller first).",
            "Sorting all distinct words by `(-count, word)` and taking the first `k` works. A size-`k` heap brings it to O(d log k).",
        ],
        approach="""
            Two steps. First **count** with a hash map: word → number of uses, one pass over the `n` words.

            Then **rank** the `d` distinct words with a combined key: higher count first, and for equal counts the
            smaller word first. In Python that's sorting by `(-count, word)`. In C++ and Java, write a comparator
            that compares counts first and words second. Take the first `k`.

            Sorting costs **O(d log d)** after O(n) counting. If `k` is much smaller than `d`, a **min-heap of size
            `k`** (whose top is the *worst* of the current best `k`) brings it to O(d log k); the heap's comparator
            is the exact reverse of the ranking, which is a common place for bugs.

            Traps: breaking ties the wrong way round (dictionary order means smaller words first), and printing the
            heap's contents without reversing them at the end.
        """,
        complexity="O(n + d log d) time, O(d) space",
        **_progs(
            py=(
                r"""
                def top_words(words: list[str], k: int) -> list[str]:
                    # Return the k most used words: higher count first, ties in dictionary order.
                    return []
                """,
                r"""
                def top_words(words: list[str], k: int) -> list[str]:
                    count: dict[str, int] = {}
                    for w in words:
                        count[w] = count.get(w, 0) + 1
                    ranked = sorted(count, key=lambda w: (-count[w], w))
                    return ranked[:k]
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.read().split()
                    n, k = int(data[0]), int(data[1])
                    print(" ".join(top_words(data[2 : 2 + n], k)))
                """,
            ),
            cpp=(
                r"""
                // Return the k most used words: higher count first, ties in dictionary order.
                vector<string> topWords(const vector<string>& words, int k) {
                    return {};
                }
                """,
                r"""
                vector<string> topWords(const vector<string>& words, int k) {
                    unordered_map<string, int> count;
                    for (const string& w : words) count[w]++;
                    vector<pair<int, string>> ranked;
                    ranked.reserve(count.size());
                    for (auto& [w, c] : count) ranked.push_back({-c, w});
                    sort(ranked.begin(), ranked.end());
                    vector<string> out;
                    for (int i = 0; i < k; i++) out.push_back(ranked[i].second);
                    return out;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<string> words(n);
                    for (auto& w : words) cin >> w;
                    vector<string> out = topWords(words, k);
                    for (size_t i = 0; i < out.size(); i++) cout << out[i] << (i + 1 < out.size() ? ' ' : '\n');
                }
                """,
            ),
            java=(
                r"""
                // Return the k most used words: higher count first, ties in dictionary order.
                static List<String> topWords(String[] words, int k) {
                    return new ArrayList<>();
                }
                """,
                r"""
                static List<String> topWords(String[] words, int k) {
                    HashMap<String, Integer> count = new HashMap<>();
                    for (String w : words) count.merge(w, 1, Integer::sum);
                    List<String> ranked = new ArrayList<>(count.keySet());
                    ranked.sort((x, y) -> {
                        int cx = count.get(x), cy = count.get(y);
                        return cx != cy ? Integer.compare(cy, cx) : x.compareTo(y);
                    });
                    return ranked.subList(0, k);
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt(), k = nextInt();
                    String[] words = new String[n];
                    for (int i = 0; i < n; i++) words[i] = next();
                    System.out.println(String.join(" ", topWords(words, k)));
                }
                """,
            ),
        ),
        tests=[
            "10 2\nso basically we so like basically so we like um",
            "6 3\nchai coffee lassi coffee chai juice",
            "1 1\nnamaste",
            "4 4\nd c b a",
            "5 1\nb a b a c",
            "8 2\nzz zz zz y y y x x",
            "7 3\nrun ran run runs ran run rung",
            "9 2\ncat cat dog dog emu emu ant ant bee",
        ],
        big=_big_topk,
    ),
    problem(
        id="longest-palindrome-from-tiles",
        title="Longest palindrome from letter tiles",
        difficulty="easy",
        track="dsa",
        patterns=["hashing", "greedy", "strings", "counting"],
        related=["algo-hash-basics"],
        statement="""
            A word game gives you a bag of letter tiles. Capital and small letters are **different** tiles (`A` is
            not `a`). You may use any of the tiles, each at most once, and arrange them in any order.

            Print the length of the **longest palindrome** you can build.
        """,
        input_format="One line with a string of English letters (upper and lower case): the tiles in the bag.",
        output_format="Print the length of the longest palindrome you can arrange.",
        constraints=["1 ≤ number of tiles ≤ 10^5", "letters a-z and A-Z only"],
        hints=[
            "In a palindrome, letters pair up around the centre. How many letters can be unpaired?",
            "Every letter can contribute an even number of tiles. At most one letter, in the middle, may contribute one extra.",
            "Add `count // 2 * 2` for every letter, then add 1 if any count was odd.",
        ],
        approach="""
            A palindrome reads the same both ways, so letters sit in **mirror pairs**, plus at most one lone letter
            in the middle. That gives a greedy rule: from each letter with count `c`, use `c // 2 * 2` tiles (all of
            its pairs). If any letter has an odd count, one leftover tile can sit in the centre, so add 1.

            Why it's optimal: no palindrome can use more than `c // 2 * 2` tiles of a letter outside the centre, and
            only one centre exists. The construction reaches that bound: put one tile of each pair on the left half,
            the mirror on the right, and an odd leftover in the middle.

            Count with an array of 52 (or 128 by character code). **O(n) time, O(1) space.**

            Traps: adding 1 for *every* odd letter instead of once, and treating `A` and `a` as the same tile.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def longest_palindrome(tiles: str) -> int:
                    # Return the length of the longest palindrome that can be built from the tiles.
                    return 0
                """,
                r"""
                def longest_palindrome(tiles: str) -> int:
                    count: dict[str, int] = {}
                    for ch in tiles:
                        count[ch] = count.get(ch, 0) + 1
                    pairs = sum(c // 2 * 2 for c in count.values())
                    has_odd = any(c % 2 for c in count.values())
                    return pairs + (1 if has_odd else 0)
                """,
                r"""
                def main() -> None:
                    print(longest_palindrome(sys.stdin.read().split()[0]))
                """,
            ),
            cpp=(
                r"""
                // Return the length of the longest palindrome that can be built from the tiles.
                long long longestPalindrome(const string& tiles) {
                    return 0;
                }
                """,
                r"""
                long long longestPalindrome(const string& tiles) {
                    array<long long, 128> count{};
                    for (unsigned char c : tiles) count[c]++;
                    long long total = 0;
                    bool odd = false;
                    for (long long c : count) {
                        total += c / 2 * 2;
                        if (c % 2) odd = true;
                    }
                    return total + (odd ? 1 : 0);
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string tiles;
                    cin >> tiles;
                    cout << longestPalindrome(tiles) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the length of the longest palindrome that can be built from the tiles.
                static long longestPalindrome(String tiles) {
                    return 0;
                }
                """,
                r"""
                static long longestPalindrome(String tiles) {
                    long[] count = new long[128];
                    for (int i = 0; i < tiles.length(); i++) count[tiles.charAt(i)]++;
                    long total = 0;
                    boolean odd = false;
                    for (long c : count) {
                        total += c / 2 * 2;
                        if (c % 2 == 1) odd = true;
                    }
                    return total + (odd ? 1 : 0);
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    System.out.println(longestPalindrome(next()));
                }
                """,
            ),
        ),
        tests=[
            "aabbbcD",
            "Aa",
            "z",
            "zzzz",
            "abcdef",
            "aaaBBBccc",
            "MalayalaM",
            "xXxXyY",
            "qqqqqqq",
        ],
        big=_big_palin,
    ),
    problem(
        id="shortest-window-with-all-letters",
        title="Shortest window that holds every needed letter",
        difficulty="hard",
        track="dsa",
        patterns=["sliding-window", "hashing", "strings", "two-pointers"],
        related=["algo-arr-sliding-window", "algo-hash-patterns"],
        statement="""
            A printing press has a long ribbon of letters `s`. A customer wants a stamp made from **one contiguous
            piece** of the ribbon that contains every letter of their word `t`, **with repeats** (if `t` has two
            `a`s, the piece needs at least two `a`s). Extra letters in the piece are fine.

            Print the **shortest** such piece. If several pieces have the same shortest length, print the one that
            starts furthest left. If no piece works, print `-1`.
        """,
        input_format="Two lines: the ribbon `s`, then the word `t`. Both are lowercase letters only.",
        output_format="Print the shortest valid piece of `s`, or `-1`.",
        constraints=["1 ≤ |s|, |t| ≤ 10^5", "only letters a-z"],
        hints=[
            "If a window `s[l..r]` contains everything, so does any bigger window around it. For each right end, you only care about the largest left end that still works.",
            "Grow the window to the right until it covers `t`, then shrink it from the left as long as it still covers `t`, recording the length each time.",
            "Keep `need[c]` (how many more of letter `c` the window still needs) and one counter `missing` of letters still needed overall, so the \"does it cover?\" check is O(1).",
        ],
        approach="""
            Use a **variable-size sliding window** with two pointers. Start with `need[c]` = count of `c` in `t`
            and `missing = |t|`. Move the right end `r` over `s`: if `need[s[r]] > 0` this letter was still
            needed, so `missing` drops; then decrement `need[s[r]]` (it may go negative, meaning a spare copy).

            Whenever `missing == 0`, the window covers `t`. Record it if it's strictly shorter than the best, then
            shrink from the left: give back `s[l]` (`need[s[l]] += 1`); if that makes `need` positive, the window
            lost a required letter, `missing` rises and shrinking stops.

            Why it's correct: for each `r`, shrinking stops at the largest `l` that still covers `t`, which is the
            best window ending at `r`. Recording only *strictly* shorter windows keeps the leftmost of the shortest,
            because windows are found in increasing order of `r` (and so of `l`).

            Each pointer moves at most `|s|` times: **O(|s| + |t|) time, O(1) space** (26 counters). Traps:
            ignoring repeated letters in `t`, and re-checking all 26 counts at every step, which still passes here
            but doesn't scale to bigger alphabets.
        """,
        complexity="O(|s| + |t|) time, O(1) space",
        **_progs(
            py=(
                r"""
                def shortest_window(s: str, t: str) -> str:
                    # Return the shortest (then leftmost) piece of s containing all letters of t with repeats, or "-1".
                    return "-1"
                """,
                r"""
                def shortest_window(s: str, t: str) -> str:
                    need = [0] * 26
                    for ch in t:
                        need[ord(ch) - 97] += 1
                    missing = len(t)
                    best_len, best_l = len(s) + 1, 0
                    l = 0
                    for r, ch in enumerate(s):
                        c = ord(ch) - 97
                        if need[c] > 0:
                            missing -= 1
                        need[c] -= 1
                        while missing == 0:
                            if r - l + 1 < best_len:
                                best_len, best_l = r - l + 1, l
                            lc = ord(s[l]) - 97
                            need[lc] += 1
                            if need[lc] > 0:
                                missing += 1
                            l += 1
                    return s[best_l : best_l + best_len] if best_len <= len(s) else "-1"
                """,
                r"""
                def main() -> None:
                    s, t = sys.stdin.read().split()[:2]
                    print(shortest_window(s, t))
                """,
            ),
            cpp=(
                r"""
                // Return the shortest (then leftmost) piece of s containing all letters of t with repeats, or "-1".
                string shortestWindow(const string& s, const string& t) {
                    return "-1";
                }
                """,
                r"""
                string shortestWindow(const string& s, const string& t) {
                    array<int, 26> need{};
                    for (char c : t) need[c - 'a']++;
                    int missing = t.size();
                    int n = s.size(), bestLen = n + 1, bestL = 0;
                    for (int l = 0, r = 0; r < n; r++) {
                        int c = s[r] - 'a';
                        if (need[c] > 0) missing--;
                        need[c]--;
                        while (missing == 0) {
                            if (r - l + 1 < bestLen) bestLen = r - l + 1, bestL = l;
                            int lc = s[l++] - 'a';
                            if (++need[lc] > 0) missing++;
                        }
                    }
                    return bestLen <= n ? s.substr(bestL, bestLen) : "-1";
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string s, t;
                    cin >> s >> t;
                    cout << shortestWindow(s, t) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the shortest (then leftmost) piece of s containing all letters of t with repeats, or "-1".
                static String shortestWindow(String s, String t) {
                    return "-1";
                }
                """,
                r"""
                static String shortestWindow(String s, String t) {
                    int[] need = new int[26];
                    for (int i = 0; i < t.length(); i++) need[t.charAt(i) - 'a']++;
                    int missing = t.length();
                    int n = s.length(), bestLen = n + 1, bestL = 0;
                    for (int l = 0, r = 0; r < n; r++) {
                        int c = s.charAt(r) - 'a';
                        if (need[c] > 0) missing--;
                        need[c]--;
                        while (missing == 0) {
                            if (r - l + 1 < bestLen) {
                                bestLen = r - l + 1;
                                bestL = l;
                            }
                            int lc = s.charAt(l++) - 'a';
                            if (++need[lc] > 0) missing++;
                        }
                    }
                    return bestLen <= n ? s.substring(bestL, bestL + bestLen) : "-1";
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    String s = next(), t = next();
                    System.out.println(shortestWindow(s, t));
                }
                """,
            ),
        ),
        tests=[
            "xbanyacbnax\nabc",
            "mumbai\nmm",
            "a\na",
            "a\nb",
            "ab\nabc",
            "abcabc\ncba",
            "aaabaaab\naab",
            "zyxwvzyx\nxyz",
            "pqrspqrs\nsp",
            "kkkkk\nkkkkk",
        ],
        big=_big_window,
    ),
    problem(
        id="compressed-label-char-lookup",
        title="Look up letters in a compressed label",
        difficulty="medium",
        track="dsa",
        patterns=["strings", "prefix-sums", "binary-search"],
        related=["algo-str-basics", "algo-arr-prefix"],
        statement="""
            A warehouse prints very long shelf labels in **run-length** form: each run is a letter followed by how
            many times it repeats, so `a3b1c2` means `aaabcc`. Some labels would be billions of letters long if
            written out.

            Given one compressed label and `q` positions (1-based), print the letter at each position **without
            expanding the label**.
        """,
        input_format="""
            The first line has the compressed label: runs of one lowercase letter followed by a positive count
            (no leading zeros). The second line has `q`. The third line has `q` positions.
        """,
        output_format="Print one line with `q` characters: the letter at each asked position, in order.",
        constraints=[
            "1 ≤ number of runs ≤ 10^5, each count between 1 and 10^9",
            "1 ≤ q ≤ 10^5",
            "1 ≤ position ≤ total length (the total can reach 10^14, use 64-bit)",
        ],
        hints=[
            "First decode the label into a list of `(letter, count)` runs. Parse the count digit by digit, since it can have many digits.",
            "If you know where each run *ends* in the full label, finding the run that holds position `p` is a search question.",
            "Build prefix sums of the counts (`end[i]` = last position covered by run `i`) and binary search for the first `end[i] ≥ p`.",
        ],
        approach="""
            Parsing: walk the label; a letter starts a new run, and the digits after it build the count
            (`count = count * 10 + digit`). Store the letters and a running **prefix sum** of counts, so `end[i]`
            is the position of the last letter of run `i` in the expanded label. The `end` array is strictly
            increasing.

            For a position `p`, the answer lies in the first run with `end[i] ≥ p`. That's a **lower-bound binary
            search** (`bisect_left` in Python, `lower_bound` in C++, a hand-written search in Java).

            Expanding the label would need up to `10^14` characters, which is impossible. With prefix sums, the
            work is **O(L) to parse plus O(log R) per query**, with O(R) memory for `R` runs.

            Traps: counts with several digits (`b12` is twelve `b`s, not `b1` then a stray `2`), using 32-bit sums
            (the total overflows), and an off-by-one between 0-based and 1-based positions.
        """,
        complexity="O(L + q log R) time, O(R) space",
        **_progs(
            py=(
                r"""
                def letters_at(label: str, positions: list[int]) -> str:
                    # Return the letters at the given 1-based positions of the expanded label, as one string.
                    return ""
                """,
                r"""
                from bisect import bisect_left


                def letters_at(label: str, positions: list[int]) -> str:
                    letters: list[str] = []
                    ends: list[int] = []
                    total = 0
                    i = 0
                    while i < len(label):
                        letter = label[i]
                        i += 1
                        count = 0
                        while i < len(label) and label[i].isdigit():
                            count = count * 10 + ord(label[i]) - 48
                            i += 1
                        total += count
                        letters.append(letter)
                        ends.append(total)
                    return "".join(letters[bisect_left(ends, p)] for p in positions)
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.read().split()
                    label, q = data[0], int(data[1])
                    positions = [int(x) for x in data[2 : 2 + q]]
                    print(letters_at(label, positions))
                """,
            ),
            cpp=(
                r"""
                // Return the letters at the given 1-based positions of the expanded label, as one string.
                string lettersAt(const string& label, const vector<long long>& positions) {
                    return "";
                }
                """,
                r"""
                string lettersAt(const string& label, const vector<long long>& positions) {
                    vector<char> letters;
                    vector<long long> ends;
                    long long total = 0;
                    size_t i = 0;
                    while (i < label.size()) {
                        char letter = label[i++];
                        long long count = 0;
                        while (i < label.size() && isdigit((unsigned char)label[i])) count = count * 10 + (label[i++] - '0');
                        total += count;
                        letters.push_back(letter);
                        ends.push_back(total);
                    }
                    string out;
                    out.reserve(positions.size());
                    for (long long p : positions) out += letters[lower_bound(ends.begin(), ends.end(), p) - ends.begin()];
                    return out;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string label;
                    int q;
                    cin >> label >> q;
                    vector<long long> positions(q);
                    for (auto& p : positions) cin >> p;
                    cout << lettersAt(label, positions) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the letters at the given 1-based positions of the expanded label, as one string.
                static String lettersAt(String label, long[] positions) {
                    return "";
                }
                """,
                r"""
                static String lettersAt(String label, long[] positions) {
                    int len = label.length();
                    char[] letters = new char[len];
                    long[] ends = new long[len];
                    int runs = 0;
                    long total = 0;
                    int i = 0;
                    while (i < len) {
                        char letter = label.charAt(i++);
                        long count = 0;
                        while (i < len && Character.isDigit(label.charAt(i))) count = count * 10 + (label.charAt(i++) - '0');
                        total += count;
                        letters[runs] = letter;
                        ends[runs++] = total;
                    }
                    StringBuilder out = new StringBuilder(positions.length);
                    for (long p : positions) {
                        int lo = 0, hi = runs - 1;
                        while (lo < hi) {
                            int mid = (lo + hi) >>> 1;
                            if (ends[mid] >= p) hi = mid;
                            else lo = mid + 1;
                        }
                        out.append(letters[lo]);
                    }
                    return out.toString();
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    String label = next();
                    int q = nextInt();
                    long[] positions = new long[q];
                    for (int i = 0; i < q; i++) positions[i] = nextLong();
                    System.out.println(lettersAt(label, positions));
                }
                """,
            ),
        ),
        tests=[
            "a3b1c2\n6\n1 2 3 4 5 6",
            "x12y1000000000z5\n4\n12 13 1000000012 1000000013",
            "k1\n1\n1",
            "p7\n3\n7 1 4",
            "a1b1a1b1\n4\n4 3 2 1",
            "m1000000000n1000000000o1000000000\n3\n3000000000 2000000000 2000000001",
            "q10r10\n5\n10 11 20 1 15",
            "a2a3b1\n3\n5 6 2",
        ],
        big=_big_rle,
    ),
]
