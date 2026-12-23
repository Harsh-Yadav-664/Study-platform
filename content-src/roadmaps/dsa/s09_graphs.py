from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 9,
    "id": "algo-graphs",
    "title": "Graphs",
    "goal": "Model problems as graphs and pick the right traversal or shortest-path algorithm.",
}

TOPICS: list[dict] = []

# ------------------------------------------------------------------ representing graphs
TOPICS.append(topic(
    "algo-graph-basics", "Representing graphs", "core", 3, 4, 18,
    covers=[
        "vertices, edges, directed and undirected",
        "adjacency list vs matrix (and edge lists)",
        "grids as implicit graphs",
        "degrees, the handshake rule and connected components",
        "weighted graphs",
        "reading graph input fast",
        "trees as connected graphs with V − 1 edges",
    ],
    brief=md(r"""
        - A **graph** is a set of **vertices** (nodes) joined by **edges**. **Undirected** edges work both ways (friendship); **directed** ones don't (follows, prerequisites).
        - **Adjacency list:** for each vertex, the list of its neighbours. O(V + E) memory. The default choice.
        - **Adjacency matrix:** a V×V table, `m[u][v]` = 1 or the weight. O(1) edge check, O(V²) memory: small or dense graphs only.
        - A **grid** is a graph you never build: cell (r, c) has up to 4 neighbours, found with direction offsets and a bounds check.
        - **Degree** = edges touching a vertex (in-degree and out-degree when directed). The degrees add up to 2E.
        - A **connected component** is a largest group of mutually reachable vertices.
        - **Weighted** graphs store `(neighbour, weight)` pairs.
        - Read big inputs in one go: `sys.stdin.buffer.read().split()`, `cin` with sync off, Java `BufferedReader`.
        - **Trap:** `[[]] * n` in Python creates n references to one list. Use `[[] for _ in range(n)]`.
    """),
    deep=md(r"""
        ### Words you need
        A graph G = (V, E) has V vertices and E edges. Interview inputs usually number the vertices 0..n−1 (or 1..n, so subtract 1). A **self-loop** joins a vertex to itself; **parallel edges** join the same pair twice. A graph is **sparse** when E is close to V (road maps, social networks) and **dense** when E is close to V². A **tree** is a connected graph with no cycles; it always has exactly V − 1 edges, and any two of "connected", "acyclic", "V − 1 edges" imply the third.

        ### Three ways to store a graph
        | | Edge list | Adjacency list | Adjacency matrix |
        |---|---|---|---|
        | memory | O(E) | O(V + E) | O(V²) |
        | is u–v an edge? | O(E) | O(deg u) | O(1) |
        | all neighbours of u | O(E) | O(deg u) | O(V) |
        | good for | Kruskal, Bellman-Ford | BFS, DFS, Dijkstra | Floyd-Warshall, V ≤ ~2000 |

        Traversals touch every neighbour of every vertex once, which costs O(V + E) with lists and O(V²) with a matrix. That is why lists win for sparse graphs. With V = 10⁵, a matrix of bytes would need 10¹⁰ bytes: about 10 GB.

        ```python
        n, edges = 4, [(0, 1), (0, 2), (2, 3)]
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)      # leave this out for a directed graph
        # adj == [[1, 2], [0], [0, 3], [2]]
        ```

        ```cpp
        int n = 4;
        vector<pair<int, int>> edges{{0, 1}, {0, 2}, {2, 3}};
        vector<vector<int>> adj(n);
        for (auto [u, v] : edges) {
            adj[u].push_back(v);
            adj[v].push_back(u);
        }
        ```

        ```java
        int n = 4;
        int[][] edges = {{0, 1}, {0, 2}, {2, 3}};
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (int[] e : edges) {
            adj.get(e[0]).add(e[1]);
            adj.get(e[1]).add(e[0]);
        }
        ```

        When vertices are names (stations, user ids, words), use a dictionary: `adj = defaultdict(list)` in Python, `unordered_map<string, vector<string>>` in C++, `Map<String, List<String>>` in Java.

        ### Grids are graphs already
        A maze, a city map of blocks or a game board is a graph whose vertices are cells. Don't build an adjacency list; compute neighbours on the fly:

        ```python
        DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]   # add the 4 diagonals for 8-way moves
        def neighbours(r, c, R, C):
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C:
                    yield nr, nc
        ```

        An R×C grid has R·C vertices and about 2·R·C edges, so it's sparse. If you need one number per cell, use `r * C + c`.

        ### Degrees and components
        Each undirected edge adds 1 to the degree of both ends, so **the sum of degrees is 2E** (the handshake rule). A consequence interviewers like: the number of odd-degree vertices is always even. In a directed graph, the in-degrees add up to E and so do the out-degrees; in-degree drives topological sort later in this stage.

        To count **connected components**, start a BFS or DFS from every vertex not yet seen and count how many times you start. Isolated vertices are components too: a vertex with no edges still counts.

        ### Weighted graphs
        Store the weight with the neighbour: `adj[u].append((v, w))`, `vector<vector<pair<int,int>>>`, or a small `record Edge(int to, int w)` in Java. An unweighted graph is a weighted one where every edge costs 1, which is why BFS later works as a special shortest-path algorithm.

        ### Reading input fast
        Graph problems often give 2·10⁵ edges. Line-by-line reading is the slowest part of many Python solutions.

        ```python
        import sys
        data = sys.stdin.buffer.read().split()
        n, m = int(data[0]), int(data[1])
        ```

        In C++ write `ios::sync_with_stdio(false); cin.tie(nullptr);` at the top of `main`. In Java use `BufferedReader` with `StringTokenizer`, or `StreamTokenizer`; `Scanner` is several times slower.

        Use it when: every graph problem starts here. Pick an adjacency list unless V is small and you need instant edge checks.
    """),
    interview=[
        card("Adjacency list or adjacency matrix: which do you use and why?",
             "An adjacency list for almost everything: O(V + E) memory and traversals in O(V + E). A matrix only when V is small (a few thousand) or the graph is dense and you need O(1) edge checks, as in Floyd-Warshall.",
             twists=["V = 10⁵ and E = 2·10⁵. Roughly how much memory would a byte matrix take?",
                     "Which operation is faster on a matrix than on a list?"]),
        card("How do you run a graph algorithm on a grid?",
             "Treat each cell as a vertex and compute its neighbours on the fly with a direction array and a bounds check. No adjacency list is built; walls are just cells you skip.",
             twists=["Moves are now 8-directional, but you may not cut a corner between two walls. What changes?"]),
        card("Seven people at a party each shake hands with exactly three others. Is that possible?",
             "No. Each handshake is an edge and adds 2 to the total degree, so the total must be even, but 7 × 3 = 21 is odd.",
             twists=["Can an undirected graph have exactly three vertices of odd degree?"], trap=True),
        card("How do you count connected components?",
             "Loop over vertices; from each one not yet visited, run BFS or DFS to mark its whole component and add 1 to the count. O(V + E). Union-find works too, and suits edges that arrive over time.",
             twists=["Edges arrive one at a time and you must report the count after each. What do you use?"]),
        card("Given n nodes and an edge list, how do you check it forms a valid tree?",
             "It must have exactly n − 1 edges and be connected (one BFS from node 0 reaches all n). With n − 1 edges, connected implies acyclic.",
             twists=["Why is checking 'no cycle' alone not enough?"]),
    ],
    checks=[
        predict("""
            edges = [(0, 1), (1, 2), (2, 0), (3, 4)]
            adj = [[] for _ in range(5)]
            for u, v in edges:
                adj[u].append(v)
                adj[v].append(u)
            print([len(a) for a in adj])
            """, ["[2, 2, 2, 1, 1]", "[1, 1, 1, 1, 0]", "[2, 2, 2, 2, 2]", "[3, 3, 3, 1, 1]"], 0,
                "Undirected edges add a neighbour to both ends: the triangle gives degree 2 each, the lone edge 1 each."),
        predict("""
            adj = [[]] * 3
            adj[0].append(1)
            print(adj)
            """, ["[[1], [1], [1]]", "[[1], [], []]", "[[1]]", "Error: IndexError"], 0,
                "`[[]] * 3` repeats a reference to one list, so every vertex shares the same neighbour list."),
        concept("V = 10⁵ cities and E = 2·10⁵ roads. Which representation?",
                ["Adjacency list: about 5·10⁵ entries", "Adjacency matrix: O(1) edge checks are worth it",
                 "Edge list only, for BFS", "Either; memory is the same"], 0,
                "A matrix needs V² = 10¹⁰ cells. Lists need V + 2E entries."),
        predict("""
            R, C = 3, 4
            r, c = 0, 3
            dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            print([(r + dr, c + dc) for dr, dc in dirs if 0 <= r + dr < R and 0 <= c + dc < C])
            """, ["[(1, 3), (0, 2)]", "[(1, 3), (-1, 3), (0, 4), (0, 2)]", "[(0, 2)]", "[(1, 3), (0, 4), (0, 2)]"], 0,
                "A corner cell has only two neighbours inside the grid; the bounds check drops the rest."),
        concept("An undirected simple graph has 9 edges. What is the sum of all vertex degrees?",
                ["18", "9", "81", "It depends on the number of vertices"], 0,
                "Every edge adds 1 to each of its two ends: the sum is 2E."),
        review("An AI wrote this to build a 'who follows whom' graph (u follows v). What's wrong?", """
            def build(n, follows):
                adj = [[] for _ in range(n)]
                for u, v in follows:
                    adj[u].append(v)
                    adj[v].append(u)
                return adj
            """, ["Line 5: following is one-way; adding v → u makes every follow mutual",
                  "Line 2: should use `[[]] * n`", "Line 3: tuples can't be unpacked in a for loop", "Nothing is wrong"], 0,
             "A directed relation needs only `adj[u].append(v)`. The extra line turns it into an undirected graph."),
        scenario("Your Python BFS is correct but times out reading 2·10⁵ edges with `input()` in a loop. What's the first fix?",
                 ["Read everything at once with `sys.stdin.buffer.read().split()`", "Switch BFS to DFS",
                  "Use an adjacency matrix", "Raise the recursion limit"], 0,
                 "Hundreds of thousands of `input()` calls are slow; one bulk read and an index into the tokens is far faster."),
        fill("Store a weighted directed graph so the code prints the total weight leaving vertex 0 (`14`).", """
            adj = {0: [], 1: [], 2: []}
            for u, v, w in [(0, 1, 5), (1, 2, 3), (0, 2, 9)]:
                adj[u].append(____)
            print(sum(w for v, w in adj[0]))
            """, ["(v, w)", "(w, v)", "v"], 0,
             "Each entry is a (neighbour, weight) pair; the sum unpacks them in that order.", expect="14"),
        predict("""
            int n = 4;
            vector<vector<int>> adj(n);
            vector<pair<int, int>> edges{{0, 1}, {0, 2}, {2, 3}, {0, 3}};
            for (auto [u, v] : edges) { adj[u].push_back(v); adj[v].push_back(u); }
            cout << adj[0].size() << " " << adj[2].size() << " " << adj[3][0] << endl;
            """, ["3 2 2", "3 2 0", "2 2 2", "4 2 2"], 0,
                "Vertex 0 touches 1, 2 and 3; vertex 3's first neighbour came from edge (2, 3).", lang="cpp"),
        predict("""
            int n = 4;
            int[][] edges = {{0, 1}, {0, 2}, {1, 2}, {3, 2}};
            int[] in = new int[n], out = new int[n];
            for (int[] e : edges) { out[e[0]]++; in[e[1]]++; }
            System.out.println(Arrays.toString(in) + " " + Arrays.toString(out));
            """, ["[0, 1, 3, 0] [2, 1, 0, 1]", "[2, 1, 0, 1] [0, 1, 3, 0]", "[2, 2, 3, 1] [2, 2, 3, 1]", "[0, 1, 2, 0] [2, 1, 0, 1]"], 0,
                "For a directed edge u → v, u's out-degree and v's in-degree go up. Both arrays sum to E = 4.", lang="java"),
        predict("""
            n = 6
            edges = [(0, 1), (1, 2), (3, 4)]
            adj = [[] for _ in range(n)]
            for u, v in edges:
                adj[u].append(v); adj[v].append(u)
            seen = [False] * n
            comps = 0
            for s in range(n):
                if not seen[s]:
                    comps += 1
                    stack = [s]; seen[s] = True
                    while stack:
                        u = stack.pop()
                        for v in adj[u]:
                            if not seen[v]:
                                seen[v] = True; stack.append(v)
            print(comps)
            """, ["3", "2", "5", "6"], 0,
                "{0, 1, 2}, {3, 4} and the isolated vertex 5: isolated vertices are components too."),
        order("Put the lines in order: read a 1-indexed edge list from text and build a 0-indexed adjacency list.", [
            "data = '3 2\\n1 2\\n2 3'.split()",
            "n, m = int(data[0]), int(data[1])",
            "adj = [[] for _ in range(n)]",
            "for i in range(m):",
            "    u, v = int(data[2 + 2 * i]) - 1, int(data[3 + 2 * i]) - 1",
            "    adj[u].append(v); adj[v].append(u)",
            "print(adj)",
        ], "Read the counts, allocate n lists, then convert each edge to 0-indexed before storing it.",
            expect="[[1], [0, 2], [1]]"),
    ],
    hook=hook(
        "A graph is the metro map on a station wall. Stations are vertices, lines between them are edges, one-way escalators are directed edges, and the minutes printed on each segment are weights.",
        "List each vertex's neighbours; reach for a matrix only when the graph is small or dense.",
    ),
))

