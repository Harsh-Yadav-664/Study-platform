"""Graph traversal problems: grids, components, topological order, BFS layers and two-colouring."""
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


def _grid_chars(rows: list[str]) -> str:
    return f"{len(rows)} {len(rows[0])}\n" + "\n".join(rows)


def _grid_ints(g: list[list[int]]) -> str:
    return f"{len(g)} {len(g[0])}\n" + "\n".join(" ".join(map(str, row)) for row in g)


# ---------------------------------------------------------------- shared templates for char grids -> int

_CHARGRID_TO_INT = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            r = int(data[0])
            grid = data[2 : 2 + r]
            print(solve(grid))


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
            vector<string> grid(r);
            for (auto& row : grid) cin >> row;
            cout << solve(grid) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int r = nextInt();
                nextInt();
                String[] grid = new String[r];
                for (int i = 0; i < r; i++) grid[i] = next();
                System.out.println(solve(grid));
            }
        }
    """,
}

# ---------------------------------------------------------------- 1. islands

_ISL_START = {
    "python": """
        def solve(grid: list[str]) -> int:
            # Return the number of islands ('#' cells joined up, down, left or right).
            return 0
    """,
    "cpp": """
        // Return the number of islands ('#' cells joined up, down, left or right).
        int solve(const vector<string>& grid) {
            return 0;
        }
    """,
    "java": """
        // Return the number of islands ('#' cells joined up, down, left or right).
        static int solve(String[] grid) {
            return 0;
        }
    """,
}
_ISL_DONE = {
    "python": """
        def solve(grid: list[str]) -> int:
            rows, cols = len(grid), len(grid[0])
            seen = [bytearray(cols) for _ in range(rows)]
            islands = 0
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] != "#" or seen[r][c]:
                        continue
                    islands += 1
                    seen[r][c] = 1
                    stack = [(r, c)]
                    while stack:
                        x, y = stack.pop()
                        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                            if 0 <= nx < rows and 0 <= ny < cols and not seen[nx][ny] and grid[nx][ny] == "#":
                                seen[nx][ny] = 1
                                stack.append((nx, ny))
            return islands
    """,
    "cpp": """
        int solve(const vector<string>& grid) {
            int rows = grid.size(), cols = grid[0].size();
            vector<vector<char>> seen(rows, vector<char>(cols, 0));
            int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
            int islands = 0;
            vector<pair<int, int>> stk;
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++) {
                    if (grid[r][c] != '#' || seen[r][c]) continue;
                    islands++;
                    seen[r][c] = 1;
                    stk.push_back({r, c});
                    while (!stk.empty()) {
                        auto [x, y] = stk.back();
                        stk.pop_back();
                        for (int d = 0; d < 4; d++) {
                            int nx = x + dx[d], ny = y + dy[d];
                            if (nx >= 0 && nx < rows && ny >= 0 && ny < cols && !seen[nx][ny] && grid[nx][ny] == '#') {
                                seen[nx][ny] = 1;
                                stk.push_back({nx, ny});
                            }
                        }
                    }
                }
            return islands;
        }
    """,
    "java": """
        static int solve(String[] grid) {
            int rows = grid.length, cols = grid[0].length();
            boolean[] seen = new boolean[rows * cols];
            int[] stack = new int[rows * cols];
            int[] dx = {1, -1, 0, 0}, dy = {0, 0, 1, -1};
            int islands = 0;
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++) {
                    if (grid[r].charAt(c) != '#' || seen[r * cols + c]) continue;
                    islands++;
                    seen[r * cols + c] = true;
                    int top = 0;
                    stack[top++] = r * cols + c;
                    while (top > 0) {
                        int cur = stack[--top], x = cur / cols, y = cur % cols;
                        for (int d = 0; d < 4; d++) {
                            int nx = x + dx[d], ny = y + dy[d];
                            if (nx < 0 || nx >= rows || ny < 0 || ny >= cols) continue;
                            int id = nx * cols + ny;
                            if (!seen[id] && grid[nx].charAt(ny) == '#') {
                                seen[id] = true;
                                stack[top++] = id;
                            }
                        }
                    }
                }
            return islands;
        }
    """,
}


def _isl_big():
    rnd = random.Random(901)
    a = ["".join("#" if rnd.random() < 0.55 else "." for _ in range(500)) for _ in range(500)]
    b = ["#" * 300 for _ in range(300)]
    return [_grid_chars(a), _grid_chars(b)]


# ---------------------------------------------------------------- 2. flood fill

_FILL_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            r, c = int(data[0]), int(data[1])
            vals = [int(x) for x in data[2 : 2 + r * c]]
            img = [vals[i * c : (i + 1) * c] for i in range(r)]
            sr, sc, k = (int(x) for x in data[2 + r * c : 5 + r * c])
            out = solve(img, sr, sc, k)
            print("\\n".join(" ".join(map(str, row)) for row in out))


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
            vector<vector<int>> img(r, vector<int>(c));
            for (auto& row : img)
                for (auto& v : row) cin >> v;
            int sr, sc, k;
            cin >> sr >> sc >> k;
            solve(img, sr, sc, k);
            string out;
            for (auto& row : img) {
                for (int j = 0; j < c; j++) {
                    if (j) out += ' ';
                    out += to_string(row[j]);
                }
                out += '\\n';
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
                int r = nextInt(), c = nextInt();
                int[][] img = new int[r][c];
                for (int i = 0; i < r; i++)
                    for (int j = 0; j < c; j++) img[i][j] = nextInt();
                int sr = nextInt(), sc = nextInt(), k = nextInt();
                solve(img, sr, sc, k);
                StringBuilder sb = new StringBuilder();
                for (int[] row : img) {
                    for (int j = 0; j < c; j++) {
                        if (j > 0) sb.append(' ');
                        sb.append(row[j]);
                    }
                    sb.append('\\n');
                }
                System.out.print(sb);
            }
        }
    """,
}
_FILL_START = {
    "python": """
        def solve(img: list[list[int]], sr: int, sc: int, k: int) -> list[list[int]]:
            # Recolour the region holding (sr, sc) to k and return the picture.
            return img
    """,
    "cpp": """
        // Recolour, in place, the region holding (sr, sc) to colour k.
        void solve(vector<vector<int>>& img, int sr, int sc, int k) {
        }
    """,
    "java": """
        // Recolour, in place, the region holding (sr, sc) to colour k.
        static void solve(int[][] img, int sr, int sc, int k) {
        }
    """,
}
_FILL_DONE = {
    "python": """
        def solve(img: list[list[int]], sr: int, sc: int, k: int) -> list[list[int]]:
            old = img[sr][sc]
            if old == k:
                return img
            rows, cols = len(img), len(img[0])
            img[sr][sc] = k
            stack = [(sr, sc)]
            while stack:
                x, y = stack.pop()
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < rows and 0 <= ny < cols and img[nx][ny] == old:
                        img[nx][ny] = k
                        stack.append((nx, ny))
            return img
    """,
    "cpp": """
        void solve(vector<vector<int>>& img, int sr, int sc, int k) {
            int old = img[sr][sc];
            if (old == k) return;
            int rows = img.size(), cols = img[0].size();
            int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
            vector<pair<int, int>> stk = {{sr, sc}};
            img[sr][sc] = k;
            while (!stk.empty()) {
                auto [x, y] = stk.back();
                stk.pop_back();
                for (int d = 0; d < 4; d++) {
                    int nx = x + dx[d], ny = y + dy[d];
                    if (nx >= 0 && nx < rows && ny >= 0 && ny < cols && img[nx][ny] == old) {
                        img[nx][ny] = k;
                        stk.push_back({nx, ny});
                    }
                }
            }
        }
    """,
    "java": """
        static void solve(int[][] img, int sr, int sc, int k) {
            int old = img[sr][sc];
            if (old == k) return;
            int rows = img.length, cols = img[0].length;
            int[] dx = {1, -1, 0, 0}, dy = {0, 0, 1, -1};
            ArrayDeque<int[]> stack = new ArrayDeque<>();
            img[sr][sc] = k;
            stack.push(new int[] {sr, sc});
            while (!stack.isEmpty()) {
                int[] cur = stack.pop();
                for (int d = 0; d < 4; d++) {
                    int nx = cur[0] + dx[d], ny = cur[1] + dy[d];
                    if (nx >= 0 && nx < rows && ny >= 0 && ny < cols && img[nx][ny] == old) {
                        img[nx][ny] = k;
                        stack.push(new int[] {nx, ny});
                    }
                }
            }
        }
    """,
}


def _fill_big():
    rnd = random.Random(902)
    g = [[0 if rnd.random() < 0.8 else 1 for _ in range(300)] for _ in range(300)]
    g[150][150] = 0
    return [_grid_ints(g) + "\n150 150 7"]


