"""Graph path problems: Dijkstra, Bellman-Ford, Floyd-Warshall, union-find and minimum spanning trees."""
from __future__ import annotations

import random
import textwrap

from plib import code, md, problem

LANGS = ("python", "cpp", "java")

# Shared fast token reader for the Java programs.
_JREAD = """
    static BufferedReader br = new BufferedReader(new InputStreamReader(System.in), 1 << 16);
    static StringTokenizer st;

    static String next() throws IOException {
        while (st == null || !st.hasMoreTokens()) st = new StringTokenizer(br.readLine());
        return st.nextToken();
    }

    static int nextInt() throws IOException {
        return Integer.parseInt(next());
    }
"""


def _build(tpl: str, fn: str, lang: str) -> str:
    t = code(tpl)
    if lang == "java":
        t = t.replace("    @READER@\n", textwrap.indent(code(_JREAD), "    "))
        return t.replace("    @FN@\n", textwrap.indent(code(fn), "    "))
    return t.replace("@FN@\n", code(fn))


def _progs(tpl: dict, start: dict, done: dict) -> tuple[dict, dict]:
    return (
        {l: _build(tpl[l], start[l], l) for l in LANGS},
        {l: _build(tpl[l], done[l], l) for l in LANGS},
    )


def _wedges(head: str, edges) -> str:
    return head + "\n" + "\n".join(f"{u} {v} {w}" for u, v, w in edges)


# ---------------------------------------------------------------- 1. Dijkstra from the depot

_DEPOT_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m, s = int(data[0]), int(data[1]), int(data[2])
            roads = [(int(data[3 + 3 * i]), int(data[4 + 3 * i]), int(data[5 + 3 * i])) for i in range(m)]
            print(" ".join(map(str, solve(n, s, roads))))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m, s;
            cin >> n >> m >> s;
            vector<array<int, 3>> roads(m);
            for (auto& r : roads) cin >> r[0] >> r[1] >> r[2];
            vector<long long> dist = solve(n, s, roads);
            string out;
            for (int i = 0; i < n; i++) {
                if (i) out += ' ';
                out += to_string(dist[i]);
            }
            cout << out << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt(), m = nextInt(), s = nextInt();
                int[][] roads = new int[m][3];
                for (int i = 0; i < m; i++)
                    for (int j = 0; j < 3; j++) roads[i][j] = nextInt();
                long[] dist = solve(n, s, roads);
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < n; i++) {
                    if (i > 0) sb.append(' ');
                    sb.append(dist[i]);
                }
                System.out.println(sb);
            }
        }
    """,
}
_DEPOT_START = {
    "python": """
        def solve(n: int, s: int, roads: list[tuple[int, int, int]]) -> list[int]:
            # Return the shortest time from s to each town 1..n (-1 if unreachable).
            return [-1] * n
    """,
    "cpp": """
        // Return the shortest time from s to each town 1..n (-1 if unreachable).
        vector<long long> solve(int n, int s, const vector<array<int, 3>>& roads) {
            return vector<long long>(n, -1);
        }
    """,
    "java": """
        // Return the shortest time from s to each town 1..n (-1 if unreachable).
        static long[] solve(int n, int s, int[][] roads) {
            long[] dist = new long[n];
            Arrays.fill(dist, -1);
            return dist;
        }
    """,
}
_DEPOT_DONE = {
    "python": """
        import heapq


        def solve(n: int, s: int, roads: list[tuple[int, int, int]]) -> list[int]:
            adj = [[] for _ in range(n + 1)]
            for u, v, w in roads:
                adj[u].append((v, w))
            inf = float("inf")
            dist = [inf] * (n + 1)
            dist[s] = 0
            heap = [(0, s)]
            while heap:
                d, u = heapq.heappop(heap)
                if d > dist[u]:
                    continue  # stale entry
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heapq.heappush(heap, (nd, v))
            return [d if d != inf else -1 for d in dist[1:]]
    """,
    "cpp": """
        vector<long long> solve(int n, int s, const vector<array<int, 3>>& roads) {
            vector<vector<pair<int, int>>> adj(n + 1);
            for (auto& r : roads) adj[r[0]].push_back({r[1], r[2]});
            const long long INF = LLONG_MAX;
            vector<long long> dist(n + 1, INF);
            priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
            dist[s] = 0;
            pq.push({0, s});
            while (!pq.empty()) {
                auto [d, u] = pq.top();
                pq.pop();
                if (d > dist[u]) continue;  // stale entry
                for (auto [v, w] : adj[u])
                    if (d + w < dist[v]) {
                        dist[v] = d + w;
                        pq.push({dist[v], v});
                    }
            }
            vector<long long> out(n);
            for (int i = 1; i <= n; i++) out[i - 1] = dist[i] == INF ? -1 : dist[i];
            return out;
        }
    """,
    "java": """
        static long[] solve(int n, int s, int[][] roads) {
            List<List<int[]>> adj = new ArrayList<>();
            for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
            for (int[] r : roads) adj.get(r[0]).add(new int[] {r[1], r[2]});
            long[] dist = new long[n + 1];
            Arrays.fill(dist, Long.MAX_VALUE);
            PriorityQueue<long[]> pq = new PriorityQueue<>((a, b) -> Long.compare(a[0], b[0]));
            dist[s] = 0;
            pq.add(new long[] {0, s});
            while (!pq.isEmpty()) {
                long[] top = pq.poll();
                int u = (int) top[1];
                if (top[0] > dist[u]) continue; // stale entry
                for (int[] e : adj.get(u)) {
                    long nd = top[0] + e[1];
                    if (nd < dist[e[0]]) {
                        dist[e[0]] = nd;
                        pq.add(new long[] {nd, e[0]});
                    }
                }
            }
            long[] out = new long[n];
            for (int i = 1; i <= n; i++) out[i - 1] = dist[i] == Long.MAX_VALUE ? -1 : dist[i];
            return out;
        }
    """,
}


def _depot_big():
    rnd = random.Random(1001)
    n, m = 10_000, 18_000
    edges = [(i, i + 1, rnd.randint(1, 10_000)) for i in range(1, 6000)]
    while len(edges) < m:
        edges.append((rnd.randint(1, n), rnd.randint(1, n), rnd.randint(0, 10_000)))
    rnd.shuffle(edges)
    return [_wedges(f"{n} {m} 1", edges)]


# ---------------------------------------------------------------- 2. alarm from several towers

_ALARM_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m, s = int(data[0]), int(data[1]), int(data[2])
            starts = [int(x) for x in data[3 : 3 + s]]
            base = 3 + s
            links = [(int(data[base + 3 * i]), int(data[base + 3 * i + 1]), int(data[base + 3 * i + 2])) for i in range(m)]
            print(solve(n, starts, links))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m, s;
            cin >> n >> m >> s;
            vector<int> starts(s);
            for (auto& x : starts) cin >> x;
            vector<array<int, 3>> links(m);
            for (auto& l : links) cin >> l[0] >> l[1] >> l[2];
            cout << solve(n, starts, links) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt(), m = nextInt(), s = nextInt();
                int[] starts = new int[s];
                for (int i = 0; i < s; i++) starts[i] = nextInt();
                int[][] links = new int[m][3];
                for (int i = 0; i < m; i++)
                    for (int j = 0; j < 3; j++) links[i][j] = nextInt();
                System.out.println(solve(n, starts, links));
            }
        }
    """,
}
_ALARM_START = {
    "python": """
        def solve(n: int, starts: list[int], links: list[tuple[int, int, int]]) -> int:
            # Return the second at which the last tower hears the alarm, or -1.
            return -1
    """,
    "cpp": """
        // Return the second at which the last tower hears the alarm, or -1.
        long long solve(int n, const vector<int>& starts, const vector<array<int, 3>>& links) {
            return -1;
        }
    """,
    "java": """
        // Return the second at which the last tower hears the alarm, or -1.
        static long solve(int n, int[] starts, int[][] links) {
            return -1;
        }
    """,
}
_ALARM_DONE = {
    "python": """
        import heapq


        def solve(n: int, starts: list[int], links: list[tuple[int, int, int]]) -> int:
            adj = [[] for _ in range(n + 1)]
            for u, v, t in links:
                adj[u].append((v, t))
                adj[v].append((u, t))
            inf = float("inf")
            dist = [inf] * (n + 1)
            heap = []
            for s in starts:
                if dist[s]:
                    dist[s] = 0
                    heap.append((0, s))
            while heap:
                d, u = heapq.heappop(heap)
                if d > dist[u]:
                    continue
                for v, t in adj[u]:
                    if d + t < dist[v]:
                        dist[v] = d + t
                        heapq.heappush(heap, (d + t, v))
            last = max(dist[1:])
            return -1 if last == inf else last
    """,
    "cpp": """
        long long solve(int n, const vector<int>& starts, const vector<array<int, 3>>& links) {
            vector<vector<pair<int, int>>> adj(n + 1);
            for (auto& l : links) {
                adj[l[0]].push_back({l[1], l[2]});
                adj[l[1]].push_back({l[0], l[2]});
            }
            const long long INF = LLONG_MAX;
            vector<long long> dist(n + 1, INF);
            priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
            for (int s : starts)
                if (dist[s] != 0) {
                    dist[s] = 0;
                    pq.push({0, s});
                }
            while (!pq.empty()) {
                auto [d, u] = pq.top();
                pq.pop();
                if (d > dist[u]) continue;
                for (auto [v, t] : adj[u])
                    if (d + t < dist[v]) {
                        dist[v] = d + t;
                        pq.push({dist[v], v});
                    }
            }
            long long last = *max_element(dist.begin() + 1, dist.end());
            return last == INF ? -1 : last;
        }
    """,
    "java": """
        static long solve(int n, int[] starts, int[][] links) {
            List<List<int[]>> adj = new ArrayList<>();
            for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
            for (int[] l : links) {
                adj.get(l[0]).add(new int[] {l[1], l[2]});
                adj.get(l[1]).add(new int[] {l[0], l[2]});
            }
            long[] dist = new long[n + 1];
            Arrays.fill(dist, Long.MAX_VALUE);
            PriorityQueue<long[]> pq = new PriorityQueue<>((a, b) -> Long.compare(a[0], b[0]));
            for (int s : starts)
                if (dist[s] != 0) {
                    dist[s] = 0;
                    pq.add(new long[] {0, s});
                }
            while (!pq.isEmpty()) {
                long[] top = pq.poll();
                int u = (int) top[1];
                if (top[0] > dist[u]) continue;
                for (int[] e : adj.get(u)) {
                    long nd = top[0] + e[1];
                    if (nd < dist[e[0]]) {
                        dist[e[0]] = nd;
                        pq.add(new long[] {nd, e[0]});
                    }
                }
            }
            long last = 0;
            for (int i = 1; i <= n; i++) last = Math.max(last, dist[i]);
            return last == Long.MAX_VALUE ? -1 : last;
        }
    """,
}