# ------------------------------------------------------------------ BFS and DFS
TOPICS.append(topic(
    "algo-graph-bfs-dfs", "BFS and DFS", "core", 3, 5, 25,
    covers=[
        "BFS for shortest paths in unweighted graphs",
        "DFS recursive and iterative",
        "counting islands (flood fill)",
        "multi-source BFS (rotting oranges)",
        "cycle detection in undirected and directed graphs",
        "visited sets and their timing",
        "O(V + E) cost and recursion depth limits",
    ],
    brief=md(r"""
        - **BFS** explores in layers with a queue. The first time it reaches a vertex is along the fewest edges, so it gives **shortest paths in unweighted graphs**. O(V + E).
        - **DFS** goes as deep as it can, then backtracks; write it with recursion or an explicit stack. Used for reachability, components, cycles and topological order.
        - **Islands:** scan the grid; each unvisited land cell starts a flood fill that marks its whole island. Count the starts.
        - **Multi-source BFS:** put every source in the queue at distance 0. One pass gives each cell its distance to the *nearest* source.
        - **Cycles:** undirected, a visited neighbour that isn't your parent; directed, a neighbour still on the current DFS path (grey).
        - Mark a vertex visited **when you push it**, so it enters the queue only once.
        - **Trap:** recursive DFS on a 10⁶-cell grid overflows the stack (Python's limit is about 1000 frames). Use an explicit stack or BFS.
    """),
    deep=md(r"""
        ### BFS: layer by layer
        BFS takes the start vertex, then all vertices 1 edge away, then all 2 edges away, and so on. A FIFO queue keeps that order: everything at distance d leaves the queue before anything at distance d + 1. So when BFS first reaches a vertex, no shorter path exists. That makes BFS **the** shortest-path algorithm when every edge costs the same.

        ```python
        from collections import deque

        def bfs(adj, src):
            dist = [-1] * len(adj)          # -1 means unvisited
            dist[src] = 0
            q = deque([src])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if dist[v] == -1:       # mark on push, not on pop
                        dist[v] = dist[u] + 1
                        q.append(v)
            return dist
        ```

        ```cpp
        vector<int> bfs(const vector<vector<int>>& adj, int src) {
            vector<int> dist(adj.size(), -1);
            queue<int> q;
            dist[src] = 0;
            q.push(src);
            while (!q.empty()) {
                int u = q.front(); q.pop();
                for (int v : adj[u])
                    if (dist[v] == -1) { dist[v] = dist[u] + 1; q.push(v); }
            }
            return dist;
        }
        ```

        ```java
        int[] bfs(List<List<Integer>> adj, int src) {
            int[] dist = new int[adj.size()];
            Arrays.fill(dist, -1);
            ArrayDeque<Integer> q = new ArrayDeque<>();
            dist[src] = 0;
            q.add(src);
            while (!q.isEmpty()) {
                int u = q.poll();
                for (int v : adj.get(u))
                    if (dist[v] == -1) { dist[v] = dist[u] + 1; q.add(v); }
            }
            return dist;
        }
        ```

        To print the path, store `parent[v] = u` when you set `dist[v]`, then walk back from the target. Use a real queue: `list.pop(0)` in Python is O(n) per pop.

        ### DFS: deep first
        Recursive DFS is three lines: mark u, then recurse into each unvisited neighbour. The iterative form replaces the call stack with your own:

        ```python
        def dfs_order(adj, s):
            seen, out, stack = set(), [], [s]
            while stack:
                u = stack.pop()
                if u in seen:
                    continue
                seen.add(u)
                out.append(u)
                for v in reversed(adj[u]):   # reversed: visit neighbours in list order
                    if v not in seen:
                        stack.append(v)
            return out
        ```

        Here a vertex can sit on the stack twice, so it is checked again when popped. Both forms are O(V + E). Recursion depth equals the longest path DFS walks, which can be V. Python stops at about 1000 frames by default, and the default C++ and Java stacks (roughly 1-8 MB) overflow somewhere between 10⁴ and 10⁶ frames, depending on frame size. Long chains and big grids need the iterative form.

        ### Counting islands
        For each land cell not yet seen, add 1 and flood-fill everything connected to it (BFS or DFS). Each cell is visited once: O(R·C). If you may modify the input, overwrite land with water instead of keeping a `seen` set. Ask first; some interviewers count changing the input against you.

        ### Multi-source BFS
        "How many minutes until every fresh orange rots?" or "distance from each house to the nearest bank branch" has many starting points. Don't run one BFS per source (O(k·V)). Push **all** sources at distance 0 and run BFS once. It behaves like a single BFS from an imaginary super-source joined to each real one. The answer to the oranges question is the largest distance reached, or −1 if some fresh cell is never reached.

        ### Cycle detection
        - **Undirected:** during DFS, a visited neighbour that is not the vertex you came from closes a cycle. Pass the parent along. With parallel edges, skip the parent *edge* (by id), not the parent vertex. Union-find also works.
        - **Directed:** a visited set is not enough, because reaching a finished vertex twice (a diamond: 0→1, 0→2, 1→3, 2→3) is not a cycle. Use three colours: white (unseen), grey (on the current path), black (done). An edge to a **grey** vertex is a back edge, which means a cycle. Kahn's in-degree method (next topic) is the BFS alternative.

        ### When to mark visited
        Mark on **push**. If you mark on pop, a vertex can be pushed by every neighbour before it is popped: the answers stay right, but the queue can hold O(E) entries, and grids slow down badly. Dijkstra is the exception: it must finalise on pop, because a cheaper route may still turn up.

        Use it when: BFS for "fewest steps", "nearest", "level by level"; DFS for "can I reach", "count the groups", "is there a cycle", "list every path".
    """),
    interview=[
        card("Why does BFS find shortest paths in an unweighted graph?",
             "The queue processes vertices in order of distance: every vertex at distance d is dequeued before any at d + 1. So the first time a vertex is discovered, it's via a path with the fewest edges.",
             twists=["Does DFS find shortest paths? Give a graph where it doesn't.",
                     "Edges now have weights 1 or 2. Is plain BFS still correct?"]),
        card("How do you detect a cycle in a directed graph?",
             "DFS with three colours: white, grey (on the current recursion path), black (finished). An edge to a grey vertex is a back edge and proves a cycle. Alternatively run Kahn's algorithm and check whether every vertex was removed.",
             twists=["Why does a single visited set give false positives here?"], trap=True),
        card("How do you detect a cycle in an undirected graph?",
             "DFS while remembering the parent: a visited neighbour other than the parent means a cycle. Or union-find: an edge whose ends are already in the same set closes a cycle.",
             twists=["The graph has two parallel edges between u and v. Does 'skip the parent' still work?"]),
        card("Many fires start at once in a forest grid and spread one cell per minute. How long until it all burns?",
             "Multi-source BFS: push every burning cell at time 0, run one BFS, and answer with the largest time reached (or −1 if a tree cell is never reached). O(R·C), not O(k·R·C).",
             twists=["Some cells are rivers that fire can't cross. What changes?"]),
        card("When should you mark a vertex visited in BFS: when you push it or when you pop it?",
             "When you push it. Marking on pop lets the same vertex be queued many times, which wastes time and memory. Dijkstra is different: it finalises a vertex when it's popped.",
             twists=["Your BFS gives correct answers but runs out of memory on a 2000×2000 grid. What is the likely bug?"], trap=True),
    ],
    checks=[
        predict("""
            from collections import deque
            adj = {0: [1, 2], 1: [3], 2: [3], 3: [4], 4: []}
            dist = {0: 0}
            q = deque([0])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if v not in dist:
                        dist[v] = dist[u] + 1
                        q.append(v)
            print(dist[4], len(dist))
            """, ["3 5", "4 5", "3 4", "2 5"], 0,
                "0 → 1 → 3 → 4 is 3 edges, and all 5 vertices are reachable."),
        predict("""
            grid = ["11000",
                    "11010",
                    "00011",
                    "10000"]
            R, C = len(grid), len(grid[0])
            seen = set()
            islands = 0
            for r in range(R):
                for c in range(C):
                    if grid[r][c] == "1" and (r, c) not in seen:
                        islands += 1
                        stack = [(r, c)]; seen.add((r, c))
                        while stack:
                            x, y = stack.pop()
                            for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                                if 0 <= nx < R and 0 <= ny < C and grid[nx][ny] == "1" and (nx, ny) not in seen:
                                    seen.add((nx, ny)); stack.append((nx, ny))
            print(islands)
            """, ["3", "4", "2", "5"], 0,
                "The 2×2 block, the bent piece at the right, and the single cell at the bottom left: diagonals don't connect."),
        predict("""
            from collections import deque
            grid = ["S..",
                    "...",
                    "..S"]
            R, C = 3, 3
            dist = [[-1] * C for _ in range(R)]
            q = deque()
            for r in range(R):
                for c in range(C):
                    if grid[r][c] == "S":
                        dist[r][c] = 0; q.append((r, c))
            while q:
                r, c = q.popleft()
                for nr, nc in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                    if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] == -1:
                        dist[nr][nc] = dist[r][c] + 1; q.append((nr, nc))
            print(max(max(row) for row in dist))
            """, ["2", "4", "3", "1"], 0,
                "Every cell takes its distance to the nearer source. From one corner alone, the far corner would be 4 away."),
        review("An AI wrote this cycle check for an undirected graph. What's wrong?", """
            def has_cycle(adj):
                seen = set()
                def dfs(u):
                    seen.add(u)
                    for v in adj[u]:
                        if v in seen:
                            return True
                        if dfs(v):
                            return True
                    return False
                return any(u not in seen and dfs(u) for u in adj)
            """, ["Line 6: the vertex we came from is already seen, so any edge looks like a cycle",
                  "Line 11: it only checks one component", "Line 2: `seen` must be a list", "Nothing is wrong"], 0,
             "In an undirected graph u's neighbour list includes its parent. Pass the parent and skip it (or skip the edge id)."),
        review("An AI wrote this cycle check for a directed graph. What's the bug?", """
            def has_cycle(adj):
                visited = set()
                def dfs(u):
                    if u in visited:
                        return True
                    visited.add(u)
                    return any(dfs(v) for v in adj[u])
                return any(dfs(u) for u in adj)
            """, ["It can't tell 'on the current path' from 'already finished', so acyclic graphs report cycles",
                  "Line 7: `any` stops too early and misses cycles", "Recursion makes it O(V²)", "Nothing is wrong"], 0,
             "Even the graph 0 → 1 fails: the outer loop calls dfs(1) after it was visited. Use grey/black colours."),
        concept("Your BFS marks vertices visited when they are popped, not pushed. What happens?",
                ["Distances stay correct, but vertices can be queued many times, wasting time and memory",
                 "Distances become wrong", "It turns into DFS", "Nothing changes at all"], 0,
                "The first pop of a vertex still has the smallest distance, but every neighbour may have pushed it before then."),
        scenario("Your recursive flood fill passes small tests but crashes with RecursionError on a 1000×1000 all-land grid in Python. Best fix?",
                 ["Rewrite it with an explicit stack or a BFS queue", "Call `sys.setrecursionlimit(10**9)` and hope",
                  "Switch to an adjacency matrix", "Process rows in reverse"], 0,
                 "One island of 10⁶ cells means 10⁶ nested calls. Raising the limit can crash the interpreter's C stack instead."),
        fill("Complete the three-colour check so it prints `False True` (a DAG, then a cycle).", """
            def has_cycle(adj):
                WHITE, GREY, BLACK = 0, 1, 2
                color = [WHITE] * len(adj)
                def dfs(u):
                    color[u] = GREY
                    for v in adj[u]:
                        if color[v] == ____:
                            return True
                        if color[v] == WHITE and dfs(v):
                            return True
                    color[u] = BLACK
                    return False
                return any(color[u] == WHITE and dfs(u) for u in range(len(adj)))

            print(has_cycle([[1, 2], [3], [3], []]), has_cycle([[1], [2], [0]]))
            """, ["GREY", "BLACK", "WHITE"], 0,
             "Only an edge back to a vertex still on the path (grey) closes a cycle. Black means finished: the diamond reaches 3 twice safely.",
             expect="False True"),
        order("Put the BFS lines in order so it prints `[0, 1, 1, 2]`.", [
            "from collections import deque",
            "q, adj, dist = deque([0]), [[1, 2], [3], [3], []], [0, -1, -1, -1]",
            "while q:",
            "    u = q.popleft()",
            "    for v in adj[u]:",
            "        if dist[v] == -1:",
            "            dist[v] = dist[u] + 1; q.append(v)",
            "print(dist)",
        ], "Pop the front, then set the distance and push each neighbour the first time it's seen.", expect="[0, 1, 1, 2]"),
        predict("""
            vector<vector<int>> adj{{1, 2}, {3}, {3}, {4}, {}};
            vector<int> dist(5, -1);
            queue<int> q;
            dist[0] = 0; q.push(0);
            while (!q.empty()) {
                int u = q.front(); q.pop();
                for (int v : adj[u]) if (dist[v] == -1) { dist[v] = dist[u] + 1; q.push(v); }
            }
            for (int d : dist) cout << d << " ";
            cout << endl;
            """, ["0 1 1 2 3", "0 1 2 3 4", "0 1 1 2 2", "0 1 1 3 4"], 0,
                "Layer 0: {0}; layer 1: {1, 2}; layer 2: {3}; layer 3: {4}.", lang="cpp"),
        predict("""
            List<List<Integer>> adj = List.of(List.of(1, 2), List.of(3), List.of(3), List.of());
            boolean[] seen = new boolean[4];
            Deque<Integer> st = new ArrayDeque<>();
            st.push(0);
            StringBuilder sb = new StringBuilder();
            while (!st.isEmpty()) {
                int u = st.pop();
                if (seen[u]) continue;
                seen[u] = true;
                sb.append(u);
                for (int v : adj.get(u)) if (!seen[v]) st.push(v);
            }
            System.out.println(sb);
            """, ["0231", "0123", "0213", "0132"], 0,
                "Pushing 1 then 2 means 2 is popped first. Iterative DFS visits neighbours in reverse unless you push them reversed.", lang="java"),
        concept("Which problem should NOT be solved with plain BFS?",
                ["Cheapest route when roads have different tolls", "Fewest moves for a knight on a chessboard",
                 "Minimum number of flight hops between two cities", "Shortest path in a maze where every step costs 1"], 0,
                "BFS counts edges. Different weights need Dijkstra (or 0-1 BFS when weights are only 0 and 1)."),
    ],
    hook=hook(
        "Drop a stone in a pond: the ripple reaches every point at its exact distance, ring by ring. That is BFS. DFS is exploring a cave with a ball of thread: go as deep as you can, and when you hit a dead end, follow the thread back to the last fork.",
        "BFS for fewest steps; DFS for reach, groups and cycles; mark visited on push.",
    ),
))

# ------------------------------------------------------------------ topological sort
TOPICS.append(topic(
    "algo-graph-topo", "Topological sort and DAGs", "interview", 3, 5, 25,
    covers=[
        "Kahn's algorithm (BFS on in-degrees)",
        "DFS-based topological order (reverse postorder)",
        "course schedule problems",
        "detecting cycles with in-degrees",
        "longest path in a DAG (critical path, minimum semesters)",
        "alien dictionary",
        "non-unique orders, smallest order with a heap",
    ],
    brief=md(r"""
        - A **topological order** lists vertices so that every edge u → v has u before v. It exists only for a **DAG** (directed acyclic graph).
        - **Kahn's algorithm:** count in-degrees, queue every vertex with in-degree 0, pop one, output it, decrement its neighbours, queue any that reach 0. O(V + E).
        - **Cycle check:** if Kahn outputs fewer than V vertices, the graph has a cycle.
        - **DFS method:** add a vertex to a list after all its neighbours finish (postorder), then reverse the list.
        - **Course schedule:** "can I finish all courses?" means "is it a DAG?"; "give an order" means "topological sort".
        - **Longest path in a DAG:** relax edges in topological order, `best[v] = max(best[v], best[u] + w)`. Linear time; in general graphs it's NP-hard.
        - **Alien dictionary:** the first differing letter of two adjacent words gives one edge.
        - **Trap:** edge direction. "Course a needs b" is the edge b → a.
    """),
    deep=md(r"""
        ### Where orderings come from
        Build tools compile a file after the files it imports, package managers install dependencies first, spreadsheets recalculate a cell after the cells it reads, and a semester plan puts Data Structures after Programming 101. Each is a directed graph where an edge u → v means "u must come before v". A valid schedule is a **topological order**, and one exists exactly when there is no cycle: a circular dependency can never be satisfied.

        ### Kahn's algorithm
        A vertex with in-degree 0 has nothing blocking it, so it can go first. Output it, delete its outgoing edges, and repeat.

        ```python
        from collections import deque

        def topo_sort(n, edges):                # (u, v): u before v
            adj = [[] for _ in range(n)]
            indeg = [0] * n
            for u, v in edges:
                adj[u].append(v)
                indeg[v] += 1
            q = deque(i for i in range(n) if indeg[i] == 0)
            order = []
            while q:
                u = q.popleft()
                order.append(u)
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        q.append(v)
            return order if len(order) == n else []   # [] means a cycle
        ```

        ```cpp
        vector<int> topoSort(int n, const vector<pair<int, int>>& edges) {
            vector<vector<int>> adj(n);
            vector<int> indeg(n, 0), order;
            for (auto [u, v] : edges) { adj[u].push_back(v); indeg[v]++; }
            queue<int> q;
            for (int i = 0; i < n; i++) if (indeg[i] == 0) q.push(i);
            while (!q.empty()) {
                int u = q.front(); q.pop();
                order.push_back(u);
                for (int v : adj[u]) if (--indeg[v] == 0) q.push(v);
            }
            if ((int)order.size() < n) order.clear();   // cycle
            return order;
        }
        ```

        ```java
        List<Integer> topoSort(int n, int[][] edges) {
            List<List<Integer>> adj = new ArrayList<>();
            for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
            int[] indeg = new int[n];
            for (int[] e : edges) { adj.get(e[0]).add(e[1]); indeg[e[1]]++; }
            ArrayDeque<Integer> q = new ArrayDeque<>();
            for (int i = 0; i < n; i++) if (indeg[i] == 0) q.add(i);
            List<Integer> order = new ArrayList<>();
            while (!q.isEmpty()) {
                int u = q.poll();
                order.add(u);
                for (int v : adj.get(u)) if (--indeg[v] == 0) q.add(v);
            }
            return order.size() == n ? order : List.of();   // empty: cycle
        }
        ```

        **Cycle detection comes free:** vertices on a cycle never reach in-degree 0, and neither does anything that depends on them, so the output is short.

        ### Many valid orders
        A graph with no edges on n vertices has n! orders. If the queue ever holds two vertices, the order is not unique; if it always holds exactly one, it is. Swap the queue for a min-heap to get the **lexicographically smallest** order in O((V + E) log V).

        ### The DFS method
        Run DFS; when a vertex finishes (all its descendants are done), append it to a list. Reverse the list. A vertex finishes only after everything reachable from it has finished, so reversing puts it before all of them. Preorder does not work: in 0 → 2, 1 → 2, a preorder from 0 could give 0, 2, 1. To also detect cycles, use the grey/black colours from the BFS and DFS topic.

        ### Course schedule
        For "course a requires b" add **b → a**. "Can you finish?" means Kahn processed all n. "What order?" is the Kahn output. "Fewest semesters if you may take any number at once?" means processing Kahn in **layers** (everything currently at in-degree 0 is one semester) and counting layers, which equals the number of vertices on the longest chain. Cap it at k courses per semester and the greedy breaks; small n is solved with bitmask DP.

        ### Longest path in a DAG
        Process vertices in topological order and relax each edge with `max` instead of `min`. Every predecessor is final before you use it, so one pass is enough: O(V + E). This is the **critical path** of a project: if tasks have durations and run in parallel when allowed, the longest chain is the minimum finishing time. In a graph with cycles, the longest *simple* path is NP-hard (it would solve Hamiltonian path). Shortest paths in a DAG work the same way with `min`, even with negative weights.

        ### Alien dictionary
        Given words sorted in an unknown alphabet, recover the letter order. Compare each adjacent pair; at the first position where they differ, letter `x` comes before `y`: add x → y and stop comparing that pair. Then topologically sort the letters. Two failure cases: a cycle (contradictory order), and a word followed by its own proper prefix (`"abc"` before `"ab"`), which no alphabet allows.

        Use it when: the problem says "before", "depends on", "prerequisite", "order of tasks", or asks for a longest or shortest path where edges only point forward.
    """),
    interview=[
        card("What is a topological sort and when does one exist?",
             "An ordering of vertices where every directed edge u → v has u before v. It exists if and only if the graph is a DAG; any cycle makes it impossible.",
             twists=["How many topological orders does a graph with n vertices and no edges have?",
                     "How can you tell, while running Kahn's algorithm, that the order is unique?"]),
        card("Kahn's algorithm or DFS for topological sort?",
             "Both are O(V + E). Kahn is iterative, detects cycles by counting output, and gives the lexicographically smallest order with a min-heap. DFS uses reverse postorder and needs grey/black colours to detect cycles.",
             twists=["Why do we reverse the DFS postorder instead of using the preorder?"], trap=True),
        card("Courses with prerequisites: can a student finish them all, and in how many semesters?",
             "Build edges prerequisite → course and run Kahn's algorithm. All courses processed means yes. With no limit per semester, the number of BFS layers (the longest chain of courses) is the minimum number of semesters.",
             twists=["Now a student can take at most k courses per semester. Does the layer method still work?"]),
        card("How do you find the longest path in a DAG?",
             "Topologically sort, then relax each edge in that order with best[v] = max(best[v], best[u] + w). O(V + E). It's the critical path of a project schedule.",
             twists=["Why can't you do this in a graph with cycles?"]),
        card("Given words sorted in an alien alphabet, find the letter order.",
             "For each adjacent pair, the first differing letters give an edge x → y; then topologically sort the letters. Return 'impossible' on a cycle, or if a word comes before its own proper prefix.",
             twists=["['abc', 'ab'] has no cycle. Why is it still invalid?"], trap=True),
    ],
    checks=[
        predict("""
            from collections import deque
            n, edges = 5, [(0, 2), (1, 2), (2, 3), (1, 4), (4, 3)]
            adj = [[] for _ in range(n)]
            indeg = [0] * n
            for u, v in edges:
                adj[u].append(v); indeg[v] += 1
            q = deque(i for i in range(n) if indeg[i] == 0)
            order = []
            while q:
                u = q.popleft(); order.append(u)
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        q.append(v)
            print(order)
            """, ["[0, 1, 2, 4, 3]", "[0, 1, 2, 3, 4]", "[1, 0, 4, 2, 3]", "[0, 2, 1, 4, 3]"], 0,
                "0 and 1 start at in-degree 0. Popping 1 frees both 2 and 4; vertex 3 waits for both 2 and 4."),
        predict("""
            from collections import deque
            n, edges = 4, [(0, 1), (1, 2), (2, 3), (3, 1)]
            adj = [[] for _ in range(n)]
            indeg = [0] * n
            for u, v in edges:
                adj[u].append(v); indeg[v] += 1
            q = deque(i for i in range(n) if indeg[i] == 0)
            order = []
            while q:
                u = q.popleft(); order.append(u)
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        q.append(v)
            print(len(order) == n, order)
            """, ["False [0]", "True [0, 1, 2, 3]", "False []", "False [0, 1]"], 0,
                "1, 2 and 3 form a cycle, so none of them ever reaches in-degree 0 and only 0 is output."),
        predict("""
            adj = {0: [1, 2], 1: [3], 2: [3], 3: []}
            seen, post = set(), []
            def dfs(u):
                seen.add(u)
                for v in adj[u]:
                    if v not in seen:
                        dfs(v)
                post.append(u)
            dfs(0)
            print(post[::-1])
            """, ["[0, 2, 1, 3]", "[0, 1, 3, 2]", "[3, 1, 2, 0]", "[0, 1, 2, 3]"], 0,
                "Postorder is 3, 1, 2, 0; reversed it is a valid topological order with 0 first and 3 last."),
        review("An AI wrote this to return a valid course order. `pairs` holds [a, b] meaning 'course a requires course b'. What's wrong?", """
            from collections import deque
            def course_order(n, pairs):
                adj = [[] for _ in range(n)]
                indeg = [0] * n
                for a, b in pairs:
                    adj[a].append(b)
                    indeg[b] += 1
                q = deque(i for i in range(n) if indeg[i] == 0)
                order = []
                while q:
                    u = q.popleft(); order.append(u)
                    for v in adj[u]:
                        indeg[v] -= 1
                        if indeg[v] == 0:
                            q.append(v)
                return order if len(order) == n else []
            """, ["Lines 6-7: edges point from course to prerequisite, so courses come before what they require",
                  "Line 16: should return order even when it's short", "Line 8: should start with in-degree 1", "Nothing is wrong"], 0,
             "The edge must be b → a (prerequisite first). As written, it still detects cycles but returns the order backwards."),
        concept("Kahn's algorithm finishes having output 4 of 6 vertices. What do you know?",
                ["There is a cycle; the 2 left over lie on it or depend on something that does", "The graph is disconnected",
                 "Two vertices had in-degree 0 and were skipped", "The order is not unique, but it's still valid"], 0,
                "Vertices on a cycle never reach in-degree 0, and neither does anything downstream of them."),
        scenario("You're writing an installer that must install each package after all its dependencies, and report circular dependencies. What do you use?",
                 ["Topological sort (Kahn's); a short output means a cycle", "Dijkstra from the root package",
                  "Sort packages alphabetically", "BFS from every package separately"], 0,
                 "Dependencies form a directed graph; a valid install order is a topological order, and Kahn's algorithm reports cycles for free."),
        fill("Complete Kahn's algorithm so it prints `[0, 1, 2, 3]`.", """
            from collections import deque
            adj, indeg = [[1, 2], [2], [3], []], [0, 1, 2, 1]
            q, order = deque([0]), []
            while q:
                u = q.popleft(); order.append(u)
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == ____:
                        q.append(v)
            print(order)
            """, ["0", "1", "-1"], 0,
             "A vertex is ready once all of its incoming edges have been removed: in-degree 0.", expect="[0, 1, 2, 3]"),
        predict("""
            from collections import deque
            n, edges = 4, [(0, 1), (1, 2), (0, 3), (3, 2)]
            adj = [[] for _ in range(n)]
            indeg = [0] * n
            for u, v in edges:
                adj[u].append(v); indeg[v] += 1
            layer = [i for i in range(n) if indeg[i] == 0]
            semesters = 0
            while layer:
                semesters += 1
                nxt = []
                for u in layer:
                    for v in adj[u]:
                        indeg[v] -= 1
                        if indeg[v] == 0:
                            nxt.append(v)
                layer = nxt
            print(semesters)
            """, ["3", "4", "2", "1"], 0,
                "Layers are {0}, {1, 3}, {2}: the longest chain has 3 courses, so 3 semesters."),
        predict("""
            int n = 4;
            vector<vector<int>> adj(n);
            vector<int> indeg(n, 0);
            vector<pair<int, int>> edges{{3, 1}, {2, 1}, {1, 0}};
            for (auto [u, v] : edges) { adj[u].push_back(v); indeg[v]++; }
            priority_queue<int, vector<int>, greater<int>> pq;
            for (int i = 0; i < n; i++) if (indeg[i] == 0) pq.push(i);
            while (!pq.empty()) {
                int u = pq.top(); pq.pop();
                cout << u << " ";
                for (int v : adj[u]) if (--indeg[v] == 0) pq.push(v);
            }
            cout << endl;
            """, ["2 3 1 0", "3 2 1 0", "0 1 2 3", "2 1 3 0"], 0,
                "A min-heap always takes the smallest ready vertex, giving the lexicographically smallest topological order.", lang="cpp"),
        predict("""
            int n = 4;
            int[][] edges = {{0, 1}, {1, 2}, {2, 0}, {3, 0}};
            List<List<Integer>> adj = new ArrayList<>();
            for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
            int[] indeg = new int[n];
            for (int[] e : edges) { adj.get(e[0]).add(e[1]); indeg[e[1]]++; }
            ArrayDeque<Integer> q = new ArrayDeque<>();
            for (int i = 0; i < n; i++) if (indeg[i] == 0) q.add(i);
            List<Integer> order = new ArrayList<>();
            while (!q.isEmpty()) {
                int u = q.poll();
                order.add(u);
                for (int v : adj.get(u)) if (--indeg[v] == 0) q.add(v);
            }
            System.out.println((order.size() == n) + " " + order);
            """, ["false [3]", "true [3, 0, 1, 2]", "false []", "false [3, 0]"], 0,
                "0 → 1 → 2 → 0 is a cycle. Removing 3 only lowers vertex 0's in-degree from 2 to 1.", lang="java"),
        review("An AI wrote this to extract letter-order edges for the alien dictionary. Which input does it get wrong?", """
            def alien_edges(words):
                edges = []
                for a, b in zip(words, words[1:]):
                    for x, y in zip(a, b):
                        if x != y:
                            edges.append((x, y))
                            break
                return edges
            """, ["['abc', 'ab']: a word before its own prefix is invalid, but it returns no edges as if fine",
                  "['ba', 'bc']: it adds the edge a → c", "['z', 'x']: it misses the edge z → x", "Nothing; cycles are the only invalid case"], 0,
             "When one word is a prefix of the other, the shorter must come first. Check `len(a) > len(b)` when no difference is found."),
        order("Put the lines in order: the longest path in a DAG whose vertices are already in topological order (prints `7`).", [
            "order, adj = [0, 1, 2, 3], {0: [(1, 3), (2, 2)], 1: [(3, 4)], 2: [(3, 1)], 3: []}",
            "best = [0] * len(order)",
            "for u in order:",
            "    for v, w in adj[u]:",
            "        best[v] = max(best[v], best[u] + w)",
            "print(max(best))",
        ], "Visit vertices in topological order so every predecessor is final, then relax each edge with max.", expect="7"),
    ],
    hook=hook(
        "Getting dressed: socks before shoes, shirt before tie, trousers before belt. Any order that respects those rules works, and at every moment you just pick something that nothing else is still waiting on.",
        "Repeatedly take what nothing is waiting for; leftovers mean a cycle.",
    ),
))