# ---------------------------------------------------------------- 3. ripening mangoes

_INTGRID_TO_INT = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            r, c = int(data[0]), int(data[1])
            vals = [int(x) for x in data[2 : 2 + r * c]]
            grid = [vals[i * c : (i + 1) * c] for i in range(r)]
            print(solve(grid))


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
            vector<vector<int>> grid(r, vector<int>(c));
            for (auto& row : grid)
                for (auto& v : row) cin >> v;
            cout << solve(grid) << '\\n';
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
                int[][] grid = new int[r][c];
                for (int i = 0; i < r; i++)
                    for (int j = 0; j < c; j++) grid[i][j] = nextInt();
                System.out.println(solve(grid));
            }
        }
    """,
}
_MANGO_START = {
    "python": """
        def solve(grid: list[list[int]]) -> int:
            # Return the days until every mango is ripe, or -1 if some never ripen.
            return -1
    """,
    "cpp": """
        // Return the days until every mango is ripe, or -1 if some never ripen.
        int solve(vector<vector<int>>& grid) {
            return -1;
        }
    """,
    "java": """
        // Return the days until every mango is ripe, or -1 if some never ripen.
        static int solve(int[][] grid) {
            return -1;
        }
    """,
}
_MANGO_DONE = {
    "python": """
        from collections import deque


        def solve(grid: list[list[int]]) -> int:
            rows, cols = len(grid), len(grid[0])
            q = deque()
            unripe = 0
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == 2:
                        q.append((r, c))
                    elif grid[r][c] == 1:
                        unripe += 1
            days = 0
            while q and unripe:
                days += 1
                for _ in range(len(q)):
                    x, y = q.popleft()
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == 1:
                            grid[nx][ny] = 2
                            unripe -= 1
                            q.append((nx, ny))
            return days if unripe == 0 else -1
    """,
    "cpp": """
        int solve(vector<vector<int>>& grid) {
            int rows = grid.size(), cols = grid[0].size();
            queue<pair<int, int>> q;
            int unripe = 0;
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++) {
                    if (grid[r][c] == 2) q.push({r, c});
                    else if (grid[r][c] == 1) unripe++;
                }
            int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
            int days = 0;
            while (!q.empty() && unripe > 0) {
                days++;
                for (int s = q.size(); s > 0; s--) {
                    auto [x, y] = q.front();
                    q.pop();
                    for (int d = 0; d < 4; d++) {
                        int nx = x + dx[d], ny = y + dy[d];
                        if (nx >= 0 && nx < rows && ny >= 0 && ny < cols && grid[nx][ny] == 1) {
                            grid[nx][ny] = 2;
                            unripe--;
                            q.push({nx, ny});
                        }
                    }
                }
            }
            return unripe == 0 ? days : -1;
        }
    """,
    "java": """
        static int solve(int[][] grid) {
            int rows = grid.length, cols = grid[0].length;
            int[] q = new int[rows * cols];
            int head = 0, tail = 0, unripe = 0;
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++) {
                    if (grid[r][c] == 2) q[tail++] = r * cols + c;
                    else if (grid[r][c] == 1) unripe++;
                }
            int[] dx = {1, -1, 0, 0}, dy = {0, 0, 1, -1};
            int days = 0;
            while (head < tail && unripe > 0) {
                days++;
                int end = tail;
                while (head < end) {
                    int cur = q[head++], x = cur / cols, y = cur % cols;
                    for (int d = 0; d < 4; d++) {
                        int nx = x + dx[d], ny = y + dy[d];
                        if (nx >= 0 && nx < rows && ny >= 0 && ny < cols && grid[nx][ny] == 1) {
                            grid[nx][ny] = 2;
                            unripe--;
                            q[tail++] = nx * cols + ny;
                        }
                    }
                }
            }
            return unripe == 0 ? days : -1;
        }
    """,
}


def _mango_big():
    rnd = random.Random(903)
    n = 350
    g = [[1 if rnd.random() < 0.97 else 0 for _ in range(n)] for _ in range(n)]
    g[0][0] = 2
    g[n - 1][n // 2] = 2
    h = [[1] * n for _ in range(n)]
    h[0][0] = 2
    return [_grid_ints(g), _grid_ints(h)]


# ---------------------------------------------------------------- shared template for "n m + m pairs -> int"

_EDGES_TO_INT = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m = int(data[0]), int(data[1])
            edges = [(int(data[2 + 2 * i]), int(data[3 + 2 * i])) for i in range(m)]
            print(solve(n, edges))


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
            vector<pair<int, int>> edges(m);
            for (auto& [a, b] : edges) cin >> a >> b;
            cout << solve(n, edges) << '\\n';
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
                int[][] edges = new int[m][2];
                for (int i = 0; i < m; i++) {
                    edges[i][0] = nextInt();
                    edges[i][1] = nextInt();
                }
                System.out.println(solve(n, edges));
            }
        }
    """,
}

# ---------------------------------------------------------------- 4. friend circles

_CIRC_START = {
    "python": """
        def solve(n: int, edges: list[tuple[int, int]]) -> int:
            # Return the number of friend circles among people 1..n.
            return 0
    """,
    "cpp": """
        // Return the number of friend circles among people 1..n.
        int solve(int n, const vector<pair<int, int>>& edges) {
            return 0;
        }
    """,
    "java": """
        // Return the number of friend circles among people 1..n.
        static int solve(int n, int[][] edges) {
            return 0;
        }
    """,
}
_CIRC_DONE = {
    "python": """
        def solve(n: int, edges: list[tuple[int, int]]) -> int:
            parent = list(range(n + 1))

            def find(x: int) -> int:
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            circles = n
            for a, b in edges:
                ra, rb = find(a), find(b)
                if ra != rb:
                    parent[ra] = rb
                    circles -= 1
            return circles
    """,
    "cpp": """
        int solve(int n, const vector<pair<int, int>>& edges) {
            vector<int> parent(n + 1);
            iota(parent.begin(), parent.end(), 0);
            auto find = [&](int x) {
                while (parent[x] != x) x = parent[x] = parent[parent[x]];
                return x;
            };
            int circles = n;
            for (auto [a, b] : edges) {
                int ra = find(a), rb = find(b);
                if (ra != rb) {
                    parent[ra] = rb;
                    circles--;
                }
            }
            return circles;
        }
    """,
    "java": """
        static int[] parent;

        static int find(int x) {
            while (parent[x] != x) x = parent[x] = parent[parent[x]];
            return x;
        }

        static int solve(int n, int[][] edges) {
            parent = new int[n + 1];
            for (int i = 0; i <= n; i++) parent[i] = i;
            int circles = n;
            for (int[] e : edges) {
                int ra = find(e[0]), rb = find(e[1]);
                if (ra != rb) {
                    parent[ra] = rb;
                    circles--;
                }
            }
            return circles;
        }
    """,
}


def _edges_text(n, edges):
    return f"{n} {len(edges)}\n" + "\n".join(f"{a} {b}" for a, b in edges)


def _circ_big():
    rnd = random.Random(904)
    n, m = 100_000, 20_000
    edges = [(rnd.randint(1, n), rnd.randint(1, n)) for _ in range(m)]
    chain = [(i, i + 1) for i in range(1, 20_000)]
    return [_edges_text(n, edges), _edges_text(25_000, chain)]


# ---------------------------------------------------------------- 5. course plan feasible