def _alarm_big():
    rnd = random.Random(1002)
    n, m = 10_000, 18_000
    edges = [(i, i + 1, rnd.randint(1, 10_000)) for i in range(1, n)]
    while len(edges) < m:
        edges.append((rnd.randint(1, n), rnd.randint(1, n), rnd.randint(1, 10_000)))
    rnd.shuffle(edges)
    starts = rnd.sample(range(1, n + 1), 5)
    return [_wedges(f"{n} {m} 5\n{' '.join(map(str, starts))}", edges)]


# ---------------------------------------------------------------- 3. cheapest fare with at most k stops

_FARE_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m, src, dst, k = (int(x) for x in data[:5])
            flights = [(int(data[5 + 3 * i]), int(data[6 + 3 * i]), int(data[7 + 3 * i])) for i in range(m)]
            print(solve(n, src, dst, k, flights))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m, src, dst, k;
            cin >> n >> m >> src >> dst >> k;
            vector<array<int, 3>> flights(m);
            for (auto& f : flights) cin >> f[0] >> f[1] >> f[2];
            cout << solve(n, src, dst, k, flights) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt(), m = nextInt(), src = nextInt(), dst = nextInt(), k = nextInt();
                int[][] flights = new int[m][3];
                for (int i = 0; i < m; i++)
                    for (int j = 0; j < 3; j++) flights[i][j] = nextInt();
                System.out.println(solve(n, src, dst, k, flights));
            }
        }
    """,
}
_FARE_START = {
    "python": """
        def solve(n: int, src: int, dst: int, k: int, flights: list[tuple[int, int, int]]) -> int:
            # Return the cheapest fare from src to dst with at most k stops in between, or -1.
            return -1
    """,
    "cpp": """
        // Return the cheapest fare from src to dst with at most k stops in between, or -1.
        long long solve(int n, int src, int dst, int k, const vector<array<int, 3>>& flights) {
            return -1;
        }
    """,
    "java": """
        // Return the cheapest fare from src to dst with at most k stops in between, or -1.
        static long solve(int n, int src, int dst, int k, int[][] flights) {
            return -1;
        }
    """,
}
_FARE_DONE = {
    "python": """
        def solve(n: int, src: int, dst: int, k: int, flights: list[tuple[int, int, int]]) -> int:
            inf = float("inf")
            cost = [inf] * (n + 1)
            cost[src] = 0
            for _ in range(k + 1):  # round r allows paths of up to r flights
                nxt = cost[:]
                for u, v, p in flights:
                    if cost[u] + p < nxt[v]:
                        nxt[v] = cost[u] + p
                cost = nxt
            return -1 if cost[dst] == inf else cost[dst]
    """,
    "cpp": """
        long long solve(int n, int src, int dst, int k, const vector<array<int, 3>>& flights) {
            const long long INF = LLONG_MAX / 4;
            vector<long long> cost(n + 1, INF);
            cost[src] = 0;
            for (int r = 0; r <= k; r++) {  // round r allows paths of up to r + 1 flights
                vector<long long> nxt = cost;
                for (auto& f : flights)
                    if (cost[f[0]] != INF && cost[f[0]] + f[2] < nxt[f[1]]) nxt[f[1]] = cost[f[0]] + f[2];
                cost.swap(nxt);
            }
            return cost[dst] == INF ? -1 : cost[dst];
        }
    """,
    "java": """
        static long solve(int n, int src, int dst, int k, int[][] flights) {
            final long INF = Long.MAX_VALUE / 4;
            long[] cost = new long[n + 1];
            Arrays.fill(cost, INF);
            cost[src] = 0;
            for (int r = 0; r <= k; r++) { // round r allows paths of up to r + 1 flights
                long[] nxt = cost.clone();
                for (int[] f : flights)
                    if (cost[f[0]] != INF && cost[f[0]] + f[2] < nxt[f[1]]) nxt[f[1]] = cost[f[0]] + f[2];
                cost = nxt;
            }
            return cost[dst] == INF ? -1 : cost[dst];
        }
    """,
}


def _fare_big():
    rnd = random.Random(1003)
    n, m, k = 500, 6000, 100
    edges = [(i, i + 1, 1) for i in range(1, 150)]  # a cheap 149-flight route: too many stops
    edges += [(1, 150, 9000)]
    while len(edges) < m:
        u, v = rnd.sample(range(1, n + 1), 2)
        edges.append((u, v, rnd.randint(50, 10_000)))
    rnd.shuffle(edges)
    return [_wedges(f"{n} {m} 1 150 {k}", edges), _wedges(f"{n} {m} 1 150 60", edges)]


# ---------------------------------------------------------------- 4. extra cable

_CABLE_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            cables = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]
            u, v = solve(n, cables)
            print(u, v)


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            vector<pair<int, int>> cables(n);
            for (auto& [a, b] : cables) cin >> a >> b;
            auto [u, v] = solve(n, cables);
            cout << u << ' ' << v << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt();
                int[][] cables = new int[n][2];
                for (int i = 0; i < n; i++) {
                    cables[i][0] = nextInt();
                    cables[i][1] = nextInt();
                }
                int[] ans = solve(n, cables);
                System.out.println(ans[0] + " " + ans[1]);
            }
        }
    """,
}
_CABLE_START = {
    "python": """
        def solve(n: int, cables: list[tuple[int, int]]) -> tuple[int, int]:
            # Return the cable to remove (the last one in the list that lies on the loop).
            return (-1, -1)
    """,
    "cpp": """
        // Return the cable to remove (the last one in the list that lies on the loop).
        pair<int, int> solve(int n, const vector<pair<int, int>>& cables) {
            return {-1, -1};
        }
    """,
    "java": """
        // Return the cable to remove (the last one in the list that lies on the loop).
        static int[] solve(int n, int[][] cables) {
            return new int[] {-1, -1};
        }
    """,
}
_CABLE_DONE = {
    "python": """
        def solve(n: int, cables: list[tuple[int, int]]) -> tuple[int, int]:
            parent = list(range(n + 1))

            def find(x: int) -> int:
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            for a, b in cables:
                ra, rb = find(a), find(b)
                if ra == rb:
                    return (a, b)  # a and b were already connected: this cable closes the loop
                parent[ra] = rb
            return (-1, -1)
    """,
    "cpp": """
        pair<int, int> solve(int n, const vector<pair<int, int>>& cables) {
            vector<int> parent(n + 1);
            iota(parent.begin(), parent.end(), 0);
            auto find = [&](int x) {
                while (parent[x] != x) x = parent[x] = parent[parent[x]];
                return x;
            };
            for (auto [a, b] : cables) {
                int ra = find(a), rb = find(b);
                if (ra == rb) return {a, b};  // already connected: this cable closes the loop
                parent[ra] = rb;
            }
            return {-1, -1};
        }
    """,
    "java": """
        static int[] parent;

        static int find(int x) {
            while (parent[x] != x) x = parent[x] = parent[parent[x]];
            return x;
        }

        static int[] solve(int n, int[][] cables) {
            parent = new int[n + 1];
            for (int i = 0; i <= n; i++) parent[i] = i;
            for (int[] c : cables) {
                int ra = find(c[0]), rb = find(c[1]);
                if (ra == rb) return new int[] {c[0], c[1]}; // already connected: closes the loop
                parent[ra] = rb;
            }
            return new int[] {-1, -1};
        }
    """,
}


def _cable_big():
    rnd = random.Random(1004)
    out = []
    for n in (20_000, 20_000):
        label = list(range(1, n + 1))
        rnd.shuffle(label)
        edges = [(label[i], label[rnd.randrange(max(0, i - 3), i)]) for i in range(1, n)]
        a, b = rnd.sample(range(1, n + 1), 2)
        edges.append((a, b))
        rnd.shuffle(edges)
        edges = [(v, u) if rnd.random() < 0.5 else (u, v) for u, v in edges]
        out.append(f"{n}\n" + "\n".join(f"{u} {v}" for u, v in edges))
    return out


# ---------------------------------------------------------------- 5. merge contact cards

