"""Heap, priority-queue and interval problems (DSA track)."""
from __future__ import annotations

import random
from textwrap import dedent, indent

from plib import problem

# ---------------------------------------------------------------- shared program pieces

JAVA_READER = '''
static BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
static StringTokenizer st;

static String next() throws IOException {
    while (st == null || !st.hasMoreTokens()) st = new StringTokenizer(br.readLine());
    return st.nextToken();
}

static int nextInt() throws IOException {
    return Integer.parseInt(next());
}
'''


def _d(s: str) -> str:
    return dedent(s).strip("\n")


def py(imports: str, func: str, main: str) -> str:
    return _d(imports) + "\n\n\n" + _d(func) + "\n\n\n" + _d(main) + "\n\n\nmain()\n"


def cpp(func: str, main: str) -> str:
    return "#include <bits/stdc++.h>\nusing namespace std;\n\n" + _d(func) + "\n\n" + _d(main) + "\n"


def java(func: str, main: str) -> str:
    body = _d(JAVA_READER) + "\n\n" + _d(func) + "\n\n" + _d(main)
    return "import java.io.*;\nimport java.util.*;\n\npublic class Main {\n" + indent(body, "    ") + "\n}\n"


def langs(imports: str, fs: dict, fsol: dict, mains: dict) -> tuple[dict, dict]:
    """fs / fsol: starter and solved function per language; mains: the shared reading/printing part."""
    def build(f):
        return {"python": py(imports, f["python"], mains["python"]),
                "cpp": cpp(f["cpp"], mains["cpp"]),
                "java": java(f["java"], mains["java"])}
    return build(fs), build(fsol)


def _intervals(pairs) -> str:
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


# ---------------------------------------------------------------- 1. k-th largest

_kl_s, _kl_sol = langs(
    "import sys\nimport heapq",
    {
        "python": """
            def solve(nums: list[int], k: int) -> int:
                # Return the k-th largest value (duplicates count separately; k = 1 is the maximum).
                return 0
        """,
        "cpp": """
            // Return the k-th largest value (duplicates count separately; k = 1 is the maximum).
            int solve(const vector<int>& nums, int k) {
                return 0;
            }
        """,
        "java": """
            // Return the k-th largest value (duplicates count separately; k = 1 is the maximum).
            static int solve(int[] nums, int k) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(nums: list[int], k: int) -> int:
                # Keep the k largest values seen so far in a min-heap; its top is the k-th largest.
                heap = nums[:k]
                heapq.heapify(heap)
                for x in nums[k:]:
                    if x > heap[0]:
                        heapq.heapreplace(heap, x)
                return heap[0]
        """,
        "cpp": """
            int solve(const vector<int>& nums, int k) {
                // Keep the k largest values seen so far in a min-heap; its top is the k-th largest.
                priority_queue<int, vector<int>, greater<int>> heap;
                for (int x : nums) {
                    if ((int)heap.size() < k) heap.push(x);
                    else if (x > heap.top()) {
                        heap.pop();
                        heap.push(x);
                    }
                }
                return heap.top();
            }
        """,
        "java": """
            static int solve(int[] nums, int k) {
                // Keep the k largest values seen so far in a min-heap; its top is the k-th largest.
                PriorityQueue<Integer> heap = new PriorityQueue<>();
                for (int x : nums) {
                    if (heap.size() < k) heap.add(x);
                    else if (x > heap.peek()) {
                        heap.poll();
                        heap.add(x);
                    }
                }
                return heap.peek();
            }
        """,
    },
    {
        "python": """
            def main() -> None:
                data = sys.stdin.read().split()
                n, k = int(data[0]), int(data[1])
                nums = [int(x) for x in data[2 : 2 + n]]
                print(solve(nums, k))
        """,
        "cpp": """
            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int n, k;
                cin >> n >> k;
                vector<int> nums(n);
                for (auto& x : nums) cin >> x;
                cout << solve(nums, k) << '\\n';
            }
        """,
        "java": """
            public static void main(String[] args) throws IOException {
                int n = nextInt(), k = nextInt();
                int[] nums = new int[n];
                for (int i = 0; i < n; i++) nums[i] = nextInt();
                System.out.println(solve(nums, k));
            }
        """,
    },
)


def _kl_big():
    rnd = random.Random(801)
    n = 30_000
    a = [rnd.randint(-10**6, 10**6) for _ in range(n)]
    b = sorted(rnd.randint(1, 10**5) for _ in range(n))
    return [f"{n} 15000\n{' '.join(map(str, a))}", f"{n} 29000\n{' '.join(map(str, b))}"]


# ---------------------------------------------------------------- 2. merge k sorted lists

_mk_s, _mk_sol = langs(
    "import sys\nimport heapq",
    {
        "python": """
            class ListNode:
                def __init__(self, val: int):
                    self.val = val
                    self.next: "ListNode | None" = None


            def solve(heads: list["ListNode | None"]) -> "ListNode | None":
                # Return the head of one sorted list holding every node (None if all lists are empty).
                return None
        """,
        "cpp": """
            struct ListNode {
                int val;
                ListNode* next = nullptr;
                explicit ListNode(int v) : val(v) {}
            };

            // Return the head of one sorted list holding every node (nullptr if all lists are empty).
            ListNode* solve(vector<ListNode*>& heads) {
                return nullptr;
            }
        """,
        "java": """
            static class ListNode {
                int val;
                ListNode next;

                ListNode(int v) {
                    val = v;
                }
            }

            // Return the head of one sorted list holding every node (null if all lists are empty).
            static ListNode solve(ListNode[] heads) {
                return null;
            }
        """,
    },
    {
        "python": """
            class ListNode:
                def __init__(self, val: int):
                    self.val = val
                    self.next: "ListNode | None" = None


            def solve(heads: list["ListNode | None"]) -> "ListNode | None":
                # The heap holds the current front node of every list; the list index breaks ties.
                heap = [(h.val, i, h) for i, h in enumerate(heads) if h]
                heapq.heapify(heap)
                dummy = tail = ListNode(0)
                while heap:
                    _, i, node = heapq.heappop(heap)
                    tail.next = node
                    tail = node
                    if node.next:
                        heapq.heappush(heap, (node.next.val, i, node.next))
                return dummy.next
        """,
        "cpp": """
            struct ListNode {
                int val;
                ListNode* next = nullptr;
                explicit ListNode(int v) : val(v) {}
            };

            ListNode* solve(vector<ListNode*>& heads) {
                // The heap holds the current front node of every list.
                auto cmp = [](ListNode* a, ListNode* b) { return a->val > b->val; };
                priority_queue<ListNode*, vector<ListNode*>, decltype(cmp)> heap(cmp);
                for (ListNode* h : heads)
                    if (h) heap.push(h);
                ListNode dummy(0);
                ListNode* tail = &dummy;
                while (!heap.empty()) {
                    ListNode* node = heap.top();
                    heap.pop();
                    tail->next = node;
                    tail = node;
                    if (node->next) heap.push(node->next);
                }
                return dummy.next;
            }
        """,
        "java": """
            static class ListNode {
                int val;
                ListNode next;

                ListNode(int v) {
                    val = v;
                }
            }

            static ListNode solve(ListNode[] heads) {
                // The heap holds the current front node of every list.
                PriorityQueue<ListNode> heap = new PriorityQueue<>((a, b) -> Integer.compare(a.val, b.val));
                for (ListNode h : heads)
                    if (h != null) heap.add(h);
                ListNode dummy = new ListNode(0);
                ListNode tail = dummy;
                while (!heap.isEmpty()) {
                    ListNode node = heap.poll();
                    tail.next = node;
                    tail = node;
                    if (node.next != null) heap.add(node.next);
                }
                return dummy.next;
            }
        """,
    },
    {
        "python": """
            def main() -> None:
                data = sys.stdin.read().split()
                k = int(data[0])
                pos = 1
                heads: list["ListNode | None"] = []
                for _ in range(k):
                    length = int(data[pos])
                    pos += 1
                    dummy = tail = ListNode(0)
                    for x in data[pos : pos + length]:
                        tail.next = ListNode(int(x))
                        tail = tail.next
                    pos += length
                    heads.append(dummy.next)
                out = []
                node = solve(heads)
                while node:
                    out.append(str(node.val))
                    node = node.next
                print(" ".join(out) if out else "empty")
        """,
        "cpp": """
            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int k;
                cin >> k;
                vector<ListNode*> heads(k, nullptr);
                for (int i = 0; i < k; i++) {
                    int length;
                    cin >> length;
                    ListNode dummy(0);
                    ListNode* tail = &dummy;
                    for (int j = 0; j < length; j++) {
                        int x;
                        cin >> x;
                        tail->next = new ListNode(x);
                        tail = tail->next;
                    }
                    heads[i] = dummy.next;
                }
                ListNode* node = solve(heads);
                if (!node) cout << "empty";
                for (bool first = true; node; node = node->next, first = false) cout << (first ? "" : " ") << node->val;
                cout << '\\n';
            }
        """,
        "java": """
            public static void main(String[] args) throws IOException {
                int k = nextInt();
                ListNode[] heads = new ListNode[k];
                for (int i = 0; i < k; i++) {
                    int length = nextInt();
                    ListNode dummy = new ListNode(0);
                    ListNode tail = dummy;
                    for (int j = 0; j < length; j++) {
                        tail.next = new ListNode(nextInt());
                        tail = tail.next;
                    }
                    heads[i] = dummy.next;
                }
                StringBuilder sb = new StringBuilder();
                ListNode node = solve(heads);
                if (node == null) sb.append("empty");
                for (boolean first = true; node != null; node = node.next, first = false) sb.append(first ? "" : " ").append(node.val);
                System.out.println(sb);
            }
        """,
    },
)