_FEAS_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m = int(data[0]), int(data[1])
            needs = [(int(data[2 + 2 * i]), int(data[3 + 2 * i])) for i in range(m)]
            print("YES" if solve(n, needs) else "NO")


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
            vector<pair<int, int>> needs(m);
            for (auto& [a, b] : needs) cin >> a >> b;
            cout << (solve(n, needs) ? "YES" : "NO") << '\\n';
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
                int[][] needs = new int[m][2];
                for (int i = 0; i < m; i++) {
                    needs[i][0] = nextInt();
                    needs[i][1] = nextInt();
                }
                System.out.println(solve(n, needs) ? "YES" : "NO");
            }
        }
    """,
}
_FEAS_START = {
    "python": """
        def solve(n: int, needs: list[tuple[int, int]]) -> bool:
            # (a, b) means course a needs course b first. Return True if all n courses can be finished.
            return False
    """,
    "cpp": """
        // (a, b) means course a needs course b first. Return true if all n courses can be finished.
        bool solve(int n, const vector<pair<int, int>>& needs) {
            return false;
        }
    """,
    "java": """
        // {a, b} means course a needs course b first. Return true if all n courses can be finished.
        static boolean solve(int n, int[][] needs) {
            return false;
        }
    """,
}
_FEAS_DONE = {
    "python": """
        from collections import deque


        def solve(n: int, needs: list[tuple[int, int]]) -> bool:
            after = [[] for _ in range(n + 1)]
            indeg = [0] * (n + 1)
            for a, b in needs:
                after[b].append(a)
                indeg[a] += 1
            q = deque(v for v in range(1, n + 1) if indeg[v] == 0)
            done = 0
            while q:
                v = q.popleft()
                done += 1
                for w in after[v]:
                    indeg[w] -= 1
                    if indeg[w] == 0:
                        q.append(w)
            return done == n
    """,
    "cpp": """
        bool solve(int n, const vector<pair<int, int>>& needs) {
            vector<vector<int>> after(n + 1);
            vector<int> indeg(n + 1, 0);
            for (auto [a, b] : needs) {
                after[b].push_back(a);
                indeg[a]++;
            }
            queue<int> q;
            for (int v = 1; v <= n; v++)
                if (indeg[v] == 0) q.push(v);
            int done = 0;
            while (!q.empty()) {
                int v = q.front();
                q.pop();
                done++;
                for (int w : after[v])
                    if (--indeg[w] == 0) q.push(w);
            }
            return done == n;
        }
    """,
    "java": """
        static boolean solve(int n, int[][] needs) {
            int[] indeg = new int[n + 1], cnt = new int[n + 2];
            for (int[] e : needs) {
                cnt[e[1] + 1]++;
                indeg[e[0]]++;
            }
            for (int i = 1; i <= n + 1; i++) cnt[i] += cnt[i - 1];
            int[] adj = new int[needs.length], pos = cnt.clone();
            for (int[] e : needs) adj[pos[e[1]]++] = e[0];
            int[] q = new int[n];
            int head = 0, tail = 0;
            for (int v = 1; v <= n; v++)
                if (indeg[v] == 0) q[tail++] = v;
            while (head < tail) {
                int v = q[head++];
                for (int k = cnt[v]; k < cnt[v + 1]; k++)
                    if (--indeg[adj[k]] == 0) q[tail++] = adj[k];
            }
            return tail == n;
        }
    """,
}


def _dag(rnd, n, m):
    perm = list(range(1, n + 1))
    rnd.shuffle(perm)
    edges = []
    for _ in range(m):
        i, j = sorted(rnd.sample(range(n), 2))
        edges.append((perm[j], perm[i]))  # later course needs an earlier one
    return perm, edges


def _feas_big():
    rnd = random.Random(905)
    n, m = 50_000, 20_000
    perm, edges = _dag(rnd, n, m)
    ok = _edges_text(n, edges)
    chain = [(perm[i + 1], perm[i]) for i in range(n - 1)]
    cyc2 = chain[: m - 1] + [(perm[0], perm[m - 1])]
    return [ok, _edges_text(n, cyc2)]


# ---------------------------------------------------------------- 6. smallest course order

_ORDER_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            n, m = int(data[0]), int(data[1])
            needs = [(int(data[2 + 2 * i]), int(data[3 + 2 * i])) for i in range(m)]
            order = solve(n, needs)
            print(" ".join(map(str, order)) if order else -1)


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
            vector<pair<int, int>> needs(m);
            for (auto& [a, b] : needs) cin >> a >> b;
            vector<int> order = solve(n, needs);
            if (order.empty()) {
                cout << -1 << '\\n';
                return 0;
            }
            string out;
            for (size_t i = 0; i < order.size(); i++) {
                if (i) out += ' ';
                out += to_string(order[i]);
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
                int n = nextInt(), m = nextInt();
                int[][] needs = new int[m][2];
                for (int i = 0; i < m; i++) {
                    needs[i][0] = nextInt();
                    needs[i][1] = nextInt();
                }
                int[] order = solve(n, needs);
                if (order.length == 0) {
                    System.out.println(-1);
                    return;
                }
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < order.length; i++) {
                    if (i > 0) sb.append(' ');
                    sb.append(order[i]);
                }
                System.out.println(sb);
            }
        }
    """,
}
_ORDER_START = {
    "python": """
        def solve(n: int, needs: list[tuple[int, int]]) -> list[int]:
            # Return the smallest valid order of courses 1..n, or [] if none exists.
            return []
    """,
    "cpp": """
        // Return the smallest valid order of courses 1..n, or {} if none exists.
        vector<int> solve(int n, const vector<pair<int, int>>& needs) {
            return {};
        }
    """,
    "java": """
        // Return the smallest valid order of courses 1..n, or an empty array if none exists.
        static int[] solve(int n, int[][] needs) {
            return new int[0];
        }
    """,
}
_ORDER_DONE = {
    "python": """
        import heapq


        def solve(n: int, needs: list[tuple[int, int]]) -> list[int]:
            after = [[] for _ in range(n + 1)]
            indeg = [0] * (n + 1)
            for a, b in needs:
                after[b].append(a)
                indeg[a] += 1
            ready = [v for v in range(1, n + 1) if indeg[v] == 0]
            heapq.heapify(ready)
            order = []
            while ready:
                v = heapq.heappop(ready)
                order.append(v)
                for w in after[v]:
                    indeg[w] -= 1
                    if indeg[w] == 0:
                        heapq.heappush(ready, w)
            return order if len(order) == n else []
    """,
    "cpp": """
        vector<int> solve(int n, const vector<pair<int, int>>& needs) {
            vector<vector<int>> after(n + 1);
            vector<int> indeg(n + 1, 0);
            for (auto [a, b] : needs) {
                after[b].push_back(a);
                indeg[a]++;
            }
            priority_queue<int, vector<int>, greater<int>> ready;
            for (int v = 1; v <= n; v++)
                if (indeg[v] == 0) ready.push(v);
            vector<int> order;
            while (!ready.empty()) {
                int v = ready.top();
                ready.pop();
                order.push_back(v);
                for (int w : after[v])
                    if (--indeg[w] == 0) ready.push(w);
            }
            if ((int)order.size() != n) order.clear();
            return order;
        }
    """,
    "java": """
        static int[] solve(int n, int[][] needs) {
            List<List<Integer>> after = new ArrayList<>();
            for (int i = 0; i <= n; i++) after.add(new ArrayList<>());
            int[] indeg = new int[n + 1];
            for (int[] e : needs) {
                after.get(e[1]).add(e[0]);
                indeg[e[0]]++;
            }
            PriorityQueue<Integer> ready = new PriorityQueue<>();
            for (int v = 1; v <= n; v++)
                if (indeg[v] == 0) ready.add(v);
            int[] order = new int[n];
            int k = 0;
            while (!ready.isEmpty()) {
                int v = ready.poll();
                order[k++] = v;
                for (int w : after.get(v))
                    if (--indeg[w] == 0) ready.add(w);
            }
            return k == n ? order : new int[0];
        }
    """,
}


def _order_big():
    rnd = random.Random(906)
    n, m = 30_000, 20_000
    _, edges = _dag(rnd, n, m)
    return [_edges_text(n, edges)]


# ---------------------------------------------------------------- 7. word chain