# ------------------------------------------------------------------ union-find
TOPICS.append(topic(
    "algo-graph-union-find", "Union-find (disjoint set union)", "interview", 3, 5, 22,
    covers=[
        "find with path compression",
        "union by rank or size",
        "connected components and redundant connections",
        "accounts merge style problems",
        "union-find vs BFS (what it can't do: paths, deletions, directed cycles)",
        "near-constant time per operation: O(α(n))",
    ],
    brief=md(r"""
        - **Union-find** (DSU) tracks disjoint groups. `find(x)` returns the group's representative (its root); `union(a, b)` merges two groups.
        - Store `parent[x]`; a root is its own parent. Start with every element alone.
        - **Path compression:** during `find`, point every node on the way straight at the root.
        - **Union by size (or rank):** hang the smaller tree under the larger root.
        - With both, each operation costs **O(α(n))** amortised; α (inverse Ackermann) is at most 4 for any real input.
        - **Components:** start at n and subtract 1 on every union that merges two different roots.
        - **Redundant connection:** an edge whose ends already share a root closes a cycle.
        - **Accounts merge:** union records that share an email, then group by root.
        - Pick DSU when edges are only **added** and you ask "same group?". Pick BFS for paths and distances.
        - **Trap:** writing `parent[a] = b` instead of linking the roots, `parent[find(a)] = find(b)`.
    """),
    deep=md(r"""
        ### The idea
        Each group is a tree stored in one `parent` array. Two elements are in the same group exactly when they reach the same root. Merging two groups is one pointer change: make one root the child of the other.

        ```python
        class DSU:
            def __init__(self, n):
                self.parent = list(range(n))
                self.size = [1] * n
                self.groups = n

            def find(self, x):
                root = x
                while self.parent[root] != root:
                    root = self.parent[root]
                while self.parent[x] != root:     # path compression
                    nxt = self.parent[x]
                    self.parent[x] = root
                    x = nxt
                return root

            def union(self, a, b):
                ra, rb = self.find(a), self.find(b)
                if ra == rb:
                    return False                  # already in one group
                if self.size[ra] < self.size[rb]:
                    ra, rb = rb, ra
                self.parent[rb] = ra              # smaller tree under the larger
                self.size[ra] += self.size[rb]
                self.groups -= 1
                return True
        ```

        ```cpp
        struct DSU {
            vector<int> parent, sz;
            int groups;
            DSU(int n) : parent(n), sz(n, 1), groups(n) { iota(parent.begin(), parent.end(), 0); }
            int find(int x) { return parent[x] == x ? x : parent[x] = find(parent[x]); }
            bool unite(int a, int b) {
                a = find(a); b = find(b);
                if (a == b) return false;
                if (sz[a] < sz[b]) swap(a, b);
                parent[b] = a; sz[a] += sz[b]; groups--;
                return true;
            }
        };
        ```

        ```java
        class DSU {
            int[] parent, size;
            int groups;
            DSU(int n) {
                parent = new int[n]; size = new int[n]; groups = n;
                for (int i = 0; i < n; i++) { parent[i] = i; size[i] = 1; }
            }
            int find(int x) {
                while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }  // path halving
                return x;
            }
            boolean union(int a, int b) {
                a = find(a); b = find(b);
                if (a == b) return false;
                if (size[a] < size[b]) { int t = a; a = b; b = t; }
                parent[b] = a; size[a] += size[b]; groups--;
                return true;
            }
        }
        ```

        The Java version uses **path halving** (each node jumps to its grandparent), a one-pass variant with the same bound. `C++`'s `union` is a keyword, hence `unite`.

        ### Why both tricks
        Without either, unions can build a chain and `find` becomes O(n). **Union by size** keeps every tree's height at most log₂ n, because a node's depth grows only when its tree is merged into one at least as big, which at least doubles its group. **Path compression** flattens the trees as you use them. Each alone gives O(log n) amortised; together, Tarjan proved a bound of O(α(n)) amortised per operation, where α grows so slowly that it never exceeds 4 for any input that fits in the universe. **Union by rank** stores an upper bound on height instead of size; both work, and size also answers "how big is my group?".

        ### What it solves
        - **Counting components** as edges arrive: `groups` after every union. This is how "number of islands" works when land cells are added one at a time.
        - **Redundant connection / cycle check in an undirected graph:** `union` returning False means the edge joined two vertices already connected.
        - **Kruskal's MST** (later in this stage) is sort plus DSU.
        - **Accounts merge:** a bank has customer records that share phone numbers or emails. Give each record an id, map every email to the first record that used it, and union each record with that one. Then collect emails by `find(record)`.
        - **Equations:** given `a == b` and `a != c` constraints, union all equalities first, then check that no inequality has both sides in one group.

        ### What it can't do
        | question | DSU | BFS/DFS |
        |---|---|---|
        | same group? (many queries, edges added online) | O(α(n)) each | O(V + E) each, or recompute |
        | shortest path or the path itself | no | yes |
        | delete an edge | no | rebuild |
        | cycle in a **directed** graph | no | yes (colours or Kahn) |

        Deletions can sometimes be handled **offline**: read every operation, then run time backwards so deletions become additions. For directed graphs, DSU ignores direction, so a diamond 0→1, 0→2, 1→3, 2→3 looks like a cycle.

        Use it when: edges or friendships arrive over time, you keep asking whether two things are connected, or you need to group items that share any attribute.
    """),
    interview=[
        card("Explain union-find and its time complexity.",
             "A parent array where each group is a tree and the root represents it. find walks to the root, union links two roots. With path compression and union by size or rank, each operation is O(α(n)) amortised, effectively constant.",
             twists=["What's the complexity with only path compression, or only union by size?",
                     "Why is α(n) called effectively constant?"]),
        card("Union by rank or union by size: does it matter?",
             "Either keeps trees at most log n tall, so either works. Size has the bonus of answering 'how many in my group?' directly. Rank stays an upper bound on height even after path compression changes the trees.",
             twists=["Does path compression make the stored ranks wrong? Does that break anything?"]),
        card("When do you choose union-find over BFS or DFS?",
             "When edges are only added and you answer many 'are these connected?' or 'how many groups?' queries along the way, and in Kruskal. Use BFS or DFS when you need the actual path, a distance, or direction.",
             twists=["Edges are removed over time instead. What can you do?"]),
        card("Can union-find detect a cycle in a directed graph?",
             "No. It ignores direction, so a diamond (0→1, 0→2, 1→3, 2→3) looks like a cycle although it is acyclic. Use DFS colours or Kahn's algorithm.",
             twists=["Then why does it work for undirected graphs?"], trap=True),
        card("Merge customer records that share any phone number or email.",
             "Give each record an index, map each contact detail to the first record that had it, and union every later record with that one. Then group details by find(record). About O(N α(N)) plus sorting the output.",
             twists=["How would you solve it with BFS instead, and what graph would you build?"]),
    ],
    checks=[
        predict("""
            parent = list(range(6))
            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x
            def union(a, b):
                ra, rb = find(a), find(b)
                if ra == rb:
                    return False
                parent[rb] = ra
                return True
            results = [union(0, 1), union(2, 3), union(1, 3), union(0, 2)]
            print(results, len({find(x) for x in range(6)}))
            """, ["[True, True, True, False] 3", "[True, True, True, True] 2", "[True, True, True, False] 2", "[True, True, False, False] 4"], 0,
                "After the first three unions {0,1,2,3} is one group, so union(0, 2) finds equal roots. Groups: {0-3}, {4}, {5}."),
        predict("""
            parent = list(range(4))
            def find(x):
                if parent[x] != x:
                    parent[x] = find(parent[x])
                return parent[x]
            answer = None
            for u, v in [(0, 1), (1, 2), (2, 0), (2, 3)]:
                ru, rv = find(u), find(v)
                if ru == rv:
                    answer = (u, v)
                    break
                parent[ru] = rv
            print(answer)
            """, ["(2, 0)", "(0, 1)", "(2, 3)", "None"], 0,
                "0, 1 and 2 are already joined when (2, 0) arrives: that edge closes the cycle."),
        predict("""
            parent = [0, 0, 1, 2]          # chain: 3 -> 2 -> 1 -> 0
            def find(x):
                if parent[x] != x:
                    parent[x] = find(parent[x])
                return parent[x]
            find(3)
            print(parent)
            """, ["[0, 0, 0, 0]", "[0, 0, 1, 2]", "[0, 0, 1, 0]", "[0, 1, 2, 3]"], 0,
                "Path compression points every node on the path from 3 straight at the root 0."),
        review("An AI wrote this union. What's the bug?", """
            parent = list(range(n))

            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x

            def union(a, b):
                if find(a) != find(b):
                    parent[a] = b
            """, ["Line 10: it relinks `a` itself, not a's root, which can cut a's old group apart",
                  "Line 4: the loop never ends", "Line 9: should compare a and b directly", "Nothing is wrong"], 0,
             "If a has children or a parent of its own, moving only a splits its group. Link the roots: `parent[find(a)] = find(b)`."),
        review("An AI used union-find to check whether course prerequisites (directed edges u → v) contain a cycle. What's wrong?", """
            def has_cycle(n, edges):
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        x = parent[x]
                    return x
                for u, v in edges:
                    ru, rv = find(u), find(v)
                    if ru == rv:
                        return True
                    parent[ru] = rv
                return False
            """, ["Union-find ignores direction: 0→1, 0→2, 1→3, 2→3 has no cycle but returns True",
                  "Line 10: should return False", "It misses self-loops", "Nothing is wrong"], 0,
             "Two paths to the same vertex are fine in a directed graph. Use Kahn's algorithm or DFS colours instead."),
        concept("With both path compression and union by size, what's the amortised cost per operation?",
                ["O(α(n)), effectively constant", "O(log n)", "O(1) worst case for every call", "O(n)"], 0,
                "α is the inverse Ackermann function; it stays at most 4 for any realistic n. Single calls can still be slower."),
        scenario("A social app receives friendships one at a time and must show the number of friend groups after each. What do you use?",
                 ["Union-find: count drops by 1 on each merging union", "Re-run BFS over the whole graph after each edge",
                  "Floyd-Warshall once at the start", "Topological sort"], 0,
                 "Each new edge costs nearly O(1) with DSU, against O(V + E) for a fresh BFS every time."),
        scenario("A bank has 10⁶ customer records. Two records belong to one person if they share any phone number or email. How do you group them?",
                 ["Map each phone/email to the first record that had it and union records through that map",
                  "Compare every pair of records", "Sort records by name and merge neighbours", "Hash each record's whole contact list"], 0,
                 "Sharing is transitive through chains of records; DSU joins them in near-linear time. Pairwise comparison is 10¹² checks."),
        fill("Complete union by size so it prints `[3, 1]`: sizes of the two groups, largest first.", """
            parent, size = list(range(4)), [1] * 4
            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x
            def union(a, b):
                ra, rb = find(a), find(b)
                if ra == rb: return
                if size[ra] < size[rb]: ra, rb = rb, ra
                parent[____] = ra
                size[ra] += size[rb]
            union(0, 1); union(2, 0)
            print(sorted((size[r] for r in {find(x) for x in range(4)}), reverse=True))
            """, ["rb", "ra", "b"], 0,
             "The smaller root rb is hung under the larger root ra. `ra` would make a self-loop and `b` moves a non-root.",
             expect="[3, 1]"),
        predict("""
            #include <bits/stdc++.h>
            using namespace std;
            struct DSU {
                vector<int> p, sz;
                DSU(int n) : p(n), sz(n, 1) { iota(p.begin(), p.end(), 0); }
                int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
                bool unite(int a, int b) {
                    a = find(a); b = find(b);
                    if (a == b) return false;
                    if (sz[a] < sz[b]) swap(a, b);
                    p[b] = a; sz[a] += sz[b];
                    return true;
                }
            };
            int main() {
                DSU d(5);
                d.unite(0, 1); d.unite(3, 4); d.unite(1, 4);
                cout << d.sz[d.find(3)] << " " << (d.find(2) == d.find(0)) << endl;
            }
            """, ["4 0", "2 0", "4 1", "5 1"], 0,
                "{0, 1} and {3, 4} merge through 1–4 into a group of 4; vertex 2 stays alone.", lang="cpp"),
        predict("""
            public class Main {
                static int[] parent;
                static int find(int x) {
                    while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }
                    return x;
                }
                public static void main(String[] args) {
                    int n = 6, groups = n;
                    parent = new int[n];
                    for (int i = 0; i < n; i++) parent[i] = i;
                    int[][] edges = {{0, 1}, {1, 2}, {3, 4}, {2, 0}};
                    for (int[] e : edges) {
                        int a = find(e[0]), b = find(e[1]);
                        if (a != b) { parent[a] = b; groups--; }
                    }
                    System.out.println(groups);
                }
            }
            """, ["3", "2", "4", "6"], 0,
                "Three successful unions (2, 0 is already joined): 6 − 3 = 3 groups, {0,1,2}, {3,4}, {5}.", lang="java"),
        order("Put the lines in order: an iterative find with path compression.", [
            "def find(x):",
            "    root = x",
            "    while parent[root] != root:",
            "        root = parent[root]",
            "    while parent[x] != root:",
            "        nxt = parent[x]",
            "        parent[x] = root",
            "        x = nxt",
            "    return root",
        ], "First walk up to find the root, then walk the same path again pointing each node at it. Save the next node before overwriting its parent."),
    ],
    hook=hook(
        "College clubs, each with a president. To check whether two students share a club, ask each for their president. When two clubs merge, the smaller club's president starts reporting to the bigger one's. Path compression is every member saving the top president's number directly.",
        "Same root means same group; link roots, small under big, and compress paths.",
    ),
))