_CONTACT_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            cards = []
            pos = 1
            for _ in range(n):
                name, k = data[pos], int(data[pos + 1])
                cards.append((name, data[pos + 2 : pos + 2 + k]))
                pos += 2 + k
            people = solve(cards)
            print(len(people))
            for name, emails in people:
                print(name, " ".join(emails))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            vector<pair<string, vector<string>>> cards(n);
            for (auto& [name, emails] : cards) {
                int k;
                cin >> name >> k;
                emails.resize(k);
                for (auto& e : emails) cin >> e;
            }
            auto people = solve(cards);
            string out = to_string(people.size()) + "\\n";
            for (auto& [name, emails] : people) {
                out += name;
                for (auto& e : emails) out += " " + e;
                out += "\\n";
            }
            cout << out;
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt();
                String[] names = new String[n];
                String[][] emails = new String[n][];
                for (int i = 0; i < n; i++) {
                    names[i] = next();
                    int k = nextInt();
                    emails[i] = new String[k];
                    for (int j = 0; j < k; j++) emails[i][j] = next();
                }
                List<List<String>> people = solve(names, emails);
                StringBuilder sb = new StringBuilder();
                sb.append(people.size()).append('\\n');
                for (List<String> p : people) sb.append(String.join(" ", p)).append('\\n');
                System.out.print(sb);
            }
        }
    """,
}
_CONTACT_START = {
    "python": """
        def solve(cards: list[tuple[str, list[str]]]) -> list[tuple[str, list[str]]]:
            # Return (name, sorted distinct emails) per person, people ordered by their smallest email.
            return []
    """,
    "cpp": """
        // Return {name, sorted distinct emails} per person, people ordered by their smallest email.
        vector<pair<string, vector<string>>> solve(const vector<pair<string, vector<string>>>& cards) {
            return {};
        }
    """,
    "java": """
        // Return one list per person: name, then sorted distinct emails; people ordered by smallest email.
        static List<List<String>> solve(String[] names, String[][] emails) {
            return new ArrayList<>();
        }
    """,
}
_CONTACT_DONE = {
    "python": """
        def solve(cards: list[tuple[str, list[str]]]) -> list[tuple[str, list[str]]]:
            parent = list(range(len(cards)))

            def find(x: int) -> int:
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            owner: dict[str, int] = {}  # email -> first card that had it
            for i, (_, emails) in enumerate(cards):
                for e in emails:
                    if e in owner:
                        parent[find(i)] = find(owner[e])
                    else:
                        owner[e] = i
            groups: dict[int, set[str]] = {}
            for e, i in owner.items():
                groups.setdefault(find(i), set()).add(e)
            people = [(cards[root][0], sorted(es)) for root, es in groups.items()]
            people.sort(key=lambda p: p[1][0])
            return people
    """,
    "cpp": """
        vector<pair<string, vector<string>>> solve(const vector<pair<string, vector<string>>>& cards) {
            int n = cards.size();
            vector<int> parent(n);
            iota(parent.begin(), parent.end(), 0);
            auto find = [&](int x) {
                while (parent[x] != x) x = parent[x] = parent[parent[x]];
                return x;
            };
            unordered_map<string, int> owner;  // email -> first card that had it
            for (int i = 0; i < n; i++)
                for (auto& e : cards[i].second) {
                    auto it = owner.find(e);
                    if (it == owner.end()) owner.emplace(e, i);
                    else parent[find(i)] = find(it->second);
                }
            unordered_map<int, vector<string>> groups;
            for (auto& [e, i] : owner) groups[find(i)].push_back(e);
            vector<pair<string, vector<string>>> people;
            for (auto& [root, es] : groups) {
                sort(es.begin(), es.end());
                people.push_back({cards[root].first, es});
            }
            sort(people.begin(), people.end(), [](auto& a, auto& b) { return a.second[0] < b.second[0]; });
            return people;
        }
    """,
    "java": """
        static int[] parent;

        static int find(int x) {
            while (parent[x] != x) x = parent[x] = parent[parent[x]];
            return x;
        }

        static List<List<String>> solve(String[] names, String[][] emails) {
            int n = names.length;
            parent = new int[n];
            for (int i = 0; i < n; i++) parent[i] = i;
            HashMap<String, Integer> owner = new HashMap<>(); // email -> first card that had it
            for (int i = 0; i < n; i++)
                for (String e : emails[i]) {
                    Integer j = owner.get(e);
                    if (j == null) owner.put(e, i);
                    else parent[find(i)] = find(j);
                }
            HashMap<Integer, List<String>> groups = new HashMap<>();
            for (Map.Entry<String, Integer> en : owner.entrySet())
                groups.computeIfAbsent(find(en.getValue()), x -> new ArrayList<>()).add(en.getKey());
            List<List<String>> people = new ArrayList<>();
            for (Map.Entry<Integer, List<String>> g : groups.entrySet()) {
                List<String> es = g.getValue();
                Collections.sort(es);
                List<String> p = new ArrayList<>();
                p.add(names[g.getKey()]);
                p.addAll(es);
                people.add(p);
            }
            people.sort((a, b) -> a.get(1).compareTo(b.get(1)));
            return people;
        }
    """,
}


def _contact_big():
    rnd = random.Random(1005)
    people = 1500
    first = ["aarav", "diya", "kabir", "meera", "rohan", "sana", "tara", "vivek", "zoya", "ishaan"]
    pool = {p: [f"{first[p % 10]}{p}.{j}@mail.in" for j in range(rnd.randint(1, 6))] for p in range(people)}
    cards = []
    for p in range(people):
        for _ in range(rnd.randint(1, 3)):
            es = rnd.sample(pool[p], rnd.randint(1, len(pool[p])))
            cards.append((first[p % 10], es))
    rnd.shuffle(cards)
    return [f"{len(cards)}\n" + "\n".join(f"{nm} {len(es)} {' '.join(es)}" for nm, es in cards)]


# ---------------------------------------------------------------- 6. cheapest road network (MST)

_MST_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m = int(data[0]), int(data[1])
            roads = [(int(data[2 + 3 * i]), int(data[3 + 3 * i]), int(data[4 + 3 * i])) for i in range(m)]
            print(solve(n, roads))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m;
            cin >> n >> m;
            vector<array<int, 3>> roads(m);
            for (auto& r : roads) cin >> r[0] >> r[1] >> r[2];
            cout << solve(n, roads) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt(), m = nextInt();
                int[][] roads = new int[m][3];
                for (int i = 0; i < m; i++)
                    for (int j = 0; j < 3; j++) roads[i][j] = nextInt();
                System.out.println(solve(n, roads));
            }
        }
    """,
}
_MST_START = {
    "python": """
        def solve(n: int, roads: list[tuple[int, int, int]]) -> int:
            # Return the least total cost that connects all n villages, or -1.
            return -1
    """,
    "cpp": """
        // Return the least total cost that connects all n villages, or -1.
        long long solve(int n, vector<array<int, 3>>& roads) {
            return -1;
        }
    """,
    "java": """
        // Return the least total cost that connects all n villages, or -1.
        static long solve(int n, int[][] roads) {
            return -1;
        }
    """,
}
_MST_DONE = {
    "python": """
        def solve(n: int, roads: list[tuple[int, int, int]]) -> int:
            parent = list(range(n + 1))

            def find(x: int) -> int:
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            total, used = 0, 0
            for u, v, c in sorted(roads, key=lambda r: r[2]):
                ru, rv = find(u), find(v)
                if ru != rv:
                    parent[ru] = rv
                    total += c
                    used += 1
                    if used == n - 1:
                        break
            return total if used == n - 1 else -1
    """,
    "cpp": """
        long long solve(int n, vector<array<int, 3>>& roads) {
            sort(roads.begin(), roads.end(), [](auto& a, auto& b) { return a[2] < b[2]; });
            vector<int> parent(n + 1);
            iota(parent.begin(), parent.end(), 0);
            auto find = [&](int x) {
                while (parent[x] != x) x = parent[x] = parent[parent[x]];
                return x;
            };
            long long total = 0;
            int used = 0;
            for (auto& r : roads) {
                int a = find(r[0]), b = find(r[1]);
                if (a == b) continue;
                parent[a] = b;
                total += r[2];
                if (++used == n - 1) break;
            }
            return used == n - 1 ? total : -1;
        }
    """,
    "java": """
        static int[] parent;

        static int find(int x) {
            while (parent[x] != x) x = parent[x] = parent[parent[x]];
            return x;
        }

        static long solve(int n, int[][] roads) {
            Arrays.sort(roads, (a, b) -> Integer.compare(a[2], b[2]));
            parent = new int[n + 1];
            for (int i = 0; i <= n; i++) parent[i] = i;
            long total = 0;
            int used = 0;
            for (int[] r : roads) {
                if (used == n - 1) break;
                int a = find(r[0]), b = find(r[1]);
                if (a == b) continue;
                parent[a] = b;
                total += r[2];
                used++;
            }
            return used == n - 1 ? total : -1;
        }
    """,
}


def _mst_big():
    rnd = random.Random(1006)
    n, m = 10_000, 17_000
    label = list(range(1, n + 1))
    rnd.shuffle(label)
    edges = [(label[i], label[rnd.randrange(i)], rnd.randint(1, 10**6)) for i in range(1, n)]
    while len(edges) < m:
        u, v = rnd.sample(range(1, n + 1), 2)
        edges.append((u, v, rnd.randint(1, 10**6)))
    rnd.shuffle(edges)
    split = [e for e in edges if e[0] != label[0] and e[1] != label[0]]
    return [_wedges(f"{n} {m}", edges), _wedges(f"{n} {len(split)}", split)]


# ---------------------------------------------------------------- 7. gentlest hike