def _lists(lists) -> str:
    return f"{len(lists)}\n" + "".join(" ".join(map(str, [len(x)] + list(x))) + "\n" for x in lists)


def _mk_big():
    rnd = random.Random(802)
    many = [sorted(rnd.randint(0, 9999) for _ in range(rnd.randint(0, 9))) for _ in range(10_000)]
    few = [sorted(rnd.randint(0, 9999) for _ in range(500)) for _ in range(100)]
    return [_lists(many), _lists(few)]


# ---------------------------------------------------------------- 3. k closest points

_cp_s, _cp_sol = langs(
    "import sys\nimport heapq",
    {
        "python": """
            def solve(points: list[tuple[int, int]], k: int) -> list[tuple[int, int]]:
                # Return the k points closest to (0, 0), ordered by distance, then x, then y.
                return []
        """,
        "cpp": """
            // Return the k points closest to (0, 0), ordered by distance, then x, then y.
            vector<pair<long long, long long>> solve(const vector<pair<long long, long long>>& points, int k) {
                return {};
            }
        """,
        "java": """
            // Return the k points closest to (0, 0), ordered by distance, then x, then y.
            static long[][] solve(long[][] points, int k) {
                return new long[0][];
            }
        """,
    },
    {
        "python": """
            def solve(points: list[tuple[int, int]], k: int) -> list[tuple[int, int]]:
                # Max-heap (keys negated) of the k best points so far; the worst of them sits on top.
                heap: list[tuple[int, int, int]] = []
                for x, y in points:
                    key = (-(x * x + y * y), -x, -y)
                    if len(heap) < k:
                        heapq.heappush(heap, key)
                    elif key > heap[0]:
                        heapq.heapreplace(heap, key)
                best = sorted((-d, -nx, -ny) for d, nx, ny in heap)
                return [(x, y) for _, x, y in best]
        """,
        "cpp": """
            vector<pair<long long, long long>> solve(const vector<pair<long long, long long>>& points, int k) {
                // Max-heap of the k best (distance, x, y) so far; the worst of them sits on top.
                priority_queue<tuple<long long, long long, long long>> heap;
                for (auto [x, y] : points) {
                    heap.push({x * x + y * y, x, y});
                    if ((int)heap.size() > k) heap.pop();
                }
                vector<pair<long long, long long>> out;
                while (!heap.empty()) {
                    auto [d, x, y] = heap.top();
                    heap.pop();
                    out.push_back({x, y});
                }
                reverse(out.begin(), out.end());
                return out;
            }
        """,
        "java": """
            static int cmp(long[] a, long[] b) {
                long da = a[0] * a[0] + a[1] * a[1], db = b[0] * b[0] + b[1] * b[1];
                if (da != db) return Long.compare(da, db);
                if (a[0] != b[0]) return Long.compare(a[0], b[0]);
                return Long.compare(a[1], b[1]);
            }

            static long[][] solve(long[][] points, int k) {
                // Max-heap of the k best points so far; the worst of them sits on top.
                PriorityQueue<long[]> heap = new PriorityQueue<>((a, b) -> cmp(b, a));
                for (long[] p : points) {
                    heap.add(p);
                    if (heap.size() > k) heap.poll();
                }
                long[][] out = new long[heap.size()][];
                for (int i = out.length - 1; i >= 0; i--) out[i] = heap.poll();
                return out;
            }
        """,
    },
    {
        "python": """
            def main() -> None:
                data = sys.stdin.read().split()
                n, k = int(data[0]), int(data[1])
                points = [(int(data[2 + 2 * i]), int(data[3 + 2 * i])) for i in range(n)]
                print("\\n".join(f"{x} {y}" for x, y in solve(points, k)))
        """,
        "cpp": """
            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int n, k;
                cin >> n >> k;
                vector<pair<long long, long long>> points(n);
                for (auto& [x, y] : points) cin >> x >> y;
                for (auto [x, y] : solve(points, k)) cout << x << ' ' << y << '\\n';
            }
        """,
        "java": """
            public static void main(String[] args) throws IOException {
                int n = nextInt(), k = nextInt();
                long[][] points = new long[n][];
                for (int i = 0; i < n; i++) points[i] = new long[] {nextInt(), nextInt()};
                StringBuilder sb = new StringBuilder();
                for (long[] p : solve(points, k)) sb.append(p[0]).append(' ').append(p[1]).append('\\n');
                System.out.print(sb);
            }
        """,
    },
)


def _cp_big():
    rnd = random.Random(803)
    n = 20_000
    pts = [(rnd.randint(-10**4, 10**4), rnd.randint(-10**4, 10**4)) for _ in range(n)]
    small = [(rnd.randint(-30, 30), rnd.randint(-30, 30)) for _ in range(n)]
    return [f"{n} 50\n" + "".join(f"{x} {y}\n" for x, y in pts),
            f"{n} 3000\n" + "".join(f"{x} {y}\n" for x, y in small)]


# ---------------------------------------------------------------- interval programs share their I/O

def _iv_main(extra_py="", extra_cpp="", extra_java="", call_py="solve(iv)", call_cpp="solve(iv)",
             call_java="solve(iv)", out="list"):
    """Reading n intervals (and maybe one more line); printing an int or an interval list."""
    if out == "list":
        pr_py = "    res = " + call_py + "\n    print(len(res))\n    for a, b in res:\n        print(a, b)"
        pr_cpp = ("    auto res = " + call_cpp + ";\n    cout << res.size() << '\\n';\n"
                  "    for (auto [a, b] : res) cout << a << ' ' << b << '\\n';")
        pr_java = ("    List<int[]> res = " + call_java + ";\n    StringBuilder sb = new StringBuilder();\n"
                   "    sb.append(res.size()).append('\\n');\n"
                   "    for (int[] r : res) sb.append(r[0]).append(' ').append(r[1]).append('\\n');\n"
                   "    System.out.print(sb);")
    else:
        pr_py = "    print(" + call_py + ")"
        pr_cpp = "    cout << " + call_cpp + " << '\\n';"
        pr_java = "    System.out.println(" + call_java + ");"
    return {
        "python": "def main() -> None:\n    data = sys.stdin.read().split()\n    n = int(data[0])\n"
                  "    iv = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]\n"
                  + extra_py + pr_py,
        "cpp": "int main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);\n    int n;\n    cin >> n;\n"
               "    vector<pair<int, int>> iv(n);\n    for (auto& [a, b] : iv) cin >> a >> b;\n"
               + extra_cpp + pr_cpp + "\n}",
        "java": "public static void main(String[] args) throws IOException {\n    int n = nextInt();\n"
                "    int[][] iv = new int[n][];\n    for (int i = 0; i < n; i++) iv[i] = new int[] {nextInt(), nextInt()};\n"
                + extra_java + pr_java + "\n}",
    }