# ------------------------------------------------------------------ shortest paths
TOPICS.append(topic(
    "algo-graph-shortest", "Shortest paths: Dijkstra, Bellman-Ford, Floyd-Warshall", "interview", 3, 6, 35,
    covers=[
        "Dijkstra with a heap (and skipping stale entries)",
        "why Dijkstra fails with negative edges",
        "Bellman-Ford and negative cycles",
        "0-1 BFS",
        "Floyd-Warshall for all pairs",
        "network delay and cheapest flights with k stops",
        "picking the algorithm from the weights",
    ],
    brief=md(r"""
        - **Dijkstra:** non-negative weights only. Pop the closest unfinished vertex from a min-heap, relax its edges. O((V + E) log V).
        - Skip stale heap entries: `if d > dist[u]: continue`.
        - **Negative edges break Dijkstra:** a vertex already finalised could later get cheaper.
        - **Bellman-Ford:** relax every edge V − 1 times, O(V·E). If one more pass still improves a distance, a **negative cycle** is reachable.
        - **0-1 BFS:** weights only 0 or 1: a deque, 0-edges to the front, 1-edges to the back. O(V + E).
        - **Floyd-Warshall:** all pairs in O(V³) with **k as the outer loop**: `d[i][j] = min(d[i][j], d[i][k] + d[k][j])`. Fine for V ≤ ~400.
        - **Network delay:** Dijkstra, then the largest distance (−1 if any is unreachable).
        - **Cheapest flight with ≤ k stops:** k + 1 Bellman-Ford rounds, each relaxing from a copy of the previous round.
        - **Trap:** putting k innermost in Floyd-Warshall silently gives wrong answers.
    """),
    deep=md(r"""
        ### Pick by the weights
        | edges | algorithm | time |
        |---|---|---|
        | all equal | BFS | O(V + E) |
        | 0 or 1 | 0-1 BFS | O(V + E) |
        | non-negative | Dijkstra | O((V + E) log V) |
        | any sign, DAG | relax in topological order | O(V + E) |
        | negative allowed | Bellman-Ford | O(V·E) |
        | all pairs, small V | Floyd-Warshall | O(V³) |

        ### Dijkstra
        Keep a tentative `dist`. Repeatedly take the unfinished vertex with the smallest distance; with no negative edges, nothing found later can beat it, so it is final. Relax its edges and push improved neighbours.

        ```python
        import heapq

        def dijkstra(adj, src):                 # adj[u] = [(v, w), ...], w >= 0
            dist = [float("inf")] * len(adj)
            dist[src] = 0
            pq = [(0, src)]
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]:
                    continue                    # stale: u was improved after this push
                for v, w in adj[u]:
                    if d + w < dist[v]:
                        dist[v] = d + w
                        heapq.heappush(pq, (dist[v], v))
            return dist
        ```

        ```cpp
        vector<long long> dijkstra(const vector<vector<pair<int, int>>>& adj, int src) {
            vector<long long> dist(adj.size(), LLONG_MAX);
            priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
            dist[src] = 0;
            pq.push({0, src});
            while (!pq.empty()) {
                auto [d, u] = pq.top(); pq.pop();
                if (d > dist[u]) continue;
                for (auto [v, w] : adj[u])
                    if (d + w < dist[v]) { dist[v] = d + w; pq.push({dist[v], v}); }
            }
            return dist;
        }
        ```

        ```java
        long[] dijkstra(List<List<int[]>> adj, int src) {
            long[] dist = new long[adj.size()];
            Arrays.fill(dist, Long.MAX_VALUE);
            PriorityQueue<long[]> pq = new PriorityQueue<>(Comparator.comparingLong(a -> a[0]));
            dist[src] = 0;
            pq.add(new long[]{0, src});
            while (!pq.isEmpty()) {
                long[] top = pq.poll();
                long d = top[0]; int u = (int) top[1];
                if (d > dist[u]) continue;
                for (int[] e : adj.get(u))
                    if (d + e[1] < dist[e[0]]) { dist[e[0]] = d + e[1]; pq.add(new long[]{dist[e[0]], e[0]}); }
            }
            return dist;
        }
        ```

        Python's `heapq` and Java's `PriorityQueue` have no decrease-key, so we push duplicates and skip stale ones; the heap holds at most E entries. C++'s `priority_queue` is a max-heap unless you pass `greater<>`. Use 64-bit distances in C++ and Java. To print the route, store `parent[v] = u` on each improvement. With a dense graph and no heap (scan for the minimum each time), Dijkstra is O(V²), which beats the heap when E ≈ V².

        ### Why negative edges break it
        Edges A→B 2, A→C 3, C→B −2. Dijkstra pops B at distance 2 and finalises it; later C offers 3 − 2 = 1. Adding a constant to every edge doesn't fix it: a path with more edges gets penalised more, so the best path can change. Re-processing improved vertices makes it correct again (without negative cycles), but the worst case becomes exponential.

        ### Bellman-Ford
        A shortest path without cycles has at most V − 1 edges. Relaxing every edge once extends correct prefixes by one edge, so V − 1 rounds suffice:

        ```python
        def bellman_ford(n, edges, src):
            dist = [float("inf")] * n
            dist[src] = 0
            for _ in range(n - 1):
                for u, v, w in edges:
                    if dist[u] + w < dist[v]:
                        dist[v] = dist[u] + w
            has_neg_cycle = any(dist[u] + w < dist[v] for u, v, w in edges)
            return dist, has_neg_cycle
        ```

        If a V-th round still improves something, a negative cycle is reachable from the source and "shortest" is undefined. In finance this is arbitrage detection: weight each currency exchange as −log(rate), and a negative cycle is a loop of trades that makes money.

        ### 0-1 BFS
        When weights are 0 or 1 (free transfers vs paid hops, walls you may break at cost 1), a deque replaces the heap: a 0-edge keeps the distance, so push to the front; a 1-edge goes to the back. The deque stays sorted by distance, giving O(V + E).

        ### Floyd-Warshall
        `d[i][j]` starts as the edge weight (0 on the diagonal, ∞ otherwise). After processing intermediate vertex k, `d[i][j]` is the shortest path using only vertices 0..k in between. That's why **k must be the outer loop**: `d[i][k]` and `d[k][j]` must already be final for stage k − 1. A negative `d[i][i]` at the end means a negative cycle. In C++/Java use an "infinity" like `Long.MAX_VALUE / 4` so `INF + INF` doesn't overflow.

        ### The two classics
        - **Network delay:** a signal leaves server s; how long until all servers have it? Dijkstra, then `max(dist)`, or −1 if any is ∞.
        - **Cheapest flight with at most k stops:** k stops means k + 1 flights. Run k + 1 Bellman-Ford rounds, each computing `nxt` from a **copy** of the previous `cost`; relaxing in place could chain two flights in one round and break the limit. Dijkstra on states (city, flights used) also works.

        Use it when: weights are given and you need the cheapest or fastest route. Real map apps add heuristics (A*) and precomputation on top of these same ideas.
    """),
    interview=[
        card("How does Dijkstra's algorithm work, and what's its complexity?",
             "Keep tentative distances in a min-heap; pop the closest vertex, which is final when weights are non-negative, and relax its edges. With a binary heap it's O((V + E) log V).",
             twists=["Why do we skip a popped entry when d > dist[u]?",
                     "The graph is dense, E ≈ V². Which Dijkstra implementation is faster?"]),
        card("Why does Dijkstra fail with negative edge weights?",
             "It finalises a vertex when popped, assuming no later path can be cheaper. A negative edge discovered later can make a finalised vertex cheaper, so the answer is wrong.",
             twists=["Can you fix it by adding the same constant to every edge so all are positive?"], trap=True),
        card("How does Bellman-Ford detect a negative cycle?",
             "After V − 1 rounds of relaxing every edge, all shortest paths are final if no negative cycle is reachable. If a V-th round still improves any distance, a reachable negative cycle exists.",
             twists=["How do you find every vertex whose distance is minus infinity?",
                     "How is this used to spot currency arbitrage?"]),
        card("Find the cheapest flight route with at most k stops.",
             "Run k + 1 rounds of Bellman-Ford, each relaxing from a copy of the previous round's costs, so each round adds at most one flight. O(k·E). Dijkstra over (city, flights used) states also works.",
             twists=["What breaks if you relax in place instead of from a copy?",
                     "Why doesn't plain Dijkstra on cities alone work?"], trap=True),
        card("When do you use Floyd-Warshall, and why is k the outer loop?",
             "For all-pairs shortest paths on small graphs (V up to a few hundred), O(V³). After iteration k, d[i][j] uses only intermediates 0..k, which needs d[i][k] and d[k][j] final for the earlier stage.",
             twists=["How does it reveal a negative cycle?"]),
        card("Edge weights are only 0 and 1. What's faster than Dijkstra?",
             "0-1 BFS with a deque: push to the front after a 0-edge and to the back after a 1-edge. O(V + E).",
             twists=["Weights are 0, 1 or 2. What can you do?"]),
    ],
    checks=[
        predict("""
            import heapq
            adj = {"A": [("B", 4), ("C", 1)], "B": [("D", 1)], "C": [("B", 2), ("D", 6)], "D": []}
            dist = {u: float("inf") for u in adj}
            dist["A"] = 0
            pq = [(0, "A")]
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]: continue
                for v, w in adj[u]:
                    if d + w < dist[v]:
                        dist[v] = d + w
                        heapq.heappush(pq, (dist[v], v))
            print(dist["B"], dist["D"])
            """, ["3 4", "4 5", "3 7", "4 7"], 0,
                "A→C→B costs 3, beating A→B at 4; then D is reached through B for 4."),
        predict("""
            import heapq
            adj = {"A": [("B", 2), ("C", 3)], "B": [], "C": [("B", -2)]}
            dist = {u: float("inf") for u in adj}
            dist["A"] = 0
            done, pq = set(), [(0, "A")]
            while pq:
                d, u = heapq.heappop(pq)
                if u in done: continue
                done.add(u)
                for v, w in adj[u]:
                    if v not in done and d + w < dist[v]:
                        dist[v] = d + w
                        heapq.heappush(pq, (dist[v], v))
            print(dist["B"])
            """, ["2", "1", "-2", "3"], 0,
                "B is finalised at 2 before C is popped, so the cheaper path A→C→B (cost 1) is never used. Negative edges break Dijkstra."),
        concept("After V − 1 rounds, Bellman-Ford runs one more pass over the edges and a distance still drops. What does that mean?",
                ["A negative cycle is reachable from the source, so some shortest paths are undefined",
                 "It needed more rounds; keep going until nothing changes", "An edge was listed twice",
                 "The graph is disconnected"], 0,
                "Without a reachable negative cycle every shortest path has at most V − 1 edges and is final by then. Extra rounds would never stop improving."),
        predict("""
            from collections import deque
            adj = {0: [(1, 1), (2, 0)], 1: [(3, 1)], 2: [(1, 1), (3, 1)], 3: []}
            dist = {u: float("inf") for u in adj}
            dist[0] = 0
            dq = deque([0])
            while dq:
                u = dq.popleft()
                for v, w in adj[u]:
                    if dist[u] + w < dist[v]:
                        dist[v] = dist[u] + w
                        if w == 0: dq.appendleft(v)
                        else: dq.append(v)
            print([dist[u] for u in adj])
            """, ["[0, 1, 0, 1]", "[0, 1, 0, 2]", "[0, 1, 1, 2]", "[0, 0, 0, 1]"], 0,
                "The free edge 0→2 gives 2 distance 0, so 3 costs 1 through 2. 0-1 BFS keeps the deque sorted by distance."),
        predict("""
            def cheapest(n, flights, src, dst, k):
                INF = float("inf")
                cost = [INF] * n
                cost[src] = 0
                for _ in range(k + 1):
                    nxt = cost[:]
                    for u, v, w in flights:
                        if cost[u] + w < nxt[v]:
                            nxt[v] = cost[u] + w
                    cost = nxt
                return -1 if cost[dst] == INF else cost[dst]

            flights = [(0, 1, 100), (1, 2, 100), (0, 2, 500)]
            print(cheapest(3, flights, 0, 2, 0), cheapest(3, flights, 0, 2, 1))
            """, ["500 200", "200 200", "500 500", "-1 200"], 0,
                "With 0 stops only the direct 500 flight is allowed; with 1 stop, 0→1→2 costs 200."),
        review("An AI wrote Floyd-Warshall. What's wrong?", """
            def all_pairs(d):
                n = len(d)
                for i in range(n):
                    for j in range(n):
                        for k in range(n):
                            d[i][j] = min(d[i][j], d[i][k] + d[k][j])
                return d
            """, ["k must be the outermost loop; here d[i][j] is fixed before d[i][k] and d[k][j] are final",
                  "Line 6: should be max, not min", "It should start k at 1", "Nothing is wrong"], 0,
             "With k innermost, each pair is settled in one sweep using distances that may still be too large. Put k outside."),
        review("An AI wrote 'cheapest flight with at most k stops'. Which bug can give a too-cheap answer?", """
            def cheapest(n, flights, src, dst, k):
                INF = float("inf")
                cost = [INF] * n
                cost[src] = 0
                for _ in range(k + 1):
                    for u, v, w in flights:
                        if cost[u] + w < cost[v]:
                            cost[v] = cost[u] + w
                return -1 if cost[dst] == INF else cost[dst]
            """, ["Line 7: relaxing in place can chain several flights in one round, exceeding k stops",
                  "Line 5: it should loop k times, not k + 1", "Line 3: costs should start at 0", "Nothing is wrong"], 0,
             "If flights are listed 0→1 then 1→2, one round already reaches 2 with a stop. Relax into a copy each round."),
        scenario("Delivery routes: some road segments are toll-free (cost 0) and the rest cost one toll each. With 10⁶ segments, what finds the fewest tolls fastest?",
                 ["0-1 BFS with a deque", "Floyd-Warshall", "Bellman-Ford", "Plain BFS ignoring weights"], 0,
                 "Weights of only 0 and 1 allow a deque instead of a heap: O(V + E). Plain BFS would count free segments as steps."),
        fill("Complete Floyd-Warshall so it prints `4 5` (shortest 0→2 and 2→1).", """
            INF = float("inf")
            d = [[0, 3, INF], [INF, 0, 1], [2, INF, 0]]
            n = 3
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        d[i][j] = min(d[i][j], ____)
            print(d[0][2], d[2][1])
            """, ["d[i][k] + d[k][j]", "d[i][k] + d[j][k]", "d[k][i] + d[k][j]"], 0,
             "Go from i to k, then from k to j. The edges are directed, so the order of indices matters.", expect="4 5"),
        predict("""
            int n = 4;
            vector<vector<pair<int, int>>> adj(n);
            vector<array<int, 3>> times{{0, 1, 4}, {0, 2, 1}, {2, 1, 2}, {1, 3, 1}};
            for (auto& t : times) adj[t[0]].push_back({t[1], t[2]});
            vector<long long> dist(n, LLONG_MAX);
            priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
            dist[0] = 0; pq.push({0, 0});
            while (!pq.empty()) {
                auto [d, u] = pq.top(); pq.pop();
                if (d > dist[u]) continue;
                for (auto [v, w] : adj[u]) if (d + w < dist[v]) { dist[v] = d + w; pq.push({dist[v], v}); }
            }
            cout << *max_element(dist.begin(), dist.end()) << endl;
            """, ["4", "5", "3", "8"], 0,
                "Network delay: 0→2→1 reaches server 1 at time 3 and server 3 at 4, the last to hear the signal.", lang="cpp"),
        predict("""
            long INF = Long.MAX_VALUE / 4;
            int n = 3;
            long[][] d = new long[n][n];
            for (long[] row : d) Arrays.fill(row, INF);
            for (int i = 0; i < n; i++) d[i][i] = 0;
            d[0][1] = 5; d[1][2] = 2; d[0][2] = 9; d[2][0] = 1;
            for (int k = 0; k < n; k++)
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < n; j++)
                        if (d[i][k] + d[k][j] < d[i][j]) d[i][j] = d[i][k] + d[k][j];
            System.out.println(d[0][2] + " " + d[2][1]);
            """, ["7 6", "9 6", "7 INF", "9 3"], 0,
                "0→1→2 costs 7, beating 9; 2→0→1 costs 6. INF is MAX/4 so that INF + INF can't overflow.", lang="java"),
        order("Put the Bellman-Ford lines in order so it prints `[0, 3, 1]`.", [
            "INF, n, edges = float('inf'), 3, [(0, 1, 4), (0, 2, 1), (2, 1, 2)]",
            "dist = [0, INF, INF]",
            "for _ in range(n - 1):",
            "    for u, v, w in edges:",
            "        if dist[u] + w < dist[v]:",
            "            dist[v] = dist[u] + w",
            "print(dist)",
        ], "Set up, then V − 1 rounds that relax every edge.", expect="[0, 3, 1]"),
    ],
    hook=hook(
        "Light a fuse network at one junction. Fire runs along each fuse at its own speed, and every junction catches at the earliest moment any flame arrives; once lit, it never relights. Dijkstra simulates that fire. A negative edge would be a fuse that burns backwards in time, which is why it breaks.",
        "Equal weights BFS, 0/1 deque, non-negative Dijkstra, negative Bellman-Ford, all pairs Floyd.",
    ),
))