_WORD_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            start, end, n = data[0], data[1], int(data[2])
            words = data[3 : 3 + n]
            print(solve(start, end, words))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        @FN@

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            string start, end;
            int n;
            cin >> start >> end >> n;
            vector<string> words(n);
            for (auto& w : words) cin >> w;
            cout << solve(start, end, words) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                String start = next(), end = next();
                int n = nextInt();
                String[] words = new String[n];
                for (int i = 0; i < n; i++) words[i] = next();
                System.out.println(solve(start, end, words));
            }
        }
    """,
}
_WORD_START = {
    "python": """
        def solve(start: str, end: str, words: list[str]) -> int:
            # Return the fewest one-letter changes from start to end, or -1.
            return -1
    """,
    "cpp": """
        // Return the fewest one-letter changes from start to end, or -1.
        int solve(const string& start, const string& end, const vector<string>& words) {
            return -1;
        }
    """,
    "java": """
        // Return the fewest one-letter changes from start to end, or -1.
        static int solve(String start, String end, String[] words) {
            return -1;
        }
    """,
}
_WORD_DONE = {
    "python": """
        from collections import deque
        from string import ascii_lowercase


        def solve(start: str, end: str, words: list[str]) -> int:
            allowed = set(words)
            if end not in allowed:
                return -1
            dist = {start: 0}
            q = deque([start])
            while q:
                w = q.popleft()
                d = dist[w]
                for i, old in enumerate(w):
                    pre, suf = w[:i], w[i + 1 :]
                    for ch in ascii_lowercase:
                        if ch == old:
                            continue
                        nxt = pre + ch + suf
                        if nxt in allowed and nxt not in dist:
                            if nxt == end:
                                return d + 1
                            dist[nxt] = d + 1
                            q.append(nxt)
            return -1
    """,
    "cpp": """
        int solve(const string& start, const string& end, const vector<string>& words) {
            unordered_set<string> allowed(words.begin(), words.end());
            if (!allowed.count(end)) return -1;
            unordered_map<string, int> dist;
            dist[start] = 0;
            queue<string> q;
            q.push(start);
            while (!q.empty()) {
                string w = q.front();
                q.pop();
                int d = dist[w];
                for (size_t i = 0; i < w.size(); i++) {
                    char old = w[i];
                    for (char ch = 'a'; ch <= 'z'; ch++) {
                        if (ch == old) continue;
                        w[i] = ch;
                        if (allowed.count(w) && !dist.count(w)) {
                            if (w == end) return d + 1;
                            dist[w] = d + 1;
                            q.push(w);
                        }
                    }
                    w[i] = old;
                }
            }
            return -1;
        }
    """,
    "java": """
        static int solve(String start, String end, String[] words) {
            HashSet<String> allowed = new HashSet<>(Arrays.asList(words));
            if (!allowed.contains(end)) return -1;
            HashMap<String, Integer> dist = new HashMap<>();
            dist.put(start, 0);
            ArrayDeque<String> q = new ArrayDeque<>();
            q.add(start);
            while (!q.isEmpty()) {
                String w = q.poll();
                int d = dist.get(w);
                char[] cs = w.toCharArray();
                for (int i = 0; i < cs.length; i++) {
                    char old = cs[i];
                    for (char ch = 'a'; ch <= 'z'; ch++) {
                        if (ch == old) continue;
                        cs[i] = ch;
                        String nxt = new String(cs);
                        if (allowed.contains(nxt) && !dist.containsKey(nxt)) {
                            if (nxt.equals(end)) return d + 1;
                            dist.put(nxt, d + 1);
                            q.add(nxt);
                        }
                    }
                    cs[i] = old;
                }
            }
            return -1;
        }
    """,
}


def _word_big():
    rnd = random.Random(907)
    letters = "abcdef"
    pool = set()
    while len(pool) < 6000:
        pool.add("".join(rnd.choice(letters) for _ in range(5)))
    words = sorted(pool)
    rnd.shuffle(words)
    start, end = words[0], words[1]
    a = f"{start} {end}\n{len(words)}\n" + " ".join(words)
    # A path of words that changes one position at a time, mixed with thousands of other words.
    chain = []
    w = list("aaaaaaaa")
    for i in range(8):
        for ch in "bcdefghijklmnopqrstuvwxyz":
            w[i] = ch
            chain.append("".join(w))
    noise = set()
    while len(noise) < 6000:
        noise.add("".join(rnd.choice("xyz") for _ in range(4)) + "".join(rnd.choice("abcd") for _ in range(4)))
    words2 = chain + sorted(noise - set(chain))
    rnd.shuffle(words2)
    b = f"aaaaaaaa {chain[-1]}\n{len(words2)}\n" + " ".join(words2)
    return [a, b]


# ---------------------------------------------------------------- 8. enclosed courtyards

_SEAL_TPL = {
    "python": """
        import sys


        @FN@


        def main() -> None:
            data = sys.stdin.read().split()
            r = int(data[0])
            grid = data[2 : 2 + r]
            print("\\n".join(solve(grid)))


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
            vector<string> grid(r);
            for (auto& row : grid) cin >> row;
            solve(grid);
            for (auto& row : grid) cout << row << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            @READER@

            @FN@

            public static void main(String[] args) throws IOException {
                int r = nextInt();
                nextInt();
                char[][] grid = new char[r][];
                for (int i = 0; i < r; i++) grid[i] = next().toCharArray();
                solve(grid);
                StringBuilder sb = new StringBuilder();
                for (char[] row : grid) sb.append(row).append('\\n');
                System.out.print(sb);
            }
        }
    """,
}
_SEAL_START = {
    "python": """
        def solve(grid: list[str]) -> list[str]:
            # Return the map with every enclosed '.' cell turned into '#'.
            return grid
    """,
    "cpp": """
        // Turn, in place, every enclosed '.' cell into '#'.
        void solve(vector<string>& grid) {
        }
    """,
    "java": """
        // Turn, in place, every enclosed '.' cell into '#'.
        static void solve(char[][] grid) {
        }
    """,
}
_SEAL_DONE = {
    "python": """
        def solve(grid: list[str]) -> list[str]:
            rows, cols = len(grid), len(grid[0])
            g = [list(row) for row in grid]
            stack = [(r, c) for r in range(rows) for c in (0, cols - 1)]
            stack += [(r, c) for c in range(cols) for r in (0, rows - 1)]
            while stack:
                x, y = stack.pop()
                if 0 <= x < rows and 0 <= y < cols and g[x][y] == ".":
                    g[x][y] = "o"  # open to the outside
                    stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            return ["".join("." if ch == "o" else "#" for ch in row) for row in g]
    """,
    "cpp": """
        void solve(vector<string>& grid) {
            int rows = grid.size(), cols = grid[0].size();
            vector<pair<int, int>> stk;
            for (int r = 0; r < rows; r++) stk.push_back({r, 0}), stk.push_back({r, cols - 1});
            for (int c = 0; c < cols; c++) stk.push_back({0, c}), stk.push_back({rows - 1, c});
            while (!stk.empty()) {
                auto [x, y] = stk.back();
                stk.pop_back();
                if (x < 0 || x >= rows || y < 0 || y >= cols || grid[x][y] != '.') continue;
                grid[x][y] = 'o';  // open to the outside
                stk.push_back({x + 1, y});
                stk.push_back({x - 1, y});
                stk.push_back({x, y + 1});
                stk.push_back({x, y - 1});
            }
            for (auto& row : grid)
                for (char& ch : row) ch = (ch == 'o') ? '.' : '#';
        }
    """,
    "java": """
        static void solve(char[][] grid) {
            int rows = grid.length, cols = grid[0].length;
            ArrayDeque<int[]> stack = new ArrayDeque<>();
            for (int r = 0; r < rows; r++) {
                stack.push(new int[] {r, 0});
                stack.push(new int[] {r, cols - 1});
            }
            for (int c = 0; c < cols; c++) {
                stack.push(new int[] {0, c});
                stack.push(new int[] {rows - 1, c});
            }
            while (!stack.isEmpty()) {
                int[] cur = stack.pop();
                int x = cur[0], y = cur[1];
                if (x < 0 || x >= rows || y < 0 || y >= cols || grid[x][y] != '.') continue;
                grid[x][y] = 'o'; // open to the outside
                stack.push(new int[] {x + 1, y});
                stack.push(new int[] {x - 1, y});
                stack.push(new int[] {x, y + 1});
                stack.push(new int[] {x, y - 1});
            }
            for (char[] row : grid)
                for (int j = 0; j < cols; j++) row[j] = row[j] == 'o' ? '.' : '#';
        }
    """,
}


def _seal_big():
    rnd = random.Random(908)
    a = ["".join("." if rnd.random() < 0.6 else "#" for _ in range(500)) for _ in range(500)]
    # A spiral-free serpentine corridor: long thin paths open to the edge.
    b = []
    for r in range(400):
        if r % 2 == 0:
            b.append("." * 400)
        elif r % 4 == 1:
            b.append("#" * 399 + ".")
        else:
            b.append("." + "#" * 399)
    return [_grid_chars(a), _grid_chars(b)]


# ---------------------------------------------------------------- 9. rain reaching both rivers

_RAIN_START = {
    "python": """
        def solve(height: list[list[int]]) -> int:
            # Return how many cells can send rain to both rivers.
            return 0
    """,
    "cpp": """
        // Return how many cells can send rain to both rivers.
        int solve(vector<vector<int>>& height) {
            return 0;
        }
    """,
    "java": """
        // Return how many cells can send rain to both rivers.
        static int solve(int[][] height) {
            return 0;
        }
    """,
}
_RAIN_DONE = {
    "python": """
        def solve(height: list[list[int]]) -> int:
            rows, cols = len(height), len(height[0])

            def climb(starts: list[tuple[int, int]]) -> list[bytearray]:
                seen = [bytearray(cols) for _ in range(rows)]
                for r, c in starts:
                    seen[r][c] = 1
                stack = list(starts)
                while stack:
                    x, y = stack.pop()
                    h = height[x][y]
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= nx < rows and 0 <= ny < cols and not seen[nx][ny] and height[nx][ny] >= h:
                            seen[nx][ny] = 1
                            stack.append((nx, ny))
                return seen

            north_west = climb([(0, c) for c in range(cols)] + [(r, 0) for r in range(1, rows)])
            south_east = climb([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows - 1)])
            return sum(1 for r in range(rows) for c in range(cols) if north_west[r][c] and south_east[r][c])
    """,
    "cpp": """
        int solve(vector<vector<int>>& height) {
            int rows = height.size(), cols = height[0].size();
            int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
            auto climb = [&](vector<pair<int, int>> stk) {
                vector<vector<char>> seen(rows, vector<char>(cols, 0));
                for (auto [r, c] : stk) seen[r][c] = 1;
                while (!stk.empty()) {
                    auto [x, y] = stk.back();
                    stk.pop_back();
                    for (int d = 0; d < 4; d++) {
                        int nx = x + dx[d], ny = y + dy[d];
                        if (nx >= 0 && nx < rows && ny >= 0 && ny < cols && !seen[nx][ny] && height[nx][ny] >= height[x][y]) {
                            seen[nx][ny] = 1;
                            stk.push_back({nx, ny});
                        }
                    }
                }
                return seen;
            };
            vector<pair<int, int>> a, b;
            for (int c = 0; c < cols; c++) a.push_back({0, c}), b.push_back({rows - 1, c});
            for (int r = 0; r < rows; r++) a.push_back({r, 0}), b.push_back({r, cols - 1});
            auto nw = climb(a), se = climb(b);
            int both = 0;
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++)
                    if (nw[r][c] && se[r][c]) both++;
            return both;
        }
    """,
    "java": """
        static boolean[][] climb(int[][] height, ArrayDeque<int[]> stack) {
            int rows = height.length, cols = height[0].length;
            int[] dx = {1, -1, 0, 0}, dy = {0, 0, 1, -1};
            boolean[][] seen = new boolean[rows][cols];
            for (int[] s : stack) seen[s[0]][s[1]] = true;
            while (!stack.isEmpty()) {
                int[] cur = stack.pop();
                for (int d = 0; d < 4; d++) {
                    int nx = cur[0] + dx[d], ny = cur[1] + dy[d];
                    if (nx >= 0 && nx < rows && ny >= 0 && ny < cols && !seen[nx][ny]
                            && height[nx][ny] >= height[cur[0]][cur[1]]) {
                        seen[nx][ny] = true;
                        stack.push(new int[] {nx, ny});
                    }
                }
            }
            return seen;
        }

        static int solve(int[][] height) {
            int rows = height.length, cols = height[0].length;
            ArrayDeque<int[]> a = new ArrayDeque<>(), b = new ArrayDeque<>();
            for (int c = 0; c < cols; c++) {
                a.push(new int[] {0, c});
                b.push(new int[] {rows - 1, c});
            }
            for (int r = 0; r < rows; r++) {
                a.push(new int[] {r, 0});
                b.push(new int[] {r, cols - 1});
            }
            boolean[][] nw = climb(height, a), se = climb(height, b);
            int both = 0;
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++)
                    if (nw[r][c] && se[r][c]) both++;
            return both;
        }
    """,
}


def _rain_big():
    rnd = random.Random(909)
    n = 200
    hill = [[max(0, 400 - abs(r - 100) - abs(c - 100) + rnd.randint(-3, 3)) for c in range(n)] for r in range(n)]
    noise = [[rnd.randint(0, 9999) for _ in range(n)] for _ in range(n)]
    cone = [[400 - abs(r - 100) - abs(c - 100) for c in range(n)] for r in range(n)]
    return [_grid_ints(hill), _grid_ints(noise), _grid_ints(cone)]


# ---------------------------------------------------------------- 10. two teams, fewest red jerseys

_RED_START = {
    "python": """
        def solve(n: int, edges: list[tuple[int, int]]) -> int:
            # Return the fewest red jerseys so every rival pair splits, or -1 if impossible.
            return -1
    """,
    "cpp": """
        // Return the fewest red jerseys so every rival pair splits, or -1 if impossible.
        int solve(int n, const vector<pair<int, int>>& edges) {
            return -1;
        }
    """,
    "java": """
        // Return the fewest red jerseys so every rival pair splits, or -1 if impossible.
        static int solve(int n, int[][] edges) {
            return -1;
        }
    """,
}
_RED_DONE = {
    "python": """
        def solve(n: int, edges: list[tuple[int, int]]) -> int:
            adj = [[] for _ in range(n + 1)]
            for a, b in edges:
                adj[a].append(b)
                adj[b].append(a)
            side = [-1] * (n + 1)
            red = 0
            for s in range(1, n + 1):
                if side[s] != -1:
                    continue
                side[s] = 0
                count = [1, 0]
                stack = [s]
                while stack:
                    v = stack.pop()
                    for w in adj[v]:
                        if side[w] == -1:
                            side[w] = 1 - side[v]
                            count[side[w]] += 1
                            stack.append(w)
                        elif side[w] == side[v]:
                            return -1
                red += min(count)
            return red
    """,
    "cpp": """
        int solve(int n, const vector<pair<int, int>>& edges) {
            vector<vector<int>> adj(n + 1);
            for (auto [a, b] : edges) {
                adj[a].push_back(b);
                adj[b].push_back(a);
            }
            vector<int> side(n + 1, -1), stk;
            int red = 0;
            for (int s = 1; s <= n; s++) {
                if (side[s] != -1) continue;
                side[s] = 0;
                int count[2] = {1, 0};
                stk.push_back(s);
                while (!stk.empty()) {
                    int v = stk.back();
                    stk.pop_back();
                    for (int w : adj[v]) {
                        if (side[w] == -1) {
                            side[w] = 1 - side[v];
                            count[side[w]]++;
                            stk.push_back(w);
                        } else if (side[w] == side[v]) {
                            return -1;
                        }
                    }
                }
                red += min(count[0], count[1]);
            }
            return red;
        }
    """,
    "java": """
        static int solve(int n, int[][] edges) {
            List<List<Integer>> adj = new ArrayList<>();
            for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
            for (int[] e : edges) {
                adj.get(e[0]).add(e[1]);
                adj.get(e[1]).add(e[0]);
            }
            int[] side = new int[n + 1];
            Arrays.fill(side, -1);
            int[] stack = new int[n + 1];
            int red = 0;
            for (int s = 1; s <= n; s++) {
                if (side[s] != -1) continue;
                side[s] = 0;
                int[] count = {1, 0};
                int top = 0;
                stack[top++] = s;
                while (top > 0) {
                    int v = stack[--top];
                    for (int w : adj.get(v)) {
                        if (side[w] == -1) {
                            side[w] = 1 - side[v];
                            count[side[w]]++;
                            stack[top++] = w;
                        } else if (side[w] == side[v]) {
                            return -1;
                        }
                    }
                }
                red += Math.min(count[0], count[1]);
            }
            return red;
        }
    """,
}


def _red_big():
    rnd = random.Random(910)
    n, m = 60_000, 20_000
    team = [rnd.randint(0, 1) for _ in range(n + 1)]
    edges = []
    while len(edges) < m:
        a, b = rnd.randint(1, n), rnd.randint(1, n)
        if team[a] != team[b]:
            edges.append((a, b))
    ok = _edges_text(n, edges)
    path = [(i, i + 1) for i in range(1, 20_001)]
    odd = path[:-1] + [(1, 20_001)]  # 20,001 players in a ring: odd cycle
    return [ok, _edges_text(20_001, odd)]


_ISL_S, _ISL_D = _progs(_CHARGRID_TO_INT, _ISL_START, _ISL_DONE)
_FILL_S, _FILL_D = _progs(_FILL_TPL, _FILL_START, _FILL_DONE)
_MANGO_S, _MANGO_D = _progs(_INTGRID_TO_INT, _MANGO_START, _MANGO_DONE)
_CIRC_S, _CIRC_D = _progs(_EDGES_TO_INT, _CIRC_START, _CIRC_DONE)
_FEAS_S, _FEAS_D = _progs(_FEAS_TPL, _FEAS_START, _FEAS_DONE)
_ORDER_S, _ORDER_D = _progs(_ORDER_TPL, _ORDER_START, _ORDER_DONE)
_WORD_S, _WORD_D = _progs(_WORD_TPL, _WORD_START, _WORD_DONE)
_SEAL_S, _SEAL_D = _progs(_SEAL_TPL, _SEAL_START, _SEAL_DONE)
_RAIN_S, _RAIN_D = _progs(_INTGRID_TO_INT, _RAIN_START, _RAIN_DONE)
_RED_S, _RED_D = _progs(_EDGES_TO_INT, _RED_START, _RED_DONE)


PROBLEMS = [
    problem(
        id="island-count-on-survey-map",
        title="Count the islands on a survey map",
        difficulty="easy",
        track="dsa",
        patterns=["graphs", "dfs", "bfs", "matrix"],
        related=["algo-graph-bfs-dfs", "algo-graph-grids"],
        statement="""
            A coastal survey team has drawn a map of `R` rows and `C` columns. Each cell is either land `#` or
            water `.`. Two land cells belong to the same island when they touch **up, down, left or right**
            (touching only at a corner does not count).

            Print how many separate islands the map shows.
        """,
        input_format="""
            The first line has `R` and `C`. Each of the next `R` lines is a string of `C` characters, each `#` or `.`.
        """,
        output_format="Print one integer: the number of islands.",
        constraints=["1 ≤ R, C ≤ 500"],
        hints=[
            "Every time you meet a land cell you haven't visited yet, you've found a new island.",
            "From that cell, visit all land reachable through up/down/left/right moves and mark it, so you never count it again.",
            "Use an explicit stack or queue instead of recursion: a single island can have 250,000 cells.",
        ],
        approach="""
            Scan the cells in order. When a `#` cell is not yet marked, it starts a new island: add one to the count
            and run a flood (DFS with a stack, or BFS with a queue) that marks every land cell reachable from it with
            four-direction moves. Later, when the scan reaches those cells, they're already marked and are skipped.

            Each island is counted exactly once, at its first cell in scan order, and every cell is marked and
            pushed at most once, so the whole thing is **O(R·C)** time and O(R·C) memory for the marks.

            The usual trap is recursion depth: a 500×500 map that is all land is one island of 250,000 cells, which
            overflows the default recursion limit in Python and can crash a recursive C++ or Java solution too. An
            explicit stack avoids that. The other trap is counting diagonal neighbours: corners touching do **not**
            join islands here.
        """,
        complexity="O(R·C) time, O(R·C) space",
        starter=_ISL_S,
        solution=_ISL_D,
        tests=[
            "4 5\n##..#\n#...#\n..#..\n....#",
            "3 3\n#.#\n.#.\n#.#",
            "1 1\n.",
            "1 1\n#",
            "2 4\n####\n####",
            "3 4\n....\n....\n....",
            "5 5\n#####\n#...#\n#.#.#\n#...#\n#####",
            "1 7\n#.#.#.#",
            "6 1\n#\n#\n.\n#\n.\n#",
        ],
        big=_isl_big,
    ),
    problem(
        id="paint-bucket-recolour-region",
        title="Paint-bucket recolour",
        difficulty="easy",
        track="dsa",
        patterns=["graphs", "dfs", "matrix"],
        related=["algo-graph-bfs-dfs"],
        statement="""
            You're writing the paint-bucket tool for a small drawing app. A picture is a grid of `R × C` pixels,
            each holding a colour number. When the user clicks pixel `(sr, sc)` with colour `k`, that pixel and every
            pixel connected to it **up, down, left or right through pixels of the same original colour** change to `k`.

            Print the picture after the click.
        """,
        input_format="""
            The first line has `R` and `C`. The next `R` lines each have `C` integers: the colours.
            The last line has `sr`, `sc` (0-based row and column of the click) and `k`.
        """,
        output_format="Print the `R` rows of the new picture, numbers separated by spaces.",
        constraints=["1 ≤ R, C ≤ 300", "0 ≤ colour, k ≤ 10^6", "0 ≤ sr < R, 0 ≤ sc < C"],
        hints=[
            "Only pixels with the clicked pixel's original colour can change. Remember that colour first.",
            "Spread out from the clicked pixel to same-coloured neighbours, recolouring as you go.",
            "What happens if `k` equals the original colour? Make sure your loop still stops.",
        ],
        approach="""
            Save `old = img[sr][sc]`. If `old == k` there is nothing to do: return the picture unchanged. Otherwise
            recolour the clicked pixel and push it on a stack. Pop pixels one at a time and, for each of the four
            neighbours inside the grid that still has colour `old`, recolour it to `k` and push it.

            Recolouring a pixel at the moment you push it doubles as the "visited" mark: a pixel that is already `k`
            no longer matches `old`, so it is never pushed twice. That's why the `old == k` check matters. Without
            it, recoloured pixels still look like `old` and the loop never ends (or a recursive version overflows
            its stack).

            Every pixel is pushed at most once and checks four neighbours, so the fill is **O(R·C)** time, with the
            stack as the only extra memory. An explicit stack also avoids recursion limits on a big one-colour picture.
        """,
        complexity="O(R·C) time, O(R·C) space",
        starter=_FILL_S,
        solution=_FILL_D,
        tests=[
            "3 4\n1 1 2 2\n1 3 3 2\n1 1 1 2\n0 0 5",
            "3 3\n4 4 4\n4 9 4\n4 4 4\n1 1 4",
            "1 1\n0\n0 0 3",
            "2 2\n7 7\n7 7\n1 1 7",
            "3 3\n1 2 1\n2 1 2\n1 2 1\n1 1 0",
            "4 4\n0 0 0 0\n0 5 5 0\n0 5 5 0\n0 0 0 0\n0 3 8",
            "2 5\n3 3 3 3 3\n1 1 1 1 3\n1 0 9",
            "3 3\n1 1 1\n2 2 1\n1 1 1\n2 0 6",
        ],
        big=_fill_big,
    ),
    problem(
        id="mango-crate-ripening-days",
        title="Days until the mango crate is ripe",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "bfs", "matrix"],
        related=["algo-graph-bfs-dfs", "algo-graph-grids"],
        statement="""
            Ripe mangoes give off a gas that ripens the fruit next to them. A fruit seller lays mangoes in a crate of
            `R × C` slots: `0` is an empty slot, `1` an unripe mango and `2` a ripe one. Each day, every unripe mango
            directly **above, below, left or right** of a ripe mango becomes ripe. Empty slots block the effect.

            Print the number of days until no unripe mango is left. Print `0` if none was unripe to begin with, and
            `-1` if some mango will never ripen.
        """,
        input_format="""
            The first line has `R` and `C`. The next `R` lines each have `C` integers, each `0`, `1` or `2`.
        """,
        output_format="Print one integer: the number of days, or `-1`.",
        constraints=["1 ≤ R, C ≤ 350"],
        hints=[
            "All the ripe mangoes spread at the same time. Can you start one search from all of them together?",
            "Put every ripe mango in a queue at day 0, then process the queue one whole layer (one day) at a time.",
            "Count unripe mangoes first. When the search ends, any still left mean the answer is -1.",
        ],
        approach="""
            This is a **multi-source BFS**. Put every ripe mango into the queue at the start, and count the unripe
            ones. Then process the queue layer by layer: one layer is one day. For each mango in the current layer,
            ripen its unripe neighbours, lower the unripe count and add them to the next layer. Stop when the queue is
            empty or nothing unripe is left.

            BFS from all sources at once gives each mango the distance to its **nearest** ripe mango, and the day a
            mango ripens is exactly that distance. So the answer is the number of layers processed, which is the
            largest such distance. If unripe mangoes remain at the end, they sit in pockets that no ripe fruit can
            reach (walled in by empty slots), so the answer is `-1`.

            Each slot enters the queue at most once: **O(R·C)** time and space. Common traps: running a separate BFS
            from each ripe mango (far too slow), counting an extra day after the last mango ripens, and forgetting the
            `0` answer when nothing is unripe.
        """,
        complexity="O(R·C) time, O(R·C) space",
        starter=_MANGO_S,
        solution=_MANGO_D,
        tests=[
            "3 3\n2 1 1\n1 1 0\n0 1 1",
            "3 3\n2 1 1\n0 1 1\n1 0 1",
            "1 1\n0",
            "1 1\n1",
            "1 1\n2",
            "2 3\n0 0 0\n0 2 0",
            "1 5\n2 1 1 1 2",
            "3 4\n1 1 1 1\n1 1 1 1\n1 1 1 2",
            "2 2\n2 0\n0 1",
            "4 4\n2 1 0 2\n1 1 0 1\n0 0 0 1\n1 1 1 1",
        ],
        big=_mango_big,
    ),
    problem(
        id="hostel-friend-circle-count",
        title="Friend circles in a hostel",
        difficulty="easy",
        track="dsa",
        patterns=["graphs", "union-find", "dfs"],
        related=["algo-graph-union-find", "algo-graph-basics"],
        statement="""
            A hostel has `n` students, numbered `1` to `n`. The warden has a list of `m` friendships, each between
            two students. Friendship spreads: if A is friends with B and B with C, then A, B and C are all in one
            **friend circle**. A student with no friends forms a circle alone.

            Print how many friend circles the hostel has.
        """,
        input_format="""
            The first line has `n` and `m`. Each of the next `m` lines has two integers `a b`: students `a` and `b`
            are friends.
        """,
        output_format="Print one integer: the number of friend circles.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ m ≤ 2·10^4", "1 ≤ a, b ≤ n (a pair may repeat, and a = b is possible)"],
        hints=[
            "A friend circle is a connected component of the friendship graph.",
            "Start with n separate circles. Each friendship either joins two different circles or changes nothing.",
            "Union-find tracks which circle a student is in: merge on each pair and lower the count only when the roots differ.",
        ],
        approach="""
            Friend circles are the **connected components** of an undirected graph. Two clean ways to count them:

            - Build adjacency lists and run BFS/DFS from every unvisited student, counting how many searches start.
            - Use **union-find**: begin with `n` circles, and for each pair `(a, b)` find both roots. If they differ,
              merge them and subtract one. If they're equal, the pair adds no new connection.

            Union-find is a good fit because it doesn't even need the adjacency lists. Each merge joins exactly two
            components, so the final count is `n` minus the number of successful merges. With path compression
            (`parent[x] = parent[parent[x]]` while walking up) each operation is nearly O(1), giving about
            **O(n + m·α(n))** time and O(n) space.

            Traps: students with no friendships still count as circles, repeated pairs and self-pairs (`a = b`) must
            not lower the count, and a recursive DFS can go deep on a long chain of friends.
        """,
        complexity="O(n + m·α(n)) time, O(n) space",
        starter=_CIRC_S,
        solution=_CIRC_D,
        tests=[
            "6 4\n1 2\n2 3\n4 5\n5 4",
            "5 0",
            "1 0",
            "1 1\n1 1",
            "4 3\n1 2\n3 4\n2 3",
            "7 3\n1 7\n7 3\n2 6",
            "3 3\n1 2\n1 2\n2 1",
            "10 5\n1 2\n3 4\n5 6\n7 8\n9 10",
        ],
        big=_circ_big,
    ),
    problem(
        id="course-plan-can-finish",
        title="Can the course plan be finished?",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "topological-sort", "bfs"],
        related=["algo-graph-topo"],
        statement="""
            A college offers `n` courses, numbered `1` to `n`. Some courses have a prerequisite: the pair `a b` means
            you must pass course `b` before you can take course `a`. You can take courses in any order that respects
            every rule.

            Print `YES` if it is possible to finish all `n` courses, and `NO` if the rules make it impossible.
        """,
        input_format="""
            The first line has `n` and `m`. Each of the next `m` lines has `a b`: course `a` needs course `b` first.
        """,
        output_format="Print `YES` or `NO`.",
        constraints=["1 ≤ n ≤ 5·10^4", "0 ≤ m ≤ 2·10^4", "1 ≤ a, b ≤ n (a = b is possible)"],
        hints=[
            "Draw an arrow from each prerequisite to the course that needs it. When is it impossible to finish?",
            "It's impossible exactly when the arrows form a cycle. Courses with no unmet prerequisites can be taken right away.",
            "Repeatedly take a course whose prerequisites are all done (in-degree 0) and update the others. Did you take all n?",
        ],
        approach="""
            Model the rules as a directed graph with an edge `b → a` for "a needs b". All courses can be finished
            exactly when this graph has **no directed cycle**: a cycle means each course in it waits for another one
            in it, forever.

            **Kahn's algorithm** checks this. Count each course's in-degree (unmet prerequisites). Put every course with
            in-degree 0 into a queue. Pop a course, mark it taken, and lower the in-degree of every course that needs
            it; any that reach 0 join the queue. If you take all `n` courses, a valid order exists. If you get stuck
            early, the leftover courses all lie on or behind a cycle.

            Each course and each rule is handled once, so this is **O(n + m)** time and space. A DFS with three
            colours (unvisited, on the current path, finished) also works: meeting an "on the path" node means a
            cycle. Traps: a self-rule `a a` is a cycle of length one, and a recursive DFS can overflow on long chains.
        """,
        complexity="O(n + m) time, O(n + m) space",
        starter=_FEAS_S,
        solution=_FEAS_D,
        tests=[
            "4 3\n2 1\n3 2\n4 2",
            "3 3\n1 2\n2 3\n3 1",
            "1 0",
            "1 1\n1 1",
            "2 2\n1 2\n1 2",
            "5 4\n2 1\n3 2\n4 3\n5 4",
            "5 5\n2 1\n3 2\n4 3\n5 4\n3 5",
            "6 4\n2 1\n1 2\n4 3\n6 5",
            "4 0",
        ],
        big=_feas_big,
    ),
    problem(
        id="course-plan-smallest-order",
        title="Smallest valid course order",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "topological-sort", "heap"],
        related=["algo-graph-topo", "cp-gr-dag"],
        statement="""
            The college from before now wants to print one official order for its `n` courses (numbered `1` to `n`).
            The pair `a b` means course `b` must come before course `a`. Many orders may follow all the rules, so the
            college picks the **smallest** one: compare two orders position by position, and the first position where
            they differ decides (the smaller course number wins).

            Print that order, or `-1` if no order follows all the rules.
        """,
        input_format="""
            The first line has `n` and `m`. Each of the next `m` lines has `a b`: course `b` must come before course `a`.
        """,
        output_format="Print the `n` course numbers of the smallest valid order separated by spaces, or `-1`.",
        constraints=["1 ≤ n ≤ 3·10^4", "0 ≤ m ≤ 2·10^4", "1 ≤ a, b ≤ n (a = b is possible)"],
        hints=[
            "Any course with no remaining prerequisites may go next. To make the order smallest, which one should you pick?",
            "Always picking the smallest available course is safe: putting a bigger one first can only make position i worse.",
            "Run Kahn's algorithm but keep the available courses in a min-heap instead of a plain queue.",
        ],
        approach="""
            Build the graph `b → a` and the in-degrees as in a normal topological sort. At every step, the courses
            allowed to go next are exactly those with in-degree 0. To make the order smallest position by position,
            take the **smallest** of them each time. Keep them in a **min-heap**: pop the smallest, append it, lower the
            in-degrees of the courses that depend on it, and push any that reach 0.

            The greedy choice is correct because the first position where two orders differ decides. Whatever comes
            later, choosing the smallest available course now beats choosing any larger one, and taking it never
            blocks a course that was available before. If the heap runs dry before all `n` courses are placed, there is
            a cycle and the answer is `-1`.

            Each course enters and leaves the heap once: **O((n + m) log n)** time and O(n + m) space. A common trap
            is using a plain FIFO queue: it gives *a* valid order, but not the smallest one. Another is a recursive
            DFS-based sort, which produces some order but cannot easily give the smallest.
        """,
        complexity="O((n + m) log n) time, O(n + m) space",
        starter=_ORDER_S,
        solution=_ORDER_D,
        tests=[
            "5 4\n2 4\n3 4\n1 3\n5 1",
            "3 3\n1 2\n2 3\n3 1",
            "1 0",
            "4 0",
            "1 1\n1 1",
            "6 5\n1 6\n2 6\n3 5\n4 5\n6 5",
            "5 4\n1 5\n2 5\n3 5\n4 5",
            "4 4\n4 3\n3 2\n2 1\n4 1",
            "6 3\n6 1\n5 2\n4 3",
        ],
        big=_order_big,
    ),
    problem(
        id="word-chain-fewest-letter-swaps",
        title="Fewest letter swaps between two words",
        difficulty="hard",
        track="dsa",
        patterns=["graphs", "bfs", "strings", "hashing"],
        related=["algo-graph-bfs-dfs"],
        statement="""
            In a word puzzle you turn one word into another by changing **exactly one letter at a time**. Every word
            you create along the way, including the final one, must appear in the puzzle's word list. The starting
            word does not have to be in the list.

            Given `start`, `end` and the word list, print the fewest changes needed to reach `end`, or `-1` if it
            can't be done. All words have the same length and use lowercase letters.
        """,
        input_format="""
            The first line has `start` and `end`. The second line has `n`. The third line has the `n` words of the list.
        """,
        output_format="Print one integer: the fewest changes, or `-1`.",
        constraints=[
            "1 ≤ word length ≤ 10",
            "1 ≤ n ≤ 2·10^4",
            "start ≠ end; all words have the same length; the list may repeat a word",
        ],
        hints=[
            "Think of every word as a node, with an edge between words that differ in one letter. What are you asked for?",
            "Fewest changes in an unweighted graph is a BFS. Comparing every pair of words to find edges is too slow, though.",
            "From a word, generate its neighbours directly: change each position to each of the 26 letters and look the result up in a hash set.",
        ],
        approach="""
            Treat each word as a node and connect two words when they differ in exactly one position. The fewest
            changes from `start` to `end` is the **shortest path in an unweighted graph**, so use BFS from `start`.

            The hard part is finding edges fast. Checking every pair is O(n²·L), which is too slow for 20,000 words.
            Instead, put the list in a hash set and, for the current word, try each position with each of the other
            25 letters: a candidate is a neighbour if the set contains it. That's 25·L lookups per word, so BFS takes
            about **O(n·L·26)** lookups (each costs O(L) to hash): fast. Another standard trick buckets words by
            patterns like `c*t`, where each `*` pattern links all words that match it.

            BFS visits words in order of distance, so the first time it reaches `end`, that distance is the answer.
            Mark words when you **enqueue** them, not when you pop them, or the queue can blow up with repeats.

            Traps: if `end` isn't in the list the answer is `-1` right away; `start` may or may not be in the list;
            and you count changes, not words in the chain.
        """,
        complexity="O(n·L·26) hash lookups, O(n·L) space",
        starter=_WORD_S,
        solution=_WORD_D,
        tests=[
            "cold warm\n6\ncord card ward warm wold word",
            "dock pond\n4\ndoc pock pork pond",
            "ab cb\n1\ncb",
            "a c\n3\nb c a",
            "abc xyz\n3\nxbc xyc abz",
            "same game\n3\nsame lame came",
            "aaa bbb\n6\naab abb bbb baa bba aba",
            "hit hot\n1\nhit",
            "mill malt\n5\nmall malt mill moll melt",
        ],
        big=_word_big,
    ),
    problem(
        id="seal-enclosed-courtyards",
        title="Seal the enclosed courtyards",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "dfs", "matrix"],
        related=["algo-graph-bfs-dfs", "algo-graph-grids"],
        statement="""
            An architect's floor plan is a grid of `R × C` cells: `#` is wall and `.` is open floor. Open cells that
            touch each other **up, down, left or right** form a region. A region that contains a cell on the outer edge
            of the plan is open to the street; every other region is an enclosed courtyard.

            The builder decides to fill every enclosed courtyard with concrete. Print the plan after all enclosed open
            cells have become `#`.
        """,
        input_format="""
            The first line has `R` and `C`. Each of the next `R` lines is a string of `C` characters, each `#` or `.`.
        """,
        output_format="Print the `R` rows of the new plan.",
        constraints=["1 ≤ R, C ≤ 500"],
        hints=[
            "Deciding for each region whether it touches the edge is awkward. Turn the question around.",
            "Which open cells survive? Exactly those you can reach from an open cell on the border.",
            "Flood from every open border cell and mark what you reach. Every unmarked open cell gets filled.",
        ],
        approach="""
            Instead of checking each region for an edge cell, work **from the border inward**. Every open cell on the
            outer edge is open to the street, and so is every open cell reachable from one of them. Push all border
            cells onto a stack and flood through open cells, marking each one you reach as "keep". When the flood
            ends, any open cell that isn't marked can't reach the edge, so it belongs to an enclosed courtyard and
            becomes `#`.

            This is correct because a region is open to the street exactly when it contains a border cell, and the
            flood from the border reaches every cell of such a region and none of the others.

            Every cell is marked at most once, so the work is **O(R·C)** time and O(R·C) space for the stack. Traps:
            a recursive flood can overflow on a long winding corridor, so use an explicit stack; and on a plan with
            one row or one column, every cell is on the border, so nothing is filled.
        """,
        complexity="O(R·C) time, O(R·C) space",
        starter=_SEAL_S,
        solution=_SEAL_D,
        tests=[
            "5 5\n#####\n#..##\n##.#.\n#.###\n#####",
            "4 4\n####\n#..#\n#..#\n####",
            "1 1\n.",
            "1 4\n.#..",
            "3 3\n...\n...\n...",
            "3 3\n###\n#.#\n###",
            "5 6\n######\n#....#\n#.##.#\n#....#\n####.#",
            "4 5\n#.###\n#.#.#\n###.#\n##.##",
            "2 2\n.#\n#.",
        ],
        big=_seal_big,
    ),
    problem(
        id="rain-reaches-both-rivers",
        title="Fields that drain into both rivers",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "dfs", "bfs", "matrix"],
        related=["algo-graph-grids", "algo-graph-bfs-dfs"],
        statement="""
            A rectangular farm of `R × C` fields lies between two rivers. The **North river** runs along the top edge
            and the left edge; the **South river** runs along the bottom edge and the right edge. Each field has a
            height. Rain on a field can flow to a neighbouring field **up, down, left or right** whose height is
            **less than or equal to** its own, and a field on an edge drains straight into the river along that edge.

            Print how many fields can send rain to **both** rivers.
        """,
        input_format="""
            The first line has `R` and `C`. The next `R` lines each have `C` integers: the heights.
        """,
        output_format="Print one integer: the number of fields that reach both rivers.",
        constraints=["1 ≤ R, C ≤ 200", "0 ≤ height ≤ 10^4"],
        hints=[
            "Simulating rain from every field separately repeats a lot of work. Turn the flow around.",
            "Start from the fields beside a river and walk *uphill* (to neighbours at least as high). Every field you reach can drain into that river.",
            "Do that walk once from the North river's edges and once from the South river's edges. Count the fields reached both times.",
        ],
        approach="""
            Running a search from every field to see where its water goes costs O((R·C)²) in the worst case. Reverse
            the direction instead: water flows from a field to a neighbour that is not higher, so going **backwards**
            we may step from a field to a neighbour that is **not lower**.

            Start a flood from every field on the top and left edges (they drain into the North river) and move to
            neighbours whose height is `>=` the current one. Every field the flood reaches has a downhill path to the
            North river. Run a second flood from the bottom and right edges for the South river. A field counts when
            both floods reach it.

            Each flood touches every field at most once: **O(R·C)** time and space. Traps: the comparison is
            "less than or equal", so flat ground lets water through; the corner fields (top-right and bottom-left)
            touch both rivers; and on a single row or column every field is on all four edges at once.
        """,
        complexity="O(R·C) time, O(R·C) space",
        starter=_RAIN_S,
        solution=_RAIN_D,
        tests=[
            "3 3\n1 2 3\n8 9 4\n7 6 5",
            "3 4\n5 5 5 5\n5 1 1 5\n5 5 5 5",
            "1 1\n7",
            "1 4\n3 1 4 1",
            "2 2\n1 1\n1 1",
            "3 3\n9 9 9\n9 1 9\n9 9 9",
            "4 4\n1 2 2 3\n3 2 3 4\n2 4 5 3\n6 7 1 4",
            "3 3\n5 4 3\n4 3 2\n3 2 1",
            "2 3\n0 0 0\n0 0 0",
        ],
        big=_rain_big,
    ),
    problem(
        id="rival-teams-fewest-red-jerseys",
        title="Split rivals into two teams",
        difficulty="medium",
        track="dsa",
        patterns=["graphs", "bfs", "dfs", "bipartite"],
        related=["algo-graph-advanced", "algo-graph-bfs-dfs"],
        statement="""
            A college cricket camp has `n` players, numbered `1` to `n`, and a list of `m` rival pairs. For a practice
            match, every player gets either a **red** or a **blue** jersey, and the two players of each rival pair must
            wear different colours. Players with no rivals can wear either colour.

            Red jerseys are in short supply. Print the **fewest red jerseys** needed so that every rival pair is split,
            or `-1` if no colouring can split every pair.
        """,
        input_format="""
            The first line has `n` and `m`. Each of the next `m` lines has `a b`: players `a` and `b` are rivals
            (`a ≠ b`; a pair may repeat).
        """,
        output_format="Print one integer: the fewest red jerseys, or `-1`.",
        constraints=["1 ≤ n ≤ 6·10^4", "0 ≤ m ≤ 2·10^4", "1 ≤ a, b ≤ n, a ≠ b"],
        hints=[
            "Inside one connected group of rivals, once one player's colour is fixed, everyone else's is forced. Why?",
            "Colour each group with BFS or DFS, alternating colours along edges. A rival pair with the same colour means -1.",
            "Each group has two sides, and you may swap them. Which side should get the red jerseys?",
        ],
        approach="""
            Treat players as nodes and rival pairs as edges. A valid split is a **two-colouring** of the graph, which
            exists exactly when the graph is **bipartite** (has no odd cycle).

            Handle each connected component separately. Give its first player side 0 and run BFS/DFS, giving every
            newly reached neighbour the opposite side. If an edge ever joins two players on the same side, the
            component has an odd cycle and the answer is `-1`.

            Inside a component, the colouring is forced up to swapping the two sides, so one side wears red and the
            other blue, and we pick the smaller side for red: `min(size0, size1)`. Components don't affect each other,
            so the answer is the sum of these minimums. A player with no rivals is a component of size 1 and needs no
            red jersey.

            Each player and pair is handled once: **O(n + m)** time and space. Traps: summing one fixed side over the
            whole graph instead of choosing per component, and forgetting that the graph may be disconnected.
        """,
        complexity="O(n + m) time, O(n + m) space",
        starter=_RED_S,
        solution=_RED_D,
        tests=[
            "6 5\n1 2\n1 3\n1 4\n5 6\n2 5",
            "3 3\n1 2\n2 3\n3 1",
            "1 0",
            "4 0",
            "2 1\n1 2",
            "5 4\n1 2\n2 3\n3 4\n4 5",
            "7 6\n1 2\n1 3\n1 4\n5 6\n6 7\n5 7",
            "6 4\n1 2\n1 2\n3 4\n5 6",
            "8 7\n1 5\n2 5\n3 5\n4 5\n6 7\n7 8\n1 6",
        ],
        big=_red_big,
    ),
]