# ---------------------------------------------------------------- 4. minimum rooms

_mr_s, _mr_sol = langs(
    "import sys\nimport heapq",
    {
        "python": """
            def solve(meetings: list[tuple[int, int]]) -> int:
                # Return the fewest rooms so that no two meetings in the same room overlap.
                return 0
        """,
        "cpp": """
            // Return the fewest rooms so that no two meetings in the same room overlap.
            int solve(vector<pair<int, int>>& meetings) {
                return 0;
            }
        """,
        "java": """
            // Return the fewest rooms so that no two meetings in the same room overlap.
            static int solve(int[][] meetings) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(meetings: list[tuple[int, int]]) -> int:
                # Rooms in use, as a min-heap of the times they become free.
                ends: list[int] = []
                for start, end in sorted(meetings):
                    if ends and ends[0] <= start:
                        heapq.heapreplace(ends, end)
                    else:
                        heapq.heappush(ends, end)
                return len(ends)
        """,
        "cpp": """
            int solve(vector<pair<int, int>>& meetings) {
                sort(meetings.begin(), meetings.end());
                // Rooms in use, as a min-heap of the times they become free.
                priority_queue<int, vector<int>, greater<int>> ends;
                for (auto [start, end] : meetings) {
                    if (!ends.empty() && ends.top() <= start) ends.pop();
                    ends.push(end);
                }
                return ends.size();
            }
        """,
        "java": """
            static int solve(int[][] meetings) {
                Arrays.sort(meetings, (a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
                // Rooms in use, as a min-heap of the times they become free.
                PriorityQueue<Integer> ends = new PriorityQueue<>();
                for (int[] m : meetings) {
                    if (!ends.isEmpty() && ends.peek() <= m[0]) ends.poll();
                    ends.add(m[1]);
                }
                return ends.size();
            }
        """,
    },
    _iv_main(out="int"),
)


def _mr_big():
    rnd = random.Random(804)
    out = []
    for span in (99_999, 3_000):
        pairs = []
        for _ in range(20_000):
            a = rnd.randint(0, span - 1)
            pairs.append((a, a + rnd.randint(1, 400)))
        out.append(_intervals(pairs))
    return out


# ---------------------------------------------------------------- 5. merge intervals

_mi_s, _mi_sol = langs(
    "import sys",
    {
        "python": """
            def solve(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
                # Return the merged intervals sorted by start (overlapping or touching ones become one).
                return []
        """,
        "cpp": """
            // Return the merged intervals sorted by start (overlapping or touching ones become one).
            vector<pair<int, int>> solve(vector<pair<int, int>>& intervals) {
                return {};
            }
        """,
        "java": """
            // Return the merged intervals sorted by start (overlapping or touching ones become one).
            static List<int[]> solve(int[][] intervals) {
                return new ArrayList<>();
            }
        """,
    },
    {
        "python": """
            def solve(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
                merged: list[list[int]] = []
                for start, end in sorted(intervals):
                    if merged and start <= merged[-1][1]:
                        merged[-1][1] = max(merged[-1][1], end)
                    else:
                        merged.append([start, end])
                return [(a, b) for a, b in merged]
        """,
        "cpp": """
            vector<pair<int, int>> solve(vector<pair<int, int>>& intervals) {
                sort(intervals.begin(), intervals.end());
                vector<pair<int, int>> merged;
                for (auto [start, end] : intervals) {
                    if (!merged.empty() && start <= merged.back().second)
                        merged.back().second = max(merged.back().second, end);
                    else
                        merged.push_back({start, end});
                }
                return merged;
            }
        """,
        "java": """
            static List<int[]> solve(int[][] intervals) {
                Arrays.sort(intervals, (a, b) -> Integer.compare(a[0], b[0]));
                List<int[]> merged = new ArrayList<>();
                for (int[] iv : intervals) {
                    if (!merged.isEmpty() && iv[0] <= merged.get(merged.size() - 1)[1]) {
                        int[] last = merged.get(merged.size() - 1);
                        last[1] = Math.max(last[1], iv[1]);
                    } else {
                        merged.add(new int[] {iv[0], iv[1]});
                    }
                }
                return merged;
            }
        """,
    },
    _iv_main(),
)


def _mi_big():
    rnd = random.Random(805)
    pairs = []
    for _ in range(20_000):
        a = rnd.randint(0, 999_999)
        pairs.append((a, a + rnd.randint(0, 60)))
    return [_intervals(pairs)]


# ---------------------------------------------------------------- 6. insert an interval

_ii_s, _ii_sol = langs(
    "import sys",
    {
        "python": """
            def solve(intervals: list[tuple[int, int]], new: tuple[int, int]) -> list[tuple[int, int]]:
                # Return the sorted, merged list after adding `new` to the sorted, separate `intervals`.
                return []
        """,
        "cpp": """
            // Return the sorted, merged list after adding `added` to the sorted, separate `intervals`.
            vector<pair<int, int>> solve(const vector<pair<int, int>>& intervals, pair<int, int> added) {
                return {};
            }
        """,
        "java": """
            // Return the sorted, merged list after adding `added` to the sorted, separate `intervals`.
            static List<int[]> solve(int[][] intervals, int[] added) {
                return new ArrayList<>();
            }
        """,
    },
    {
        "python": """
            def solve(intervals: list[tuple[int, int]], new: tuple[int, int]) -> list[tuple[int, int]]:
                lo, hi = new
                out = []
                i, n = 0, len(intervals)
                while i < n and intervals[i][1] < lo:  # entirely before the new one
                    out.append(intervals[i])
                    i += 1
                while i < n and intervals[i][0] <= hi:  # overlaps or touches: absorb it
                    lo = min(lo, intervals[i][0])
                    hi = max(hi, intervals[i][1])
                    i += 1
                out.append((lo, hi))
                out.extend(intervals[i:])  # entirely after
                return out
        """,
        "cpp": """
            vector<pair<int, int>> solve(const vector<pair<int, int>>& intervals, pair<int, int> added) {
                auto [lo, hi] = added;
                vector<pair<int, int>> out;
                size_t i = 0, n = intervals.size();
                while (i < n && intervals[i].second < lo) out.push_back(intervals[i++]);  // entirely before
                while (i < n && intervals[i].first <= hi) {  // overlaps or touches: absorb it
                    lo = min(lo, intervals[i].first);
                    hi = max(hi, intervals[i].second);
                    i++;
                }
                out.push_back({lo, hi});
                while (i < n) out.push_back(intervals[i++]);  // entirely after
                return out;
            }
        """,
        "java": """
            static List<int[]> solve(int[][] intervals, int[] added) {
                int lo = added[0], hi = added[1];
                List<int[]> out = new ArrayList<>();
                int i = 0, n = intervals.length;
                while (i < n && intervals[i][1] < lo) out.add(intervals[i++]);  // entirely before
                while (i < n && intervals[i][0] <= hi) {  // overlaps or touches: absorb it
                    lo = Math.min(lo, intervals[i][0]);
                    hi = Math.max(hi, intervals[i][1]);
                    i++;
                }
                out.add(new int[] {lo, hi});
                while (i < n) out.add(intervals[i++]);  // entirely after
                return out;
            }
        """,
    },
    _iv_main(
        extra_py="    p = 1 + 2 * n\n    new = (int(data[p]), int(data[p + 1]))\n",
        extra_cpp="    pair<int, int> added;\n    cin >> added.first >> added.second;\n",
        extra_java="    int[] added = {nextInt(), nextInt()};\n",
        call_py="solve(iv, new)", call_cpp="solve(iv, added)", call_java="solve(iv, added)",
    ),
)


def _ii_big():
    rnd = random.Random(806)
    out = []
    for lo, hi in ((300_000, 700_000), (999_990, 999_999)):
        pairs, x = [], 0
        for _ in range(20_000):
            a = x + rnd.randint(1, 20)
            b = a + rnd.randint(0, 25)
            pairs.append((a, b))
            x = b + 1
        out.append(_intervals(pairs) + f"{lo} {hi}\n")
    return out


# ---------------------------------------------------------------- 7. fewest removals