# ------------------------------------------------------------------ minimum spanning trees
TOPICS.append(topic(
    "algo-graph-mst", "Minimum spanning trees", "interview", 2, 5, 25,
    covers=[
        "Kruskal with union-find",
        "Prim with a heap",
        "the cut property (and the cycle property)",
        "connecting cities at minimum cost",
        "MST vs shortest path tree",
        "complexity of each",
        "variants: pre-built edges, virtual nodes, maximum spanning tree",
    ],
    brief=md(r"""
        - A **minimum spanning tree** connects all V vertices of a weighted undirected graph using V − 1 edges with the smallest total weight.
        - **Kruskal:** sort edges by weight; take each edge whose ends are in different union-find sets. O(E log E).
        - **Prim:** grow one tree from any vertex, always adding the cheapest edge that leaves it (min-heap). O(E log V), or O(V²) with an array for dense graphs.
        - **Cut property:** split the vertices into two sides; the lightest edge crossing the split is in some MST. Both algorithms apply this rule repeatedly.
        - **Connecting cities:** the MST weight, or −1 if Kruskal ends with more than one component.
        - **MST is not a shortest-path tree:** it minimises total cable, not the distance from one source.
        - Negative weights are fine, and with distinct weights the MST is unique.
        - **Trap:** answering "shortest route from A to B" with an MST.
    """),
    deep=md(r"""
        ### What it is for
        You must connect villages with fibre, offices with network cable, or pumping stations with pipes, and every link has a cost. Any set of links that connects everything without a cycle is a **spanning tree** (V − 1 edges); the cheapest one is the **minimum spanning tree**. The problem is about undirected graphs; for directed graphs the analogue (minimum arborescence) needs a different algorithm.

        ### Kruskal: cheapest edges first
        Sort all edges by weight. Take each edge unless it would close a cycle, which union-find detects in near-constant time: the edge is useless when both ends already share a root.

        ```python
        def kruskal(n, edges):                  # edges: (w, u, v)
            parent = list(range(n))
            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x
            total = used = 0
            for w, u, v in sorted(edges):
                ru, rv = find(u), find(v)
                if ru != rv:
                    parent[ru] = rv
                    total += w
                    used += 1
            return total if used == n - 1 else -1   # -1: not connected
        ```

        ```cpp
        long long kruskal(int n, vector<array<int, 3>> edges) {      // {w, u, v}
            sort(edges.begin(), edges.end());
            vector<int> parent(n);
            iota(parent.begin(), parent.end(), 0);
            function<int(int)> find = [&](int x) { return parent[x] == x ? x : parent[x] = find(parent[x]); };
            long long total = 0; int used = 0;
            for (auto [w, u, v] : edges) {
                int ru = find(u), rv = find(v);
                if (ru != rv) { parent[ru] = rv; total += w; used++; }
            }
            return used == n - 1 ? total : -1;
        }
        ```

        ```java
        static long kruskal(int n, int[][] edges) {                  // {w, u, v}
            Arrays.sort(edges, Comparator.comparingInt(e -> e[0]));
            int[] parent = new int[n];
            for (int i = 0; i < n; i++) parent[i] = i;
            long total = 0; int used = 0;
            for (int[] e : edges) {
                int ru = find(parent, e[1]), rv = find(parent, e[2]);
                if (ru != rv) { parent[ru] = rv; total += e[0]; used++; }
            }
            return used == n - 1 ? total : -1;
        }
        static int find(int[] p, int x) {
            while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; }
            return x;
        }
        ```

        Sorting dominates: O(E log E), which equals O(E log V) because E ≤ V².

        ### Prim: grow one tree
        Start anywhere. Keep a min-heap of edges leaving the tree; pop the cheapest, skip it if its far end is already inside, otherwise add that vertex and push its edges.

        ```python
        import heapq
        def prim(adj):                        # adj[u] = [(w, v), ...]
            n = len(adj)
            in_tree = [False] * n
            pq, total, taken = [(0, 0)], 0, 0
            while pq:
                w, u = heapq.heappop(pq)
                if in_tree[u]:
                    continue
                in_tree[u] = True
                total += w
                taken += 1
                for wv, v in adj[u]:
                    if not in_tree[v]:
                        heapq.heappush(pq, (wv, v))   # key = edge weight, not path length
            return total if taken == n else -1
        ```

        That is O(E log V). For a dense graph given as a matrix, keep `best[v]` (the cheapest edge from the tree to v) in an array and scan for the minimum: O(V²) with no heap, which wins when E ≈ V².

        ### Why they are correct
        **Cut property:** for any split of the vertices into two groups, the lightest edge crossing it belongs to some MST (if a tree avoided it, swapping it in for the crossing edge on the tree's path would not cost more). Kruskal's chosen edge is the lightest crossing between its two components; Prim's is the lightest crossing between the tree and the rest. The **cycle property** is the mirror: the strictly heaviest edge on any cycle is in no MST. With all weights distinct, the MST is unique.

        ### MST vs shortest-path tree
        Triangle A–B 2, B–C 2, A–C 3. The MST is {AB, BC} with total 4. The shortest-path tree from A is {AB, AC}, because A→C directly (3) beats A→B→C (4). The MST minimises the *sum* of chosen edges; Dijkstra minimises each vertex's *distance from the source*. Adding 10 to every edge never changes the MST (every spanning tree has V − 1 edges) but can change shortest paths.

        ### Variants interviewers use
        - **Some links already exist:** union their ends first at cost 0, then run Kruskal on the rest.
        - **Each village may dig its own well at cost wᵢ or lay pipes:** add a virtual vertex 0 joined to village i with weight wᵢ, then find the MST.
        - **Maximum spanning tree:** sort descending. The MST path between two vertices also minimises the largest edge on the route (the bottleneck path).
        - **Clustering into k groups:** run Kruskal and stop when k components remain.

        | | Kruskal | Prim (heap) | Prim (array) |
        |---|---|---|---|
        | time | O(E log E) | O(E log V) | O(V²) |
        | best for | edge lists, sparse | adjacency lists | dense matrices |

        Use it when: the problem says "connect all ... at minimum total cost" in an undirected graph.
    """),
    interview=[
        card("How does Kruskal's algorithm work, and what's its complexity?",
             "Sort edges by weight and add each one whose endpoints are in different union-find sets, stopping at V − 1 edges. Sorting makes it O(E log E); the DSU work is nearly linear.",
             twists=["Why can't a simple visited set of vertices replace union-find here?"]),
        card("How does Prim's algorithm work, and when is it better than Kruskal?",
             "Grow one tree from any vertex, always adding the cheapest edge from the tree to a new vertex using a min-heap: O(E log V). On dense graphs given as a matrix, the array version is O(V²), which beats sorting E ≈ V² edges.",
             twists=["What goes wrong if the heap key is the distance from the start vertex instead of the edge weight?"], trap=True),
        card("State the cut property and why it matters.",
             "For any partition of the vertices, the minimum-weight edge crossing it is in some MST. Both Kruskal and Prim repeatedly pick such an edge, which proves them correct.",
             twists=["All edge weights are distinct. Is the MST unique?",
                     "Can the strictly heaviest edge of a cycle be in an MST?"]),
        card("Is the minimum spanning tree the same as the shortest-path tree from a vertex?",
             "No. The MST minimises total edge weight; the shortest-path tree minimises each vertex's distance from the source. In a triangle with sides 2, 2, 3 they differ.",
             twists=["Does the MST contain the shortest path between every pair of vertices?"], trap=True),
        card("Every edge weight goes up by 10. What happens to the MST, and to shortest paths?",
             "The MST stays the same, because every spanning tree has exactly V − 1 edges and all totals rise by the same amount. Shortest paths can change, because paths with more edges rise more.",
             twists=["Some weights are negative. Do Kruskal and Prim still work?"], trap=True),
        card("Each village can either dig a well at its own cost or be piped to a neighbour. Minimise total cost.",
             "Add a virtual vertex joined to each village with an edge equal to its well cost, then find the MST of the enlarged graph.",
             twists=["Some pipes are already laid for free. How do you include them?"]),
    ],
    checks=[
        predict("""
            def kruskal(n, edges):
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        x = parent[x]
                    return x
                total = used = 0
                for w, u, v in sorted(edges):
                    ru, rv = find(u), find(v)
                    if ru != rv:
                        parent[ru] = rv; total += w; used += 1
                return total if used == n - 1 else -1

            edges = [(1, 0, 1), (4, 0, 2), (3, 1, 2), (2, 1, 3), (5, 2, 3)]
            print(kruskal(4, edges), kruskal(5, edges))
            """, ["6 -1", "6 6", "15 -1", "7 -1"], 0,
                "Edges 1, 2 and 3 connect all four vertices for 6. With a fifth, unconnected vertex no spanning tree exists."),
        predict("""
            import heapq
            n = 5
            adj = [[] for _ in range(n)]
            for u, v, w in [(0, 1, 2), (0, 3, 6), (1, 2, 3), (1, 3, 8), (1, 4, 5), (2, 4, 7), (3, 4, 9)]:
                adj[u].append((w, v)); adj[v].append((w, u))
            in_tree, pq, total = [False] * n, [(0, 0)], 0
            while pq:
                w, u = heapq.heappop(pq)
                if in_tree[u]: continue
                in_tree[u] = True; total += w
                for wv, v in adj[u]:
                    if not in_tree[v]: heapq.heappush(pq, (wv, v))
            print(total)
            """, ["16", "18", "13", "40"], 0,
                "Prim adds 0–1 (2), 1–2 (3), 1–4 (5), 0–3 (6): total 16."),
        review("An AI wrote this 'Prim's algorithm'. What does it actually build?", """
            import heapq
            def prim(adj, n):                 # adj[u] = [(v, w), ...]
                dist = [float("inf")] * n
                dist[0], done, pq = 0, set(), [(0, 0)]
                while pq:
                    d, u = heapq.heappop(pq)
                    if u in done: continue
                    done.add(u)
                    for v, w in adj[u]:
                        if v not in done and d + w < dist[v]:
                            dist[v] = d + w
                            heapq.heappush(pq, (dist[v], v))
                return sum(dist)
            """, ["Lines 10-11 key vertices by path length d + w: that's Dijkstra's shortest-path tree, not an MST",
                  "Line 7 should allow revisiting vertices", "It's correct Prim; only the return is off by one", "Nothing is wrong"], 0,
             "Prim's key is the single edge weight w. On a triangle with sides 2, 2, 3 this code picks AB and AC instead of AB and BC."),
        review("An AI wrote Kruskal without union-find. Which input breaks it?", """
            def kruskal(n, edges):
                used, total = set(), 0
                for w, u, v in sorted(edges):
                    if u not in used or v not in used:
                        used.add(u); used.add(v)
                        total += w
                return total
            """, ["[(1, 0, 1), (2, 2, 3), (3, 1, 2)]: the edge joining {0,1} and {2,3} is skipped",
                  "[(1, 0, 1)]: a single edge", "Any graph with negative weights", "Nothing breaks it"], 0,
             "Once two separate groups each have their vertices 'used', the edge between them looks redundant. Only union-find knows they're different components."),
        concept("Which statement is the cut property?",
                ["For any split of the vertices, the lightest edge crossing it is in some MST",
                 "The heaviest edge of the graph is never in the MST", "Every MST contains the shortest path between any two vertices",
                 "The MST has exactly E − V + 1 edges"], 0,
                "It's the rule both Kruskal and Prim rely on. The heaviest edge overall may be required, for example if it's a bridge."),
        concept("Triangle A–B 2, B–C 2, A–C 3. Compare the MST and the shortest-path tree from A.",
                ["MST {AB, BC} (total 4); shortest-path tree {AB, AC}", "Both are {AB, BC}", "Both are {AB, AC}",
                 "MST {AB, AC}; shortest-path tree {AB, BC}"], 0,
                "The MST minimises total weight; the shortest-path tree uses the direct A–C edge because 3 < 2 + 2."),
        scenario("A district must connect 300 villages with fibre. 40 links already exist from an old project; the rest have quoted costs. How do you plan the cheapest network?",
                 ["Union the 40 existing links first at cost 0, then run Kruskal on the quoted links",
                  "Run Dijkstra from the district office", "Run Kruskal ignoring the existing links", "Use Floyd-Warshall and sum each row"], 0,
                 "Existing links are free edges; merging them first lets Kruskal buy only what's missing."),
        fill("Complete Kruskal so it prints `6`.", """
            parent = list(range(4))
            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x
            total = 0
            for w, u, v in sorted([(1, 0, 1), (4, 0, 2), (3, 1, 2), (2, 1, 3), (5, 2, 3)]):
                if ____:
                    parent[find(u)] = find(v)
                    total += w
            print(total)
            """, ["find(u) != find(v)", "u != v", "find(u) == find(v)"], 0,
             "Take an edge only when it joins two different components; `u != v` takes every edge and creates cycles.", expect="6"),
        predict("""
            int n = 4;
            vector<array<int, 3>> edges{{10, 0, 1}, {6, 0, 2}, {5, 0, 3}, {15, 1, 3}, {4, 2, 3}};
            sort(edges.begin(), edges.end());
            vector<int> parent(n);
            iota(parent.begin(), parent.end(), 0);
            function<int(int)> find = [&](int x) { return parent[x] == x ? x : parent[x] = find(parent[x]); };
            long long total = 0;
            for (auto [w, u, v] : edges) {
                int ru = find(u), rv = find(v);
                if (ru != rv) { parent[ru] = rv; total += w; }
            }
            cout << total << endl;
            """, ["19", "15", "21", "25"], 0,
                "Take 4 (2–3) and 5 (0–3); 6 (0–2) would close a cycle; 10 (0–1) connects vertex 1. 4 + 5 + 10 = 19.", lang="cpp"),
        predict("""
            int n = 4;
            int[][] edges = {{7, 0, 1}, {5, 1, 2}, {8, 0, 2}, {9, 1, 3}, {15, 2, 3}};
            Arrays.sort(edges, (a, b) -> b[0] - a[0]);
            int[] parent = {0, 1, 2, 3};
            long total = 0;
            for (int[] e : edges) {
                int a = e[1], b = e[2];
                while (parent[a] != a) a = parent[a];
                while (parent[b] != b) b = parent[b];
                if (a != b) { parent[a] = b; total += e[0]; }
            }
            System.out.println(total);
            """, ["32", "21", "39", "44"], 0,
                "Sorting descending builds a maximum spanning tree: 15 + 9 + 8 = 32.", lang="java"),
        order("Put the lines in order: Prim's O(V²) version on a matrix (0 means no edge). It prints `11`.", [
            "INF, g = float('inf'), [[0, 2, 0, 6], [2, 0, 3, 8], [0, 3, 0, 0], [6, 8, 0, 0]]",
            "best, used, total = [0, INF, INF, INF], [False] * 4, 0",
            "for _ in range(4):",
            "    u = min((b, i) for i, b in enumerate(best) if not used[i])[1]; used[u] = True; total += best[u]",
            "    for v in range(4):",
            "        if g[u][v] and not used[v]: best[v] = min(best[v], g[u][v])",
            "print(total)",
        ], "Pick the cheapest vertex not yet in the tree, add it, then lower best[] for its neighbours.", expect="11"),
    ],
    hook=hook(
        "A district laying electricity cables between villages doesn't care how far each village is from the power station along the cables. It cares about the total length of cable bought, with every village connected.",
        "MST minimises total weight: cheapest edges first, never close a cycle.",
    ),
))