_HIKE_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            r, c = int(data[0]), int(data[1])
            vals = [int(x) for x in data[2 : 2 + r * c]]
            height = [vals[i * c : (i + 1) * c] for i in range(r)]
            print(solve(height))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int r, c;
            cin >> r >> c;
            vector<vector<int>> height(r, vector<int>(c));
            for (auto& row : height)
                for (auto& v : row) cin >> v;
            cout << solve(height) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int r = nextInt(), c = nextInt();
                int[][] height = new int[r][c];
                for (int i = 0; i < r; i++)
                    for (int j = 0; j < c; j++) height[i][j] = nextInt();
                System.out.println(solve(height));
            }
        }
    """,
}
_HIKE_START = {
    "python": """
        def solve(height: list[list[int]]) -> int:
            # Return the smallest possible steepest step on a route from top-left to bottom-right.
            return 0
    """,
    "cpp": """
        // Return the smallest possible steepest step on a route from top-left to bottom-right.
        int solve(const vector<vector<int>>& height) {
            return 0;
        }
    """,
    "java": """
        // Return the smallest possible steepest step on a route from top-left to bottom-right.
        static int solve(int[][] height) {
            return 0;
        }
    """,
}
_HIKE_DONE = {
    "python": """
        import heapq


        def solve(height: list[list[int]]) -> int:
            rows, cols = len(height), len(height[0])
            best = [[float("inf")] * cols for _ in range(rows)]
            best[0][0] = 0
            heap = [(0, 0, 0)]
            while heap:
                e, x, y = heapq.heappop(heap)
                if x == rows - 1 and y == cols - 1:
                    return e
                if e > best[x][y]:
                    continue
                h = height[x][y]
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < rows and 0 <= ny < cols:
                        ne = max(e, abs(height[nx][ny] - h))
                        if ne < best[nx][ny]:
                            best[nx][ny] = ne
                            heapq.heappush(heap, (ne, nx, ny))
            return 0
    """,
    "cpp": """
        int solve(const vector<vector<int>>& height) {
            int rows = height.size(), cols = height[0].size();
            vector<vector<int>> best(rows, vector<int>(cols, INT_MAX));
            priority_queue<array<int, 3>, vector<array<int, 3>>, greater<>> pq;
            best[0][0] = 0;
            pq.push({0, 0, 0});
            int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
            while (!pq.empty()) {
                auto [e, x, y] = pq.top();
                pq.pop();
                if (x == rows - 1 && y == cols - 1) return e;
                if (e > best[x][y]) continue;
                for (int d = 0; d < 4; d++) {
                    int nx = x + dx[d], ny = y + dy[d];
                    if (nx < 0 || nx >= rows || ny < 0 || ny >= cols) continue;
                    int ne = max(e, abs(height[nx][ny] - height[x][y]));
                    if (ne < best[nx][ny]) {
                        best[nx][ny] = ne;
                        pq.push({ne, nx, ny});
                    }
                }
            }
            return 0;
        }
    """,
    "java": """
        static int solve(int[][] height) {
            int rows = height.length, cols = height[0].length;
            int[][] best = new int[rows][cols];
            for (int[] row : best) Arrays.fill(row, Integer.MAX_VALUE);
            PriorityQueue<int[]> pq = new PriorityQueue<>((a, b) -> Integer.compare(a[0], b[0]));
            best[0][0] = 0;
            pq.add(new int[] {0, 0, 0});
            int[] dx = {1, -1, 0, 0}, dy = {0, 0, 1, -1};
            while (!pq.isEmpty()) {
                int[] t = pq.poll();
                int e = t[0], x = t[1], y = t[2];
                if (x == rows - 1 && y == cols - 1) return e;
                if (e > best[x][y]) continue;
                for (int d = 0; d < 4; d++) {
                    int nx = x + dx[d], ny = y + dy[d];
                    if (nx < 0 || nx >= rows || ny < 0 || ny >= cols) continue;
                    int ne = Math.max(e, Math.abs(height[nx][ny] - height[x][y]));
                    if (ne < best[nx][ny]) {
                        best[nx][ny] = ne;
                        pq.add(new int[] {ne, nx, ny});
                    }
                }
            }
            return 0;
        }
    """,
}


def _hike_big():
    rnd = random.Random(1007)
    n = 200
    rough = [[rnd.randint(0, 99_999) for _ in range(n)] for _ in range(n)]
    slope = [[r * 300 + c * 200 + rnd.randint(0, 2000) for c in range(n)] for r in range(n)]
    return [
        f"{n} {n}\n" + "\n".join(" ".join(map(str, row)) for row in rough),
        f"{n} {n}\n" + "\n".join(" ".join(map(str, row)) for row in slope),
    ]


# ---------------------------------------------------------------- 8. Bellman-Ford with loop check

_BF_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m, s = int(data[0]), int(data[1]), int(data[2])
            edges = [(int(data[3 + 3 * i]), int(data[4 + 3 * i]), int(data[5 + 3 * i])) for i in range(m)]
            dist = solve(n, s, edges)
            if dist is None:
                print("CYCLE")
            else:
                print(" ".join("INF" if d is None else str(d) for d in dist))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        const long long INF = LLONG_MAX;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m, s;
            cin >> n >> m >> s;
            vector<array<int, 3>> edges(m);
            for (auto& e : edges) cin >> e[0] >> e[1] >> e[2];
            vector<long long> dist = solve(n, s, edges);
            if (dist.empty()) {
                cout << "CYCLE\\n";
                return 0;
            }
            string out;
            for (int i = 0; i < n; i++) {
                if (i) out += ' ';
                out += dist[i] == INF ? string("INF") : to_string(dist[i]);
            }
            cout << out << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            static final long INF = Long.MAX_VALUE;

            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt(), m = nextInt(), s = nextInt();
                int[][] edges = new int[m][3];
                for (int i = 0; i < m; i++)
                    for (int j = 0; j < 3; j++) edges[i][j] = nextInt();
                long[] dist = solve(n, s, edges);
                if (dist == null) {
                    System.out.println("CYCLE");
                    return;
                }
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < n; i++) {
                    if (i > 0) sb.append(' ');
                    if (dist[i] == INF) sb.append("INF");
                    else sb.append(dist[i]);
                }
                System.out.println(sb);
            }
        }
    """,
}
_BF_START = {
    "python": """
        def solve(n: int, s: int, edges: list[tuple[int, int, int]]) -> list[int | None] | None:
            # Return None if a negative loop is reachable from s,
            # else the distance to each node 1..n (None where unreachable).
            return [None] * n
    """,
    "cpp": """
        // Return {} if a negative loop is reachable from s,
        // else the distance to each node 1..n (INF where unreachable).
        vector<long long> solve(int n, int s, const vector<array<int, 3>>& edges) {
            return vector<long long>(n, INF);
        }
    """,
    "java": """
        // Return null if a negative loop is reachable from s,
        // else the distance to each node 1..n (INF where unreachable).
        static long[] solve(int n, int s, int[][] edges) {
            long[] dist = new long[n];
            Arrays.fill(dist, INF);
            return dist;
        }
    """,
}
_BF_DONE = {
    "python": """
        def solve(n: int, s: int, edges: list[tuple[int, int, int]]) -> list[int | None] | None:
            dist: list[int | None] = [None] * (n + 1)
            dist[s] = 0
            for _ in range(n - 1):
                changed = False
                for u, v, w in edges:
                    du = dist[u]
                    if du is not None and (dist[v] is None or du + w < dist[v]):
                        dist[v] = du + w
                        changed = True
                if not changed:
                    break
            for u, v, w in edges:  # one more round: any improvement means a reachable negative loop
                if dist[u] is not None and (dist[v] is None or dist[u] + w < dist[v]):
                    return None
            return dist[1:]
    """,
    "cpp": """
        vector<long long> solve(int n, int s, const vector<array<int, 3>>& edges) {
            vector<long long> dist(n + 1, INF);
            dist[s] = 0;
            for (int round = 0; round < n - 1; round++) {
                bool changed = false;
                for (auto& e : edges)
                    if (dist[e[0]] != INF && dist[e[0]] + e[2] < dist[e[1]]) {
                        dist[e[1]] = dist[e[0]] + e[2];
                        changed = true;
                    }
                if (!changed) break;
            }
            for (auto& e : edges)  // one more round: any improvement means a reachable negative loop
                if (dist[e[0]] != INF && dist[e[0]] + e[2] < dist[e[1]]) return {};
            return vector<long long>(dist.begin() + 1, dist.end());
        }
    """,
    "java": """
        static long[] solve(int n, int s, int[][] edges) {
            long[] dist = new long[n + 1];
            Arrays.fill(dist, INF);
            dist[s] = 0;
            for (int round = 0; round < n - 1; round++) {
                boolean changed = false;
                for (int[] e : edges)
                    if (dist[e[0]] != INF && dist[e[0]] + e[2] < dist[e[1]]) {
                        dist[e[1]] = dist[e[0]] + e[2];
                        changed = true;
                    }
                if (!changed) break;
            }
            for (int[] e : edges) // one more round: any improvement means a reachable negative loop
                if (dist[e[0]] != INF && dist[e[0]] + e[2] < dist[e[1]]) return null;
            return Arrays.copyOfRange(dist, 1, n + 1);
        }
    """,
}