_fr_s, _fr_sol = langs(
    "import sys",
    {
        "python": """
            def solve(intervals: list[tuple[int, int]]) -> int:
                # Return the fewest intervals to remove so that the rest don't overlap (touching is fine).
                return 0
        """,
        "cpp": """
            // Return the fewest intervals to remove so that the rest don't overlap (touching is fine).
            int solve(vector<pair<int, int>>& intervals) {
                return 0;
            }
        """,
        "java": """
            // Return the fewest intervals to remove so that the rest don't overlap (touching is fine).
            static int solve(int[][] intervals) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(intervals: list[tuple[int, int]]) -> int:
                # Keep as many as possible: always keep the one that ends earliest among those that fit.
                kept = 0
                free_from = None
                for start, end in sorted(intervals, key=lambda iv: iv[1]):
                    if free_from is None or start >= free_from:
                        kept += 1
                        free_from = end
                return len(intervals) - kept
        """,
        "cpp": """
            int solve(vector<pair<int, int>>& intervals) {
                // Keep as many as possible: always keep the one that ends earliest among those that fit.
                sort(intervals.begin(), intervals.end(), [](auto& a, auto& b) { return a.second < b.second; });
                int kept = 0;
                long long freeFrom = LLONG_MIN;
                for (auto [start, end] : intervals) {
                    if (start >= freeFrom) {
                        kept++;
                        freeFrom = end;
                    }
                }
                return (int)intervals.size() - kept;
            }
        """,
        "java": """
            static int solve(int[][] intervals) {
                // Keep as many as possible: always keep the one that ends earliest among those that fit.
                Arrays.sort(intervals, (a, b) -> Integer.compare(a[1], b[1]));
                int kept = 0;
                long freeFrom = Long.MIN_VALUE;
                for (int[] iv : intervals) {
                    if (iv[0] >= freeFrom) {
                        kept++;
                        freeFrom = iv[1];
                    }
                }
                return intervals.length - kept;
            }
        """,
    },
    _iv_main(out="int"),
)


def _fr_big():
    rnd = random.Random(807)
    pairs = []
    for _ in range(20_000):
        a = rnd.randint(-99_999, 99_999)
        pairs.append((a, a + rnd.randint(1, 300)))
    return [_intervals(pairs)]


# ---------------------------------------------------------------- 8. cooldown scheduler

_ts_s, _ts_sol = langs(
    "import sys",
    {
        "python": """
            def solve(orders: str, gap: int) -> int:
                # Return the fewest minutes needed to cook every order with the cooling rule.
                return 0
        """,
        "cpp": """
            // Return the fewest minutes needed to cook every order with the cooling rule.
            long long solve(const string& orders, int gap) {
                return 0;
            }
        """,
        "java": """
            // Return the fewest minutes needed to cook every order with the cooling rule.
            static long solve(String orders, int gap) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(orders: str, gap: int) -> int:
                counts = [0] * 26
                for ch in orders:
                    counts[ord(ch) - 65] += 1
                top = max(counts)
                tied = counts.count(top)
                # (top - 1) full blocks of length gap + 1, then one last slot per dish tied for the top count.
                return max(len(orders), (top - 1) * (gap + 1) + tied)
        """,
        "cpp": """
            long long solve(const string& orders, int gap) {
                array<long long, 26> counts{};
                for (char ch : orders) counts[ch - 'A']++;
                long long top = *max_element(counts.begin(), counts.end());
                long long tied = count(counts.begin(), counts.end(), top);
                // (top - 1) full blocks of length gap + 1, then one last slot per dish tied for the top count.
                return max((long long)orders.size(), (top - 1) * (gap + 1) + tied);
            }
        """,
        "java": """
            static long solve(String orders, int gap) {
                long[] counts = new long[26];
                for (int i = 0; i < orders.length(); i++) counts[orders.charAt(i) - 'A']++;
                long top = 0, tied = 0;
                for (long c : counts) top = Math.max(top, c);
                for (long c : counts) if (c == top) tied++;
                // (top - 1) full blocks of length gap + 1, then one last slot per dish tied for the top count.
                return Math.max(orders.length(), (top - 1) * (gap + 1) + tied);
            }
        """,
    },
    {
        "python": """
            def main() -> None:
                data = sys.stdin.read().split()
                gap = int(data[1])
                orders = data[2]
                print(solve(orders, gap))
        """,
        "cpp": """
            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int len, gap;
                string orders;
                cin >> len >> gap >> orders;
                cout << solve(orders, gap) << '\\n';
            }
        """,
        "java": """
            public static void main(String[] args) throws IOException {
                nextInt();
                int gap = nextInt();
                String orders = next();
                System.out.println(solve(orders, gap));
            }
        """,
    },
)


def _ts_big():
    rnd = random.Random(808)
    a = "".join(rnd.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(100_000))
    b = "".join(rnd.choice("PPPPPPQRS") for _ in range(100_000))
    return [f"{len(a)} 30\n{a}", f"{len(b)} 1000\n{b}"]


# ---------------------------------------------------------------- 9. running median

_md_s, _md_sol = langs(
    "import sys\nimport heapq",
    {
        "python": """
            class MedianKeeper:
                def __init__(self) -> None:
                    pass

                def add(self, x: int) -> None:
                    # Store x.
                    pass

                def median(self) -> float:
                    # Return the median of everything added so far (average of the two middle values if even).
                    return 0.0
        """,
        "cpp": """
            struct MedianKeeper {
                void add(long long x) {
                    // Store x.
                }

                double median() {
                    // Return the median of everything added so far (average of the two middle values if even).
                    return 0.0;
                }
            };
        """,
        "java": """
            static class MedianKeeper {
                void add(long x) {
                    // Store x.
                }

                double median() {
                    // Return the median of everything added so far (average of the two middle values if even).
                    return 0.0;
                }
            }
        """,
    },
    {
        "python": """
            class MedianKeeper:
                def __init__(self) -> None:
                    self.low: list[int] = []  # smaller half, as a max-heap (values negated)
                    self.high: list[int] = []  # larger half, as a min-heap

                def add(self, x: int) -> None:
                    heapq.heappush(self.low, -x)
                    heapq.heappush(self.high, -heapq.heappop(self.low))
                    if len(self.high) > len(self.low):
                        heapq.heappush(self.low, -heapq.heappop(self.high))

                def median(self) -> float:
                    if len(self.low) > len(self.high):
                        return float(-self.low[0])
                    return (-self.low[0] + self.high[0]) / 2
        """,
        "cpp": """
            struct MedianKeeper {
                priority_queue<long long> low;                                      // smaller half
                priority_queue<long long, vector<long long>, greater<long long>> high;  // larger half

                void add(long long x) {
                    low.push(x);
                    high.push(low.top());
                    low.pop();
                    if (high.size() > low.size()) {
                        low.push(high.top());
                        high.pop();
                    }
                }

                double median() {
                    if (low.size() > high.size()) return (double)low.top();
                    return (low.top() + high.top()) / 2.0;
                }
            };
        """,
        "java": """
            static class MedianKeeper {
                PriorityQueue<Long> low = new PriorityQueue<>(Collections.reverseOrder());  // smaller half
                PriorityQueue<Long> high = new PriorityQueue<>();                          // larger half

                void add(long x) {
                    low.add(x);
                    high.add(low.poll());
                    if (high.size() > low.size()) low.add(high.poll());
                }

                double median() {
                    if (low.size() > high.size()) return low.peek();
                    return (low.peek() + high.peek()) / 2.0;
                }
            }
        """,
    },
    {
        "python": """
            def main() -> None:
                data = sys.stdin.read().split()
                q = int(data[0])
                keeper = MedianKeeper()
                out = []
                pos = 1
                for _ in range(q):
                    if data[pos] == "add":
                        keeper.add(int(data[pos + 1]))
                        pos += 2
                    else:
                        out.append(f"{keeper.median():.1f}")
                        pos += 1
                print("\\n".join(out))
        """,
        "cpp": """
            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int q;
                cin >> q;
                MedianKeeper keeper;
                string op;
                cout << fixed << setprecision(1);
                for (int i = 0; i < q; i++) {
                    cin >> op;
                    if (op == "add") {
                        long long x;
                        cin >> x;
                        keeper.add(x);
                    } else {
                        cout << keeper.median() << '\\n';
                    }
                }
            }
        """,
        "java": """
            public static void main(String[] args) throws IOException {
                int q = nextInt();
                MedianKeeper keeper = new MedianKeeper();
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < q; i++) {
                    if (next().equals("add")) keeper.add(Long.parseLong(next()));
                    else sb.append(String.format(Locale.ROOT, "%.1f", keeper.median())).append('\\n');
                }
                System.out.print(sb);
            }
        """,
    },
)