# ------------------------------------------------------------------ advanced graph structure
TOPICS.append(topic(
    "algo-graph-advanced", "Bipartite graphs, SCCs, bridges and articulation points", "mastery", 2, 6, 35,
    covers=[
        "bipartite check by colouring (odd cycles)",
        "strongly connected components (Kosaraju, Tarjan) and the condensation DAG",
        "bridges and articulation points (low-link values)",
        "Euler paths and circuits (Hierholzer)",
        "grid graphs with states",
        "when interviews go this deep",
    ],
    brief=md(r"""
        - **Bipartite:** vertices split into two sides with every edge crossing. BFS/DFS 2-colouring; a same-colour edge means an **odd cycle**, so not bipartite. Check every component.
        - **Strongly connected component (SCC):** a largest set of vertices in a directed graph where each reaches every other. **Kosaraju:** DFS for finish order, then DFS on the reversed graph in reverse finish order. **Tarjan:** one DFS with low-links. Both O(V + E).
        - Shrinking each SCC to a point leaves a **DAG** (the condensation).
        - **Bridge:** an edge whose removal disconnects the graph; tree edge u→v with `low[v] > tin[u]`. **Articulation point:** a vertex whose removal does; `low[v] >= tin[u]`, and the DFS root only if it has two or more children.
        - **Euler path:** uses every edge once. Undirected: 0 or 2 odd-degree vertices. Built with Hierholzer in O(E).
        - Grids with extra state are covered in the next topic.
        - **Trap:** Euler (every edge) is easy; Hamiltonian (every vertex) is NP-complete.
    """),
    deep=md(r"""
        ### Bipartite graphs
        A graph is **bipartite** if its vertices can be split into two groups with every edge going between them: students and the clubs they joined, two teams of rivals, jobs and workers. A graph is bipartite exactly when it has **no odd cycle**. Colour a start vertex 0, give every neighbour the other colour, and fail if an edge joins two equal colours. Repeat from every uncoloured vertex, because each component must pass.

        ```python
        from collections import deque
        def is_bipartite(adj):
            color = [-1] * len(adj)
            for s in range(len(adj)):
                if color[s] != -1:
                    continue
                color[s] = 0
                q = deque([s])
                while q:
                    u = q.popleft()
                    for v in adj[u]:
                        if color[v] == -1:
                            color[v] = 1 - color[u]
                            q.append(v)
                        elif color[v] == color[u]:
                            return False          # odd cycle
            return True
        ```

        ```cpp
        bool isBipartite(const vector<vector<int>>& adj) {
            vector<int> color(adj.size(), -1);
            for (int s = 0; s < (int)adj.size(); s++) {
                if (color[s] != -1) continue;
                queue<int> q; color[s] = 0; q.push(s);
                while (!q.empty()) {
                    int u = q.front(); q.pop();
                    for (int v : adj[u]) {
                        if (color[v] == -1) { color[v] = color[u] ^ 1; q.push(v); }
                        else if (color[v] == color[u]) return false;
                    }
                }
            }
            return true;
        }
        ```

        ```java
        boolean isBipartite(int[][] adj) {
            int[] color = new int[adj.length];
            Arrays.fill(color, -1);
            for (int s = 0; s < adj.length; s++) {
                if (color[s] != -1) continue;
                ArrayDeque<Integer> q = new ArrayDeque<>();
                color[s] = 0; q.add(s);
                while (!q.isEmpty()) {
                    int u = q.poll();
                    for (int v : adj[u]) {
                        if (color[v] == -1) { color[v] = color[u] ^ 1; q.add(v); }
                        else if (color[v] == color[u]) return false;
                    }
                }
            }
            return true;
        }
        ```

        Trees and even cycles are bipartite; a triangle is not. Bipartite graphs are where matching problems live (the flow topic).

        ### Strongly connected components
        In a directed graph, u and v are in one SCC when each can reach the other. **Kosaraju** uses two DFS passes. Pass 1 on the graph records vertices by finish time. Pass 2 runs on the **reversed** graph, starting from the latest-finished vertex; each DFS tree it grows is one SCC. Reversal stops the second pass from leaking out of a component into components that come after it. **Tarjan** does it in one DFS: each vertex gets a discovery time `tin` and a `low` (the smallest `tin` reachable through its subtree plus one back edge to a vertex still on the stack); when `low[u] == tin[u]`, u is the root of an SCC and everything above it on the stack is popped as one component.

        Contracting every SCC gives the **condensation**, always a DAG. That turns "minimum roads to add so every city reaches every other" or "which modules are mutually dependent" into DAG questions. 2-SAT is solved with SCCs too.

        ### Bridges and articulation points
        Run DFS with `tin[u]` and `low[u]` = the smallest `tin` reachable from u's subtree using at most one non-tree edge.

        ```python
        def bridges(n, edges):
            adj = [[] for _ in range(n)]
            for i, (u, v) in enumerate(edges):
                adj[u].append((v, i)); adj[v].append((u, i))
            tin, low, out = [-1] * n, [0] * n, []
            timer = 0
            def dfs(u, parent_edge):
                nonlocal timer
                tin[u] = low[u] = timer; timer += 1
                for v, i in adj[u]:
                    if i == parent_edge:
                        continue                  # skip the edge we came in on
                    if tin[v] != -1:
                        low[u] = min(low[u], tin[v])
                    else:
                        dfs(v, i)
                        low[u] = min(low[u], low[v])
                        if low[v] > tin[u]:       # v's subtree can't climb above u
                            out.append(edges[i])
            for u in range(n):
                if tin[u] == -1:
                    dfs(u, -1)
            return out
        ```

        The edge u–v is a **bridge** when `low[v] > tin[u]`: nothing in v's subtree reaches u or above without it. Vertex u is an **articulation point** when some child has `low[v] >= tin[u]` (reaching u itself doesn't help once u is removed). The DFS root is the exception: it is an articulation point only with two or more DFS children. Skipping the parent by edge id keeps parallel edges correct. Real use: "which single cable failure splits the data centre network?" Removing each edge and re-running BFS is O(E·(V + E)); low-links are O(V + E). Use an iterative DFS in Python for large inputs.

        ### Euler paths
        An **Euler path** uses every edge exactly once; a **circuit** also ends where it started. Undirected (all edges in one component): a circuit needs every degree even, a path needs exactly 0 or 2 odd-degree vertices, starting at an odd one. Directed: a circuit needs in = out everywhere; a path needs one vertex with out = in + 1 (start) and one with in = out + 1 (end). **Hierholzer** builds it in O(E): walk unused edges until stuck, then backtrack, adding vertices to the answer as you leave them, and reverse at the end. Rebuilding a journey from a pile of used train tickets is this problem; keep each station's destinations in a min-heap for the alphabetically smallest journey.

        ### States and depth
        BFS over (cell, keys held) or (cell, walls broken) is the next topic. As for depth: bipartite checks appear at every level. Bridges ("critical connections") and Euler itineraries show up in some top product-company rounds. SCCs, articulation points and 2-SAT mostly appear in contest-style rounds, including those some quant and HFT firms run. Know the definitions and complexity for all of them; practise the code for bipartite and bridges first.

        Use it when: "split into two groups with no conflict" (bipartite), "mutually reachable" (SCC), "single point of failure" (bridges, articulation points), "use every edge once" (Euler).
    """),
    interview=[
        card("How do you check whether a graph is bipartite?",
             "BFS or DFS 2-colouring: give each uncoloured neighbour the opposite colour, and fail if an edge joins two vertices of the same colour. Run it from every uncoloured vertex. A graph is bipartite exactly when it has no odd-length cycle.",
             twists=["Is every tree bipartite? Is a graph containing a triangle?",
                     "Your check passes on a disconnected graph that does contain an odd cycle. What did you forget?"]),
        card("What are strongly connected components and how do you find them?",
             "Maximal sets of vertices in a directed graph where every vertex reaches every other. Kosaraju: DFS for finish order, then DFS on the reversed graph in decreasing finish order. Tarjan: one DFS with low-link values and a stack. Both O(V + E).",
             twists=["Why must Kosaraju's second pass use the reversed graph?",
                     "What kind of graph do you get after contracting every SCC to one vertex?"]),
        card("Find every network cable whose failure disconnects some servers.",
             "Those are bridges. One DFS computing tin and low: tree edge u→v is a bridge when low[v] > tin[u]. O(V + E), instead of removing each edge and re-running BFS.",
             twists=["Why is the bridge test low[v] > tin[u] but the articulation-point test low[v] >= tin[u]?",
                     "Why is the DFS root treated specially for articulation points?"], trap=True),
        card("When does a graph have an Euler path, and how do you build one?",
             "Undirected and connected (ignoring isolated vertices): 0 odd-degree vertices for a circuit, exactly 2 for a path. Directed: in = out everywhere, or one start with out = in + 1 and one end with in = out + 1. Hierholzer's algorithm builds it in O(E).",
             twists=["Rebuild a journey from a pile of used tickets, alphabetically smallest when there's a choice. How?"]),
        card("Euler path vs Hamiltonian path: which is hard?",
             "Euler (every edge once) is solved in linear time. Hamiltonian (every vertex once) is NP-complete; for small n it's solved with bitmask DP in O(2ⁿ·n²).",
             twists=["An interviewer asks for a route visiting all 15 delivery points once. Which one is it?"], trap=True),
    ],
    checks=[
        predict("""
            from collections import deque
            def is_bipartite(adj):
                color = [-1] * len(adj)
                for s in range(len(adj)):
                    if color[s] != -1: continue
                    color[s] = 0
                    q = deque([s])
                    while q:
                        u = q.popleft()
                        for v in adj[u]:
                            if color[v] == -1:
                                color[v] = 1 - color[u]; q.append(v)
                            elif color[v] == color[u]:
                                return False
                return True

            square = [[1, 3], [0, 2], [1, 3], [0, 2]]
            triangle = [[1, 2], [0, 2], [0, 1]]
            print(is_bipartite(square), is_bipartite(triangle))
            """, ["True False", "True True", "False False", "False True"], 0,
                "A 4-cycle is even and 2-colourable; a triangle is an odd cycle."),
        predict("""
            def bridges(n, edges):
                adj = [[] for _ in range(n)]
                for i, (u, v) in enumerate(edges):
                    adj[u].append((v, i)); adj[v].append((u, i))
                tin, low, out = [-1] * n, [0] * n, []
                timer = 0
                def dfs(u, pe):
                    nonlocal timer
                    tin[u] = low[u] = timer; timer += 1
                    for v, i in adj[u]:
                        if i == pe: continue
                        if tin[v] != -1:
                            low[u] = min(low[u], tin[v])
                        else:
                            dfs(v, i)
                            low[u] = min(low[u], low[v])
                            if low[v] > tin[u]:
                                out.append(edges[i])
                dfs(0, -1)
                return sorted(out)

            print(bridges(5, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4)]))
            """, ["[(2, 3), (3, 4)]", "[(3, 4)]", "[(0, 1), (1, 2), (2, 0)]", "[]"], 0,
                "Triangle edges lie on a cycle, so none is a bridge. The tail 2–3–4 hangs by single edges."),
        predict("""
            adj = [[1], [2], [0, 3], [4], [3], []]
            n = len(adj)
            order, seen = [], [False] * n
            def dfs1(u):
                seen[u] = True
                for v in adj[u]:
                    if not seen[v]: dfs1(v)
                order.append(u)
            for u in range(n):
                if not seen[u]: dfs1(u)
            radj = [[] for _ in range(n)]
            for u in range(n):
                for v in adj[u]: radj[v].append(u)
            comp = [-1] * n
            def dfs2(u, c):
                comp[u] = c
                for v in radj[u]:
                    if comp[v] == -1: dfs2(v, c)
            c = 0
            for u in reversed(order):
                if comp[u] == -1:
                    dfs2(u, c); c += 1
            print(c)
            """, ["3", "6", "2", "4"], 0,
                "Kosaraju finds {0, 1, 2}, {3, 4} and {5}: three strongly connected components."),
        review("An AI wrote this bipartite check. Which input does it get wrong?", """
            from collections import deque
            def is_bipartite(adj):            # adj: list of neighbour lists
                color = {0: 0}
                q = deque([0])
                while q:
                    u = q.popleft()
                    for v in adj[u]:
                        if v not in color:
                            color[v] = 1 - color[u]
                            q.append(v)
                        elif color[v] == color[u]:
                            return False
                return True
            """, ["A graph where vertex 0 is isolated and vertices 1, 2, 3 form a triangle",
                  "A single edge 0–1", "A 4-cycle", "Nothing; BFS colouring is always right"], 0,
             "It only colours vertex 0's component. Loop over every uncoloured vertex as a new start."),
        review("An AI wrote the bridge test inside a low-link DFS. What's wrong?", """
            for v, i in adj[u]:
                if i == parent_edge:
                    continue
                if tin[v] != -1:
                    low[u] = min(low[u], tin[v])
                else:
                    dfs(v, i)
                    low[u] = min(low[u], low[v])
                    if low[v] >= tin[u]:
                        out.append(edges[i])
            """, ["Line 9: `>=` is the articulation-point test; a triangle's edges get reported as bridges",
                  "Line 5: back edges should use low[v]", "Line 2: skipping the parent edge is wrong", "Nothing is wrong"], 0,
             "If v's subtree can climb back exactly to u, the edge u–v is on a cycle. Bridges need low[v] > tin[u]."),
        concept("A directed graph: when does it have an Euler circuit (assuming all edges are in one strongly connected piece)?",
                ["Every vertex has in-degree equal to out-degree", "Every vertex has even total degree",
                 "Exactly two vertices have odd degree", "It is a DAG"], 0,
                "Each time the circuit enters a vertex it must leave it, so in = out everywhere. A DAG can't have any circuit."),
        scenario("Ops asks which single cable failures would cut off part of a 10⁵-server network with 2·10⁵ cables. What do you run?",
                 ["One DFS computing low-links to list the bridges, O(V + E)", "Remove each cable and re-run BFS",
                  "Kosaraju's SCC algorithm", "Kruskal's MST"], 0,
                 "Removing each edge and searching is 2·10⁵ BFS runs. Bridges come out of one DFS."),
        scenario("A teacher must split 40 students into two teams so that no pair of listed rivals is on the same team. How do you decide if it's possible?",
                 ["Treat rivalries as edges and check whether the graph is bipartite", "Topological sort",
                  "Find the minimum spanning tree", "Count the rivalries; even means yes"], 0,
                 "Two teams with every rivalry crossing is exactly a 2-colouring. An odd cycle of rivals makes it impossible."),
        fill("Complete the bridge test so it prints `[(1, 2)]` for two triangles joined by the edge 1–2.", """
            edges = [(0, 1), (1, 3), (3, 0), (1, 2), (2, 4), (4, 5), (5, 2)]
            n = 6
            adj = [[] for _ in range(n)]
            for i, (u, v) in enumerate(edges):
                adj[u].append((v, i)); adj[v].append((u, i))
            tin, low, out, timer = [-1] * n, [0] * n, [], [0]
            def dfs(u, pe):
                tin[u] = low[u] = timer[0]; timer[0] += 1
                for v, i in adj[u]:
                    if i == pe: continue
                    if tin[v] != -1:
                        low[u] = min(low[u], tin[v])
                    else:
                        dfs(v, i)
                        low[u] = min(low[u], low[v])
                        if low[v] ____ tin[u]:
                            out.append(edges[i])
            dfs(0, -1)
            print(out)
            """, [">", ">=", "<"], 0,
             "Only an edge whose lower side can't climb back to u or above is a bridge.", expect="[(1, 2)]"),
        predict("""
            int n = 5;
            vector<vector<int>> adj(n);
            for (int i = 0; i < n; i++) { adj[i].push_back((i + 1) % n); adj[(i + 1) % n].push_back(i); }
            vector<int> color(n, -1);
            bool ok = true;
            queue<int> q; color[0] = 0; q.push(0);
            while (!q.empty() && ok) {
                int u = q.front(); q.pop();
                for (int v : adj[u]) {
                    if (color[v] == -1) { color[v] = color[u] ^ 1; q.push(v); }
                    else if (color[v] == color[u]) ok = false;
                }
            }
            cout << (ok ? "bipartite" : "odd cycle") << endl;
            """, ["odd cycle", "bipartite"], 0,
                "A 5-cycle has odd length, so two neighbours eventually receive the same colour.", lang="cpp"),
        predict("""
            int n = 4;
            int[][] edges = {{0, 1}, {1, 2}, {2, 3}, {3, 0}, {0, 2}};
            int[] deg = new int[n];
            for (int[] e : edges) { deg[e[0]]++; deg[e[1]]++; }
            int odd = 0;
            for (int d : deg) if (d % 2 == 1) odd++;
            System.out.println(odd == 0 ? "circuit" : odd == 2 ? "path" : "none");
            """, ["path", "circuit", "none"], 0,
                "The diagonal 0–2 makes vertices 0 and 2 odd (degree 3). Two odd vertices: an Euler path from 0 to 2, but no circuit.", lang="java"),
        order("Put the 2-colouring lines in order so it prints `True [0, 1, 0, 1]`.", [
            "from collections import deque",
            "adj, color, q, ok = [[1, 3], [0, 2], [1, 3], [0, 2]], [0, -1, -1, -1], deque([0]), True",
            "while q:",
            "    u = q.popleft()",
            "    for v in adj[u]:",
            "        if color[v] == -1: color[v] = 1 - color[u]; q.append(v)",
            "        elif color[v] == color[u]: ok = False",
            "print(ok, color)",
        ], "Colour each new neighbour opposite to u; a neighbour already sharing u's colour means an odd cycle.",
            expect="True [0, 1, 0, 1]"),
    ],
    hook=hook(
        "A hill town reached by one road: if a landslide takes that road, the town is cut off. That road is a bridge, and the junction it hangs from is an articulation point. Bipartite is a wedding planner seating guests at two tables so no two people who quarrel share one.",
        "Odd cycle: not bipartite. low[v] > tin[u]: bridge. Every edge once is Euler, every vertex once is hard.",
    ),
))