def _bf_big():
    rnd = random.Random(1008)
    n, m = 300, 3000
    chain = [(i, i + 1, rnd.randint(-1000, -1)) for i in range(n - 1, 0, -1)]  # listed backwards: n-1 rounds
    extra = []
    while len(chain) + len(extra) < m:
        u, v = sorted(rnd.sample(range(1, n + 1), 2))
        extra.append((u, v, rnd.randint(1, 10**6)))  # forward and costly: the chain stays cheapest, no loop
    a = chain + extra
    loop = list(a)
    loop[-1] = (n, n // 2, 10)  # back edge; the chain from n/2 to n is negative enough to make a loop
    return [_wedges(f"{n} {m} 1", a), _wedges(f"{n} {m} 1", loop)]


# ---------------------------------------------------------------- 9. best city for the warehouse

_WARE_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m = int(data[0]), int(data[1])
            roads = [(int(data[2 + 3 * i]), int(data[3 + 3 * i]), int(data[4 + 3 * i])) for i in range(m)]
            city, far = solve(n, roads)
            print(city, far)


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m;
            cin >> n >> m;
            vector<array<int, 3>> roads(m);
            for (auto& r : roads) cin >> r[0] >> r[1] >> r[2];
            auto [city, far] = solve(n, roads);
            cout << city << ' ' << far << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt(), m = nextInt();
                int[][] roads = new int[m][3];
                for (int i = 0; i < m; i++)
                    for (int j = 0; j < 3; j++) roads[i][j] = nextInt();
                long[] ans = solve(n, roads);
                System.out.println(ans[0] + " " + ans[1]);
            }
        }
    """,
}
_WARE_START = {
    "python": """
        def solve(n: int, roads: list[tuple[int, int, int]]) -> tuple[int, int]:
            # Return (city, farthest distance) for the best warehouse city.
            return (1, 0)
    """,
    "cpp": """
        // Return {city, farthest distance} for the best warehouse city.
        pair<int, long long> solve(int n, const vector<array<int, 3>>& roads) {
            return {1, 0};
        }
    """,
    "java": """
        // Return {city, farthest distance} for the best warehouse city.
        static long[] solve(int n, int[][] roads) {
            return new long[] {1, 0};
        }
    """,
}
_WARE_DONE = {
    "python": """
        def solve(n: int, roads: list[tuple[int, int, int]]) -> tuple[int, int]:
            inf = float("inf")
            d = [[inf] * n for _ in range(n)]
            for i in range(n):
                d[i][i] = 0
            for u, v, w in roads:
                if w < d[u - 1][v - 1]:
                    d[u - 1][v - 1] = d[v - 1][u - 1] = w
            for k in range(n):
                dk = d[k]
                for i in range(n):
                    dik = d[i][k]
                    if dik == inf:
                        continue
                    d[i] = [a if a <= dik + b else dik + b for a, b in zip(d[i], dk)]
            best_city, best_far = 1, inf
            for i in range(n):
                far = max(d[i])
                if far < best_far:
                    best_city, best_far = i + 1, far
            return (best_city, best_far)
    """,
    "cpp": """
        pair<int, long long> solve(int n, const vector<array<int, 3>>& roads) {
            const long long INF = LLONG_MAX / 4;
            vector<vector<long long>> d(n, vector<long long>(n, INF));
            for (int i = 0; i < n; i++) d[i][i] = 0;
            for (auto& r : roads) {
                int u = r[0] - 1, v = r[1] - 1;
                if (r[2] < d[u][v]) d[u][v] = d[v][u] = r[2];
            }
            for (int k = 0; k < n; k++)
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < n; j++)
                        if (d[i][k] + d[k][j] < d[i][j]) d[i][j] = d[i][k] + d[k][j];
            int bestCity = 1;
            long long bestFar = INF;
            for (int i = 0; i < n; i++) {
                long long far = *max_element(d[i].begin(), d[i].end());
                if (far < bestFar) {
                    bestFar = far;
                    bestCity = i + 1;
                }
            }
            return {bestCity, bestFar};
        }
    """,
    "java": """
        static long[] solve(int n, int[][] roads) {
            final long INF = Long.MAX_VALUE / 4;
            long[][] d = new long[n][n];
            for (int i = 0; i < n; i++) {
                Arrays.fill(d[i], INF);
                d[i][i] = 0;
            }
            for (int[] r : roads) {
                int u = r[0] - 1, v = r[1] - 1;
                if (r[2] < d[u][v]) d[u][v] = d[v][u] = r[2];
            }
            for (int k = 0; k < n; k++)
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < n; j++)
                        if (d[i][k] + d[k][j] < d[i][j]) d[i][j] = d[i][k] + d[k][j];
            long bestCity = 1, bestFar = INF;
            for (int i = 0; i < n; i++) {
                long far = 0;
                for (long x : d[i]) far = Math.max(far, x);
                if (far < bestFar) {
                    bestFar = far;
                    bestCity = i + 1;
                }
            }
            return new long[] {bestCity, bestFar};
        }
    """,
}


def _ware_big():
    rnd = random.Random(1009)
    n = 150
    edges = [(i, rnd.randint(1, i - 1), rnd.randint(1, 10**6)) for i in range(2, n + 1)]
    while len(edges) < 3000:
        u, v = rnd.sample(range(1, n + 1), 2)
        edges.append((u, v, rnd.randint(1, 10**6)))
    path = [(i, i + 1, 1000) for i in range(1, n)]  # a straight line: the middle city wins
    return [_wedges(f"{n} {len(edges)}", edges), _wedges(f"{n} {len(path)}", path)]


# ---------------------------------------------------------------- 10. rail link queries

_RAIL_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, q = int(data[0]), int(data[1])
            ops = [(data[2 + 3 * i], int(data[3 + 3 * i]), int(data[4 + 3 * i])) for i in range(q)]
            answers = solve(n, ops)
            print("\\n".join("YES" if a else "NO" for a in answers))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, q;
            cin >> n >> q;
            vector<tuple<char, int, int>> ops(q);
            for (auto& [t, a, b] : ops) cin >> t >> a >> b;
            string out;
            for (bool ok : solve(n, ops)) out += ok ? "YES\\n" : "NO\\n";
            cout << out;
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int n = nextInt(), q = nextInt();
                char[] type = new char[q];
                int[] a = new int[q], b = new int[q];
                for (int i = 0; i < q; i++) {
                    type[i] = next().charAt(0);
                    a[i] = nextInt();
                    b[i] = nextInt();
                }
                StringBuilder sb = new StringBuilder();
                for (boolean ok : solve(n, type, a, b)) sb.append(ok ? "YES\\n" : "NO\\n");
                System.out.print(sb);
            }
        }
    """,
}
_RAIL_START = {
    "python": """
        def solve(n: int, ops: list[tuple[str, int, int]]) -> list[bool]:
            # Return one answer per "Q" operation: True if the two stations are connected.
            return []
    """,
    "cpp": """
        // Return one answer per 'Q' operation: true if the two stations are connected.
        vector<bool> solve(int n, const vector<tuple<char, int, int>>& ops) {
            return {};
        }
    """,
    "java": """
        // Return one answer per 'Q' operation: true if the two stations are connected.
        static List<Boolean> solve(int n, char[] type, int[] a, int[] b) {
            return new ArrayList<>();
        }
    """,
}
_RAIL_DONE = {
    "python": """
        def solve(n: int, ops: list[tuple[str, int, int]]) -> list[bool]:
            parent = list(range(n + 1))
            size = [1] * (n + 1)

            def find(x: int) -> int:
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            answers = []
            for t, a, b in ops:
                ra, rb = find(a), find(b)
                if t == "Q":
                    answers.append(ra == rb)
                elif ra != rb:
                    if size[ra] < size[rb]:
                        ra, rb = rb, ra
                    parent[rb] = ra  # hang the smaller tree under the bigger one
                    size[ra] += size[rb]
            return answers
    """,
    "cpp": """
        vector<bool> solve(int n, const vector<tuple<char, int, int>>& ops) {
            vector<int> parent(n + 1), sz(n + 1, 1);
            iota(parent.begin(), parent.end(), 0);
            auto find = [&](int x) {
                while (parent[x] != x) x = parent[x] = parent[parent[x]];
                return x;
            };
            vector<bool> answers;
            for (auto& [t, a, b] : ops) {
                int ra = find(a), rb = find(b);
                if (t == 'Q') {
                    answers.push_back(ra == rb);
                } else if (ra != rb) {
                    if (sz[ra] < sz[rb]) swap(ra, rb);
                    parent[rb] = ra;  // hang the smaller tree under the bigger one
                    sz[ra] += sz[rb];
                }
            }
            return answers;
        }
    """,
    "java": """
        static int[] parent, size;

        static int find(int x) {
            while (parent[x] != x) x = parent[x] = parent[parent[x]];
            return x;
        }

        static List<Boolean> solve(int n, char[] type, int[] a, int[] b) {
            parent = new int[n + 1];
            size = new int[n + 1];
            for (int i = 0; i <= n; i++) {
                parent[i] = i;
                size[i] = 1;
            }
            List<Boolean> answers = new ArrayList<>();
            for (int i = 0; i < type.length; i++) {
                int ra = find(a[i]), rb = find(b[i]);
                if (type[i] == 'Q') {
                    answers.add(ra == rb);
                } else if (ra != rb) {
                    if (size[ra] < size[rb]) {
                        int t = ra;
                        ra = rb;
                        rb = t;
                    }
                    parent[rb] = ra; // hang the smaller tree under the bigger one
                    size[ra] += size[rb];
                }
            }
            return answers;
        }
    """,
}


def _rail_big():
    rnd = random.Random(1010)
    n, q = 100_000, 18_000
    lines = []
    for i in range(q):
        t = "L" if rnd.random() < 0.6 else "Q"
        if i < 9000 and t == "L":
            a = rnd.randint(1, 3000)
            b = rnd.randint(1, 3000)
        else:
            a, b = rnd.randint(1, 3000), rnd.randint(1, 3000)
            if rnd.random() < 0.1:
                b = rnd.randint(1, n)
        lines.append(f"{t} {a} {b}")
    chain = [f"L {i} {i + 1}" for i in range(1, 15_000)] + [f"Q 1 {rnd.randint(1, 16_000)}" for _ in range(3000)]
    return [f"{n} {q}\n" + "\n".join(lines), f"{n} {len(chain)}\n" + "\n".join(chain)]


_DEPOT_S, _DEPOT_D = _progs(_DEPOT_TPL, _DEPOT_START, _DEPOT_DONE)
_ALARM_S, _ALARM_D = _progs(_ALARM_TPL, _ALARM_START, _ALARM_DONE)
_FARE_S, _FARE_D = _progs(_FARE_TPL, _FARE_START, _FARE_DONE)
_CABLE_S, _CABLE_D = _progs(_CABLE_TPL, _CABLE_START, _CABLE_DONE)
_CONTACT_S, _CONTACT_D = _progs(_CONTACT_TPL, _CONTACT_START, _CONTACT_DONE)
_MST_S, _MST_D = _progs(_MST_TPL, _MST_START, _MST_DONE)
_HIKE_S, _HIKE_D = _progs(_HIKE_TPL, _HIKE_START, _HIKE_DONE)
_BF_S, _BF_D = _progs(_BF_TPL, _BF_START, _BF_DONE)
_WARE_S, _WARE_D = _progs(_WARE_TPL, _WARE_START, _WARE_DONE)
_RAIL_S, _RAIL_D = _progs(_RAIL_TPL, _RAIL_START, _RAIL_DONE)