def _ops(ops) -> str:
    return f"{len(ops)}\n" + "\n".join(ops) + "\n"


def _md_big():
    rnd = random.Random(809)
    out = []
    for lo, hi in ((-9999, 9999), (0, 50)):
        ops = [f"add {rnd.randint(lo, hi)}"]
        for _ in range(29_999):
            ops.append(f"add {rnd.randint(lo, hi)}" if rnd.random() < 0.6 else "median")
        out.append(_ops(ops))
    return out


# ---------------------------------------------------------------- 10. smallest arrangement with no equal neighbours

_ra_s, _ra_sol = langs(
    "import sys",
    {
        "python": """
            def solve(s: str) -> str:
                # Return the alphabetically smallest rearrangement with no two equal letters side by side,
                # or "" if there is none.
                return ""
        """,
        "cpp": """
            // Return the alphabetically smallest rearrangement with no two equal letters side by side,
            // or "" if there is none.
            string solve(const string& s) {
                return "";
            }
        """,
        "java": """
            // Return the alphabetically smallest rearrangement with no two equal letters side by side,
            // or "" if there is none.
            static String solve(String s) {
                return "";
            }
        """,
    },
    {
        "python": """
            def solve(s: str) -> str:
                counts = [0] * 26
                for ch in s:
                    counts[ord(ch) - 97] += 1
                left = len(s)
                if max(counts) > (left + 1) // 2:
                    return ""
                out = []
                prev = -1
                for _ in range(len(s)):
                    for c in range(26):
                        if counts[c] == 0 or c == prev:
                            continue
                        counts[c] -= 1
                        left -= 1
                        # Can the rest still be arranged without starting with c?
                        half = (left + 1) // 2
                        if max(counts) <= half and not (left % 2 == 1 and counts[c] == half):
                            out.append(chr(97 + c))
                            prev = c
                            break
                        counts[c] += 1
                        left += 1
                return "".join(out)
        """,
        "cpp": """
            string solve(const string& s) {
                array<int, 26> counts{};
                for (char ch : s) counts[ch - 'a']++;
                int left = s.size();
                if (*max_element(counts.begin(), counts.end()) > (left + 1) / 2) return "";
                string out;
                int prev = -1;
                for (size_t step = 0; step < s.size(); step++) {
                    for (int c = 0; c < 26; c++) {
                        if (counts[c] == 0 || c == prev) continue;
                        counts[c]--;
                        left--;
                        // Can the rest still be arranged without starting with c?
                        int half = (left + 1) / 2;
                        int top = *max_element(counts.begin(), counts.end());
                        if (top <= half && !(left % 2 == 1 && counts[c] == half)) {
                            out += char('a' + c);
                            prev = c;
                            break;
                        }
                        counts[c]++;
                        left++;
                    }
                }
                return out;
            }
        """,
        "java": """
            static String solve(String s) {
                int[] counts = new int[26];
                for (int i = 0; i < s.length(); i++) counts[s.charAt(i) - 'a']++;
                int left = s.length();
                int top = 0;
                for (int c : counts) top = Math.max(top, c);
                if (top > (left + 1) / 2) return "";
                StringBuilder out = new StringBuilder();
                int prev = -1;
                for (int step = 0; step < s.length(); step++) {
                    for (int c = 0; c < 26; c++) {
                        if (counts[c] == 0 || c == prev) continue;
                        counts[c]--;
                        left--;
                        // Can the rest still be arranged without starting with c?
                        int half = (left + 1) / 2;
                        top = 0;
                        for (int x : counts) top = Math.max(top, x);
                        if (top <= half && !(left % 2 == 1 && counts[c] == half)) {
                            out.append((char) ('a' + c));
                            prev = c;
                            break;
                        }
                        counts[c]++;
                        left++;
                    }
                }
                return out.toString();
            }
        """,
    },
    {
        "python": """
            def main() -> None:
                data = sys.stdin.read().split()
                ans = solve(data[0])
                print(ans if ans else "IMPOSSIBLE")
        """,
        "cpp": """
            int main() {
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                string s;
                cin >> s;
                string ans = solve(s);
                cout << (ans.empty() ? "IMPOSSIBLE" : ans) << '\\n';
            }
        """,
        "java": """
            public static void main(String[] args) throws IOException {
                String ans = solve(next());
                System.out.println(ans.isEmpty() ? "IMPOSSIBLE" : ans);
            }
        """,
    },
)


def _ra_big():
    rnd = random.Random(810)
    a = "".join(rnd.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(100_000))
    b = "z" * 50_000 + "".join(rnd.choice("abc") for _ in range(49_999))
    b = "".join(rnd.sample(b, len(b)))
    c = "".join(rnd.choice("yz") for _ in range(100_000))
    return [a, b, c]


# ---------------------------------------------------------------- the problems

INTERVALS_IN = """
    The first line has `n`. Each of the next `n` lines has two integers `start end`.
"""