# ------------------------------------------------------------------ grids with state
TOPICS.append(topic(
    "algo-graph-grids", "Grid graphs with state: obstacles, keys and multi-step BFS", "interview", 3, 6, 30,
    covers=[
        "BFS over (row, col, state)",
        "shortest path with obstacle elimination",
        "keys and locks with bitmask states",
        "bidirectional BFS",
        "word ladder",
        "cloning a graph",
        "counting states before you code",
    ],
    brief=md(r"""
        - If how you arrive at a cell matters later, the vertex is **(r, c, state)**, and `visited` must include the state.
        - **Obstacle elimination:** state = breaks left. O(R·C·(k + 1)). If k ≥ R + C − 2, the answer is just R + C − 2.
        - **Keys and locks:** state = bitmask of keys held; a lock needs its bit set. O(R·C·2ᴷ).
        - Count states first: 30×30 cells × 2⁶ masks ≈ 58,000 is fine.
        - **Bidirectional BFS:** search from both ends, expand the smaller frontier, stop when they touch: about 2·b^(d/2) work, not b^d.
        - **Word ladder:** words are vertices; neighbours differ in one letter (try 26 letters per position).
        - **Clone a graph:** BFS/DFS with an old → new map.
        - **Trap:** visited keyed by (r, c) only: a cell first reached without the key blocks the later visit with it.
    """),
    deep=md(r"""
        ### The vertex is the whole situation
        Plain BFS on a grid assumes that standing on a cell is all that matters. Add a rule like "you may smash up to k walls" or "doors open only if you hold the matching key" and that breaks: arriving with 2 smashes left is better than arriving with 0. So the vertex becomes (r, c, state), every state is visited separately, and BFS still finds the fewest steps because each move costs 1. The cost is the number of states: R·C·(number of possible states).

        ### Obstacle elimination
        ```python
        from collections import deque

        def shortest_with_breaks(grid, k):        # 0 free, 1 wall
            R, C = len(grid), len(grid[0])
            if k >= R + C - 2:
                return R + C - 2                   # walk straight through anything
            seen = {(0, 0, k)}
            q = deque([(0, 0, k, 0)])              # row, col, breaks left, steps
            while q:
                r, c, left, steps = q.popleft()
                if (r, c) == (R - 1, C - 1):
                    return steps
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < R and 0 <= nc < C:
                        nl = left - grid[nr][nc]
                        if nl >= 0 and (nr, nc, nl) not in seen:
                            seen.add((nr, nc, nl))
                            q.append((nr, nc, nl, steps + 1))
            return -1
        ```

        ```cpp
        int shortestWithBreaks(const vector<vector<int>>& g, int k) {
            int R = g.size(), C = g[0].size();
            vector seen(R, vector(C, vector<char>(k + 1, 0)));
            queue<array<int, 4>> q;                    // r, c, left, steps
            q.push({0, 0, k, 0}); seen[0][0][k] = 1;
            int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
            while (!q.empty()) {
                auto [r, c, left, steps] = q.front(); q.pop();
                if (r == R - 1 && c == C - 1) return steps;
                for (int d = 0; d < 4; d++) {
                    int nr = r + dr[d], nc = c + dc[d];
                    if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
                    int nl = left - g[nr][nc];
                    if (nl >= 0 && !seen[nr][nc][nl]) { seen[nr][nc][nl] = 1; q.push({nr, nc, nl, steps + 1}); }
                }
            }
            return -1;
        }
        ```

        ```java
        static int shortestWithBreaks(int[][] g, int k) {
            int R = g.length, C = g[0].length;
            boolean[][][] seen = new boolean[R][C][k + 1];
            ArrayDeque<int[]> q = new ArrayDeque<>();
            q.add(new int[]{0, 0, k, 0}); seen[0][0][k] = true;
            int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
            while (!q.isEmpty()) {
                int[] s = q.poll();
                if (s[0] == R - 1 && s[1] == C - 1) return s[3];
                for (int d = 0; d < 4; d++) {
                    int nr = s[0] + dr[d], nc = s[1] + dc[d];
                    if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
                    int nl = s[2] - g[nr][nc];
                    if (nl >= 0 && !seen[nr][nc][nl]) { seen[nr][nc][nl] = true; q.add(new int[]{nr, nc, nl, s[3] + 1}); }
                }
            }
            return -1;
        }
        ```

        A cheaper alternative stores only `best[r][c]` = most breaks left on arrival and skips any visit that doesn't beat it, since more breaks left is never worse at the same step count.

        ### Keys and locks: a bitmask state
        With up to 6 keys `a`-`f` and matching locks `A`-`F`, the keys held fit in 6 bits. Picking up key `ch` does `mask |= 1 << (ord(ch) - ord('a'))`; a lock `ch` is passable when `mask >> (ord(ch) - ord('A')) & 1` is 1. The goal is `mask == (1 << K) - 1`. States: R·C·2ᴷ. On the row `b.A@a` the answer needs you to walk right for key `a`, then back past the start and through lock `A` to `b`; a visited set on cells alone would refuse to revisit the start.

        The same shape solves "shortest walk visiting every node" for n ≤ 12: BFS over (node, visited mask), starting from every node at once.

        ### Bidirectional BFS
        If each vertex has about b neighbours and the answer is d steps away, BFS explores about b^d vertices. Searching from both ends and meeting in the middle explores about 2·b^(d/2). Keep two frontier sets, always expand the smaller, and stop as soon as a generated vertex is in the other frontier. It needs a known target and edges you can walk backwards.

        ### Word ladder
        Turn one word into another by changing a letter at a time, every step a real word. Words are vertices; two words are adjacent if they differ in one position. Comparing all pairs is O(N²·L). Instead, try 26 letters in each of the L positions and check a set, or bucket words by wildcard patterns (`l*ad`, `le*d`, ...).

        ```python
        def ladder_length(begin, end, words):
            words = set(words)
            if end not in words:
                return 0
            words -= {begin, end}
            front, back, steps = {begin}, {end}, 1
            while front and back:
                if len(front) > len(back):
                    front, back = back, front          # expand the smaller side
                nxt = set()
                for w in front:
                    for i in range(len(w)):
                        for ch in "abcdefghijklmnopqrstuvwxyz":
                            cand = w[:i] + ch + w[i + 1:]
                            if cand in back:
                                return steps + 1
                            if cand in words:
                                words.remove(cand)
                                nxt.add(cand)
                front, steps = nxt, steps + 1
            return 0
        ```

        Word ladders go back to Lewis Carroll's "Doublets" puzzles of 1879. `lead → load → goad → gold` is a ladder of length 4: the length counts words, not changes.

        ### Cloning a graph
        Deep-copying a graph with cycles needs a map from each original node to its copy. Create the copy the first time a node is seen and queue it; when processing a node, append the copies of its neighbours. Without the map, a cycle (even one undirected edge, stored both ways) recurses forever. The same idea deep-copies a linked list with random pointers.

        Use it when: a grid or graph problem adds a limited resource, an inventory, a direction, or "visit all", or the graph's vertices are strings or objects rather than numbers.
    """),
    interview=[
        card("Shortest path in a grid where you may break through up to k walls.",
             "BFS where the state is (row, col, breaks left); moving into a wall uses one break. Each state is visited once: O(R·C·k). If k ≥ R + C − 2, return R + C − 2 straight away.",
             twists=["Why can't the visited set be just (row, col)?",
                     "How does keeping the best breaks-left per cell prune states?"], trap=True),
        card("Collect every key in a grid where locks need the matching key. How do you model it?",
             "BFS over (row, col, mask of keys held). Picking up a key sets a bit; a lock is passable only if its bit is set; finish when the mask has all bits. O(R·C·2ᴷ).",
             twists=["How many states are there for 6 keys on a 30×30 grid, and is that fast enough?"]),
        card("What is bidirectional BFS and when does it help?",
             "Run BFS from the start and the target at the same time, expanding the smaller frontier, and stop when they meet. With branching factor b and distance d it explores about 2·b^(d/2) vertices instead of b^d.",
             twists=["When can't you use it?", "Why expand the smaller frontier rather than alternating?"]),
        card("Word ladder: fewest one-letter changes from one word to another using a dictionary.",
             "BFS where words are vertices; generate neighbours by trying 26 letters in each position and checking a set (or wildcard buckets). Remove words when visited. Bidirectional BFS speeds it up.",
             twists=["Now return every shortest ladder, not just the length. What changes?"]),
        card("How do you deep-copy (clone) a graph?",
             "BFS or DFS with a map from original node to copy. Create a node's copy the first time it's seen, and wire each copy's neighbours to the neighbours' copies. O(V + E).",
             twists=["What happens without the map on a graph with a cycle?"]),
        card("Find the shortest walk that visits every node of a small graph (n ≤ 12). Nodes may be revisited.",
             "Multi-source BFS over (node, visited mask), starting from every node with only its own bit set; the first state with all bits set gives the answer. O(2ⁿ·(n + E))-ish states and transitions.",
             twists=["Why does revisiting nodes rule out a plain Hamiltonian-path approach?"]),
    ],
    checks=[
        predict("""
            from collections import deque
            def shortest_with_breaks(grid, k):
                R, C = len(grid), len(grid[0])
                if k >= R + C - 2:
                    return R + C - 2
                seen = {(0, 0, k)}
                q = deque([(0, 0, k, 0)])
                while q:
                    r, c, left, steps = q.popleft()
                    if (r, c) == (R - 1, C - 1):
                        return steps
                    for nr, nc in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                        if 0 <= nr < R and 0 <= nc < C:
                            nl = left - grid[nr][nc]
                            if nl >= 0 and (nr, nc, nl) not in seen:
                                seen.add((nr, nc, nl)); q.append((nr, nc, nl, steps + 1))
                return -1

            grid = [[0, 0, 0],
                    [1, 1, 0],
                    [0, 0, 0],
                    [0, 1, 1],
                    [0, 0, 0]]
            print(shortest_with_breaks(grid, 0), shortest_with_breaks(grid, 1))
            """, ["10 6", "6 6", "10 8", "-1 6"], 0,
                "With no breaks the path snakes through the gaps (10 steps). One break opens a straight 6-step route."),
        predict("""
            from collections import deque
            grid = ["b.A@a"]
            R, C = 1, 5
            start = (0, 3)
            full = 0b11
            q = deque([(0, 3, 0, 0)])
            seen = {(0, 3, 0)}
            ans = -1
            while q:
                r, c, mask, steps = q.popleft()
                if mask == full:
                    ans = steps; break
                for nr, nc in ((r, c - 1), (r, c + 1)):
                    if not (0 <= nc < C): continue
                    ch, nmask = grid[nr][nc], mask
                    if ch.isupper() and not (mask >> (ord(ch) - 65) & 1): continue
                    if ch.islower(): nmask |= 1 << (ord(ch) - 97)
                    if (nr, nc, nmask) not in seen:
                        seen.add((nr, nc, nmask)); q.append((nr, nc, nmask, steps + 1))
            print(ans)
            """, ["5", "3", "-1", "4"], 0,
                "Right for key a (1 step), then 4 steps left through lock A to key b. The start cell is revisited with a different mask."),
        review("An AI wrote this keys-and-locks BFS. On the row `b.A@a` it returns -1. Why?", """
            from collections import deque
            def collect(grid, start, full):
                q = deque([(start, 0, 0)])
                seen = {start}
                while q:
                    (r, c), mask, steps = q.popleft()
                    if mask == full:
                        return steps
                    for nr, nc in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                        if not (0 <= nr < len(grid) and 0 <= nc < len(grid[0])): continue
                        ch, nmask = grid[nr][nc], mask
                        if ch.isupper() and not (mask >> (ord(ch) - 65) & 1): continue
                        if ch.islower(): nmask |= 1 << (ord(ch) - 97)
                        if (nr, nc) not in seen:
                            seen.add((nr, nc)); q.append(((nr, nc), nmask, steps + 1))
                return -1
            """, ["Lines 4 and 14: visited ignores the mask, so the start can't be revisited after picking up key a",
                  "Line 11: the lock test should use 97", "Line 7: it should check the goal after expanding", "Nothing; the grid has no answer"], 0,
             "Standing on a cell with key a is a different state from standing there without it. Store (r, c, mask) in seen."),
        predict("""
            def ladder_length(begin, end, words):
                words = set(words)
                if end not in words:
                    return 0
                words -= {begin, end}
                front, back, steps = {begin}, {end}, 1
                while front and back:
                    if len(front) > len(back):
                        front, back = back, front
                    nxt = set()
                    for w in front:
                        for i in range(len(w)):
                            for ch in "abcdefghijklmnopqrstuvwxyz":
                                cand = w[:i] + ch + w[i + 1:]
                                if cand in back:
                                    return steps + 1
                                if cand in words:
                                    words.remove(cand); nxt.add(cand)
                    front, steps = nxt, steps + 1
                return 0

            words = ["load", "goad", "gold", "lord", "word", "cold"]
            print(ladder_length("lead", "gold", words), ladder_length("lead", "cold", words))
            """, ["4 5", "3 4", "4 4", "5 6"], 0,
                "lead → load → goad → gold has 4 words; cold is one more change after gold. The length counts words, not changes."),
        predict("""
            from collections import deque
            class Node:
                def __init__(self, val):
                    self.val, self.neighbors = val, []
            a, b, c = Node(1), Node(2), Node(3)
            a.neighbors, b.neighbors, c.neighbors = [b, c], [a, c], [a, b]
            def clone(node):
                copies = {node: Node(node.val)}
                q = deque([node])
                while q:
                    u = q.popleft()
                    for v in u.neighbors:
                        if v not in copies:
                            copies[v] = Node(v.val); q.append(v)
                        copies[u].neighbors.append(copies[v])
                return copies[node]
            x = clone(a)
            print(x is not a, [n.val for n in x.neighbors], x.neighbors[0].neighbors[0] is x)
            """, ["True [2, 3] True", "True [2, 3] False", "False [2, 3] True", "True [1, 2, 3] True"], 0,
                "The copy is a new object, its neighbours are copies, and the copy of 2 points back to the copy of 1, not the original."),
        review("An AI wrote this graph clone. What happens on an undirected graph with edge 1–2?", """
            def clone(node):
                copy = Node(node.val)
                for nb in node.neighbors:
                    copy.neighbors.append(clone(nb))
                return copy
            """, ["It recurses forever: 1 clones 2, which clones 1 again; it needs an old → new map",
                  "It works but makes a shallow copy", "It returns None for leaf nodes", "Nothing is wrong"], 0,
             "An undirected edge is stored in both lists, which is a cycle. Memoise copies in a dictionary keyed by original node."),
        concept("A 30×30 grid has 6 keys. How many (cell, keys held) states can BFS visit at most?",
                ["57,600", "900", "5,400", "About 10⁹"], 0,
                "900 cells × 2⁶ = 64 key sets = 57,600: small enough for BFS to be instant."),
        scenario("A warehouse robot may push through at most 3 shelf stacks on its way to a dock. The floor is 500×500. What's your plan?",
                 ["BFS over (row, col, pushes left): about 10⁶ states", "Dijkstra on (row, col) with shelves costing 3",
                  "DFS trying every path", "BFS on (row, col) ignoring shelves, then subtract"], 0,
                 "The limit is a resource, so it goes in the state: 250,000 cells × 4 values of pushes left."),
        fill("Complete the key pickup so the BFS prints `5` on the row `b.A@a`.", """
            from collections import deque
            grid, C = "b.A@a", 5
            q, seen, ans = deque([(3, 0, 0)]), {(3, 0)}, -1
            while q:
                c, mask, steps = q.popleft()
                if mask == 0b11:
                    ans = steps; break
                for nc in (c - 1, c + 1):
                    if not (0 <= nc < C): continue
                    ch, nmask = grid[nc], mask
                    if ch.isupper() and not (mask >> (ord(ch) - 65) & 1): continue
                    if ch.islower(): nmask |= 1 << ____
                    if (nc, nmask) not in seen:
                        seen.add((nc, nmask)); q.append((nc, nmask, steps + 1))
            print(ans)
            """, ["(ord(ch) - 97)", "ord(ch)", "(ord(ch) - 65)"], 0,
             "Key 'a' must set bit 0 and 'b' bit 1, matching locks 'A' and 'B' at ord(ch) − 65.", expect="5"),
        predict("""
            #include <bits/stdc++.h>
            using namespace std;
            int solve(const vector<vector<int>>& g, int k) {
                int R = g.size(), C = g[0].size();
                vector seen(R, vector(C, vector<char>(k + 1, 0)));
                queue<array<int, 4>> q;
                q.push({0, 0, k, 0}); seen[0][0][k] = 1;
                int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
                while (!q.empty()) {
                    auto [r, c, left, steps] = q.front(); q.pop();
                    if (r == R - 1 && c == C - 1) return steps;
                    for (int d = 0; d < 4; d++) {
                        int nr = r + dr[d], nc = c + dc[d];
                        if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
                        int nl = left - g[nr][nc];
                        if (nl >= 0 && !seen[nr][nc][nl]) { seen[nr][nc][nl] = 1; q.push({nr, nc, nl, steps + 1}); }
                    }
                }
                return -1;
            }
            int main() {
                vector<vector<int>> g{{0, 1, 0}, {0, 1, 0}, {0, 1, 0}};
                cout << solve(g, 0) << " " << solve(g, 1) << endl;
            }
            """, ["-1 4", "4 4", "-1 6", "6 4"], 0,
                "A full wall column blocks every route without a break; with one break the path is the Manhattan distance, 4.", lang="cpp"),
        predict("""
            int n = 4;
            int[][] adj = {{1, 2, 3}, {0}, {0}, {0}};
            int full = (1 << n) - 1;
            boolean[][] seen = new boolean[n][1 << n];
            ArrayDeque<int[]> q = new ArrayDeque<>();
            for (int i = 0; i < n; i++) { q.add(new int[]{i, 1 << i, 0}); seen[i][1 << i] = true; }
            int ans = -1;
            while (!q.isEmpty()) {
                int[] s = q.poll();
                if (s[1] == full) { ans = s[2]; break; }
                for (int v : adj[s[0]]) {
                    int m = s[1] | (1 << v);
                    if (!seen[v][m]) { seen[v][m] = true; q.add(new int[]{v, m, s[2] + 1}); }
                }
            }
            System.out.println(ans);
            """, ["4", "3", "6", "5"], 0,
                "On a star you must return to the centre between leaves: leaf, centre, leaf, centre, leaf is 4 moves.", lang="java"),
        order("Put the lines in order: generate a word's one-letter neighbours that are in the dictionary.", [
            "words, w, out = {'cat', 'cot', 'cut', 'dog'}, 'cat', []",
            "for i in range(len(w)):",
            "    for ch in 'abcdefghijklmnopqrstuvwxyz':",
            "        cand = w[:i] + ch + w[i + 1:]",
            "        if cand != w and cand in words:",
            "            out.append(cand)",
            "print(out)",
        ], "For each position try every letter, skip the word itself, and keep real words.", expect="['cot', 'cut']"),
    ],
    hook=hook(
        "In an adventure game the same corridor means different things depending on what's in your bag: with the key the door ahead opens, without it you're stuck. Where you are is the map square plus your inventory.",
        "Put everything that changes future moves into the state, and into visited.",
    ),
))