PROBLEMS = [
    problem(
        id="courier-depot-shortest-times",
        title="Shortest delivery times from the depot",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "dijkstra", "heap"],
        related=["algo-graph-shortest"],
        statement="""
            A courier company has its depot in town `s`. The region has `n` towns (numbered `1` to `n`) and `m`
            **one-way** roads; each road takes a known number of minutes to drive. Before planning routes, the company
            wants the shortest driving time from the depot to every town.

            Print, for each town from `1` to `n`, the least number of minutes needed to reach it from `s`, or `-1`
            if it can't be reached. The depot's own time is `0`.
        """,
        input_format="""
            The first line has `n`, `m` and `s`. Each of the next `m` lines has `u v w`: a one-way road from `u` to
            `v` that takes `w` minutes.
        """,
        output_format="Print `n` integers on one line: the times for towns `1` to `n`.",
        constraints=["1 ≤ n ≤ 10^4", "0 ≤ m ≤ 2·10^4", "0 ≤ w ≤ 10^4", "roads may repeat and loops `u = v` may appear"],
        hints=[
            "BFS finds fewest roads, not fewest minutes. You need to account for the weights.",
            "Always settle the unsettled town with the smallest known time next. Its time can't improve later, because no road is negative.",
            "Use a min-heap of (time, town). When you pop an entry older than the town's best time, skip it.",
        ],
        approach="""
            With non-negative road times, **Dijkstra's algorithm** finds every shortest time. Keep `dist[v]`, the best
            time known so far (`0` for `s`, infinity elsewhere), and a min-heap of `(time, town)` pairs. Pop the
            smallest pair. If its time is larger than `dist[u]`, it's a stale copy, so skip it. Otherwise relax each
            road `u → v`: when `dist[u] + w < dist[v]`, update `dist[v]` and push the new pair.

            Why is it correct? When a town is popped with its current best time, every other route to it would have
            to pass through some town still in the heap, which is at least as far, and roads only add time. So that
            popped time is final.

            Each road causes at most one push, so the cost is **O((n + m) log m)** time and O(n + m) space. Traps:
            using BFS (ignores weights), marking towns as done when they're pushed instead of popped, and forgetting
            to print `-1` for towns the depot can't reach. Dijkstra is **not** safe with negative roads: that needs
            Bellman-Ford.
        """,
        complexity="O((n + m) log m) time, O(n + m) space",
        starter=_DEPOT_S,
        solution=_DEPOT_D,
        tests=[
            "5 6 1\n1 2 4\n1 3 1\n3 2 2\n2 4 5\n3 4 8\n4 5 3",
            "4 2 2\n2 3 7\n3 2 1",
            "1 0 1",
            "3 3 1\n1 2 0\n2 3 0\n1 3 5",
            "3 4 3\n3 1 9\n3 1 4\n1 2 2\n2 2 1",
            "4 4 1\n1 2 10\n2 3 10\n3 4 10\n1 4 25",
            "6 7 4\n4 5 1\n5 6 1\n6 4 1\n4 1 100\n5 1 50\n6 1 20\n1 2 1",
            "3 1 1\n2 3 5",
        ],
        big=_depot_big,
    ),
    problem(
        id="flood-alarm-from-several-towers",
        title="Flood alarm from several towers",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "dijkstra", "heap"],
        related=["algo-graph-shortest"],
        statement="""
            A river district has `n` alarm towers (numbered `1` to `n`) joined by `m` **two-way** radio links. A
            link between towers `u` and `v` passes a message in `t` seconds. When a flood warning arrives, `s` towers
            get it directly at second `0` and start relaying it. A tower relays the moment it first hears the alarm.

            Print the second at which the **last** tower hears the alarm, or `-1` if some tower never hears it.
        """,
        input_format="""
            The first line has `n`, `m` and `s`. The second line has the `s` towers that hear the warning first
            (a tower may be listed twice). Each of the next `m` lines has `u v t`.
        """,
        output_format="Print one integer: the time the last tower hears the alarm, or `-1`.",
        constraints=["1 ≤ n ≤ 10^4", "0 ≤ m ≤ 2·10^4", "1 ≤ s ≤ n", "1 ≤ t ≤ 10^4"],
        hints=[
            "Each tower hears the alarm at its shortest time from the *nearest* starting tower.",
            "You don't need s separate searches. Start one Dijkstra with all starting towers in the heap at time 0.",
            "The answer is the largest of those shortest times, or -1 if any tower is still at infinity.",
        ],
        approach="""
            A tower hears the alarm at the shortest time from **any** starting tower. Running Dijkstra from each
            starting tower separately would repeat a lot of work. Instead, run **multi-source Dijkstra**: set the
            distance of every starting tower to `0`, push them all into the min-heap, and run the usual loop.

            This is the same as adding an imaginary tower joined to every starting tower by a 0-second link and
            running ordinary Dijkstra from it. So every distance comes out as the shortest time from the nearest
            starting tower, and correctness follows from Dijkstra's.

            When the heap is empty, the answer is the **maximum** distance over all towers. If any tower is still at
            infinity, it's in a part of the network no starting tower can reach, so print `-1`.

            Cost: **O((n + m) log m)** time and O(n + m) space. Traps: links are two-way, so add both directions;
            a starting tower listed twice must not break anything; and the answer is `0` when every tower is a
            starting tower.
        """,
        complexity="O((n + m) log m) time, O(n + m) space",
        starter=_ALARM_S,
        solution=_ALARM_D,
        tests=[
            "6 6 2\n1 6\n1 2 4\n2 3 3\n3 4 2\n4 5 6\n5 6 1\n2 5 9",
            "4 2 1\n1\n1 2 5\n3 4 5",
            "1 0 1\n1",
            "3 0 3\n1 2 3",
            "3 2 2\n2 2\n1 2 7\n2 3 4",
            "4 4 1\n4\n4 3 1\n3 2 1\n2 1 1\n4 1 10",
            "5 4 2\n1 5\n1 2 10\n2 3 10\n3 4 10\n4 5 10",
            "5 6 1\n3\n1 2 2\n1 2 1\n2 3 8\n3 4 1\n4 5 1\n5 1 1",
        ],
        big=_alarm_big,
    ),
    problem(
        id="cheapest-fare-limited-layovers",
        title="Cheapest fare with a layover limit",
        difficulty="hard",
        track="dsa",
        patterns=["graphs", "bellman-ford", "dp"],
        related=["algo-graph-shortest"],
        statement="""
            A travel site lists `m` **one-way** flights between `n` cities (numbered `1` to `n`), each with a fare in
            rupees. A traveller wants to fly from city `src` to city `dst` but will accept **at most `k` stops in
            between** (so at most `k + 1` flights).

            Print the cheapest total fare for such a trip, or `-1` if no trip fits the limit.
        """,
        input_format="""
            The first line has `n`, `m`, `src`, `dst` and `k`. Each of the next `m` lines has `u v p`: a flight from
            `u` to `v` costing `p` rupees.
        """,
        output_format="Print one integer: the cheapest fare, or `-1`.",
        constraints=["2 ≤ n ≤ 500", "0 ≤ m ≤ 6000", "0 ≤ k ≤ 100", "1 ≤ p ≤ 10^4", "src ≠ dst"],
        hints=[
            "Plain Dijkstra finds the cheapest route but may use too many flights. Track the number of flights too.",
            "Let cost_r[v] be the cheapest fare to v using at most r flights. How do you get cost_{r+1} from cost_r?",
            "Run k + 1 rounds of Bellman-Ford relaxation, but in each round read only from the previous round's costs (work on a copy).",
        ],
        approach="""
            Let `cost_r[v]` be the cheapest fare from `src` to `v` using **at most `r` flights**. Then `cost_0` is `0`
            at `src` and infinity elsewhere, and each round of relaxation over all flights gives the next one:
            `cost_{r+1}[v] = min(cost_r[v], cost_r[u] + p)` over flights `u → v`. After `k + 1` rounds, `cost[dst]` is
            the answer. This is **Bellman-Ford stopped after k + 1 rounds**.

            The key detail is to read from the previous round and write to a **copy**. If you update the same array
            while looping, one round can chain several flights together, and the flight-count limit stops meaning
            anything.

            Each round scans every flight: **O((k + 1)·m)** time and O(n) space. A Dijkstra over states
            `(city, flights used)` also works.

            Traps: plain Dijkstra on the city alone is wrong here, because the cheapest way to reach a middle city
            may use too many flights while a pricier, shorter one leads to a valid trip. Also remember that `k`
            counts stops, so the number of flights is `k + 1`.
        """,
        complexity="O((k + 1)·m) time, O(n) space",
        starter=_FARE_S,
        solution=_FARE_D,
        tests=[
            "4 5 1 4 1\n1 2 100\n2 3 100\n3 4 100\n1 3 500\n2 4 450",
            "4 5 1 4 0\n1 2 100\n2 3 100\n3 4 100\n1 3 500\n2 4 450",
            "2 0 1 2 5",
            "2 1 1 2 0\n1 2 7",
            "3 2 1 3 0\n1 2 1\n2 3 1",
            "4 5 1 4 2\n1 2 100\n2 3 100\n3 4 100\n1 3 500\n2 4 450",
            "3 3 3 1 5\n1 2 5\n2 3 5\n3 1 5",
            "5 6 1 5 1\n1 2 1\n2 5 1\n1 5 9\n1 3 2\n3 5 2\n2 5 3",
            "4 4 1 4 3\n1 2 1\n2 1 1\n2 3 1\n3 2 1",
        ],
        big=_fare_big,
    ),
    problem(
        id="extra-cable-in-office-network",
        title="Find the extra cable",
        difficulty="easy",
        track="dsa",
        patterns=["graphs", "union-find"],
        related=["algo-graph-union-find"],
        statement="""
            An office network had `n` computers (numbered `1` to `n`) joined by `n - 1` cables so that every computer
            could reach every other in exactly one way. A technician then added **one more** cable between two
            different computers, creating a single loop.

            You get all `n` cables in the order they were recorded. Print the cable to unplug so the network is back
            to one-way-only. If several cables would work, print the one that appears **last** in the list, exactly as
            it is written there.
        """,
        input_format="""
            The first line has `n`. Each of the next `n` lines has `u v`: a cable between computers `u` and `v`.
        """,
        output_format="Print the two numbers of the cable to unplug, as written in the input.",
        constraints=["3 ≤ n ≤ 2·10^4", "1 ≤ u, v ≤ n, u ≠ v", "the cables connect all computers and form exactly one loop"],
        hints=[
            "The cables that could be removed are exactly the ones on the loop. Which of them comes last in the list?",
            "Add cables one at a time. The first cable whose two ends are already connected closes the loop.",
            "Union-find answers \"are these already connected?\" in nearly O(1) per cable.",
        ],
        approach="""
            Removing a cable fixes the network exactly when that cable lies on the loop. Among the loop's cables, we
            want the last one in the list.

            Process cables in order with **union-find**. For cable `u v`, find both roots. If they differ, merge the
            two groups. If they're the **same**, `u` and `v` were already connected through earlier cables, so this
            cable closes the loop: print it and stop.

            Why is that the last loop cable? The loop only becomes complete when its final cable arrives. Every other
            loop cable came earlier and merged two groups normally, and no cable before that point can find its ends
            already joined, because the earlier cables form a forest. So the first cable that "fails" to merge is the
            last loop cable in the list.

            With path compression the work is almost linear: **O(n·α(n))** time and O(n) space. Traps: printing the
            cable reversed (print it as written), and building the graph and searching for the loop with DFS, which
            works but is longer and easier to get wrong.
        """,
        complexity="O(n·α(n)) time, O(n) space",
        starter=_CABLE_S,
        solution=_CABLE_D,
        tests=[
            "4\n1 2\n2 3\n3 1\n3 4",
            "5\n1 2\n3 4\n4 5\n1 5\n2 4",
            "3\n1 2\n2 3\n3 1",
            "3\n2 1\n3 1\n2 3",
            "6\n1 2\n2 3\n3 4\n4 5\n5 6\n6 1",
            "6\n5 6\n1 2\n6 1\n2 5\n3 4\n4 1",
            "4\n4 1\n4 2\n4 3\n2 1",
            "5\n1 2\n1 3\n2 3\n3 4\n4 5",
        ],
        big=_cable_big,
    ),
    problem(
        id="merge-duplicate-contact-cards",
        title="Merge duplicate contact cards",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "union-find", "hashing", "sorting"],
        related=["algo-graph-union-find"],
        statement="""
            A phone's address book has `n` contact cards. Each card has a name and one or more email addresses. Over
            the years the same person was saved several times, so two cards belong to the **same person** when they
            share at least one email, and this links up in chains (card A shares an email with B, B with C: all three
            are one person). Cards of the same person always have the same name, but different people can share a name.

            Merge the cards. For each person print the name followed by all their distinct emails in sorted order.
            Print the people in order of their **smallest** email.
        """,
        input_format="""
            The first line has `n`. Each of the next `n` lines has a name, a count `k`, then `k` emails.
            Names and emails contain no spaces.
        """,
        output_format="""
            Print the number of people `P`, then `P` lines: a name and that person's sorted emails, separated by spaces.
        """,
        constraints=[
            "1 ≤ n ≤ 10^4",
            "1 ≤ k ≤ 10; at most 3·10^4 emails in total",
            "emails use lowercase letters, digits, `.` and `@`; sort them by plain character order",
        ],
        hints=[
            "Think of cards as nodes. Two cards are joined when they share an email. Each person is a connected component.",
            "Map every email to the first card that had it. When a later card has the same email, union the two cards.",
            "Finally, gather each email under its card's root, sort each group, and sort the groups by their first email.",
        ],
        approach="""
            Each person is a **connected component** of cards, where an edge joins two cards that share an email.
            Comparing every pair of cards is too slow, so link them through the emails instead.

            Keep a hash map `owner` from each email to the first card that listed it. Walk through the cards: for each
            email, if it's new, record the current card as its owner; if it was seen before, **union** the current
            card with that owner. After the pass, every card of one person sits in one union-find set.

            To build the output, put each distinct email into the group of `find(owner[email])`. Sort the emails inside
            each group, take the name from the root card, and sort the groups by their smallest email. Because every
            email belongs to exactly one person, that order is unique.

            Cost: about **O(E log E)** for E total emails, dominated by sorting, plus near-constant union-find work.
            Traps: merging cards by name (two different people can be called Rohan), printing an email twice when two
            cards share it, and forgetting chained links, which union-find handles for free.
        """,
        complexity="O(E log E) time, O(E) space",
        starter=_CONTACT_S,
        solution=_CONTACT_D,
        tests=[
            "4\nrohan 2 rohan@home.in r.k@work.in\nmeera 1 meera@mail.in\nrohan 2 r.k@work.in rk99@old.in\nrohan 1 rohan2@mail.in",
            "3\nasha 1 a@x.in\nbala 2 b@x.in c@x.in\nasha 2 c@x.in d@x.in",
            "1\nsam 1 sam@x.in",
            "2\nsam 2 s2@x.in s1@x.in\nsam 1 s3@x.in",
            "3\nlee 2 l1@a.in l2@a.in\nlee 2 l2@a.in l1@a.in\nlee 1 l1@a.in",
            "4\nzoya 1 z1@m.in\nanu 1 a1@m.in\nzoya 1 z2@m.in\nanu 2 a1@m.in z9@m.in",
            "5\nkai 1 k1@q.in\nkai 1 k2@q.in\nkai 2 k3@q.in k1@q.in\nkai 2 k2@q.in k3@q.in\nkai 1 k4@q.in",
            "3\nb 1 bb@x.in\na 1 cc@x.in\nc 1 aa@x.in",
        ],
        big=_contact_big,
    ),
    problem(
        id="cheapest-village-road-network",
        title="Cheapest roads to join every village",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "mst", "union-find", "greedy", "sorting"],
        related=["algo-graph-mst", "algo-graph-union-find"],
        statement="""
            A district plans paved roads between `n` villages (numbered `1` to `n`). Engineers have surveyed `m`
            possible **two-way** roads, each with a building cost in lakh rupees. The district wants every village to
            be reachable from every other using paved roads, at the **least total cost**.

            Print that least total cost, or `-1` if even building every surveyed road can't join all villages.
        """,
        input_format="""
            The first line has `n` and `m`. Each of the next `m` lines has `u v c`: a possible road between `u` and
            `v` costing `c`.
        """,
        output_format="Print one integer: the least total cost, or `-1`.",
        constraints=["1 ≤ n ≤ 10^4", "0 ≤ m ≤ 2·10^4", "1 ≤ c ≤ 10^6", "roads may repeat; `u = v` may appear"],
        hints=[
            "The cheapest network never contains a loop: dropping any road of a loop keeps everything joined and costs less.",
            "Try roads from cheapest to most expensive. When is a road worth building?",
            "Build a road only if it joins two groups that aren't connected yet (union-find). Stop after n - 1 roads.",
        ],
        approach="""
            The cheapest set of roads that joins all villages is a **minimum spanning tree**. **Kruskal's algorithm**
            builds it greedily: sort roads by cost, then go through them cheapest first. Keep villages in a union-find
            structure. If a road's two ends are in different groups, build it (union them and add its cost); if
            they're already joined, skip it, because it would only create a loop.

            Why is greedy safe? For any split of the villages into two sides, the cheapest road crossing the split can
            always be part of some minimum network (the **cut property**). Each road Kruskal builds is the cheapest one
            that joins its two groups, so it's always a safe choice.

            A spanning tree has exactly `n - 1` roads. If you run out of roads before building that many, the
            villages can't all be joined: print `-1`. With one village the answer is `0`.

            Cost: **O(m log m)** for sorting plus near-linear union-find, O(n + m) space. Traps: the total can exceed
            32-bit range (10^4 roads × 10^6), so use 64-bit sums; and self-roads `u = v` must be skipped, which the
            union-find check does on its own.
        """,
        complexity="O(m log m) time, O(n + m) space",
        starter=_MST_S,
        solution=_MST_D,
        tests=[
            "5 7\n1 2 4\n1 3 2\n2 3 5\n2 4 10\n3 4 3\n4 5 7\n3 5 8",
            "4 2\n1 2 3\n3 4 3",
            "1 0",
            "2 0",
            "2 3\n1 2 9\n2 1 4\n1 1 1",
            "3 3\n1 2 1\n2 3 1\n1 3 1",
            "4 6\n1 2 1000000\n2 3 1000000\n3 4 1000000\n1 3 999999\n2 4 999999\n1 4 999999",
            "6 5\n1 2 1\n2 3 2\n3 1 3\n4 5 1\n5 6 1",
        ],
        big=_mst_big,
    ),
    problem(
        id="gentlest-hiking-route-effort",
        title="The gentlest hiking route",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "dijkstra", "heap", "binary-search", "matrix"],
        related=["algo-graph-shortest", "algo-graph-grids"],
        statement="""
            A trekking map of `R × C` squares gives the height of each square in metres. You start at the top-left
            square and must reach the bottom-right one, moving **up, down, left or right** one square at a time. A
            route's **effort** is its steepest single step: the largest height difference between two consecutive
            squares on it.

            Print the smallest effort any route can have.
        """,
        input_format="""
            The first line has `R` and `C`. The next `R` lines each have `C` integers: the heights.
        """,
        output_format="Print one integer: the smallest possible effort.",
        constraints=["1 ≤ R, C ≤ 200", "0 ≤ height ≤ 10^6"],
        hints=[
            "A route's cost is its maximum step, not the sum. Can a shortest-path algorithm still work?",
            "Dijkstra works for any cost that never decreases as you extend a route. max(effort so far, next step) never decreases.",
            "Or: binary search the effort E and check with BFS whether you can cross using only steps ≤ E.",
        ],
        approach="""
            Treat squares as nodes and neighbouring squares as edges weighted by their height difference. Instead of
            the sum of weights, a route costs its **maximum** weight. Dijkstra still works, because extending a route
            never lowers its cost: the new cost is `max(old effort, next step)`.

            Keep `best[x][y]`, the smallest effort found so far to reach each square, and a min-heap of
            `(effort, x, y)`. Pop the smallest, skip stale entries, and for each neighbour compute
            `max(effort, |height difference|)`. If that beats the neighbour's best, record it and push. The first time
            the bottom-right square is popped, its effort is the answer.

            Cost: **O(R·C·log(R·C))** time and O(R·C) space. Two other correct routes: **binary search** on the effort
            with a BFS feasibility check (O(R·C·log H)), or sort all edges by weight and add them with union-find until
            the two corners join.

            Traps: adding step heights instead of taking the maximum, only moving right and down (the best route may
            go up or left), and the 1×1 map, whose answer is `0`.
        """,
        complexity="O(R·C·log(R·C)) time, O(R·C) space",
        starter=_HIKE_S,
        solution=_HIKE_D,
        tests=[
            "3 3\n1 2 2\n3 8 2\n5 3 5",
            "3 4\n1 10 6 7\n2 9 9 7\n3 4 5 8",
            "1 1\n42",
            "1 4\n5 1 9 2",
            "2 2\n0 1000000\n1000000 0",
            "3 3\n4 4 4\n4 4 4\n4 4 4",
            "4 4\n1 9 9 9\n1 9 1 1\n1 1 1 9\n9 9 1 1",
            "2 3\n10 13 7\n20 6 8",
        ],
        big=_hike_big,
    ),
    problem(
        id="ledger-negative-loop-check",
        title="Shortest costs with negative edges, or a loop",
        difficulty="hard",
        track="dsa",
        patterns=["graphs", "bellman-ford"],
        related=["algo-graph-shortest"],
        statement="""
            A trading simulation has `n` goods (numbered `1` to `n`) and `m` one-way exchanges. Exchange `u v w` turns
            good `u` into good `v` and costs `w` coins; a **negative** `w` means you earn coins. Starting with good
            `s`, a player wants the cheapest cost to reach every good.

            If some chain of exchanges reachable from `s` forms a loop with negative total cost, the player could earn
            coins forever, and the costs are meaningless: print `CYCLE`. Otherwise print, for each good `1` to `n`, the
            cheapest cost from `s`, or `INF` if it can't be reached. A negative loop that `s` can't reach doesn't matter.
        """,
        input_format="""
            The first line has `n`, `m` and `s`. Each of the next `m` lines has `u v w`.
        """,
        output_format="Print `CYCLE`, or `n` values on one line (integers or `INF`).",
        constraints=["1 ≤ n ≤ 300", "0 ≤ m ≤ 3000", "-10^6 ≤ w ≤ 10^6"],
        hints=[
            "Dijkstra breaks with negative edges: a settled node can still get cheaper later.",
            "Relax every edge, n - 1 times. A cheapest path without loops has at most n - 1 edges, so that's enough.",
            "After those rounds, try one more. If any edge from a reachable node still improves something, there's a reachable negative loop.",
        ],
        approach="""
            **Bellman-Ford** handles negative edges. Set `dist[s] = 0` and every other distance to infinity. Then, `n - 1`
            times, go over every exchange `u → v` and relax it: if `dist[u]` is finite and `dist[u] + w < dist[v]`,
            lower `dist[v]`. After round `r`, every node's distance is at least as good as the cheapest path with at
            most `r` edges. A cheapest path with no repeated node has at most `n - 1` edges, so `n - 1` rounds are
            enough when there is no negative loop.

            To detect a loop, run **one more round**. If any edge still improves a distance, some path keeps getting
            cheaper with more edges, which only happens with a negative loop reachable from `s`. Only relax from nodes
            with a finite distance, so unreachable loops are ignored.

            You can stop early when a full round changes nothing. Cost: **O(n·m)** time worst case and O(n) space.

            Traps: treating "unreachable" as a big number and relaxing from it (that can create fake updates), using
            32-bit sums, and printing distances when the loop exists.
        """,
        complexity="O(n·m) time, O(n) space",
        starter=_BF_S,
        solution=_BF_D,
        tests=[
            "5 6 1\n1 2 4\n1 3 2\n3 2 -3\n2 4 2\n4 5 -1\n3 5 6",
            "4 4 1\n1 2 1\n2 3 -2\n3 2 1\n3 4 5",
            "1 0 1",
            "3 0 2",
            "4 3 1\n1 2 5\n3 4 -2\n4 3 -2",
            "3 3 1\n1 2 -1000000\n2 3 -1000000\n1 3 0",
            "2 1 1\n1 1 -1",
            "4 4 4\n4 3 -5\n3 2 -5\n2 1 -5\n1 4 16",
            "4 4 4\n4 3 -5\n3 2 -5\n2 1 -5\n1 4 14",
        ],
        big=_bf_big,
    ),
    problem(
        id="warehouse-best-centre-city",
        title="Best city for a central warehouse",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "floyd-warshall", "dp"],
        related=["algo-graph-shortest"],
        statement="""
            A grocery chain serves `n` cities (numbered `1` to `n`) joined by `m` **two-way** highways of known
            length in km. Every city can reach every other. The chain will build one warehouse and wants the city
            where the **farthest** city is as close as possible (measured along shortest routes).

            Print the best city and that farthest distance. If several cities tie, pick the smallest number.
        """,
        input_format="""
            The first line has `n` and `m`. Each of the next `m` lines has `u v w`: a highway of `w` km between `u`
            and `v`.
        """,
        output_format="Print the city and its farthest shortest distance, separated by a space.",
        constraints=["1 ≤ n ≤ 150", "n - 1 ≤ m ≤ 5000", "1 ≤ w ≤ 10^6", "the cities are connected; highways may repeat"],
        hints=[
            "For each candidate city you need its shortest distance to every other city. That's all-pairs shortest paths.",
            "With n ≤ 150, Floyd-Warshall's three nested loops (about 3.4 million steps) are fine.",
            "For each city take the maximum of its row, then the smallest maximum wins; scan cities in order so ties go to the smaller number.",
        ],
        approach="""
            We need every pairwise shortest distance, then for each city the largest distance in its row (its
            **eccentricity**), and finally the city with the smallest one: the graph's **centre**.

            **Floyd-Warshall** computes all pairs in one go. Start with `d[i][i] = 0`, `d[u][v] = w` for highways (keep
            the shorter of repeated ones), and infinity elsewhere. Then for each `k` from 1 to `n`, for every pair
            `(i, j)`, set `d[i][j] = min(d[i][j], d[i][k] + d[k][j])`. After step `k`, `d[i][j]` is the shortest route
            whose middle stops all come from cities `1..k`, so after the last step it's the true shortest distance.

            Then scan cities in increasing order and keep the first one whose row maximum is strictly smaller than the
            best so far. That gives the smallest number among ties.

            Cost: **O(n³)** time and O(n²) space. Running Dijkstra from every city also works and is better for sparse
            big graphs. Traps: highways are two-way, repeated highways must keep the shorter length, and `k` must be
            the **outer** loop.
        """,
        complexity="O(n³) time, O(n²) space",
        starter=_WARE_S,
        solution=_WARE_D,
        tests=[
            "5 5\n1 2 3\n2 3 4\n3 4 2\n4 5 6\n2 5 5",
            "4 3\n1 2 10\n2 3 10\n3 4 10",
            "1 0",
            "2 1\n1 2 7",
            "3 3\n1 2 1\n2 3 1\n1 3 1",
            "4 4\n1 2 5\n1 2 2\n2 3 2\n3 4 2",
            "5 4\n3 1 8\n3 2 8\n3 4 8\n3 5 9",
            "6 7\n1 2 4\n2 3 4\n3 4 4\n4 5 4\n5 6 4\n6 1 4\n1 4 1",
        ],
        big=_ware_big,
    ),
    problem(
        id="rail-link-connectivity-queries",
        title="Are these stations connected yet?",
        difficulty="easy",
        track="dsa",
        patterns=["union-find", "graphs"],
        related=["algo-graph-union-find", "cp-ds-dsu"],
        statement="""
            A new rail network is being built across `n` stations (numbered `1` to `n`). At first no tracks exist.
            You receive `q` events in order:

            - `L a b`: a two-way track between stations `a` and `b` is opened.
            - `Q a b`: a passenger asks whether they can travel from `a` to `b` using the tracks opened so far.

            For every `Q` event, print `YES` or `NO`.
        """,
        input_format="""
            The first line has `n` and `q`. Each of the next `q` lines has a letter (`L` or `Q`) and two station numbers.
        """,
        output_format="For each `Q` event, in order, print `YES` or `NO` on its own line.",
        constraints=["1 ≤ n ≤ 10^5", "1 ≤ q ≤ 2·10^4", "1 ≤ a, b ≤ n (a = b is possible)", "at least one `Q` event"],
        hints=[
            "Running a BFS for every question costs too much once the network grows. Keep the groups up to date instead.",
            "Every opened track merges two groups of stations. Two stations are connected exactly when they're in the same group.",
            "Union-find with path compression and union by size makes each event almost O(1).",
        ],
        approach="""
            Tracks are only ever **added**, never removed, so the stations split into groups that only merge over
            time. That is exactly what **union-find** (disjoint set union) is for.

            Give every station its own group at first. For `L a b`, find both roots and, if they differ, hang the
            root of the smaller group under the root of the larger one (**union by size**). For `Q a b`, the answer is
            `YES` exactly when `find(a) == find(b)`. **Path compression** (pointing nodes closer to their root while
            walking up) keeps the trees flat.

            With both tricks each operation costs **O(α(n))**, effectively constant, so all events take about
            O(n + q) time and O(n) space. By comparison, answering each question with a fresh BFS over the tracks
            could cost O(q·(n + q)).

            Traps: `Q a a` is always `YES`; opening a track between already-connected stations must change nothing;
            and without union by size or path compression a long chain of tracks can make `find` slow.
        """,
        complexity="O((n + q)·α(n)) time, O(n) space",
        starter=_RAIL_S,
        solution=_RAIL_D,
        tests=[
            "5 6\nQ 1 2\nL 1 2\nL 2 3\nQ 1 3\nQ 1 4\nQ 4 4",
            "4 5\nL 1 2\nL 3 4\nQ 2 3\nL 2 3\nQ 1 4",
            "1 1\nQ 1 1",
            "3 4\nL 1 1\nQ 1 2\nL 1 2\nQ 2 1",
            "6 7\nL 1 2\nL 2 3\nL 3 1\nL 4 5\nQ 3 5\nQ 4 5\nQ 6 1",
            "5 6\nL 5 4\nL 4 3\nL 3 2\nL 2 1\nQ 5 1\nQ 1 5",
            "2 3\nQ 1 2\nQ 2 1\nQ 2 2",
            "7 8\nL 1 2\nL 3 4\nL 5 6\nL 2 3\nQ 1 4\nQ 4 5\nL 6 7\nQ 5 7",
        ],
        big=_rail_big,
    ),
]