PROBLEMS = [
    problem(
        id="heap-kth-largest-score",
        title="The k-th highest score",
        difficulty="easy",
        track="dsa",
        patterns=["heap", "sorting"],
        related=["algo-heap-patterns", "algo-heap-basics"],
        statement="""
            A state-level quiz has `n` scores. The organisers announce a cut-off: the `k`-th highest score. Ties
            count separately, so in the scores `90 90 80` the 1st and 2nd highest are both 90, and the 3rd highest is
            80.

            Print the `k`-th highest score.
        """,
        input_format="The first line has `n` and `k`. The second line has `n` integers: the scores.",
        output_format="Print the `k`-th largest score.",
        constraints=["1 ≤ k ≤ n ≤ 3·10^4", "-10^9 ≤ score ≤ 10^9"],
        hints=[
            "Sorting works in O(n log n). Can you avoid keeping every score in order?",
            "You only need the top `k` scores. Which of those `k` is the answer?",
            "Keep a min-heap of the `k` largest seen so far: if a new score beats the smallest in it, swap them. The heap's top is the answer.",
        ],
        approach="""
            The answer is the smallest of the `k` largest values. Keep exactly those `k` values in a **min-heap**:
            fill it with the first `k` scores, then for each further score `x`, if `x` is bigger than the heap's top
            (the smallest of the current top `k`), replace the top with `x`. At the end the heap holds the `k`
            largest scores and its top is the `k`-th largest.

            Why it works: a score thrown away (or never added) is smaller than or equal to `k` scores already kept,
            so it can't be among the top `k`.

            Time is **O(n log k)** and space O(k), which beats sorting when `k` is small. Quickselect gets O(n) on
            average but has an O(n²) worst case. A common trap is removing duplicates first: here ties count
            separately, so `90 90 80` with `k = 2` gives 90, not 80.
        """,
        complexity="O(n log k) time, O(k) space",
        starter=_kl_s,
        solution=_kl_sol,
        tests=[
            "6 2\n45 72 18 72 60 33",
            "5 4\n12 -7 30 5 19",
            "1 1\n-4",
            "4 1\n3 3 3 3",
            "4 4\n3 3 3 3",
            "7 3\n-1 -9 -3 -7 -5 -2 -8",
            "5 5\n1000000000 -1000000000 0 999999999 -999999999",
            "8 6\n8 1 8 2 8 3 8 4",
            "3 2\n0 0 1",
        ],
        big=_kl_big,
    ),
    problem(
        id="merge-k-sorted-queues",
        title="Merge many sorted lists into one",
        difficulty="medium",
        track="dsa",
        patterns=["heap", "linked-list"],
        related=["algo-heap-patterns"],
        statement="""
            Each of `k` ticket counters at a railway station has its own queue of passengers, kept as a **linked
            list** sorted by token number (smallest first). The station is merging all counters into one.

            Join the `k` lists into a single sorted linked list using the existing nodes, and return its head. Some
            lists may be empty. The starter builds the lists and prints the result for you.
        """,
        input_format="""
            The first line has `k`. Each of the next `k` lines describes one list: its length `L`, then `L` token
            numbers in non-decreasing order (a line with just `0` is an empty list).
        """,
        output_format="The starter prints the merged values on one line, or `empty` if every list is empty.",
        constraints=["1 ≤ k ≤ 10^4", "total number of nodes ≤ 5·10^4", "-10^4 ≤ token ≤ 10^4"],
        hints=[
            "The smallest remaining node overall is always at the front of one of the `k` lists.",
            "Scanning all `k` fronts every time costs O(k) per node. Which structure gives the minimum faster?",
            "Put every non-empty list's head in a min-heap. Pop the smallest, attach it to the result, and push its `next` if there is one.",
        ],
        approach="""
            At any moment the next node of the merged list is the smallest among the `k` current fronts. A
            **min-heap of the fronts** gives it in O(log k): pop the minimum node, append it to the result, and push
            that node's successor (if any). Each node enters and leaves the heap once.

            With `N` nodes in total that's **O(N log k) time** and O(k) extra space, reusing the original nodes. The
            alternatives are slower: repeatedly merging lists one by one into a growing result costs O(N·k), and
            collecting all values and sorting costs O(N log N) plus new nodes. Merging in pairs (like merge sort)
            also reaches O(N log k).

            Traps: pushing empty lists (null heads) into the heap, and in Python comparing two nodes when their
            values tie. Put the list index in the tuple to break ties.
        """,
        complexity="O(N log k) time, O(k) space",
        starter=_mk_s,
        solution=_mk_sol,
        tests=[
            _lists([[2, 9, 14], [1, 9], [4, 5, 20]]),
            _lists([[], [3], [], [-2, 3, 3]]),
            _lists([[]]),
            _lists([[], [], []]),
            _lists([[7]]),
            _lists([[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
            _lists([[5, 5, 5], [5, 5], [5]]),
            _lists([[-10000, 0, 10000], [-9999, 9999]]),
            _lists([[1], [0], [3], [2], [5], [4]]),
            _lists([[1, 100], [2, 3, 4, 5, 6, 7, 8, 9, 10]]),
        ],
        big=_mk_big,
    ),
    problem(
        id="nearest-k-points-to-origin",
        title="The k nearest shops",
        difficulty="medium",
        track="dsa",
        patterns=["heap", "sorting", "math"],
        related=["algo-heap-patterns"],
        statement="""
            A delivery app puts your home at `(0, 0)` and knows the grid positions of `n` shops. It wants the `k`
            shops closest to you by straight-line distance.

            Print those `k` shops ordered by distance, nearest first. Break ties by smaller `x`, then smaller `y`.
            Two shops may share a position; then both are listed.
        """,
        input_format="The first line has `n` and `k`. Each of the next `n` lines has `x y`: a shop's position.",
        output_format="Print `k` lines, each `x y`, in the order described.",
        constraints=["1 ≤ k ≤ n ≤ 2·10^4", "-10^4 ≤ x, y ≤ 10^4"],
        hints=[
            "Comparing distances doesn't need a square root: compare `x² + y²`.",
            "You need only the best `k`. Keep a heap where the *worst* of your current best `k` is on top.",
            "Push each shop into a max-heap keyed by (distance², x, y); when it grows past `k`, pop the top. Sort what's left.",
        ],
        approach="""
            Square roots are monotone, so ordering by `x² + y²` is the same as ordering by distance, and it stays in
            exact integers. The full order key is `(x² + y², x, y)`, which also settles ties.

            To pick the `k` smallest keys, keep a **max-heap of size `k`**: push each shop, and when the heap holds
            `k + 1` items pop its top, the worst of them. Anything popped is worse than `k` others, so it can't be in
            the answer. Finally, the `k` survivors are sorted (popping the max-heap gives them in reverse).

            That's **O(n log k + k log k) time** and O(k) space; sorting all shops (O(n log n)) also works and is a
            fine first answer. Quickselect is O(n) on average. Traps: comparing floating-point distances (rounding
            can mix up near-ties), forgetting the tie-break, and in Python remembering that `heapq` is a min-heap,
            so negate the keys.
        """,
        complexity="O(n log k) time, O(k) space",
        starter=_cp_s,
        solution=_cp_sol,
        tests=[
            "5 2\n3 4\n-1 2\n6 0\n0 -2\n2 2",
            "4 3\n1 0\n0 1\n-1 0\n0 -1",
            "1 1\n7 -3",
            "3 3\n0 0\n0 0\n5 5",
            "6 1\n-3 -3\n3 3\n-3 3\n3 -3\n4 0\n0 5",
            "5 4\n10000 10000\n-10000 -10000\n10000 -10000\n-10000 10000\n0 0",
            "6 3\n2 1\n1 2\n-2 1\n1 -2\n-1 -2\n-2 -1",
            "4 2\n9 9\n9 9\n8 8\n10 10",
        ],
        big=_cp_big,
    ),
    problem(
        id="fewest-rooms-for-meetings",
        title="How many meeting rooms are needed",
        difficulty="medium",
        track="dsa",
        patterns=["heap", "intervals", "sorting", "greedy"],
        related=["algo-greedy-intervals", "algo-greedy-heaps"],
        statement="""
            A co-working space in Bengaluru has a day's list of `n` meetings, each from `start` to `end` (minutes from
            opening). A meeting uses its room for the time `[start, end)`: a room freed at minute 30 can host a
            meeting that starts at minute 30.

            Print the **fewest rooms** needed so that no two meetings share a room at the same time.
        """,
        input_format=INTERVALS_IN,
        output_format="Print one integer: the minimum number of rooms.",
        constraints=["1 ≤ n ≤ 2·10^4", "0 ≤ start < end ≤ 10^9"],
        hints=[
            "Think about the busiest moment of the day. How many meetings are running then?",
            "Handle meetings in order of start time. When one starts, is there a room that is already free?",
            "Keep a min-heap of the end times of rooms in use. If the earliest end is ≤ the new start, reuse that room; otherwise open a new one.",
        ],
        approach="""
            The answer equals the largest number of meetings running at the same moment: you need at least that many
            rooms, and the greedy below never uses more.

            Sort meetings by start time. Keep a **min-heap of end times**, one per room in use. For each meeting, if
            the room that frees up earliest is free by now (`heap top ≤ start`), give that room to this meeting
            (replace its end time); otherwise open a new room (push). The heap's final size is the room count.
            Reusing the earliest-free room is safe because every later meeting starts no earlier than this one.

            A heap-free alternative: sort all starts and all ends separately and sweep with two pointers, counting
            meetings in progress. Both are **O(n log n) time**, O(n) space. The trap is the boundary: with `[start,
            end)` a meeting ending at 30 and one starting at 30 can share a room, so use `≤`, and in the sweep
            process ends before starts at equal times.
        """,
        complexity="O(n log n) time, O(n) space",
        starter=_mr_s,
        solution=_mr_sol,
        tests=[
            _intervals([(0, 45), (10, 25), (30, 60), (50, 90)]),
            _intervals([(9, 10), (10, 11), (11, 12)]),
            _intervals([(5, 6)]),
            _intervals([(1, 100), (1, 100), (1, 100)]),
            _intervals([(1, 5), (2, 6), (3, 7), (8, 9), (8, 9)]),
            _intervals([(0, 1000000000), (1, 2), (3, 4), (5, 6)]),
            _intervals([(4, 9), (1, 3), (2, 8), (6, 7), (8, 10)]),
            _intervals([(10, 20), (20, 30), (15, 25), (25, 35), (30, 40)]),
            _intervals([(0, 2), (1, 3), (2, 4), (3, 5), (4, 6), (5, 7)]),
        ],
        big=_mr_big,
    ),
    problem(
        id="merge-touching-intervals",
        title="Combine overlapping bookings",
        difficulty="easy",
        track="dsa",
        patterns=["intervals", "sorting"],
        related=["algo-greedy-intervals"],
        statement="""
            A cricket ground's booking register has `n` slots `[start, end]`, in no particular order (both ends
            included). The groundsman wants a clean list of the times the ground is in use.

            Merge every group of slots that **overlap or touch** (share at least one point, like `[1, 4]` and `[4,
            7]`) into one slot, and print the result sorted by start. Slots like `[1, 3]` and `[4, 6]` don't share a
            point, so they stay separate.
        """,
        input_format=INTERVALS_IN,
        output_format="Print the number of merged slots, then each merged slot as `start end` on its own line.",
        constraints=["1 ≤ n ≤ 2·10^4", "0 ≤ start ≤ end ≤ 10^9"],
        hints=[
            "If the slots were sorted by start, where could an overlapping slot be?",
            "After sorting, each slot either joins the most recent merged slot or starts a new one.",
            "Sort by start; if a slot's start is ≤ the last merged slot's end, extend that end to the larger of the two; otherwise append it.",
        ],
        approach="""
            Sort the slots by start. Now walk them, keeping the list of merged slots so far. A slot whose start is
            `≤` the end of the **last** merged slot overlaps or touches it, so extend that end to
            `max(last end, this end)`. Otherwise there's a gap, and the slot starts a new merged one.

            Why checking only the last merged slot is enough: all earlier merged slots end before the last one
            begins, and every remaining slot starts at or after the current one, so none of them can reach back.

            Sorting dominates: **O(n log n) time**, O(n) space for the output. Traps: forgetting the `max` when one
            slot lies entirely inside another (`[1, 10]` then `[2, 3]` must stay `[1, 10]`), and using `<` instead of
            `≤`, which would leave touching slots apart.
        """,
        complexity="O(n log n) time, O(n) space",
        starter=_mi_s,
        solution=_mi_sol,
        tests=[
            _intervals([(8, 12), (1, 4), (3, 6), (16, 19)]),
            _intervals([(1, 4), (4, 7), (8, 9)]),
            _intervals([(5, 5)]),
            _intervals([(1, 10), (2, 3), (4, 5)]),
            _intervals([(3, 3), (3, 3), (3, 3)]),
            _intervals([(10, 20), (0, 5), (21, 30), (6, 9)]),
            _intervals([(0, 1000000000), (5, 6)]),
            _intervals([(7, 8), (1, 2), (4, 5), (2, 4)]),
            _intervals([(1, 3), (2, 4), (3, 5), (6, 6), (6, 7)]),
        ],
        big=_mi_big,
    ),
    problem(
        id="insert-booking-into-schedule",
        title="Add a booking to a sorted schedule",
        difficulty="easy",
        track="dsa",
        patterns=["intervals", "arrays"],
        related=["algo-greedy-intervals"],
        statement="""
            A banquet hall keeps its bookings as a list of slots `[start, end]` (both ends included), **sorted by
            start and already separate**: no two of them overlap or touch. A new booking `[a, b]` comes in.

            Add it to the list, merging it with every slot it overlaps or touches, and print the updated list, still
            sorted and separate.
        """,
        input_format="""
            The first line has `n`. Each of the next `n` lines has `start end`: the current slots, sorted and
            separate. The last line has `a b`: the new booking. `n` can be 0.
        """,
        output_format="Print the number of slots, then each slot as `start end` on its own line.",
        constraints=[
            "0 ≤ n ≤ 2·10^4",
            "0 ≤ start ≤ end ≤ 10^9 and 0 ≤ a ≤ b ≤ 10^9",
            "each slot starts at least 2 after the previous one ends",
        ],
        hints=[
            "The list is already sorted, so there's no need to sort again. Which slots can't be affected by `[a, b]`?",
            "Slots split into three groups: ending before `a`, overlapping `[a, b]`, and starting after `b`.",
            "Copy the first group, fold the middle group into `[min start, max end]` together with `[a, b]`, then copy the rest.",
        ],
        approach="""
            Because the slots are sorted and separate, they fall into three consecutive groups:

            1. slots that end **before** `a` (`end < a`): untouched, copy them;
            2. slots that overlap or touch `[a, b]` (`start ≤ b` once group 1 is done): merge them all into one slot,
               growing it to `[min(a, starts), max(b, ends)]`;
            3. slots that start **after** `b`: untouched, copy them.

            One left-to-right pass handles all three, so it is **O(n) time** and O(n) for the output; re-sorting
            would cost O(n log n) for nothing. Binary search can find the group boundaries in O(log n), but copying
            the output is O(n) anyway.

            Traps: off-by-one at the edges (a slot ending exactly at `a` touches and must merge, so the first test is
            `end < a`, not `≤`), forgetting the empty list, and forgetting to add the new booking when it lands after
            every slot.
        """,
        complexity="O(n) time, O(n) space",
        starter=_ii_s,
        solution=_ii_sol,
        tests=[
            _intervals([(2, 3), (7, 9), (12, 15)]) + "4 7\n",
            _intervals([(1, 2), (5, 6), (9, 10), (14, 20)]) + "6 9\n",
            _intervals([]) + "4 8\n",
            _intervals([(10, 20)]) + "1 5\n",
            _intervals([(10, 20)]) + "25 30\n",
            _intervals([(10, 20)]) + "12 13\n",
            _intervals([(1, 2), (4, 5), (7, 8)]) + "0 100\n",
            _intervals([(1, 2), (4, 5), (7, 8)]) + "3 3\n",
            _intervals([(0, 0), (2, 2), (4, 4)]) + "1 1\n",
            _intervals([(5, 9), (20, 30)]) + "9 20\n",
        ],
        big=_ii_big,
    ),
    problem(
        id="fewest-removals-no-overlap",
        title="Fewest talks to cancel so none clash",
        difficulty="medium",
        track="dsa",
        patterns=["greedy", "intervals", "sorting"],
        related=["algo-greedy-intervals"],
        statement="""
            A college fest has one auditorium and `n` proposed talks, each using the hall for `[start, end)`. A talk
            ending at minute 50 doesn't clash with one starting at minute 50.

            Print the **fewest talks to cancel** so that no two of the remaining talks clash.
        """,
        input_format=INTERVALS_IN,
        output_format="Print one integer: the minimum number of talks to cancel.",
        constraints=["1 ≤ n ≤ 2·10^4", "-10^9 ≤ start < end ≤ 10^9"],
        hints=[
            "Cancelling the fewest is the same as keeping the most. Which talk would you keep first?",
            "Sorting by start time and keeping the earliest is a trap. Think about a long talk that starts first.",
            "Sort by end time. Keep a talk whenever it starts at or after the end of the last kept talk.",
        ],
        approach="""
            Minimising cancellations means **maximising the talks kept**, and that's the classic activity-selection
            greedy: sort by **end** time and keep every talk that starts no earlier than the end of the last one
            kept.

            Why earliest end is right (exchange argument): take any best schedule. Its first talk can be swapped for
            the talk that ends earliest overall without causing a clash, because that one ends even sooner. Repeat
            the argument on the remaining talks, which start after it ends. So the greedy keeps as many as the best
            schedule.

            Sorting costs **O(n log n)**, the pass O(n). The answer is `n - kept`. Traps: sorting by start (one long
            early talk would block many short ones), using `>` where touching talks are allowed (`start ≥ last end`
            is correct here), and initialising "last end" to 0 when start times can be negative.
        """,
        complexity="O(n log n) time, O(1) extra space",
        starter=_fr_s,
        solution=_fr_sol,
        tests=[
            _intervals([(0, 30), (10, 20), (20, 40), (35, 50)]),
            _intervals([(1, 100), (2, 3), (4, 5), (6, 7)]),
            _intervals([(3, 4)]),
            _intervals([(4, 6), (4, 6), (4, 6)]),
            _intervals([(1, 2), (2, 5), (5, 6)]),
            _intervals([(-10, -5), (-6, 0), (-1, 3), (2, 4)]),
            _intervals([(0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]),
            _intervals([(5, 10), (0, 4), (11, 12), (3, 6), (9, 11)]),
            _intervals([(-1000000000, 1000000000), (0, 1)]),
        ],
        big=_fr_big,
    ),
    problem(
        id="cooldown-kitchen-orders",
        title="Cooking orders with a cooling gap",
        difficulty="medium",
        track="dsa",
        patterns=["greedy", "heap", "math"],
        related=["algo-greedy-heaps"],
        statement="""
            A cloud kitchen's tandoor cooks one order per minute. Orders are dish codes, single capital letters, and
            they can be cooked in **any order**. After cooking a dish, the tandoor must handle at least `gap` other
            minutes (other dishes, or idle minutes) before it cooks that same dish again.

            Print the **fewest minutes** needed to cook every order, counting idle minutes.
        """,
        input_format="""
            The first line has `L` (the number of orders) and `gap`. The second line is a string of `L` capital
            letters: the orders.
        """,
        output_format="Print one integer: the minimum number of minutes.",
        constraints=["1 ≤ L ≤ 10^5", "0 ≤ gap ≤ 1000"],
        hints=[
            "Only how many times each dish appears matters, not where. Which dish limits you the most?",
            "Lay out the most common dish first with `gap` slots between copies, then fill the slots with others.",
            "If the top count is `t` and `k` dishes share it, the frame is `(t - 1)·(gap + 1) + k`; the answer is the larger of that and `L`.",
        ],
        approach="""
            Let the most frequent dish appear `t` times. Its copies must be at least `gap + 1` minutes apart, so
            they alone need a frame of `(t - 1)` blocks of length `gap + 1`, plus a final minute. Every other dish
            that also appears `t` times needs one extra minute at the end, so the frame is
            `(t - 1)·(gap + 1) + k`, where `k` is the number of dishes tied at count `t`.

            The other dishes fit into the empty slots of the frame, placed round-robin. If there are more orders than
            slots, nothing ever has to idle and the answer is simply `L`. So the answer is
            **`max(L, (t - 1)·(gap + 1) + k)`**.

            Counting takes **O(L)**, space O(1) (26 letters). A heap-based simulation (always cook the dish with the
            most remaining orders that is allowed now) gives the same answer in O(L log 26), and is the way to go if
            you need the actual order. Traps: forgetting the tie count `k`, and assuming the answer is always the
            frame size when many different dishes make idling unnecessary.
        """,
        complexity="O(L) time, O(1) space",
        starter=_ts_s,
        solution=_ts_sol,
        tests=[
            "6 2\nPPPQQR",
            "7 3\nPPPQQQR",
            "1 5\nZ",
            "4 0\nAAAA",
            "4 3\nAAAA",
            "7 1\nABCDEFG",
            "8 2\nAAABBBCC",
            "9 4\nXXXYYYZZW",
            "10 1\nKKKKKLLLLL",
            "5 1000\nMMNNO",
        ],
        big=_ts_big,
    ),
    problem(
        id="running-median-two-heaps",
        title="Live median of incoming readings",
        difficulty="hard",
        track="dsa",
        patterns=["heap", "design"],
        related=["algo-heap-patterns"],
        statement="""
            A weather station in Shimla receives temperature readings one at a time and must report the **median** of
            all readings so far whenever asked. With an odd count, the median is the middle value in sorted order;
            with an even count, it is the average of the two middle values.

            Fill in the `MedianKeeper` class: `add(x)` stores a reading and `median()` returns the current median.
            The starter runs the commands and prints each median with one digit after the decimal point.
        """,
        input_format="""
            The first line has `q`. Each of the next `q` lines is `add x` or `median`. The first command is always
            an `add`.
        """,
        output_format="For every `median` command, the starter prints the median with one decimal place.",
        constraints=["1 ≤ q ≤ 3·10^4", "-10^9 ≤ x ≤ 10^9"],
        hints=[
            "Re-sorting on every `median` is far too slow. What do you really need to know? Only the middle.",
            "Split the readings into a smaller half and a larger half. The median depends only on the largest of the smaller half and the smallest of the larger half.",
            "Keep the smaller half in a max-heap and the larger half in a min-heap, with sizes equal or the max-heap one bigger. Rebalance after each add.",
        ],
        approach="""
            Keep the readings split into two halves:

            - `low`: the smaller half, in a **max-heap** (its top is the largest of the small values);
            - `high`: the larger half, in a **min-heap** (its top is the smallest of the large values).

            Keep two rules: every value in `low` is `≤` every value in `high`, and `low` has the same size as
            `high` or one more. Then the median is `low`'s top (odd count) or the average of both tops (even count).

            To add `x`: push it into `low`, move `low`'s top to `high` (this keeps the order rule), and if `high` is
            now bigger, move its top back to `low`. Each add is **O(log n)** and each median **O(1)**; space is O(n).

            Traps: averaging in 32-bit integers (two values near 10^9 overflow), integer division that drops the
            `.5`, and Python's `heapq` being a min-heap only, so store negated values for `low`.
        """,
        complexity="O(log n) per add, O(1) per median",
        starter=_md_s,
        solution=_md_sol,
        tests=[
            _ops(["add 12", "median", "add 4", "median", "add 9", "median"]),
            _ops(["add -3", "add -8", "median", "add 5", "add 5", "median"]),
            _ops(["add 7", "median"]),
            _ops(["add 1000000000", "add 999999999", "median"]),
            _ops(["add -1000000000", "add -999999999", "median", "add -1000000000", "median"]),
            _ops(["add 2", "add 2", "add 2", "median", "add 3", "median"]),
            _ops(["add 10", "add 1", "add 8", "add 3", "add 6", "median", "add 4", "median"]),
            _ops(["add 0", "median", "median", "add 1", "median"]),
            _ops(["add 5", "add 4", "add 3", "add 2", "add 1", "median", "add 0", "median"]),
        ],
        compare="float",
        big=_md_big,
    ),
    problem(
        id="smallest-no-repeat-neighbours",
        title="Alphabetically smallest arrangement with no equal neighbours",
        difficulty="hard",
        track="dsa",
        patterns=["greedy", "strings", "heap"],
        related=["algo-greedy-heaps"],
        statement="""
            A sign painter has a bag of lowercase letter tiles and wants to line up **all** of them so that no two
            equal letters stand next to each other. Among all such lines, the client wants the one that comes first
            in dictionary order.

            Print that arrangement, or `IMPOSSIBLE` if no arrangement works.
        """,
        input_format="One line: a string `s` of lowercase letters (the tiles).",
        output_format="Print the alphabetically smallest valid arrangement, or `IMPOSSIBLE`.",
        constraints=["1 ≤ |s| ≤ 10^5", "s has only the letters a-z"],
        hints=[
            "First decide whether any arrangement exists. How many copies of one letter can you fit into a line of length `L` without neighbours?",
            "A line of length `L` fits at most `⌈L/2⌉` copies of one letter. Now build the answer left to right, trying the smallest letter first.",
            "Place letter `c` only if the remaining tiles can still be arranged without starting with `c`: the biggest count must be `≤ ⌈R/2⌉`, and if `R` is odd, `c` itself must not have exactly `⌈R/2⌉` left.",
        ],
        approach="""
            **Existence:** a letter with count `m` needs `m - 1` other tiles between its copies, so an arrangement
            exists exactly when `m ≤ ⌈L/2⌉` for the most common letter.

            **Smallest:** build the answer greedily, one position at a time, trying letters from `a` to `z`. A letter
            `c` (different from the previous one) is allowed if, after placing it, the remaining `R` tiles can still
            be arranged with a first tile **other than `c`**. That holds exactly when the largest remaining count is
            `≤ ⌈R/2⌉`, **except** when `R` is odd and `c` itself has `⌈R/2⌉` left, since then `c` would have to come
            first. Picking the smallest allowed letter at each step gives the dictionary-smallest result, because a
            smaller letter at an earlier position beats anything later.

            Each position tries at most 26 letters, each check scans 26 counts: **O(26² · L)** in the worst case, and
            usually much less. A popular trap is the max-heap approach (always place the most common letter): it
            builds *a* valid line, but not the smallest one.
        """,
        complexity="O(26² · L) time, O(1) extra space",
        starter=_ra_s,
        solution=_ra_sol,
        tests=[
            "bbaac",
            "kkkm",
            "z",
            "zz",
            "xxy",
            "aabbb",
            "abcabc",
            "ccccbbbbaa",
            "bananas",
            "mississippi",
            "zzzyyx",
        ],
        big=_ra_big,
    ),
]