# ------------------------------------------------------------------ max flow and matching
TOPICS.append(topic(
    "algo-graph-flow", "Max flow and bipartite matching at a glance", "mastery", 1, 5, 30,
    covers=[
        "what a flow network is (capacities, conservation, source and sink)",
        "Ford-Fulkerson and Edmonds-Karp ideas (residual graph, augmenting paths)",
        "bipartite matching with augmenting paths (Kuhn's algorithm)",
        "min-cut = max-flow",
        "where it appears in interviews (rarely, top firms)",
        "recognising matching problems",
    ],
    brief=md(r"""
        - A **flow network** is a directed graph with a **source** s, a **sink** t and a **capacity** on every edge. Flow never exceeds capacity, and every other vertex passes on what it receives.
        - **Ford-Fulkerson:** while the **residual graph** has an s → t path with spare capacity (an **augmenting path**), push its bottleneck amount. Each push adds reverse capacity so later paths can undo it.
        - **Edmonds-Karp:** find augmenting paths with BFS: O(V·E²), whatever the capacities.
        - **Max-flow = min-cut:** the most you can send equals the smallest total capacity of edges whose removal separates s from t.
        - **Bipartite matching:** s → left (cap 1) → right (cap 1) → t, or **Kuhn's** augmenting-path DFS in O(V·E).
        - Spot it: "each X gets at most one compatible Y", "fewest edges to cut".
        - Interviews: rare, mostly top firms; recognise it and state the complexity.
        - **Trap:** greedy path-pushing without reverse edges gets stuck below the maximum.
    """),
    deep=md(r"""
        ### The model
        Picture a water network from a reservoir (s) to a city (t), each pipe with a maximum rate. A **flow** assigns an amount to every edge with two rules: never above capacity, and **conservation** (what enters a junction leaves it). The **max flow** is the largest total that can leave s. The same model covers seats on connecting trains, bandwidth between data centres, and assignment problems in disguise.

        ### Residual graphs and augmenting paths
        Pushing flow greedily along any path can paint you into a corner. Number the vertices s = 0, a = 1, d = 2, b = 3, c = 4, t = 5 with unit edges s→a, s→c, a→b, b→t, c→d, d→t and a shortcut a→d. If the first path taken is s→a→d→t, no second path exists in the remaining edges, so greedy stops at 1. The fix is the **residual graph**: when you push x units along u→v, the spare capacity of u→v drops by x and a **reverse edge** v→u gains x. Now s→c→d→a→b→t is possible: travelling d→a cancels the earlier a→d, and the flow becomes 2.

        **Ford-Fulkerson** repeats "find any s → t path with spare residual capacity, push its bottleneck" until none is left. With integer capacities it terminates in at most F augmentations (F = the max flow), so O(E·F), which is slow when capacities are huge. **Edmonds-Karp** always takes the shortest augmenting path (BFS), which bounds the work at O(V·E²) independent of capacities.

        ```python
        from collections import deque

        def max_flow(cap, s, t):                  # cap: V×V matrix, modified in place
            n, flow = len(cap), 0
            while True:
                parent = [-1] * n
                parent[s] = s
                q = deque([s])
                while q and parent[t] == -1:      # BFS: shortest augmenting path
                    u = q.popleft()
                    for v in range(n):
                        if parent[v] == -1 and cap[u][v] > 0:
                            parent[v] = u
                            q.append(v)
                if parent[t] == -1:
                    return flow
                push, v = float("inf"), t
                while v != s:                     # bottleneck capacity on the path
                    push = min(push, cap[parent[v]][v])
                    v = parent[v]
                v = t
                while v != s:
                    cap[parent[v]][v] -= push
                    cap[v][parent[v]] += push     # reverse edge: a later path may undo this
                    v = parent[v]
                flow += push
        ```

        The matrix version is fine for V up to a few hundred. Contest solutions use adjacency lists and **Dinic's algorithm**, O(V²·E) in general and O(E·√V) on unit-capacity bipartite graphs (the Hopcroft-Karp bound).

        ### Min cut
        A **cut** splits the vertices into S (containing s) and T (containing t); its capacity is the sum of edges going from S to T. Every unit of flow must cross every cut, so flow ≤ any cut. The **max-flow min-cut theorem** says the best flow equals the smallest cut. After max flow, the vertices still reachable from s in the residual graph form S, and the saturated edges leaving S are a minimum cut. With all capacities 1, max flow also counts the most **edge-disjoint** s → t routes, and the min cut is the fewest links whose failure separates s from t.

        ### Bipartite matching
        Interns and projects, students and hostel rooms, drivers and riders: each left vertex may be paired with at most one right vertex it's compatible with. Build s → every left vertex, left → right for each compatible pair, every right vertex → t, all capacity 1; the max flow is the maximum matching. **Kuhn's algorithm** is that idea without the network: for each left vertex, DFS for a free right vertex, re-routing already-matched ones along an alternating path.

        ```python
        def max_matching(adj, n_left, n_right):   # adj[u]: right vertices u accepts
            match_right = [-1] * n_right
            def try_assign(u, seen):
                for v in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        if match_right[v] == -1 or try_assign(match_right[v], seen):
                            match_right[v] = u
                            return True
                return False
            return sum(try_assign(u, [False] * n_right) for u in range(n_left))
        ```

        ```cpp
        bool tryAssign(int u, const vector<vector<int>>& adj, vector<int>& matchR, vector<char>& seen) {
            for (int v : adj[u]) {
                if (seen[v]) continue;
                seen[v] = 1;
                if (matchR[v] == -1 || tryAssign(matchR[v], adj, matchR, seen)) { matchR[v] = u; return true; }
            }
            return false;
        }
        int maxMatching(const vector<vector<int>>& adj, int nRight) {
            vector<int> matchR(nRight, -1);
            int result = 0;
            for (int u = 0; u < (int)adj.size(); u++) {
                vector<char> seen(nRight, 0);
                if (tryAssign(u, adj, matchR, seen)) result++;
            }
            return result;
        }
        ```

        ```java
        static boolean tryAssign(int u, List<List<Integer>> adj, int[] matchR, boolean[] seen) {
            for (int v : adj.get(u)) {
                if (seen[v]) continue;
                seen[v] = true;
                if (matchR[v] == -1 || tryAssign(matchR[v], adj, matchR, seen)) { matchR[v] = u; return true; }
            }
            return false;
        }
        ```

        `seen` must be fresh for each left vertex. Kuhn runs in O(V·E).

        ### Recognising it, and how often it comes up
        Signals: "each X gets at most one Y", "maximum number of pairs", "fewest edges or vertices to remove so A can't reach B", "most routes that share no link". Disguises include covering a board with dominoes when some squares are blocked (colour it like a chessboard: dominoes match black squares to white ones) and König's theorem (in bipartite graphs, minimum vertex cover = maximum matching). Weighted assignment, such as maximising total preference, needs the Hungarian algorithm or min-cost flow. In SDE interviews flow is rare; some top product companies, quant firms and contest-style rounds use it. Being able to model the problem, name the algorithm and its complexity, and code Kuhn's matching covers most of what is asked.

        Use it when: pairing under compatibility constraints, or measuring how much can get through a network and where it bottlenecks.
    """),
    interview=[
        card("What is the max-flow problem, and how does Ford-Fulkerson solve it?",
             "Send as much as possible from a source to a sink in a directed graph without exceeding edge capacities, with conservation at every other vertex. Ford-Fulkerson repeatedly finds an augmenting path in the residual graph and pushes its bottleneck capacity, until no path remains.",
             twists=["Why are reverse residual edges necessary? Give a graph where greedy fails without them.",
                     "What does Edmonds-Karp change, and what complexity does that guarantee?"]),
        card("State the max-flow min-cut theorem.",
             "The maximum flow value equals the minimum total capacity of a cut separating source from sink. After running max flow, the vertices reachable from s in the residual graph form one side of a minimum cut.",
             twists=["How do you list the edges of a minimum cut once max flow is done?",
                     "Every road has capacity 1. What do the max flow and the min cut each count?"]),
        card("How do you find a maximum bipartite matching?",
             "Either model it as unit-capacity max flow (source → left → right → sink) or use Kuhn's algorithm: for each left vertex, DFS for a free right vertex, re-matching occupied ones along alternating paths. Kuhn is O(V·E); Hopcroft-Karp is O(E·√V).",
             twists=["Why must the visited array be reset for each left vertex in Kuhn's algorithm?"], trap=True),
        card("An 8×8 board has some squares blocked. Can dominoes cover all the free squares?",
             "Colour it like a chessboard: each domino covers one black and one white square. Build a bipartite graph between free black and free white neighbours and check whether the maximum matching covers every free square.",
             twists=["Two opposite corners are removed from a full board. Why is the answer immediately no?"]),
        card("Interns rank projects and you want to maximise total satisfaction, one intern per project. Is this plain matching?",
             "No. Plain matching maximises the number of pairs. Maximising total weight is the assignment problem: the Hungarian algorithm in O(n³), or min-cost max-flow.",
             twists=["What if you only need everyone matched to some acceptable project?"], trap=True),
    ],
    checks=[
        predict("""
            from collections import deque
            def max_flow(cap, s, t):
                n, flow = len(cap), 0
                while True:
                    parent = [-1] * n; parent[s] = s
                    q = deque([s])
                    while q and parent[t] == -1:
                        u = q.popleft()
                        for v in range(n):
                            if parent[v] == -1 and cap[u][v] > 0:
                                parent[v] = u; q.append(v)
                    if parent[t] == -1:
                        return flow
                    push, v = float("inf"), t
                    while v != s:
                        push = min(push, cap[parent[v]][v]); v = parent[v]
                    v = t
                    while v != s:
                        cap[parent[v]][v] -= push; cap[v][parent[v]] += push; v = parent[v]
                    flow += push

            cap = [[0, 3, 2, 0],
                   [0, 0, 1, 2],
                   [0, 0, 0, 3],
                   [0, 0, 0, 0]]
            print(max_flow(cap, 0, 3))
            """, ["5", "4", "6", "3"], 0,
                "Everything leaving the source (3 + 2) can reach the sink: 2 via 1→3, 2 via 2→3, and 1 via 1→2→3."),
        predict("""
            from collections import deque
            def max_flow(cap, s, t):
                n, flow = len(cap), 0
                while True:
                    parent = [-1] * n; parent[s] = s
                    q = deque([s])
                    while q and parent[t] == -1:
                        u = q.popleft()
                        for v in range(n):
                            if parent[v] == -1 and cap[u][v] > 0:
                                parent[v] = u; q.append(v)
                    if parent[t] == -1:
                        return flow
                    push, v = float("inf"), t
                    while v != s:
                        push = min(push, cap[parent[v]][v]); v = parent[v]
                    v = t
                    while v != s:
                        cap[parent[v]][v] -= push; cap[v][parent[v]] += push; v = parent[v]
                    flow += push

            cap = [[0, 10, 10, 0], [0, 0, 5, 1], [0, 0, 0, 1], [0, 0, 0, 0]]
            f = max_flow(cap, 0, 3)
            side, stack = {0}, [0]
            while stack:
                u = stack.pop()
                for v in range(4):
                    if cap[u][v] > 0 and v not in side:
                        side.add(v); stack.append(v)
            print(f, sorted(side))
            """, ["2 [0, 1, 2]", "2 [0]", "20 [0, 1, 2]", "2 [0, 1, 2, 3]"], 0,
                "Only the two capacity-1 edges into the sink limit the flow. They are saturated, so the source side of the min cut is {0, 1, 2}."),
        predict("""
            adj = [[0, 1], [0], [1]]
            match_right = [-1, -1]
            def try_assign(u, seen):
                for v in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        if match_right[v] == -1 or try_assign(match_right[v], seen):
                            match_right[v] = u
                            return True
                return False
            print(sum(try_assign(u, [False, False]) for u in range(3)), match_right)
            """, ["2 [1, 0]", "3 [1, 0]", "2 [0, 1]", "1 [0, -1]"], 0,
                "Intern 1 can only take project 0, so intern 0 is re-routed to project 1. Intern 2 then finds nothing: only two projects exist."),
        review("An AI wrote Ford-Fulkerson with BFS. On the graph s→a, s→c, a→b, b→t, c→d, d→t, a→d (all capacity 1) it returns 1 instead of 2. Why?", """
            def max_flow(cap, s, t):
                n, flow = len(cap), 0
                while True:
                    parent = bfs_path(cap, s, t)    # parent links, or None
                    if parent is None:
                        return flow
                    push, v = float("inf"), t
                    while v != s:
                        push = min(push, cap[parent[v]][v]); v = parent[v]
                    v = t
                    while v != s:
                        cap[parent[v]][v] -= push
                        v = parent[v]
                    flow += push
            """, ["Line 12: it never adds reverse capacity, so the path s→a→d→t can't be partly undone",
                  "Line 9: the bottleneck should be the maximum, not the minimum", "BFS should be DFS", "Nothing; 1 is the max flow"], 0,
             "Without `cap[v][parent[v]] += push`, the later path s→c→d→a→b→t is impossible, and the flow is stuck at 1."),
        review("An AI wrote Kuhn's matching. Which input shows the bug?", """
            def max_matching(adj, n_left, n_right):
                match_right = [-1] * n_right
                seen = [False] * n_right
                def try_assign(u):
                    for v in adj[u]:
                        if not seen[v]:
                            seen[v] = True
                            if match_right[v] == -1 or try_assign(match_right[v]):
                                match_right[v] = u
                                return True
                    return False
                return sum(try_assign(u) for u in range(n_left))
            """, ["adj = [[0, 1], [0]]: it returns 1, not 2, because `seen` is never reset per left vertex",
                  "adj = [[0], [1]]: it returns 0", "Any graph with an isolated left vertex crashes", "Nothing is wrong"], 0,
             "Left vertex 1 needs to re-route left 0 through right 0, but right 0 is still marked seen from the first search."),
        concept("Which statement is the max-flow min-cut theorem?",
                ["The maximum flow equals the minimum capacity of a cut separating source and sink",
                 "The maximum flow equals the sum of all edge capacities", "The minimum cut always contains the source's edges",
                 "Max flow equals the number of vertices on the shortest path"], 0,
                "Every unit of flow crosses every s-t cut, so flow ≤ cut; the theorem says the bound is reached."),
        scenario("A college must give each of 300 students one exam slot from the slots each student can attend, and every slot room seats one student. How do you check whether everyone can be placed?",
                 ["Maximum bipartite matching between students and slots", "Topological sort of slots",
                  "Minimum spanning tree over students", "Dijkstra from each student"], 0,
                 "Each student gets at most one compatible slot and each slot one student: matching. Everyone is placed iff the matching has size 300."),
        scenario("Find the fewest cables to cut so that server A can no longer reach server B (every cable counts the same).",
                 ["Max flow with capacity 1 per cable; the min cut gives the cables", "Remove the bridges only",
                  "BFS and cut the first edge of the shortest path", "Kruskal's MST"], 0,
                 "With unit capacities, min cut = max flow = number of edge-disjoint routes. Bridges only find single-cable failures."),
        fill("Complete Kuhn's algorithm so it prints `3`.", """
            adj = [[0, 1], [0], [1, 2]]
            match_right = [-1] * 3
            def try_assign(u, seen):
                for v in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        if match_right[v] == -1 or ____:
                            match_right[v] = u
                            return True
                return False
            print(sum(try_assign(u, [False] * 3) for u in range(3)))
            """, ["try_assign(match_right[v], seen)", "match_right[v] == u", "try_assign(u, seen)"], 0,
             "Re-route the left vertex currently holding v; if it finds another partner, v is free for u.", expect="3"),
        predict("""
            #include <bits/stdc++.h>
            using namespace std;
            bool tryAssign(int u, const vector<vector<int>>& adj, vector<int>& matchR, vector<char>& seen) {
                for (int v : adj[u]) {
                    if (seen[v]) continue;
                    seen[v] = 1;
                    if (matchR[v] == -1 || tryAssign(matchR[v], adj, matchR, seen)) { matchR[v] = u; return true; }
                }
                return false;
            }
            int main() {
                vector<vector<int>> adj{{0, 1}, {0}, {1, 2}};
                vector<int> matchR(3, -1);
                int result = 0;
                for (int u = 0; u < 3; u++) {
                    vector<char> seen(3, 0);
                    if (tryAssign(u, adj, matchR, seen)) result++;
                }
                cout << result << " " << matchR[0] << matchR[1] << matchR[2] << endl;
            }
            """, ["3 102", "2 10-1", "3 012", "3 120"], 0,
                "Left 1 takes right 0 by moving left 0 to right 1; left 2 then takes the free right 2.", lang="cpp"),
        predict("""
            int n = 6, s = 0, t = 5;
            int[][] cap = new int[n][n];
            int[][] edges = {{0, 1}, {0, 4}, {1, 3}, {3, 5}, {4, 2}, {2, 5}, {1, 2}};
            for (int[] e : edges) cap[e[0]][e[1]] = 1;
            int flow = 0;
            while (true) {
                int[] parent = new int[n];
                Arrays.fill(parent, -1);
                parent[s] = s;
                ArrayDeque<Integer> q = new ArrayDeque<>();
                q.add(s);
                while (!q.isEmpty() && parent[t] == -1) {
                    int u = q.poll();
                    for (int v = 0; v < n; v++) if (parent[v] == -1 && cap[u][v] > 0) { parent[v] = u; q.add(v); }
                }
                if (parent[t] == -1) break;
                for (int v = t; v != s; v = parent[v]) { cap[parent[v]][v]--; cap[v][parent[v]]++; }
                flow++;
            }
            System.out.println(flow);
            """, ["2", "1", "3", "7"], 0,
                "BFS first takes 0→1→2→5; the reverse edge 2→1 then allows 0→4→2→1→3→5. Unit capacities make every push 1.", lang="java"),
        order("Put the lines of Kuhn's augmenting step in order.", [
            "def try_assign(u, seen):",
            "    for v in adj[u]:",
            "        if not seen[v]:",
            "            seen[v] = True",
            "            if match_right[v] == -1 or try_assign(match_right[v], seen):",
            "                match_right[v] = u",
            "                return True",
            "    return False",
        ], "Try each acceptable right vertex once per search; take it if free or if its current partner can move elsewhere."),
    ],
    hook=hook(
        "Water from a reservoir to a city through pipes of different widths. However clever the routing, the city can't get more than the narrowest waist of the network lets through. Matching is a hostel warden giving each student one room they'll accept, shuffling earlier students when that frees a room.",
        "Push along augmenting paths with reverse edges; max flow equals min cut.",
    ),
))


MEDIA = {
    "algo-graph-basics": [
        diagram(
            "Adjacency list for edges 0–1, 0–2, 2–3",
            "Each vertex keeps the list of its neighbours. An undirected edge appears in both lists: V + 2E entries in total.",
            [
                box("v0", "vertex 0", 0, 0, None, "name"), box("l0", "[1, 2]", 1, 0, "degree 2", "object"),
                box("v1", "vertex 1", 0, 1, None, "name"), box("l1", "[0]", 1, 1, "degree 1", "object"),
                box("v2", "vertex 2", 0, 2, None, "name"), box("l2", "[0, 3]", 1, 2, "degree 2", "object"),
                box("v3", "vertex 3", 0, 3, None, "name"), box("l3", "[2]", 1, 3, "degree 1", "object"),
            ],
            [arrow("v0", "l0"), arrow("v1", "l1"), arrow("v2", "l2"), arrow("v3", "l3")],
        ),
    ],
    "algo-graph-bfs-dfs": [
        diagram(
            "BFS explores in layers",
            "Everything at distance d leaves the queue before anything at d + 1, so the first visit to a vertex is by the fewest edges.",
            [
                box("l0", "layer 0", 0, 0, "{0}", "accent"),
                box("l1", "layer 1", 1, 0, "{1, 2}", "plain"),
                box("l2", "layer 2", 2, 0, "{3}", "plain"),
                box("l3", "layer 3", 3, 0, "{4}", "plain"),
                box("q", "queue (FIFO)", 1, 1, "pop front, push back", "muted"),
            ],
            [arrow("l0", "l1", "1 edge"), arrow("l1", "l2", "2 edges"), arrow("l2", "l3", "3 edges")],
        ),
    ],
    "algo-graph-topo": [
        diagram(
            "Prerequisites as a DAG",
            "Kahn's algorithm starts with the courses that have in-degree 0. Algorithms unlocks only after both of its prerequisites are done.",
            [
                box("p", "Programming 101", 0, 0, "in-degree 0", "name"),
                box("dm", "Discrete Maths", 0, 1, "in-degree 0", "name"),
                box("ds", "Data Structures", 1, 0, "in-degree 1", "plain"),
                box("al", "Algorithms", 2, 1, "in-degree 2", "accent"),
                box("ml", "Machine Learning", 3, 1, "in-degree 1", "plain"),
            ],
            [arrow("p", "ds"), arrow("ds", "al"), arrow("dm", "al"), arrow("al", "ml")],
        ),
    ],
    "algo-graph-union-find": [
        diagram(
            "union(1, 4) links the roots",
            "Arrows point to parents. find(1) is 0 and find(4) is 3; the smaller tree's root is hung under the larger one.",
            [
                box("r0", "0", 0, 0, "root, size 3", "accent"),
                box("n1", "1", 0, 1, None, "plain"),
                box("n2", "2", 1, 1, None, "plain"),
                box("r3", "3", 3, 0, "root, size 2", "name"),
                box("n4", "4", 3, 1, None, "plain"),
            ],
            [arrow("n1", "r0"), arrow("n2", "r0"), arrow("n4", "r3"), arrow("r3", "r0", "small under big", dashed=True)],
        ),
    ],
    "algo-graph-shortest": [
        diagram(
            "Why a negative edge breaks Dijkstra",
            "Dijkstra pops B at distance 2 and finalises it before C is processed. The real cheapest route A → C → B costs 1.",
            [
                box("a", "A", 0, 0, "dist 0", "accent"),
                box("b", "B", 2, 0, "finalised at 2", "name"),
                box("c", "C", 1, 1, "dist 3", "plain"),
            ],
            [arrow("a", "b", "2"), arrow("a", "c", "3"), arrow("c", "b", "−2", dashed=True)],
        ),
    ],
    "algo-graph-mst": [
        diagram(
            "MST vs shortest-path tree",
            "Triangle with sides 2, 2, 3. The MST keeps A–B and B–C (total 4). The shortest-path tree from A keeps A–B and A–C, because 3 < 2 + 2.",
            [
                box("a", "A", 0, 0, "source", "name"),
                box("b", "B", 2, 0, None, "plain"),
                box("c", "C", 1, 1, None, "plain"),
                box("m", "MST: AB + BC = 4", 3, 0, "least total weight", "accent"),
                box("s", "SPT: AB + AC", 3, 1, "least distance from A", "object"),
            ],
            [arrow("a", "b", "2"), arrow("b", "c", "2"), arrow("a", "c", "3", dashed=True)],
        ),
    ],
    "algo-graph-advanced": [
        diagram(
            "Bridges and articulation points",
            "Edges on the triangle 0–1–2 have a second route, so none is a bridge. Removing 2–3 or 3–4 disconnects the graph; removing vertex 2 or 3 does too.",
            [
                box("v0", "0", 0, 0, None, "plain"),
                box("v1", "1", 0, 1, None, "plain"),
                box("v2", "2", 1, 0, "articulation point", "accent"),
                box("v3", "3", 2, 0, "articulation point", "accent"),
                box("v4", "4", 3, 0, None, "plain"),
            ],
            [arrow("v0", "v1"), arrow("v1", "v2"), arrow("v2", "v0"), arrow("v2", "v3", "bridge"), arrow("v3", "v4", "bridge")],
        ),
    ],
    "algo-graph-grids": [
        diagram(
            "Same cell, different state",
            "On the row b.A@a you fetch key a, return through the start (a new state, because the keys differ), pass lock A and reach b.",
            [
                box("s0", "@ at col 3", 0, 0, "keys {}", "name"),
                box("s1", "a at col 4", 1, 0, "keys {a}", "plain"),
                box("s2", "@ at col 3 again", 2, 0, "keys {a}: new state", "accent"),
                box("s3", "lock A at col 2", 3, 0, "opens with a", "plain"),
                box("s4", "b at col 0", 4, 0, "keys {a, b}: done", "object"),
            ],
            [arrow("s0", "s1", "1"), arrow("s1", "s2", "2"), arrow("s2", "s3", "3"), arrow("s3", "s4", "5")],
        ),
    ],
    "algo-graph-flow": [
        diagram(
            "A reverse edge undoes a bad first path",
            "BFS first sends 1 unit along s→a→d→t. The residual reverse edge d→a lets s→c→d→a→b→t cancel the a→d part, so the max flow is 2.",
            [
                box("s", "s", 0, 1, "source", "name"),
                box("a", "a", 1, 0, None, "plain"),
                box("c", "c", 1, 2, None, "plain"),
                box("b", "b", 2, 0, None, "plain"),
                box("d", "d", 2, 2, None, "plain"),
                box("t", "t", 3, 1, "sink", "name"),
            ],
            [
                arrow("s", "a"), arrow("s", "c"), arrow("a", "b"), arrow("b", "t"), arrow("c", "d"), arrow("d", "t"),
                arrow("a", "d", "first path"), arrow("d", "a", "reverse edge", dashed=True),
            ],
        ),
    ],
}
