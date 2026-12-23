from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 6,
    "id": "cp-gr",
    "title": "Graph algorithms",
    "goal": "Apply the full contest graph toolkit, from BFS to flows.",
}

TOPICS = []

TOPICS.append(topic(
    "cp-gr-traversal", "BFS, DFS, 0-1 BFS and grid graphs", "core", 3, 5, 22,
    covers=[
        "Adjacency lists with vectors (vector<vector<int>> or vector<pair<int,int>> for weights)",
        "BFS distances and multi-source BFS",
        "Iterative DFS to avoid deep recursion",
        "0-1 BFS with a deque",
        "Bipartite checks by 2-colouring",
        "Connected components and cycles in undirected graphs",
        "Grid graphs: 4 or 8 neighbours with direction arrays",
    ],
    brief=md(r"""
        - Store a graph as `vector<vector<int>> g(n)`; for weights use `vector<vector<pair<int,int>>>`. Push both ways if undirected.
        - **BFS** from a source gives shortest distances in an unweighted graph. Mark a vertex visited when you **push** it, not when you pop it.
        - **Multi-source BFS:** push every source with distance 0 at the start; you get the distance to the *nearest* source in one O(n + m) pass.
        - **0-1 BFS:** edge weights 0 or 1. Use a `deque`: 0-edges go to the front, 1-edges to the back. O(n + m), no heap.
        - **Bipartite** means 2-colourable; BFS/DFS colouring fails exactly when there is an odd cycle.
        - Components: run BFS/DFS from every unvisited vertex. An undirected graph has a cycle iff `m > n - components`.
        - Grids: `dx[] = {1,-1,0,0}`, `dy[] = {0,0,1,-1}` plus a bounds check.
        - **Trap:** recursive DFS on a path of 10⁶ vertices overflows the stack. Use an explicit stack.
    """),
    deep=md(r"""
        ### Storing the graph
        Contest graphs arrive as `n m` followed by `m` edges, usually 1-indexed. Convert to 0-indexed on read and keep adjacency lists:

        ```cpp
        int n, m; cin >> n >> m;
        vector<vector<int>> g(n);
        for (int i = 0; i < m; i++) {
            int a, b; cin >> a >> b; --a; --b;
            g[a].push_back(b);
            g[b].push_back(a);          // drop this line for a directed graph
        }
        ```

        An adjacency matrix costs n² memory and is only right when n ≤ ~5000 and you need O(1) "is there an edge" checks. For very tight time limits, a CSR layout (one flat array of neighbours plus an offset array) is faster than `vector<vector<int>>` because it avoids n separate allocations.

        ### BFS and multi-source BFS
        BFS explores in layers, so the first time a vertex is reached is along a shortest path (counting edges).

        ```cpp
        vector<int> dist(n, -1);
        queue<int> q;
        for (int s : sources) { dist[s] = 0; q.push(s); }   // one source or many
        while (!q.empty()) {
            int v = q.front(); q.pop();
            for (int u : g[v]) if (dist[u] == -1) {
                dist[u] = dist[v] + 1;
                q.push(u);
            }
        }
        ```

        Pushing all sources first is the same as adding a virtual super-source joined to each of them by a 0-length edge. Typical uses: "distance from each cell to the nearest hospital", "minutes until the fire reaches every cell", "nearest ATM to every junction".

        Marking on push matters. If you mark when popping, the same vertex can sit in the queue once per incoming edge, and on dense graphs the queue grows to O(m) with repeated work.

        ### Iterative DFS
        Codeforces gives a large stack on its Windows machines, but many judges (and your own Linux terminal, often 8 MB) do not. A path graph of 10⁶ vertices means 10⁶ nested calls. Write DFS with your own stack when depth can be large:

        ```cpp
        vector<int> st{root}; vector<char> seen(n, 0); seen[root] = 1;
        while (!st.empty()) {
            int v = st.back(); st.pop_back();
            for (int u : g[v]) if (!seen[u]) { seen[u] = 1; st.push_back(u); }
        }
        ```

        This visits every reachable vertex but not in the exact order of recursive DFS. When you need entry/exit times (Euler tours, low-link), keep an index per vertex: push `(v, next edge index)` and advance the index each time you look at the top.

        ### 0-1 BFS
        When edges cost 0 or 1 (free moves versus paid moves, "flip this arrow for cost 1"), a deque replaces Dijkstra's heap:

        ```cpp
        deque<int> dq{s}; dist[s] = 0;               // dist starts at INF
        while (!dq.empty()) {
            int v = dq.front(); dq.pop_front();
            for (auto [u, w] : g[v]) if (dist[v] + w < dist[u]) {
                dist[u] = dist[v] + w;
                if (w == 0) dq.push_front(u); else dq.push_back(u);
            }
        }
        ```

        The deque always holds vertices whose distances are only d and d + 1, so it behaves like a two-bucket priority queue. A vertex may be pushed more than once; its later entries are harmless.

        ### Bipartite check
        Colour the start 0, each neighbour the opposite colour. If an edge joins two vertices of the same colour, the graph has an odd cycle and is not bipartite. Run it from every uncoloured vertex, because the graph may be disconnected. Bipartite graphs model "two teams", "two shifts" and matching problems.

        ### Components and cycles
        Count components by starting a BFS from every unvisited vertex (or use a DSU while reading edges). A forest with c components has exactly n − c edges, so an undirected graph has a cycle iff m > n − c. Inside a DFS, a cycle shows as an edge to a visited vertex that isn't your parent; with multi-edges, compare edge ids instead of parent vertices.

        ### Grids
        A grid is a graph with up to 4 (or 8) neighbours per cell; never build the adjacency list. Encode a cell as `r * W + c` if you need a single index.

        ```cpp
        const int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
        for (int k = 0; k < 4; k++) {
            int nr = r + dr[k], nc = c + dc[k];
            if (nr < 0 || nr >= H || nc < 0 || nc >= W || grid[nr][nc] == '#') continue;
            // relax (nr, nc)
        }
        ```

        Use it when: distances count edges (BFS), edges cost 0 or 1 (0-1 BFS), you need reachability, components, or a two-colouring.
    """),
    interview=[
        card("Why does BFS give shortest paths in an unweighted graph?",
             "BFS processes vertices in order of distance: everything at distance d is popped before anything at d + 1. So the first time a vertex is discovered, it is through a shortest path.",
             twists=["Would BFS still be correct if some edges had weight 2? What would you do instead?",
                     "Why must you mark a vertex visited when you push it rather than when you pop it?"]),
        card("How do you find each cell's distance to the nearest of k sources?",
             "Multi-source BFS: push all k sources with distance 0, then run one BFS. It's O(n + m) total instead of k separate BFS runs, and equals BFS from a virtual super-source.",
             twists=["How would you also report *which* source is nearest?"]),
        card("When is 0-1 BFS correct, and why does it work?",
             "When every edge weight is 0 or 1. Pushing 0-edges to the front and 1-edges to the back keeps the deque sorted with at most two distinct distances, so it pops vertices in Dijkstra order without a heap: O(n + m).",
             twists=["Can 0-1 BFS handle weights 0, 1 and 2?"], trap=True),
        card("How do you check if a graph is bipartite?",
             "2-colour it with BFS or DFS from every uncoloured vertex; it's bipartite iff no edge joins two same-coloured vertices, which is the same as having no odd cycle.",
             twists=["A graph has a cycle of length 6 and one of length 9. Is it bipartite?"]),
        card("Your recursive DFS crashes on a 10⁶-vertex chain. Why, and what are your options?",
             "Each call uses a stack frame, and 10⁶ nested calls exceed a typical 8 MB stack. Use an explicit stack (or BFS if order doesn't matter), or raise the stack limit where the judge allows it.",
             twists=["Why might the same code pass on one judge and crash on another?"]),
    ],
    checks=[
        predict(r"""
            int n = 6;
            vector<vector<int>> g(n);
            auto add = [&](int a, int b) { g[a].push_back(b); g[b].push_back(a); };
            add(0, 1); add(0, 2); add(1, 3); add(2, 3); add(3, 4);
            vector<int> d(n, -1);
            queue<int> q; q.push(0); d[0] = 0;
            while (!q.empty()) {
                int v = q.front(); q.pop();
                for (int u : g[v]) if (d[u] == -1) { d[u] = d[v] + 1; q.push(u); }
            }
            for (int i = 0; i < n; i++) cout << d[i] << (i + 1 < n ? " " : "\n");
            """, ["0 1 1 2 3 -1", "0 1 1 2 3 0", "0 1 2 2 3 -1", "0 1 1 3 4 -1"], 0,
                "Vertex 3 is two edges away by either route, 4 is one more, and 5 is never reached so stays -1."),
        predict(r"""
            vector<string> grid = {"A...", "..#.", "...A"};
            int H = 3, W = 4;
            vector<vector<int>> d(H, vector<int>(W, -1));
            queue<pair<int,int>> q;
            for (int r = 0; r < H; r++) for (int c = 0; c < W; c++)
                if (grid[r][c] == 'A') { d[r][c] = 0; q.push({r, c}); }
            int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
            int best = 0;
            while (!q.empty()) {
                auto [r, c] = q.front(); q.pop();
                best = max(best, d[r][c]);
                for (int k = 0; k < 4; k++) {
                    int nr = r + dr[k], nc = c + dc[k];
                    if (nr < 0 || nr >= H || nc < 0 || nc >= W || grid[nr][nc] == '#' || d[nr][nc] != -1) continue;
                    d[nr][nc] = d[r][c] + 1; q.push({nr, nc});
                }
            }
            cout << best << "\n";
            """, ["2", "3", "4", "5"], 0,
                "Two ATMs (A) start together. Every free cell is within 2 steps of one of them, so the farthest cell is 2 away."),
        predict(r"""
            // 0-1 BFS: weight 0 = follow a road's direction, 1 = drive against it
            int n = 4;
            vector<vector<pair<int,int>>> g(n);
            auto road = [&](int a, int b) { g[a].push_back({b, 0}); g[b].push_back({a, 1}); };
            road(0, 1); road(2, 1); road(2, 3);
            vector<int> d(n, INT_MAX);
            deque<int> dq{0}; d[0] = 0;
            while (!dq.empty()) {
                int v = dq.front(); dq.pop_front();
                for (auto [u, w] : g[v]) if (d[v] + w < d[u]) {
                    d[u] = d[v] + w;
                    if (w == 0) dq.push_front(u); else dq.push_back(u);
                }
            }
            cout << d[3] << "\n";
            """, ["1", "0", "2", "3"], 0,
                "0→1 is free, 1→2 goes against road 2→1 (cost 1), 2→3 is free. Total 1."),
        predict(r"""
            int n = 7;
            vector<int> p(n); iota(p.begin(), p.end(), 0);
            function<int(int)> find = [&](int x) { return p[x] == x ? x : p[x] = find(p[x]); };
            vector<pair<int,int>> edges = {{0,1},{1,2},{2,0},{3,4},{5,5}};
            int comps = n;
            for (auto [a, b] : edges) { int ra = find(a), rb = find(b); if (ra != rb) { p[ra] = rb; comps--; } }
            cout << comps << " " << (int(edges.size()) > n - comps ? "cycle" : "forest") << "\n";
            """, ["4 cycle", "3 cycle", "4 forest", "5 cycle"], 0,
                "Components: {0,1,2}, {3,4}, {5}, {6}. A forest on 7 vertices with 4 components has 3 edges; we have 5, so there is a cycle (the triangle and the self-loop)."),
        predict(r"""
            int n = 5;
            vector<vector<int>> g(n);
            auto add = [&](int a, int b) { g[a].push_back(b); g[b].push_back(a); };
            add(0, 1); add(1, 2); add(2, 3); add(3, 4); add(4, 0);
            vector<int> col(n, -1);
            bool ok = true;
            for (int s = 0; s < n; s++) if (col[s] == -1) {
                queue<int> q; q.push(s); col[s] = 0;
                while (!q.empty()) {
                    int v = q.front(); q.pop();
                    for (int u : g[v]) {
                        if (col[u] == -1) { col[u] = col[v] ^ 1; q.push(u); }
                        else if (col[u] == col[v]) ok = false;
                    }
                }
            }
            cout << (ok ? "YES" : "NO") << "\n";
            """, ["NO", "YES", "Error: RuntimeError", "YES\nNO"], 0,
                "A 5-cycle is an odd cycle, so it cannot be 2-coloured."),
        fill("Fill in the 0-1 BFS so a weight-0 edge is handled before waiting weight-1 work. The program prints the pop order `0 1 2 2`.", r"""
            vector<vector<pair<int,int>>> g(3);
            g[0].push_back({2, 1}); g[0].push_back({1, 0}); g[1].push_back({2, 0});
            vector<int> d(3, INT_MAX); d[0] = 0;
            deque<int> dq{0};
            while (!dq.empty()) {
                int v = dq.front(); dq.pop_front();
                cout << v << (dq.empty() && v == 2 ? "\n" : " ");
                for (auto [u, w] : g[v]) if (d[v] + w < d[u]) {
                    d[u] = d[v] + w;
                    if (w == 0) ____; else dq.push_back(u);
                }
            }
            """, ["dq.push_front(u)", "dq.push_back(u)", "dq.pop_front()", "continue"], 0,
             "Zero-cost moves keep the same distance, so they jump to the front. Vertex 2 is pushed twice (once at cost 1, once at cost 0); the stale copy is popped last and does nothing.",
             expect="0 1 2 2"),
        review("An AI wrote this BFS for a dense graph (n = 2000, m ≈ 2·10⁶). It's correct but very slow. Why?", r"""
            vector<int> dist(n, -1);
            queue<int> q; q.push(s); dist[s] = 0;
            vector<char> done(n, 0);
            while (!q.empty()) {
                int v = q.front(); q.pop();
                if (done[v]) continue;
                done[v] = 1;
                for (int u : g[v]) if (!done[u]) { if (dist[u] == -1) dist[u] = dist[v] + 1; q.push(u); }
            }
            """, ["Line 8: it pushes a vertex once per incoming edge, so the queue holds O(m) entries; mark on push and push once",
                  "Line 2: queue should be a stack", "Line 6: the `continue` skips the source", "Nothing is wrong; BFS is O(n + m)"], 0,
               "Marking on pop lets every edge push again. Set dist on discovery and push only when dist was -1."),
        review("An AI's DFS counts components for n ≤ 10⁶ given as a path 1-2-3-...-n. It passes small tests and crashes on the big one. Which line?", r"""
            vector<vector<int>> g;
            vector<char> seen;
            void dfs(int v) {
                seen[v] = 1;
                for (int u : g[v]) if (!seen[u]) dfs(u);
            }
            // main: for each unseen v: comps++, dfs(v)
            """, ["Line 5: recursion depth reaches 10⁶ and overflows the stack; use an explicit stack or BFS",
                  "Line 4: seen should be vector<bool>", "Line 2: globals are slow", "Nothing is wrong"], 0,
               "A path graph is the worst case for recursion depth. Iterative traversal uses the heap, which has room."),
        scenario("A city grid shows fire stations (F), buildings (.) and walls (#). For each building you must print the minimum steps to any station. H, W ≤ 1000. What do you do?",
                 ["One multi-source BFS starting from every F at distance 0", "A BFS from every building", "Dijkstra from each F separately",
                  "Floyd-Warshall over all cells"], 0,
                 "10⁶ cells and one O(HW) pass. A BFS per building or per station would be far too slow."),
        concept("An undirected graph has n = 10 vertices, m = 9 edges and 2 connected components. What can you say?",
                ["It has at least one cycle", "It is a tree", "It is a forest", "It must be bipartite"], 0,
                "A forest with 10 vertices and 2 components has exactly 8 edges. Nine edges means some component has a cycle."),
        order("Put the BFS lines in order (prints `0 1 2`).", [
            "vector<vector<int>> g = {{1}, {2}, {}};",
            "vector<int> d(3, -1); queue<int> q;",
            "d[0] = 0; q.push(0);",
            "while (!q.empty()) {",
            "    int v = q.front(); q.pop();",
            "    for (int u : g[v]) if (d[u] == -1) { d[u] = d[v] + 1; q.push(u); }",
            "}",
            "cout << d[0] << \" \" << d[1] << \" \" << d[2] << \"\\n\";",
        ], "Build the graph, set up distances and the queue, seed the source, then the loop, then print.", expect="0 1 2"),
    ],
    hook=hook(
        "BFS is news spreading in a WhatsApp family group: first the people the sender told directly, then the people they forwarded it to, layer by layer. Multi-source BFS is the same rumour started by three aunties at once.",
        "Layers mean shortest edge counts; mark on push; 0-cost goes to the front of the deque.",
    ),
))

TOPICS.append(topic(
    "cp-gr-shortest", "Shortest paths in contests", "interview", 3, 5, 28,
    covers=[
        "Dijkstra with a priority queue and the stale-entry skip",
        "Bellman-Ford and negative cycles",
        "Floyd-Warshall for all pairs",
        "Shortest paths with extra state (layered graphs)",
        "Counting shortest paths",
        "SPFA and why it can be hacked",
        "Choosing INF and avoiding overflow",
    ],
    brief=md(r"""
        - **Dijkstra** (non-negative weights): min-heap of `(dist, vertex)`; pop, and if `d > dist[v]` skip the stale entry. O((n + m) log n).
        - **Bellman-Ford:** relax every edge n − 1 times, O(nm). If round n still improves something, a negative cycle is reachable.
        - **Floyd-Warshall:** all pairs in O(n³), fine for n ≤ 400-500. Loop `k` outermost. `d[i][i] < 0` means i is on a negative cycle.
        - **Extra state:** "one free ticket", "at most k discounts", "parity of steps" → run Dijkstra on `(vertex, state)` pairs.
        - **Counting paths:** with Dijkstra, a strictly better distance resets `cnt[u] = cnt[v]`; an equal one adds `cnt[u] += cnt[v]` (mod p).
        - **SPFA** is Bellman-Ford with a queue. Fast on random graphs, O(nm) on crafted ones; setters include anti-SPFA tests.
        - Use `long long` and `INF = 1e18`, and never add to INF unchecked.
        - **Trap:** Dijkstra with a negative edge gives wrong answers without any error.
    """),
    deep=md(r"""
        ### Dijkstra, the contest version
        ```cpp
        using ll = long long;
        const ll INF = 1e18;
        vector<ll> dist(n, INF);
        priority_queue<pair<ll,int>, vector<pair<ll,int>>, greater<>> pq;
        dist[s] = 0; pq.push({0, s});
        while (!pq.empty()) {
            auto [d, v] = pq.top(); pq.pop();
            if (d > dist[v]) continue;                 // stale entry: v was improved after this push
            for (auto [u, w] : g[v]) if (d + w < dist[u]) {
                dist[u] = d + w;
                pq.push({dist[u], u});
            }
        }
        ```

        `priority_queue` has no decrease-key, so we push a new pair on every improvement and throw old ones away when popped (lazy deletion). The heap holds at most m entries, so the cost is O(m log m) = O(m log n). Forgetting the `continue` keeps the answer right but rescans a vertex's whole list once per stale copy, and a test with a hub vertex of degree 10⁵ improved many times turns that into TLE.

        Why non-negative only: once a vertex is popped with its final distance, Dijkstra never revisits it. A later negative edge could make it cheaper, and that improvement is lost.

        To rebuild the path, store `par[u] = v` when you relax, then walk back from the target.

        ### Bellman-Ford and negative cycles
        A shortest simple path has at most n − 1 edges, so n − 1 rounds of relaxing every edge are enough. If round n still improves a distance, some negative cycle is reachable from the source.

        ```cpp
        vector<ll> d(n, INF); d[s] = 0;
        for (int it = 0; it < n; it++)
            for (auto [a, b, w] : edges)
                if (d[a] != INF && d[a] + w < d[b]) {
                    d[b] = d[a] + w;
                    if (it == n - 1) { /* negative cycle reachable */ }
                }
        ```

        The `d[a] != INF` test matters: without it, `INF + (-5)` "improves" an unreachable vertex. When the task says "print -inf for vertices whose cost is unbounded", mark every vertex relaxed in round n and everything reachable from them.

        ### Floyd-Warshall
        ```cpp
        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (d[i][k] < INF && d[k][j] < INF)
                        d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
        ```

        After step k, `d[i][j]` is the shortest path using only intermediate vertices 0..k. That invariant is why `k` must be the outer loop. Floyd also answers "is j reachable from i" (transitive closure; with `bitset` rows it runs in n³/64) and handles queries that add a vertex at a time, since each new k is one more round.

        ### Layered graphs: shortest paths with extra state
        Many statements hide a second dimension: "you may use one coupon that halves a fare", "you can break at most k walls", "the train runs only on even minutes". Make the state `(v, used)` and run Dijkstra or BFS on that product graph of n·(k + 1) vertices:

        ```cpp
        // dist[v][c]: reached v having used c coupons (c ≤ 1)
        for (auto [u, w] : g[v]) {
            relax(u, c, d + w);                     // pay full
            if (c == 0) relax(u, 1, d + w / 2);     // use the coupon here
        }
        ```

        The answer is `min(dist[t][0], dist[t][1])`. The same trick covers "path whose length parity is odd" (state = parity) and time-dependent edges (state = time mod period).

        ### Counting shortest paths
        Process vertices in Dijkstra order. When `d + w < dist[u]`, set `cnt[u] = cnt[v]`; when `d + w == dist[u]`, add `cnt[u] = (cnt[u] + cnt[v]) % MOD`. Add only from non-stale pops, or counts double. This is correct for positive weights; zero-weight edges need care because a zero-weight cycle makes the count infinite. For unweighted graphs, do the same in BFS.

        ### SPFA and why it gets hacked
        SPFA pushes a vertex into a queue only when its distance improves. On random graphs it looks nearly linear, which tempts people to use it everywhere. Its worst case is still O(nm), and well-known constructions (grids with tuned weights, chains with shortcuts) force that. Use Dijkstra whenever weights are non-negative. With negative weights, Bellman-Ford's O(nm) is the honest bound anyway; when you need many runs, **Johnson's** trick computes potentials once with Bellman-Ford, reweights edges to `w + h[a] − h[b] ≥ 0`, and then runs Dijkstra.

        ### Picking an algorithm
        | situation | use | cost |
        |---|---|---|
        | unweighted | BFS | O(n + m) |
        | weights 0/1 | 0-1 BFS | O(n + m) |
        | non-negative | Dijkstra | O(m log n) |
        | negative edges, one source | Bellman-Ford | O(nm) |
        | all pairs, n ≤ 500 | Floyd-Warshall | O(n³) |
        | DAG, any weights | DP in topological order | O(n + m) |

        Use it when: the limits and the edge weights tell you which row of the table you are in; the state, not the vertex, is often the real node.
    """),
    interview=[
        card("Why does Dijkstra fail with negative edges?",
             "It finalises a vertex when it's popped, assuming no later path can be cheaper. A negative edge discovered later can make an already-finalised vertex cheaper, and Dijkstra never revisits it.",
             twists=["Can you fix negative edges by adding a constant to every edge weight?"], trap=True),
        card("What is the stale-entry check in Dijkstra and what happens without it?",
             "`if (d > dist[v]) continue;` skips heap entries pushed before v was improved. Without it the answer is still correct, but v's adjacency list is rescanned for every stale copy, which can blow up to TLE on hub-heavy tests.",
             twists=["How many entries can the heap hold at most, and why?"]),
        card("How do you detect a negative cycle, and how do you find which vertices have cost minus infinity?",
             "Run Bellman-Ford for n rounds; any relaxation in the n-th round means a reachable negative cycle. Every vertex relaxed in that round, and everything reachable from them, has unbounded cost.",
             twists=["With Floyd-Warshall, how do you tell that the pair (i, j) has no shortest path?"]),
        card("You may use one coupon that halves the cost of one ticket. How do you find the cheapest trip?",
             "Run Dijkstra on states (city, used ∈ {0, 1}). Each edge gives two moves: full price keeping the state, or half price from used = 0 to used = 1. Answer min over both states at the target.",
             twists=["What changes with k coupons, and what's the complexity?", "Why is 'halve the most expensive edge on the normal shortest path' wrong?"]),
        card("Why do experienced contestants avoid SPFA?",
             "Its worst case is O(nm), and setters add tests built to trigger it, so a solution that looks fast on random data gets TLE. Use Dijkstra for non-negative weights; for negative weights, budget Bellman-Ford's O(nm) honestly.",
             twists=["When is SPFA acceptable?"]),
        card("Why must k be the outer loop in Floyd-Warshall?",
             "The DP state after iteration k is 'shortest paths using intermediates from {0..k}'. Each round extends that set by one vertex. With k inside, `d[i][k]` and `d[k][j]` aren't yet final when you use them.",
             twists=["Is Floyd-Warshall correct with negative edges but no negative cycles?"]),
    ],
    checks=[
        predict(r"""
            int n = 4;
            vector<vector<pair<int,int>>> g(n);
            g[0] = {{1, 4}, {2, 1}}; g[2] = {{1, 2}, {3, 5}}; g[1] = {{3, 1}};
            vector<long long> dist(n, LLONG_MAX);
            priority_queue<pair<long long,int>, vector<pair<long long,int>>, greater<>> pq;
            dist[0] = 0; pq.push({0, 0});
            while (!pq.empty()) {
                auto [d, v] = pq.top(); pq.pop();
                if (d > dist[v]) continue;
                for (auto [u, w] : g[v]) if (d + w < dist[u]) { dist[u] = d + w; pq.push({dist[u], u}); }
            }
            for (int i = 0; i < n; i++) cout << dist[i] << (i + 1 < n ? " " : "\n");
            """, ["0 3 1 4", "0 4 1 5", "0 3 1 6", "0 4 1 6"], 0,
                "0→2 costs 1, 2→1 brings vertex 1 to 3, and 1→3 brings vertex 3 to 4, beating 2→3 at 6."),
        predict(r"""
            int n = 5;
            vector<vector<pair<int,int>>> g(n);
            g[0] = {{1, 1}, {2, 1}, {3, 2}}; g[1] = {{3, 1}}; g[2] = {{3, 1}}; g[3] = {{4, 1}};
            vector<long long> dist(n, LLONG_MAX), cnt(n, 0);
            priority_queue<pair<long long,int>, vector<pair<long long,int>>, greater<>> pq;
            dist[0] = 0; cnt[0] = 1; pq.push({0, 0});
            while (!pq.empty()) {
                auto [d, v] = pq.top(); pq.pop();
                if (d > dist[v]) continue;
                for (auto [u, w] : g[v]) {
                    if (d + w < dist[u]) { dist[u] = d + w; cnt[u] = cnt[v]; pq.push({dist[u], u}); }
                    else if (d + w == dist[u]) cnt[u] += cnt[v];
                }
            }
            cout << dist[4] << " " << cnt[4] << "\n";
            """, ["3 3", "3 2", "3 1", "4 3"], 0,
                "Vertex 3 is reached at distance 2 three ways (via 1, via 2, and directly), and all three extend to 4."),
        predict(r"""
            int n = 4;
            vector<array<int,3>> edges = {{0, 1, 1}, {1, 2, -1}, {2, 1, -1}, {2, 3, 1}};
            const long long INF = 1e18;
            vector<long long> d(n, INF); d[0] = 0;
            bool neg = false;
            for (int it = 0; it < n; it++)
                for (auto [a, b, w] : edges)
                    if (d[a] != INF && d[a] + w < d[b]) { d[b] = d[a] + w; if (it == n - 1) neg = true; }
            cout << (neg ? "NEG" : "OK") << "\n";
            """, ["NEG", "OK", "Error: RuntimeError", "OK\nNEG"], 0,
                "1→2→1 has total weight -2, so distances keep falling in every round, including the n-th."),
        predict(r"""
            const long long INF = 1e18;
            int n = 4;
            vector<vector<long long>> d(n, vector<long long>(n, INF));
            for (int i = 0; i < n; i++) d[i][i] = 0;
            d[0][1] = 5; d[1][2] = 3; d[0][2] = 10; d[2][3] = 1; d[0][3] = 20;
            for (int k = 0; k < n; k++)
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < n; j++)
                        if (d[i][k] < INF && d[k][j] < INF) d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
            cout << d[0][3] << " " << (d[3][0] == INF ? "unreachable" : "reachable") << "\n";
            """, ["9 unreachable", "11 unreachable", "20 unreachable", "9 reachable"], 0,
                "0→1→2→3 costs 5 + 3 + 1 = 9. Edges are one-way, so 3 can't get back to 0."),
        predict(r"""
            // one coupon halves a single ticket
            int n = 3;
            vector<vector<pair<int,int>>> g(n);
            g[0] = {{1, 10}, {2, 25}}; g[1] = {{2, 10}};
            const long long INF = 1e18;
            vector<array<long long,2>> dist(n, {INF, INF});
            priority_queue<tuple<long long,int,int>, vector<tuple<long long,int,int>>, greater<>> pq;
            dist[0][0] = 0; pq.push({0, 0, 0});
            while (!pq.empty()) {
                auto [d, v, c] = pq.top(); pq.pop();
                if (d > dist[v][c]) continue;
                for (auto [u, w] : g[v]) {
                    if (d + w < dist[u][c]) { dist[u][c] = d + w; pq.push({dist[u][c], u, c}); }
                    if (c == 0 && d + w / 2 < dist[u][1]) { dist[u][1] = d + w / 2; pq.push({dist[u][1], u, 1}); }
                }
            }
            cout << min(dist[2][0], dist[2][1]) << "\n";
            """, ["12", "15", "20", "10"], 0,
                "Halving the direct 25 gives 12, cheaper than 10 + 5 or 5 + 10. A greedy 'halve an edge of the normal shortest path' would answer 15."),
        fill("Fill in the stale-entry check. The program prints how many pops did real work, then dist[3] (`4 4`).", r"""
            int n = 4;
            vector<vector<pair<int,int>>> g(n);
            g[0] = {{1, 4}, {2, 1}}; g[2] = {{1, 2}, {3, 5}}; g[1] = {{3, 1}};
            vector<long long> dist(n, LLONG_MAX);
            priority_queue<pair<long long,int>, vector<pair<long long,int>>, greater<>> pq;
            dist[0] = 0; pq.push({0, 0});
            int work = 0;
            while (!pq.empty()) {
                auto [d, v] = pq.top(); pq.pop();
                if (____) continue;
                work++;
                for (auto [u, w] : g[v]) if (d + w < dist[u]) { dist[u] = d + w; pq.push({dist[u], u}); }
            }
            cout << work << " " << dist[3] << "\n";
            """, ["d > dist[v]", "d < dist[v]", "d == dist[v]", "d >= dist[v]"], 0,
             "Only the pop whose key equals the current distance is real. `d < dist[v]` never fires, so stale copies of vertices 1 and 3 are processed too (work becomes 6).",
             expect="4 4"),
        review("An AI wrote Dijkstra for road lengths up to 10⁹ and n up to 2·10⁵. What breaks?", r"""
            const int INF = INT_MAX;
            vector<int> dist(n, INF);
            dist[s] = 0; pq.push({0, s});
            while (!pq.empty()) {
                auto [d, v] = pq.top(); pq.pop();
                if (d > dist[v]) continue;
                for (auto [u, w] : g[v]) if (d + w < dist[u]) { dist[u] = d + w; pq.push({dist[u], u}); }
            }
            """, ["Line 7: d + w overflows int (paths reach ~2·10¹⁴); use long long and INF = 1e18",
                  "Line 6: the stale check should be d >= dist[v]", "Line 3: the source should start at INF", "Nothing is wrong"], 0,
               "Path lengths reach 2·10⁵ × 10⁹. Signed overflow is undefined behaviour and usually wraps to a negative 'shortest' distance."),
        review("An AI's Floyd-Warshall gives wrong distances on some tests. Which line is the bug?", r"""
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    for (int k = 0; k < n; k++)
                        if (d[i][k] < INF && d[k][j] < INF)
                            d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
            """, ["Line 3: k must be the outermost loop; here d[i][k] and d[k][j] aren't final when used",
                  "Line 4: the INF checks are unnecessary", "Line 5: should use max", "Nothing is wrong; loop order doesn't matter"], 0,
               "With k innermost, d[i][j] is fixed after one pass using unfinished values. (Repeating the whole wrong-order loop three times does happen to work, but that's a curiosity, not a fix.)"),
        scenario("A forex desk gives exchange rates between 300 currencies and asks whether some cycle of trades turns 1 rupee into more than 1 rupee. How do you model it?",
                 ["Edge weight −log(rate); a profitable cycle is a negative cycle, found with Bellman-Ford or Floyd", "Dijkstra on the rates directly",
                  "BFS counting trades", "MST on the rates"], 0,
                 "Products become sums under log, and 'product > 1' becomes 'sum of −log < 0'. n = 300 lets Floyd's O(n³) run easily too."),
        concept("Why can an SPFA solution pass all random tests and still get TLE after hacks?",
                ["Its worst case is O(nm), and crafted graphs force many re-relaxations", "It uses too much memory",
                 "It can't handle positive weights", "Queues are slower than heaps on all inputs"], 0,
                "SPFA's speed on random data says nothing about the adversarial worst case."),
        order("Put the Dijkstra loop body in order (prints `0 2 5`).", [
            "vector<vector<pair<int,int>>> g = {{{1, 2}, {2, 7}}, {{2, 3}}, {}};",
            "vector<long long> dist(3, LLONG_MAX); dist[0] = 0;",
            "priority_queue<pair<long long,int>, vector<pair<long long,int>>, greater<>> pq; pq.push({0, 0});",
            "while (!pq.empty()) {",
            "    auto [d, v] = pq.top(); pq.pop();",
            "    if (d > dist[v]) continue;",
            "    for (auto [u, w] : g[v]) if (d + w < dist[u]) { dist[u] = d + w; pq.push({dist[u], u}); }",
            "}",
            "cout << dist[0] << \" \" << dist[1] << \" \" << dist[2] << \"\\n\";",
        ], "Pop the smallest, skip stale entries, relax neighbours, then print.", expect="0 2 5"),
    ],
    hook=hook(
        "Dijkstra is an IRCTC agent who always confirms the cheapest pending ticket first; once a fare is confirmed it never changes. A negative edge is a surprise refund after confirmation, and the agent has no counter for refunds.",
        "Non-negative: Dijkstra with the stale skip. Negative: Bellman-Ford. Extra rule: add it to the state.",
    ),
))

TOPICS.append(topic(
    "cp-gr-mst", "Minimum spanning trees and their properties", "interview", 2, 5, 25,
    covers=[
        "Kruskal and Prim",
        "The cut property and the cycle property",
        "Unique MST and the second-best MST",
        "MST with forced edges",
        "Minimum bottleneck paths",
        "Boruvka at a glance",
        "DSU in Kruskal",
    ],
    brief=md(r"""
        - A **minimum spanning tree** joins all n vertices with n − 1 edges of least total weight.
        - **Kruskal:** sort edges by weight, add each edge whose ends are in different DSU sets. O(m log m).
        - **Prim:** grow one tree with a heap, O(m log n); the O(n²) array version wins on dense graphs.
        - **Cut property:** the lightest edge across any cut is in some MST. **Cycle property:** a strictly heaviest edge on a cycle is in no MST.
        - The MST is **unique** iff no equal-weight swap exists. **Second-best MST:** add a non-tree edge, drop the heaviest edge on its tree path; take the cheapest such swap.
        - **Forced edges:** union them first, then run Kruskal on the rest.
        - The MST path between u and v **minimises the maximum edge** over all u-v paths.
        - **Boruvka:** each component grabs its cheapest outgoing edge; O(log n) rounds.
        - **Trap:** a shortest-path tree is not an MST.
    """),
    deep=md(r"""
        ### Kruskal with a DSU
        ```cpp
        struct DSU {
            vector<int> p, sz;
            DSU(int n) : p(n), sz(n, 1) { iota(p.begin(), p.end(), 0); }
            int find(int x) { while (x != p[x]) x = p[x] = p[p[x]]; return x; }   // path halving
            bool unite(int a, int b) {
                a = find(a); b = find(b);
                if (a == b) return false;
                if (sz[a] < sz[b]) swap(a, b);
                p[b] = a; sz[a] += sz[b];
                return true;
            }
        };

        sort(edges.begin(), edges.end());          // edges as {w, a, b}
        DSU d(n); long long total = 0; int used = 0;
        for (auto [w, a, b] : edges) if (d.unite(a, b)) { total += w; used++; }
        if (used != n - 1) { /* graph is disconnected: no spanning tree */ }
        ```

        With path compression and union by size, each DSU operation is effectively constant (inverse Ackermann), so the sort dominates. Always check `used == n - 1`; otherwise you've built a spanning forest. For a **maximum** spanning tree, sort in decreasing order.

        ### Prim
        Start from any vertex, keep a min-heap of edges leaving the tree, and repeatedly take the cheapest one that reaches a new vertex. With a heap it is O(m log n). On a complete graph (m ≈ n²/2, for example points on a plane with Euclidean distances), the O(n²) version with an array `best[v]` and no heap is faster and avoids building the edge list at all.

        ### Why they are correct: cut and cycle properties
        - **Cut property:** split the vertices into two sides; a minimum-weight edge crossing the split belongs to some MST. Kruskal's edge joins two components, which is a cut, and it is the lightest one crossing it.
        - **Cycle property:** if an edge is strictly the heaviest on some cycle, no MST contains it, because swapping it for another cycle edge would be cheaper.

        These two facts answer most "is this edge in the MST?" questions without building anything.

        ### Uniqueness and the second-best MST
        All MSTs have the same multiset of edge weights. The MST is unique iff, for every non-tree edge (u, v, w), every edge on the tree path from u to v is strictly lighter than w. During Kruskal you can test this cheaply: process edges in groups of equal weight; first count the edges in the group whose ends are in different components (*candidates*), then union them and count how many actually merged. If candidates > merges, two edges of the same weight compete and another MST exists.

        The **second-best** spanning tree differs from an MST by one swap. For each non-tree edge (u, v, w), adding it creates a cycle; removing the heaviest tree edge on that cycle gives a tree of weight `MST + w − maxOnPath(u, v)`. Answer the path-maximum queries with binary lifting (stored maximum per jump), O((n + m) log n) in total. If the task wants a *strictly* larger weight, also store the second-largest distinct value per jump, and use it when the maximum equals w.

        ### Forced edges and modified Kruskal
        "Edges listed as existing cables must stay": unite them first and add their cost, then run Kruskal on the rest. If two forced edges already close a cycle, no spanning tree contains them all. The same pattern handles "pick exactly k edges of colour red" with a binary-searched penalty added to red edges (Aliens trick), which is a mastery idea.

        ### Bottleneck paths
        The path in an MST between u and v has the smallest possible maximum edge among all u-v paths (the **minimax** path). So "what's the lowest bridge-height limit that still lets a truck from city u reach city v" is "maximum edge on the MST path" (with a maximum spanning tree for "maximise the minimum"). Many queries can be answered offline: sort queries by limit and add edges in weight order with a DSU, or build a Kruskal reconstruction tree (covered in a later topic).

        ### Boruvka at a glance
        Each round, every component finds its cheapest edge to another component, and all those edges are added. The number of components at least halves, so there are O(log n) rounds. It shines when edges are implicit and you can find "cheapest edge out of a component" with a data structure, for example the XOR-MST (weights `a[i] ^ a[j]`, found with a binary trie) or MSTs on complete graphs defined by a formula.

        ### Worked example
        ```cpp
        vector<array<int,3>> e = {{1,0,1},{4,0,2},{3,1,2},{2,1,3},{5,2,3},{7,3,4},{6,2,4}};
        // Kruskal takes weights 1, 2, 3, 6 → total 12; 4 and 5 close cycles; 7 is never needed
        ```

        Use it when: the task asks to connect everything as cheaply as possible, to minimise the worst link on a route, or asks which edges must, may or cannot be in an optimal network.
    """),
    interview=[
        card("Compare Kruskal and Prim. When would you pick each?",
             "Kruskal sorts edges and uses a DSU, O(m log m), simple for sparse edge lists. Prim grows one tree with a heap, O(m log n), or O(n²) without a heap, which wins for dense or complete graphs where you don't want to materialise all edges.",
             twists=["You have 5000 points and the weight is their Euclidean distance. Which do you use and why?"]),
        card("State the cut property and the cycle property.",
             "Cut: for any partition of the vertices, a lightest crossing edge belongs to some MST. Cycle: an edge that is strictly the heaviest on some cycle belongs to no MST.",
             twists=["An edge is the heaviest on a cycle but tied with another edge on it. Can it be in an MST?"], trap=True),
        card("How do you check whether the MST is unique?",
             "In Kruskal, handle equal weights as a group: count edges whose endpoints are in different components before merging, then count merges. If any group has more candidates than merges, an equal-weight swap exists.",
             twists=["If all edge weights are distinct, is the MST always unique?"]),
        card("How do you find the second-best spanning tree?",
             "Build the MST, then for every non-tree edge (u, v, w) compute MST − maxOnPath(u, v) + w using binary lifting for path maxima, and take the minimum. O((n + m) log n).",
             twists=["The problem wants the cheapest tree strictly heavier than the MST. What extra information do you store?"]),
        card("Why does the MST answer 'minimise the largest edge on a path between u and v'?",
             "If some u-v path had a smaller maximum than the MST path, the heaviest edge on the MST path could be swapped for an edge of that path, contradicting minimality. So the MST path is a minimax path.",
             twists=["Is the MST path also the shortest u-v path by total weight?"], trap=True),
    ],
    checks=[
        predict(r"""
            vector<array<int,3>> e = {{1,0,1},{4,0,2},{3,1,2},{2,1,3},{5,2,3},{7,3,4},{6,2,4}};
            int n = 5;
            vector<int> p(n); iota(p.begin(), p.end(), 0);
            auto find = [&](int x) { while (x != p[x]) x = p[x] = p[p[x]]; return x; };
            sort(e.begin(), e.end());
            long long total = 0; int used = 0;
            for (auto [w, a, b] : e) { a = find(a); b = find(b); if (a != b) { p[a] = b; total += w; used++; } }
            cout << total << " " << used << "\n";
            """, ["12 4", "13 4", "11 4", "28 7"], 0,
                "Kruskal takes weights 1, 2, 3 and 6. Edges of weight 4 and 5 would close cycles."),
        predict(r"""
            vector<array<int,3>> e = {{1,0,1},{2,1,2},{2,0,2},{3,2,3}};
            int n = 4;
            vector<int> p(n); iota(p.begin(), p.end(), 0);
            auto find = [&](int x) { while (x != p[x]) x = p[x] = p[p[x]]; return x; };
            sort(e.begin(), e.end());
            long long total = 0; bool unique = true;
            for (size_t i = 0; i < e.size();) {
                size_t j = i; int cand = 0, merged = 0;
                while (j < e.size() && e[j][0] == e[i][0]) { if (find(e[j][1]) != find(e[j][2])) cand++; j++; }
                for (size_t k = i; k < j; k++) {
                    int a = find(e[k][1]), b = find(e[k][2]);
                    if (a != b) { p[a] = b; merged++; total += e[k][0]; }
                }
                if (cand > merged) unique = false;
                i = j;
            }
            cout << total << " " << (unique ? "UNIQUE" : "NOT UNIQUE") << "\n";
            """, ["6 NOT UNIQUE", "6 UNIQUE", "8 NOT UNIQUE", "5 UNIQUE"], 0,
                "Both weight-2 edges are candidates but only one can be used, so either gives an MST of weight 6."),
        predict(r"""
            vector<array<int,3>> e = {{1,0,1},{4,0,2},{3,1,2},{2,1,3},{5,2,3},{7,3,4},{6,2,4}};
            int n = 5;
            vector<int> p(n); iota(p.begin(), p.end(), 0);
            auto find = [&](int x) { while (x != p[x]) x = p[x] = p[p[x]]; return x; };
            long long total = 4; p[find(0)] = find(2);      // forced: the existing cable 0-2 of cost 4
            sort(e.begin(), e.end());
            for (auto [w, a, b] : e) { a = find(a); b = find(b); if (a != b) { p[a] = b; total += w; } }
            cout << total << "\n";
            """, ["13", "12", "16", "17"], 0,
                "With 0-2 forced, Kruskal adds 1 (0-1), 2 (1-3) and 6 (2-4); 3 (1-2) now closes a cycle. 4 + 1 + 2 + 6 = 13."),
        predict(r"""
            // smallest possible 'worst road' on a route from 0 to 4
            vector<array<int,3>> e = {{1,0,1},{4,0,2},{3,1,2},{2,1,3},{5,2,3},{7,3,4},{6,2,4}};
            vector<int> p(5); iota(p.begin(), p.end(), 0);
            auto find = [&](int x) { while (x != p[x]) x = p[x] = p[p[x]]; return x; };
            sort(e.begin(), e.end());
            for (auto [w, a, b] : e) {
                a = find(a); b = find(b);
                if (a != b) p[a] = b;
                if (find(0) == find(4)) { cout << w << "\n"; break; }
            }
            """, ["6", "7", "12", "3"], 0,
                "Adding edges in weight order, 0 and 4 first join when the 6-edge arrives. That is the max edge on their MST path."),
        predict(r"""
            // Prim, O(n^2), on a dense matrix (0 = no edge)
            int n = 4;
            int w[4][4] = {{0, 2, 9, 4}, {2, 0, 3, 8}, {9, 3, 0, 1}, {4, 8, 1, 0}};
            vector<int> best(n, INT_MAX); vector<char> in(n, 0);
            best[0] = 0; long long total = 0;
            for (int it = 0; it < n; it++) {
                int v = -1;
                for (int i = 0; i < n; i++) if (!in[i] && (v == -1 || best[i] < best[v])) v = i;
                in[v] = 1; total += best[v];
                for (int u = 0; u < n; u++) if (!in[u] && w[v][u] && w[v][u] < best[u]) best[u] = w[v][u];
            }
            cout << total << "\n";
            """, ["6", "7", "10", "15"], 0,
                "Prim picks 0-1 (2), then 1-2 (3), then 2-3 (1): total 6."),
        fill("Fill in the Kruskal test so only edges joining different components are taken (prints `12`).", r"""
            vector<array<int,3>> e = {{1,0,1},{4,0,2},{3,1,2},{2,1,3},{5,2,3},{7,3,4},{6,2,4}};
            vector<int> p(5); iota(p.begin(), p.end(), 0);
            auto find = [&](int x) { while (x != p[x]) x = p[x] = p[p[x]]; return x; };
            sort(e.begin(), e.end());
            long long total = 0;
            for (auto [w, a, b] : e) {
                int ra = find(a), rb = find(b);
                if (____) { p[ra] = rb; total += w; }
            }
            cout << total << "\n";
            """, ["ra != rb", "a != b", "ra == rb", "p[a] != p[b]"], 0,
             "Compare roots, not raw vertices. `a != b` takes every edge (28); comparing parents without find misses merged components.",
             expect="12"),
        review("An AI says this builds a minimum spanning tree for a road network. What's wrong?", r"""
            // run Dijkstra from city 0, then keep the parent edge of each city
            dijkstra(0);                       // fills par[v] and the edge weight pw[v]
            long long cost = 0;
            for (int v = 1; v < n; v++) cost += pw[v];
            cout << cost << "\n";
            """, ["It builds a shortest-path tree, which minimises distances from 0, not the total edge weight",
                  "Line 4 should start at v = 0", "Dijkstra can't produce parents", "Nothing is wrong; the two trees are always equal"], 0,
               "Triangle 0-1 (5), 0-2 (5), 1-2 (1): the shortest-path tree costs 10, the MST costs 6."),
        review("An AI's Kruskal passes small tests but gets TLE when n = m = 2·10⁵ and the edges form a long chain. Which line?", r"""
            int find(int x) { return p[x] == x ? x : find(p[x]); }
            void unite(int a, int b) { p[find(a)] = find(b); }
            // edges sorted by weight; for each: if (find(a) != find(b)) unite(a, b), add w
            """, ["Line 1: no path compression and no union by size, so trees degenerate into chains with O(n) finds",
                  "Line 2: unite must return bool", "The sort is too slow", "Nothing is wrong"], 0,
               "Without either optimisation, a chain makes each find walk the whole set; this is O(nm) and can also overflow the stack in recursion."),
        scenario("A telecom company has the cheapest fibre layout (an MST) and the regulator asks for the cheapest backup layout that differs from it in at least one link. n = 10⁵, m = 2·10⁵. What do you compute?",
                 ["Second-best MST: for each non-tree edge, add it and drop the max edge on its tree path; take the minimum, using binary lifting",
                  "Run Kruskal again from a different start vertex", "Remove each tree edge and rerun Kruskal (n Kruskal runs)", "The maximum spanning tree"], 0,
                 "One swap is enough to reach the second-best tree, and binary lifting answers each path maximum in O(log n)."),
        concept("Edge e is strictly the heaviest edge on some cycle. What follows?",
                ["e is in no MST", "e is in every MST", "e is in some MST", "Nothing can be concluded"], 0,
                "Cycle property: replacing e by a lighter edge on the cycle keeps the graph connected and lowers the total."),
        concept("All edge weights are distinct. How many MSTs are there?",
                ["Exactly one", "At least two", "It depends on n", "It depends on whether the graph is planar"], 0,
                "With distinct weights there is never an equal-weight swap, so the MST is unique."),
        order("Put Kruskal in order (prints `8`).", [
            "vector<array<int,3>> e = {{3,0,1},{1,1,2},{2,0,2},{5,2,3}};",
            "vector<int> p(4); iota(p.begin(), p.end(), 0);",
            "auto find = [&](int x) { while (x != p[x]) x = p[x] = p[p[x]]; return x; };",
            "sort(e.begin(), e.end());",
            "long long total = 0;",
            "for (auto [w, a, b] : e) { a = find(a); b = find(b); if (a != b) { p[a] = b; total += w; } }",
            "cout << total << \"\\n\";",
        ], "Edges, DSU, find, sort, then scan in weight order and print. The 3-edge closes a cycle, so the total is 1 + 2 + 5.", expect="8"),
    ],
    hook=hook(
        "Laying gas pipes between colony houses: always lay the cheapest pipe that joins two houses not yet on the same network. You never regret a cheap pipe, and you never need a pipe that only closes a loop.",
        "Cheapest edge joining two different components; MST paths also minimise the worst edge.",
    ),
))

TOPICS.append(topic(
    "cp-gr-dag", "DAGs, topological order and DP on DAGs", "core", 3, 4, 22,
    covers=[
        "Topological sort with Kahn's algorithm and with DFS (reverse postorder)",
        "Longest and shortest paths in DAGs",
        "Counting paths in DAGs",
        "Lexicographically smallest topological order",
        "Detecting cycles with either method",
        "DAG DP as the shape of every DP",
    ],
    brief=md(r"""
        - A **topological order** lists vertices so every edge goes forward. It exists iff the directed graph has no cycle (is a **DAG**).
        - **Kahn:** queue every vertex of in-degree 0; pop, append, decrement neighbours' in-degrees, push those that hit 0. O(n + m). If fewer than n vertices come out, there is a cycle.
        - **DFS:** append a vertex when it *finishes*; the reversed list is a topological order.
        - In topological order, **longest and shortest paths** are one pass of DP, O(n + m), even with negative weights. (Longest path in a general graph is NP-hard.)
        - **Counting paths:** `ways[u] += ways[v]` in order, usually mod 10⁹ + 7.
        - **Lexicographically smallest order:** Kahn with a min-heap, O((n + m) log n).
        - Every DP is a DAG of states; the recurrence's evaluation order is a topological order.
        - **Trap:** "put vertex 1 as early as possible" is not the smallest-lexicographic order.
    """),
    deep=md(r"""
        ### Kahn's algorithm
        ```cpp
        vector<int> indeg(n, 0);
        for (int v = 0; v < n; v++) for (int u : g[v]) indeg[u]++;
        queue<int> q;
        for (int v = 0; v < n; v++) if (indeg[v] == 0) q.push(v);
        vector<int> order;
        while (!q.empty()) {
            int v = q.front(); q.pop();
            order.push_back(v);
            for (int u : g[v]) if (--indeg[u] == 0) q.push(u);
        }
        bool hasCycle = (int)order.size() < n;
        ```

        Vertices on a cycle never reach in-degree 0, so they never come out. That makes Kahn both a sorter and a cycle detector, with no recursion.

        ### DFS order
        Run DFS from every unvisited vertex and push each vertex onto a list when all its descendants are done. Reverse the list. An edge v → u always has u finished before v (or u is still on the stack, which means a cycle; see the cycles topic for the three-colour test). DFS order is handy when you already need a DFS for something else, such as SCCs.

        ### Shortest and longest paths
        Process vertices in topological order and relax outgoing edges. Because no edge goes backwards, every vertex's value is final when you reach it, so negative weights are fine and "longest" is as easy as "shortest":

        ```cpp
        vector<long long> best(n, LLONG_MIN);
        best[s] = 0;
        for (int v : order) if (best[v] != LLONG_MIN)
            for (auto [u, w] : wg[v]) best[u] = max(best[u], best[v] + w);
        ```

        Classic disguises: the minimum number of semesters for a course plan (longest path counted in vertices, i.e. the level of each course), the critical path of a project schedule, the longest chain of boxes that fit inside each other (sort, then a DAG of "fits into").

        ### Counting paths
        `ways[s] = 1`, then in order `ways[u] = (ways[u] + ways[v]) % MOD` for every edge v → u. The same skeleton counts paths through a grid with blocked cells, ways to reach a score, or the number of shortest paths once you keep only edges that lie on some shortest path (that subgraph is a DAG when weights are positive).

        ### Lexicographically smallest order
        Replace the queue with a min-heap: among all vertices that are currently free, always output the smallest.

        ```cpp
        priority_queue<int, vector<int>, greater<int>> pq;
        ```

        A twist that catches people: "output an order where vertex 1 is as early as possible, then vertex 2 as early as possible, and so on". The smallest lexicographic order does *not* do this. Example: edges 3 → 1, and vertex 2 is free. The min-heap outputs `2 3 1`, but `3 1 2` puts 1 earlier. The fix is to reverse every edge, run Kahn with a **max**-heap, and reverse the output: deciding the *last* position greedily with the largest label pushes small labels as early as possible.

        ### Detecting cycles
        Kahn: fewer than n vertices output. DFS: an edge to a vertex that is still on the recursion stack (grey). Use whichever you are already writing.

        ### Every DP is a DAG
        A DP state is a vertex, a transition is an edge, and "compute dp in an order where dependencies come first" is exactly a topological order. That view helps in three ways:
        - When the state graph is not obviously ordered (for example dp over vertices of an arbitrary DAG), compute a topological order explicitly or use memoised DFS.
        - If the "state graph" has a cycle, plain DP is wrong; you need shortest paths (Dijkstra/Bellman-Ford) on the states instead.
        - Counting, min, max and probability recurrences all use the same pass; only the combine operation changes.

        ### Worked example
        ```cpp
        // edges: 5→2, 5→0, 4→0, 4→1, 2→3, 3→1
        // Kahn with a FIFO queue:   4 5 2 0 3 1
        // Kahn with a min-heap:     4 5 0 2 3 1
        ```

        Use it when: there are dependencies (tasks, prerequisites, build steps), a "process in an order where everything before is done" requirement, or a DP over a directed acyclic structure.
    """),
    interview=[
        card("How does Kahn's algorithm detect a cycle?",
             "Vertices on a cycle always keep at least one incoming edge from the cycle, so their in-degree never reaches 0 and they are never output. If the output has fewer than n vertices, the graph has a cycle.",
             twists=["Can Kahn tell you which vertices are on the cycle? What exactly is left over?"]),
        card("Why is the longest path easy in a DAG but hard in general?",
             "In a DAG, a topological order lets you finalise each vertex before using it, so one O(n + m) DP pass works. In general graphs, the longest simple path is NP-hard (it contains Hamiltonian path).",
             twists=["Can you find the longest path by negating weights and running Dijkstra?"], trap=True),
        card("How do you get the lexicographically smallest topological order?",
             "Kahn's algorithm with a min-heap instead of a queue: always output the smallest vertex currently with in-degree 0. O((n + m) log n).",
             twists=["Now the task wants vertex 1 as early as possible, then 2, and so on. Is the same order correct?"], trap=True),
        card("How many paths go from s to t in a DAG?",
             "Set ways[s] = 1 and, in topological order, add ways[v] to ways[u] for each edge v → u. ways[t] is the answer, usually mod a prime because it grows exponentially.",
             twists=["Why can't you count paths this way in a graph with a cycle?"]),
        card("What's the minimum number of semesters for a course plan if you can take any number of courses per semester?",
             "The length (in vertices) of the longest path in the prerequisite DAG. Compute level[u] = max(level[v] + 1) over prerequisites in topological order; Kahn processed layer by layer gives the same answer.",
             twists=["What changes if at most k courses fit in a semester?"]),
    ],
    checks=[
        predict(r"""
            int n = 6;
            vector<vector<int>> g(n);
            g[5] = {2, 0}; g[4] = {0, 1}; g[2] = {3}; g[3] = {1};
            vector<int> indeg(n, 0);
            for (int v = 0; v < n; v++) for (int u : g[v]) indeg[u]++;
            queue<int> q;
            for (int v = 0; v < n; v++) if (indeg[v] == 0) q.push(v);
            while (!q.empty()) {
                int v = q.front(); q.pop();
                cout << v << " ";
                for (int u : g[v]) if (--indeg[u] == 0) q.push(u);
            }
            cout << "\n";
            """, ["4 5 2 0 3 1", "4 5 0 2 3 1", "5 4 2 3 0 1", "4 0 5 2 3 1"], 0,
                "4 and 5 start free. Popping 5 frees 2, then 0 (in adjacency order), and the rest follow."),
        predict(r"""
            int n = 6;
            vector<vector<int>> g(n);
            g[5] = {2, 0}; g[4] = {0, 1}; g[2] = {3}; g[3] = {1};
            vector<int> indeg(n, 0);
            for (int v = 0; v < n; v++) for (int u : g[v]) indeg[u]++;
            priority_queue<int, vector<int>, greater<int>> pq;
            for (int v = 0; v < n; v++) if (indeg[v] == 0) pq.push(v);
            while (!pq.empty()) {
                int v = pq.top(); pq.pop();
                cout << v << " ";
                for (int u : g[v]) if (--indeg[u] == 0) pq.push(u);
            }
            cout << "\n";
            """, ["4 5 0 2 3 1", "4 5 2 0 3 1", "0 1 2 3 4 5", "4 0 5 2 3 1"], 0,
                "The min-heap always outputs the smallest free vertex. After 4 and 5, both 0 and 2 are free, and 0 goes first."),
        predict(r"""
            // longest weighted path from 0 in a DAG (vertices already in topological order 0..4)
            int n = 5;
            vector<vector<pair<int,int>>> g(n);
            g[0] = {{1, 3}, {2, 2}}; g[1] = {{3, 4}}; g[2] = {{3, 6}, {4, 1}}; g[3] = {{4, 2}};
            vector<long long> best(n, LLONG_MIN); best[0] = 0;
            for (int v = 0; v < n; v++) if (best[v] != LLONG_MIN)
                for (auto [u, w] : g[v]) best[u] = max(best[u], best[v] + w);
            cout << best[4] << "\n";
            """, ["10", "9", "3", "7"], 0,
                "0→2→3→4 gives 2 + 6 + 2 = 10, beating 0→1→3→4 (9) and 0→2→4 (3)."),
        predict(r"""
            const long long MOD = 1e9 + 7;
            int n = 5;
            vector<vector<int>> g(n);
            g[0] = {1, 2}; g[1] = {2, 3}; g[2] = {3, 4}; g[3] = {4};
            vector<long long> ways(n, 0); ways[0] = 1;
            for (int v = 0; v < n; v++) for (int u : g[v]) ways[u] = (ways[u] + ways[v]) % MOD;
            cout << ways[4] << "\n";
            """, ["5", "4", "3", "8"], 0,
                "ways: 1, 1, 2, 3, 5. Each vertex adds the counts of its predecessors, Fibonacci-style."),
        predict(r"""
            int n = 4;
            vector<vector<int>> g(n);
            g[0] = {1}; g[1] = {2}; g[2] = {1, 3};
            vector<int> indeg(n, 0);
            for (int v = 0; v < n; v++) for (int u : g[v]) indeg[u]++;
            queue<int> q;
            for (int v = 0; v < n; v++) if (indeg[v] == 0) q.push(v);
            int out = 0;
            while (!q.empty()) { int v = q.front(); q.pop(); out++; for (int u : g[v]) if (--indeg[u] == 0) q.push(u); }
            cout << out << " " << (out < n ? "cycle" : "dag") << "\n";
            """, ["1 cycle", "4 dag", "2 cycle", "0 cycle"], 0,
                "Only 0 starts free. Vertex 1 still has the edge from 2, which is on the 1-2 cycle, so 1, 2 and 3 never come out."),
        predict(r"""
            int n = 4;
            vector<vector<int>> g(n);
            g[0] = {1, 2}; g[1] = {3}; g[2] = {3};
            vector<char> seen(n, 0); vector<int> post;
            function<void(int)> dfs = [&](int v) {
                seen[v] = 1;
                for (int u : g[v]) if (!seen[u]) dfs(u);
                post.push_back(v);
            };
            for (int v = 0; v < n; v++) if (!seen[v]) dfs(v);
            reverse(post.begin(), post.end());
            for (int v : post) cout << v << " ";
            cout << "\n";
            """, ["0 2 1 3", "0 1 2 3", "3 1 2 0", "0 1 3 2"], 0,
                "Finish order is 3, 1, 2, 0. Reversed: 0 2 1 3, which is a valid topological order."),
        fill("Fill in the container so Kahn returns the lexicographically smallest order (prints `0 2 1`).", r"""
            vector<vector<int>> g(3);
            g[2] = {1};
            vector<int> indeg(3, 0);
            for (int v = 0; v < 3; v++) for (int u : g[v]) indeg[u]++;
            ____ pq;
            for (int v = 0; v < 3; v++) if (indeg[v] == 0) pq.push(v);
            while (!pq.empty()) {
                int v = pq.top(); pq.pop();
                cout << v << (pq.empty() && v == 1 ? "\n" : " ");
                for (int u : g[v]) if (--indeg[u] == 0) pq.push(u);
            }
            """, ["priority_queue<int, vector<int>, greater<int>>", "priority_queue<int>", "stack<int>"], 0,
             "A plain priority_queue is a max-heap and would output 2 first. `greater<int>` makes it a min-heap.",
             expect="0 2 1"),
        review("An AI counts the paths from 0 to n − 1 in a DAG with n = 10⁵. It's right on samples but TLEs. Which line?", r"""
            long long countPaths(int v) {
                if (v == n - 1) return 1;
                long long total = 0;
                for (int u : g[v]) total = (total + countPaths(u)) % MOD;
                return total;
            }
            """, ["Line 4: no memo, so shared sub-paths are recounted and the work is exponential", "Line 2: should return 0",
                  "Line 4: the modulo is in the wrong place", "Nothing is wrong"], 0,
               "A ladder-shaped DAG has 2^(n/2) paths and this recursion visits each one. Memoise ways[v] or use the topological pass."),
        review("An AI's DFS topological sort outputs an order where some edges go backwards. Which line is wrong?", r"""
            void dfs(int v) {
                seen[v] = 1;
                order.push_back(v);
                for (int u : g[v]) if (!seen[u]) dfs(u);
            }
            // for every unseen v: dfs(v); then print order as is
            """, ["Line 3: a vertex must be appended after its descendants (postorder), then the list reversed",
                  "Line 2: seen should be set after the loop", "Line 4: it must also visit seen vertices", "Nothing is wrong; preorder is a topological order"], 0,
               "Preorder fails: with edges 0→2, 1→2 and start 0, it prints 0 2 1, and 1→2 goes backwards."),
        scenario("A university's course planner has 10⁵ courses and prerequisite pairs; students may take any number of courses per semester. The dean asks for the fewest semesters to finish everything. What do you compute?",
                 ["The longest path (in courses) in the prerequisite DAG, via Kahn layers or DP in topological order",
                  "The shortest path from the first course", "The number of connected components", "A minimum spanning tree of the prerequisites"], 0,
                 "A course's semester is 1 + the latest semester among its prerequisites, so the answer is the depth of the deepest chain."),
        concept("Edges: 3 → 1, and vertex 2 has no edges. The task asks to place 1 as early as possible, then 2. Which order is correct?",
                ["3 1 2", "2 3 1", "1 2 3", "1 3 2"], 0,
                "1 needs 3 first, so the earliest 1 can be is position 2 (order 3 1 2). The lexicographically smallest order, 2 3 1, puts 1 last."),
        order("Put Kahn's algorithm in order (prints `0 1 2`).", [
            "vector<vector<int>> g = {{1, 2}, {2}, {}};",
            "vector<int> indeg(3, 0);",
            "for (int v = 0; v < 3; v++) for (int u : g[v]) indeg[u]++;",
            "queue<int> q; for (int v = 0; v < 3; v++) if (indeg[v] == 0) q.push(v);",
            "while (!q.empty()) {",
            "    int v = q.front(); q.pop(); cout << v << (v == 2 ? \"\\n\" : \" \");",
            "    for (int u : g[v]) if (--indeg[u] == 0) q.push(u);",
            "}",
        ], "Count in-degrees before seeding the queue; then pop, print, and release neighbours.", expect="0 1 2"),
    ],
    hook=hook(
        "Getting dressed is a topological sort: socks before shoes, shirt before tie, and you can only put on something whose 'before' items are already on. A cycle would be 'shoes before socks before shoes': you'd never leave home.",
        "Free vertices first; finish order reversed; DP in that order handles any weights.",
    ),
))

TOPICS.append(topic(
    "cp-gr-scc", "Strongly connected components and 2-SAT", "interview", 2, 6, 35,
    covers=[
        "Tarjan's and Kosaraju's SCC algorithms",
        "The condensation DAG (sources, sinks, DP over components)",
        "2-SAT with implication graphs",
        "Reading a 2-SAT assignment from component order",
        "Bridges and articulation points with low-link values",
        "Biconnected components (2-edge and 2-vertex) and the block-cut tree",
    ],
    brief=md(r"""
        - A **strongly connected component (SCC)** is a maximal set where every vertex reaches every other.
        - **Tarjan:** one DFS with `tin`, `low` and a stack; when `low[v] == tin[v]`, pop an SCC. **Kosaraju:** DFS for finish order, then DFS on the reversed graph in decreasing finish time. Both O(n + m).
        - Shrinking each SCC to a vertex gives the **condensation**, always a DAG. Tarjan numbers SCCs in reverse topological order.
        - **2-SAT:** literal nodes `x`, `¬x`; clause `(a ∨ b)` adds `¬a → b` and `¬b → a`. Unsatisfiable iff some `x` and `¬x` share an SCC.
        - Assignment with Tarjan ids: `x = true` iff `comp[x] < comp[¬x]`.
        - Undirected: tree edge v-u is a **bridge** iff `low[u] > tin[v]`; v is an **articulation point** iff some child has `low[u] >= tin[v]` (root: two or more children).
        - **Trap:** skip the parent *edge id*, not the parent vertex, or doubled edges become fake bridges.
    """),
    deep=md(r"""
        ### Tarjan's algorithm
        `tin[v]` is the DFS entry time; `low[v]` is the smallest entry time reachable from v's subtree using tree edges plus one edge to a vertex still on the stack.

        ```cpp
        vector<int> tin(n, -1), low(n), comp(n, -1), st;
        vector<char> on(n, 0);
        int timer = 0, nc = 0;
        function<void(int)> dfs = [&](int v) {
            tin[v] = low[v] = timer++; st.push_back(v); on[v] = 1;
            for (int u : g[v]) {
                if (tin[u] == -1) { dfs(u); low[v] = min(low[v], low[u]); }
                else if (on[u]) low[v] = min(low[v], tin[u]);   // only vertices still on the stack
            }
            if (low[v] == tin[v]) {                              // v is the root of an SCC
                int u;
                do { u = st.back(); st.pop_back(); on[u] = 0; comp[u] = nc; } while (u != v);
                nc++;
            }
        };
        for (int v = 0; v < n; v++) if (tin[v] == -1) dfs(v);
        ```

        The `on[u]` test is essential: an edge to a finished vertex in an *earlier* SCC is a cross edge and must not lower `low`. The first SCC completed has no edges to unfinished SCCs, so it is a sink; ids come out in **reverse topological order**. For n near 10⁶, recursion depth is a risk; write it iteratively or use Kosaraju with explicit stacks.

        ### Kosaraju's algorithm
        1. DFS the graph and record vertices by finish time.
        2. On the reversed graph, start DFS from vertices in decreasing finish time; each DFS collects one SCC.

        It needs the reversed graph (twice the memory) but is easy to write without low-links, and it numbers SCCs in topological order.

        ### The condensation
        Map each edge a → b with `comp[a] != comp[b]` to an edge between components. The result is a DAG, so everything from the DAG topic applies: longest paths with vertex weights equal to SCC sizes, counting reachable components, DP over components. A classic question: how many one-way roads must be added to make the whole city strongly connected? If there is one SCC, zero; otherwise `max(#sources, #sinks)` of the condensation.

        ### 2-SAT
        Each boolean variable has two literal nodes. A clause `(a ∨ b)` is equivalent to `¬a → b` and `¬b → a`. Constraints translate as:
        - "a must be true": `(a ∨ a)`, i.e. the edge `¬a → a`.
        - "exactly one of a, b": `(a ∨ b)` and `(¬a ∨ ¬b)`.
        - "a implies b": `(¬a ∨ b)`.

        If x and ¬x are in the same SCC, each forces the other, so the formula is unsatisfiable. Otherwise, set x to whichever literal comes **later** in topological order of the condensation: with Tarjan ids, `x = comp[x] < comp[¬x]`; with Kosaraju ids, `x = comp[x] > comp[¬x]`. Choosing the later literal never forces anything false, which is why the rule works.

        ```cpp
        auto node = [&](int x, bool val) { return 2 * x + (val ? 0 : 1); };   // "x == val"
        auto clause = [&](int a, bool va, int b, bool vb) {                    // (a == va) or (b == vb)
            g[node(a, !va)].push_back(node(b, vb));
            g[node(b, !vb)].push_back(node(a, va));
        };
        ```

        Typical stories: choose one of two time slots for each exam with no clashes, orient switches so lamps meet rules, place each flag at one of two spots without two flags too close. 3-SAT is NP-complete, so if a clause has three free literals, look for structure instead.

        ### Bridges and articulation points
        In an undirected DFS, every non-tree edge goes to an ancestor (a back edge). Define `low[v]` as the smallest `tin` reachable from v's subtree using one back edge.

        ```cpp
        // g[v] holds {neighbour, edge id}
        function<void(int,int)> dfs = [&](int v, int pe) {
            tin[v] = low[v] = timer++;
            int children = 0;
            for (auto [u, id] : g[v]) {
                if (id == pe) continue;                         // skip only the edge we came by
                if (tin[u] != -1) low[v] = min(low[v], tin[u]);
                else {
                    dfs(u, id); children++;
                    low[v] = min(low[v], low[u]);
                    if (low[u] > tin[v]) { /* edge id is a bridge */ }
                    if (pe != -1 && low[u] >= tin[v]) cut[v] = 1;
                }
            }
            if (pe == -1 && children > 1) cut[v] = 1;
        };
        ```

        `low[u] > tin[v]`: nothing below u climbs back to v or above, so removing v-u disconnects u's subtree. `low[u] >= tin[v]`: nothing below u climbs *above* v, so removing v cuts that subtree off. The root is special because it has no "above"; it is a cut vertex iff it has at least two DFS children. Skipping the parent vertex instead of the parent edge breaks on multi-edges: two cables between the same towers are not a bridge.

        ### Biconnected components
        - **2-edge-connected components:** delete the bridges; the remaining connected components are the answer. Shrinking them gives the **bridge tree**, a tree, so path questions about "which bridges must I cross" become tree questions.
        - **2-vertex-connected components (blocks):** push edges on a stack during the DFS; when `low[u] >= tin[v]` for a tree edge v-u, pop edges down to v-u to form one block. Blocks share articulation points. The **block-cut tree** joins each block to its cut vertices, and questions like "which junctions must every route from s to t pass through" become path queries on it.

        Use it when: a directed graph has cycles you want to collapse, a problem is a set of two-choice constraints, or a network question asks about single points or links of failure.
    """),
    interview=[
        card("What does Tarjan's `low` value mean, and why must you check `on[u]`?",
             "low[v] is the smallest entry time reachable from v's DFS subtree using tree edges plus one edge to a vertex still on the stack. Vertices off the stack belong to already-completed SCCs; edges to them are cross edges and must not merge components.",
             twists=["What goes wrong if you update low through an edge to a finished SCC?"]),
        card("How do you turn a set of two-choice constraints into 2-SAT?",
             "Make nodes x and ¬x per variable. Each clause (a ∨ b) adds implications ¬a → b and ¬b → a. Run SCC; unsatisfiable iff x and ¬x share an SCC; otherwise pick the literal later in topological order.",
             twists=["How do you encode 'exactly one of a and b'?", "How do you force a variable to be true?"]),
        card("Given SCC ids from Tarjan, how do you read the 2-SAT assignment?",
             "Tarjan assigns ids in reverse topological order, so the literal with the smaller id is later in topological order. Set x = true iff comp[x] < comp[¬x]. With Kosaraju (topological ids) the comparison flips.",
             twists=["Why is choosing the literal that comes later in topological order always safe?"], trap=True),
        card("What's the minimum number of directed edges to add to make a graph strongly connected?",
             "Condense SCCs. If there's only one, 0. Otherwise max(number of source components, number of sink components).",
             twists=["The graph is a single vertex with no edges. What's the answer?"], trap=True),
        card("How do you find bridges and articulation points?",
             "One DFS with tin and low. Tree edge v-u is a bridge iff low[u] > tin[v]. A non-root v is an articulation point iff some child u has low[u] >= tin[v]; the root iff it has two or more DFS children.",
             twists=["Why is the root a special case for articulation points but not for bridges?",
                     "Your bridge finder reports a doubled cable as a bridge. What did you skip wrongly?"]),
    ],
    checks=[
        predict(r"""
            int n = 8;
            vector<vector<int>> g(n);
            g[0] = {1}; g[1] = {2}; g[2] = {0, 3}; g[3] = {4}; g[4] = {5}; g[5] = {3}; g[6] = {5, 7}; g[7] = {6};
            vector<int> tin(n, -1), low(n), comp(n, -1), st; vector<char> on(n, 0);
            int timer = 0, nc = 0;
            function<void(int)> dfs = [&](int v) {
                tin[v] = low[v] = timer++; st.push_back(v); on[v] = 1;
                for (int u : g[v]) {
                    if (tin[u] == -1) { dfs(u); low[v] = min(low[v], low[u]); }
                    else if (on[u]) low[v] = min(low[v], tin[u]);
                }
                if (low[v] == tin[v]) { int u; do { u = st.back(); st.pop_back(); on[u] = 0; comp[u] = nc; } while (u != v); nc++; }
            };
            for (int v = 0; v < n; v++) if (tin[v] == -1) dfs(v);
            cout << nc << " " << comp[3] << " " << comp[0] << "\n";
            """, ["3 0 1", "3 1 0", "2 0 1", "8 3 0"], 0,
                "SCCs: {0,1,2}, {3,4,5}, {6,7}. Tarjan finishes the sink {3,4,5} first (id 0), then {0,1,2} (id 1)."),
        predict(r"""
            // condensation of the same graph: count source and sink components
            int n = 8;
            vector<vector<int>> g(n);
            g[0] = {1}; g[1] = {2}; g[2] = {0, 3}; g[3] = {4}; g[4] = {5}; g[5] = {3}; g[6] = {5, 7}; g[7] = {6};
            vector<int> comp = {1, 1, 1, 0, 0, 0, 2, 2};      // SCC ids from Tarjan
            int nc = 3;
            vector<int> in(nc, 0), out(nc, 0);
            for (int v = 0; v < n; v++) for (int u : g[v]) if (comp[v] != comp[u]) { out[comp[v]]++; in[comp[u]]++; }
            int sources = 0, sinks = 0;
            for (int c = 0; c < nc; c++) { sources += in[c] == 0; sinks += out[c] == 0; }
            cout << sources << " " << sinks << " " << max(sources, sinks) << "\n";
            """, ["2 1 2", "1 2 2", "2 1 1", "1 1 1"], 0,
                "{0,1,2} and {6,7} both point into {3,4,5}: two sources, one sink, so two new edges make it strongly connected."),
        predict(r"""
            int nv = 3, n = 2 * nv;
            vector<vector<int>> g(n);
            auto lit = [&](int x, bool val) { return 2 * x + (val ? 0 : 1); };
            auto clause = [&](int a, bool va, int b, bool vb) {
                g[lit(a, !va)].push_back(lit(b, vb));
                g[lit(b, !vb)].push_back(lit(a, va));
            };
            clause(0, true, 1, true); clause(0, false, 1, true); clause(1, false, 2, true);
            vector<int> tin(n, -1), low(n), comp(n, -1), st; vector<char> on(n, 0);
            int timer = 0, nc = 0;
            function<void(int)> dfs = [&](int v) {
                tin[v] = low[v] = timer++; st.push_back(v); on[v] = 1;
                for (int u : g[v]) {
                    if (tin[u] == -1) { dfs(u); low[v] = min(low[v], low[u]); }
                    else if (on[u]) low[v] = min(low[v], tin[u]);
                }
                if (low[v] == tin[v]) { int u; do { u = st.back(); st.pop_back(); on[u] = 0; comp[u] = nc; } while (u != v); nc++; }
            };
            for (int v = 0; v < n; v++) if (tin[v] == -1) dfs(v);
            for (int x = 0; x < nv; x++) cout << (comp[2 * x] < comp[2 * x + 1]) << (x + 1 < nv ? " " : "\n");
            """, ["1 1 1", "0 1 1", "1 0 1", "1 1 0"], 0,
                "(x0 ∨ x1) and (¬x0 ∨ x1) force x1; (¬x1 ∨ x2) then forces x2. x0 is free, and the component order picks true."),
        predict(r"""
            int nv = 2, n = 2 * nv;
            vector<vector<int>> g(n);
            auto lit = [&](int x, bool val) { return 2 * x + (val ? 0 : 1); };
            auto clause = [&](int a, bool va, int b, bool vb) {
                g[lit(a, !va)].push_back(lit(b, vb));
                g[lit(b, !vb)].push_back(lit(a, va));
            };
            clause(0, true, 1, true); clause(0, true, 1, false); clause(0, false, 1, true); clause(0, false, 1, false);
            vector<int> tin(n, -1), low(n), comp(n, -1), st; vector<char> on(n, 0);
            int timer = 0, nc = 0;
            function<void(int)> dfs = [&](int v) {
                tin[v] = low[v] = timer++; st.push_back(v); on[v] = 1;
                for (int u : g[v]) {
                    if (tin[u] == -1) { dfs(u); low[v] = min(low[v], low[u]); }
                    else if (on[u]) low[v] = min(low[v], tin[u]);
                }
                if (low[v] == tin[v]) { int u; do { u = st.back(); st.pop_back(); on[u] = 0; comp[u] = nc; } while (u != v); nc++; }
            };
            for (int v = 0; v < n; v++) if (tin[v] == -1) dfs(v);
            bool ok = true;
            for (int x = 0; x < nv; x++) if (comp[2 * x] == comp[2 * x + 1]) ok = false;
            cout << (ok ? "SAT" : "UNSAT") << " " << nc << "\n";
            """, ["UNSAT 1", "SAT 2", "UNSAT 2", "SAT 4"], 0,
                "The four clauses rule out every assignment of two variables, and all four literals end up in one SCC."),
        predict(r"""
            int n = 7;
            vector<pair<int,int>> E = {{0,1},{1,2},{2,0},{1,3},{3,4},{4,5},{5,3},{5,6}};
            vector<vector<pair<int,int>>> g(n);
            for (int i = 0; i < (int)E.size(); i++) { auto [a, b] = E[i]; g[a].push_back({b, i}); g[b].push_back({a, i}); }
            vector<int> tin(n, -1), low(n); int timer = 0, bridges = 0;
            vector<int> cut(n, 0);
            function<void(int,int)> dfs = [&](int v, int pe) {
                tin[v] = low[v] = timer++;
                int children = 0;
                for (auto [u, id] : g[v]) {
                    if (id == pe) continue;
                    if (tin[u] != -1) low[v] = min(low[v], tin[u]);
                    else {
                        dfs(u, id); children++;
                        low[v] = min(low[v], low[u]);
                        if (low[u] > tin[v]) bridges++;
                        if (pe != -1 && low[u] >= tin[v]) cut[v] = 1;
                    }
                }
                if (pe == -1 && children > 1) cut[v] = 1;
            };
            dfs(0, -1);
            cout << bridges << " " << accumulate(cut.begin(), cut.end(), 0) << "\n";
            """, ["2 3", "2 2", "3 3", "1 3"], 0,
                "Two triangles joined by bridge 1-3, plus the pendant edge 5-6: bridges 1-3 and 5-6; cut vertices 1, 3 and 5."),
        fill("Fill in the bridge test (prints `2`: edges 1-3 and 5-6 are the bridges).", r"""
            int n = 7;
            vector<pair<int,int>> E = {{0,1},{1,2},{2,0},{1,3},{3,4},{4,5},{5,3},{5,6}};
            vector<vector<pair<int,int>>> g(n);
            for (int i = 0; i < (int)E.size(); i++) { auto [a, b] = E[i]; g[a].push_back({b, i}); g[b].push_back({a, i}); }
            vector<int> tin(n, -1), low(n); int timer = 0, bridges = 0;
            function<void(int,int)> dfs = [&](int v, int pe) {
                tin[v] = low[v] = timer++;
                for (auto [u, id] : g[v]) {
                    if (id == pe) continue;
                    if (tin[u] != -1) low[v] = min(low[v], tin[u]);
                    else { dfs(u, id); low[v] = min(low[v], low[u]); if (____) bridges++; }
                }
            };
            dfs(0, -1);
            cout << bridges << "\n";
            """, ["low[u] > tin[v]", "low[u] >= tin[v]", "low[v] > tin[u]", "tin[u] > tin[v]"], 0,
             "Strictly greater: u's subtree can't even reach v without this edge. `>=` is the articulation-point test and also flags edges inside a cycle (3-4 here).",
             expect="2"),
        review("An AI's bridge finder says the doubled power line between towers 0 and 1 is a bridge. Which line causes it?", r"""
            void dfs(int v, int parent) {
                tin[v] = low[v] = timer++;
                for (int u : g[v]) {
                    if (u == parent) continue;
                    if (tin[u] != -1) low[v] = min(low[v], tin[u]);
                    else { dfs(u, v); low[v] = min(low[v], low[u]); if (low[u] > tin[v]) bridges.push_back({v, u}); }
                }
            }
            """, ["Line 4: it skips every edge back to the parent, including the second copy; skip only the edge id used to arrive",
                  "Line 5: should use low[u]", "Line 6: the test should be >=", "Nothing is wrong; parallel edges are bridges"], 0,
               "With two edges 0-1, removing one still leaves the other, so neither is a bridge. Track edge ids."),
        review("An AI's Tarjan SCC merges components that shouldn't be merged on some tests. Which line?", r"""
            void dfs(int v) {
                tin[v] = low[v] = timer++; st.push_back(v); on[v] = 1;
                for (int u : g[v]) {
                    if (tin[u] == -1) { dfs(u); low[v] = min(low[v], low[u]); }
                    else low[v] = min(low[v], tin[u]);
                }
                if (low[v] == tin[v]) { /* pop the stack down to v as one SCC */ }
            }
            """, ["Line 5: it lowers low through edges to finished SCCs; only vertices still on the stack may count",
                  "Line 4: should use tin[u] instead of low[u]", "Line 7: the test should be low[v] < tin[v]", "Nothing is wrong"], 0,
               "A cross edge into an earlier, completed SCC makes low[v] too small, so v's real SCC is never popped on its own and gets glued onto another."),
        scenario("Pune's traffic team makes some streets one-way and asks: can every junction still reach every other, and if not, how many new one-way links are needed at least? n = 2·10⁵.",
                 ["Find SCCs; if one SCC the answer is yes; otherwise add max(#source SCCs, #sink SCCs) links", "Count bridges in the undirected graph",
                  "Run Dijkstra from every junction", "Compute an MST of the streets"], 0,
                 "Reachability both ways is strong connectivity. The condensation DAG's sources and sinks tell you how many links fix it."),
        scenario("Each of 10⁵ exams must go in the morning or afternoon slot, and some pairs of exams can't share a slot because students take both. How do you decide if a timetable exists?",
                 ["2-SAT: per conflicting pair add clauses (a ∨ b) and (¬a ∨ ¬b) with a = 'exam is in the morning'", "Graph colouring with 3 colours",
                  "Max flow from morning to afternoon", "Sort the exams by size"], 0,
                 "'Different slots' is 'exactly one is morning'. Here it is also a bipartite check, and 2-SAT handles extra rules like 'exam 7 must be in the morning'."),
        concept("Tarjan's algorithm numbers SCCs 0, 1, 2, ... in the order they are completed. What order is that in the condensation DAG?",
                ["Reverse topological order (sinks first)", "Topological order (sources first)", "Order of SCC size", "No particular order"], 0,
                "An SCC is completed only after every SCC it can reach is completed, so the first one finished is a sink."),
        order("Put the 2-SAT clause helper in order (it prints the two implication edges of (x0 ∨ ¬x1): `1->3 2->0`).", [
            "vector<vector<int>> g(4);",
            "auto lit = [&](int x, bool val) { return 2 * x + (val ? 0 : 1); };",
            "auto clause = [&](int a, bool va, int b, bool vb) {",
            "    g[lit(a, !va)].push_back(lit(b, vb));",
            "    g[lit(b, !vb)].push_back(lit(a, va));",
            "};",
            "clause(0, true, 1, false);",
            "cout << 1 << \"->\" << g[1][0] << \" \" << 2 << \"->\" << g[2][0] << \"\\n\";",
        ], "Node 2x is 'x true' and 2x + 1 is 'x false'. (x0 ∨ ¬x1) gives ¬x0 → ¬x1 (1 → 3) and x1 → x0 (2 → 0).", expect="1->3 2->0"),
    ],
    hook=hook(
        "An SCC is a group of friends who can all pass gossip to each other through the group; the condensation is the map of which friend groups leak to which. A bridge is the one footbridge over a nala: close it and the colony splits in two.",
        "low-link finds SCCs, bridges and cut vertices; 2-SAT is SCCs on literals.",
    ),
))

TOPICS.append(topic(
    "cp-gr-trees", "Tree techniques: LCA, binary lifting and Euler tours", "interview", 3, 6, 32,
    covers=[
        "LCA with binary lifting",
        "Distances on trees through the LCA",
        "Euler tour (tin/tout) and subtree ranges",
        "LCA with RMQ on an Euler tour",
        "k-th ancestor queries",
        "Tree diameter and centre",
        "Path aggregates (max, sum) stored alongside lifting jumps",
    ],
    brief=md(r"""
        - **Binary lifting:** `up[j][v]` is v's 2ʲ-th ancestor; `up[j][v] = up[j-1][up[j-1][v]]`. O(n log n) build, O(log n) per query.
        - **LCA:** lift the deeper vertex to the same depth, then jump both while their 2ʲ-ancestors differ (high j to low); the answer is the parent.
        - **Distance:** `dep[u] + dep[v] − 2·dep[lca]` (use weighted depths for weighted trees).
        - **Euler tour:** with entry/exit times, v's subtree is the range `[tin[v], tout[v])`; subtree queries become array range queries. u is an ancestor of v iff `tin[u] ≤ tin[v] < tout[u]`.
        - **LCA via RMQ:** the shallowest vertex between two positions of a full Euler tour; O(1) per query with a sparse table.
        - **k-th ancestor:** jump by the set bits of k.
        - **Diameter:** BFS to the farthest x, then from x to the farthest y. The **centre** is the middle of that path.
        - **Trap:** in the LCA loop, j must go from high to low.
    """),
    deep=md(r"""
        ### Binary lifting
        Root the tree, compute parents and depths with a BFS or iterative DFS, then fill the table:

        ```cpp
        const int LOG = 18;                                  // 2^18 > 2·10^5
        vector<array<int, LOG>> up(n);
        // up[v][0] = parent (root's parent is root itself)
        for (int j = 1; j < LOG; j++)
            for (int v = 0; v < n; v++) up[v][j] = up[up[v][j - 1]][j - 1];
        ```

        Making the root its own parent means jumps past the root stay at the root, so no bounds checks are needed. Memory is n·LOG ints (about 14 MB for 2·10⁵), so prefer `vector<array<int, LOG>>` (one allocation, good locality) over `vector<vector<int>>`. Note the loop order: all vertices for j − 1 must be ready before j, which is why j is the outer loop.

        ### LCA
        ```cpp
        int lca(int a, int b) {
            if (dep[a] < dep[b]) swap(a, b);
            int diff = dep[a] - dep[b];
            for (int j = 0; j < LOG; j++) if (diff >> j & 1) a = up[a][j];   // same depth now
            if (a == b) return a;
            for (int j = LOG - 1; j >= 0; j--)
                if (up[a][j] != up[b][j]) { a = up[a][j]; b = up[b][j]; }
            return up[a][0];
        }
        ```

        The second loop keeps both vertices strictly below the LCA, taking the largest safe jump each time; at the end they are children of the LCA. Going from small j upwards would take small jumps first and then be unable to take the big one it actually needed.

        ### Distances and path aggregates
        For weighted trees keep `wdep[v]` (sum of weights from the root): `dist(u, v) = wdep[u] + wdep[v] − 2·wdep[lca]`. For "maximum edge on the path", store `mx[v][j]` = maximum edge over the 2ʲ edges above v, combined during the same jumps. This is the engine behind second-best MST and many "minimum fuel tank to drive from u to v" questions.

        ### Euler tour and subtrees
        ```cpp
        int timer = 0;
        void dfs(int v, int p) {
            tin[v] = timer; order[timer++] = v;
            for (int u : g[v]) if (u != p) dfs(u, v);
            tout[v] = timer;                                 // subtree = positions [tin[v], tout[v])
        }
        ```

        Now "add x to every node in v's subtree" or "sum of values in v's subtree" is a range update/query on positions, handled by prefix sums, a Fenwick tree or a segment tree. Ancestor tests are O(1): u is an ancestor of v iff `tin[u] <= tin[v] && tin[v] < tout[u]`.

        ### LCA with RMQ
        Record a vertex every time the DFS enters or returns to it, giving a tour of length 2n − 1. Between the first occurrences of u and v, the vertex of smallest depth is their LCA. A sparse table over that tour answers each query in O(1) after O(n log n) preprocessing, which beats binary lifting when there are 10⁶ queries. A lighter variant uses only the n-length preorder: for `tin[u] < tin[v]`, the LCA is the parent of the shallowest vertex at preorder positions `(tin[u], tin[v]]`.

        ### k-th ancestor
        Jump by each set bit of k; if k > dep[v] the ancestor doesn't exist:

        ```cpp
        int kth(int v, int k) {
            if (k > dep[v]) return -1;
            for (int j = 0; j < LOG; j++) if (k >> j & 1) v = up[v][j];
            return v;
        }
        ```

        Offline, a DFS that keeps the current root-to-v path in an array answers "k-th ancestor of v" as `path[dep[v] − k]` in O(1) each.

        ### Diameter and centre
        The **diameter** is the longest path in the tree. Two passes find it: from any vertex, the farthest vertex x is an endpoint of some diameter; from x, the farthest y gives the diameter x-y. This works for non-negative edge weights. A DP alternative takes, at each vertex, the two longest downward paths into different children, which also handles "longest path through each vertex".

        The **centre** is the vertex (or adjacent pair) in the middle of a diameter path; its eccentricity, the **radius**, is ⌈D/2⌉ in an unweighted tree. Every diameter passes through the centre. Another way to find it: repeatedly peel all leaves; the last one or two vertices are the centre. Centres answer "where to place one fire station so the farthest house is closest".

        ### Worked example
        ```cpp
        // parents: 1→0, 2→0, 3→1, 4→1, 5→2, 6→4, 7→4
        // lca(6, 3) = 1, lca(7, 5) = 0, dist(6, 5) = 3 + 2 − 0 = 5 (the diameter here)
        ```

        Use it when: queries ask about paths or ancestors in a static tree (lifting or RMQ), about subtrees (Euler tour plus a range structure), or about the farthest pair or best central point (diameter and centre).
    """),
    interview=[
        card("How does binary lifting find the LCA?",
             "Store 2ʲ-th ancestors. Lift the deeper vertex by the depth difference using its binary digits. If they meet, done. Otherwise, for j from high to low, jump both when their 2ʲ-ancestors differ; finally return the parent. O(log n) per query.",
             twists=["Why must the second loop go from the largest jump to the smallest?", "What would break if the root's parent were -1 instead of itself?"]),
        card("How do you answer 'sum of values in the subtree of v' with point updates?",
             "Euler tour: number vertices by DFS entry time so each subtree is the contiguous range [tin[v], tout[v]). Put values in a Fenwick tree at tin positions; a subtree sum is one range query, O(log n).",
             twists=["How would you add x to a whole subtree and query a single vertex?"]),
        card("How do you get O(1) LCA queries?",
             "Build the 2n − 1 Euler tour with depths and a sparse table for range-minimum by depth. LCA(u, v) is the shallowest vertex between their first occurrences. O(n log n) build, O(1) per query.",
             twists=["When is this worth it over binary lifting?"]),
        card("How do you find a tree's diameter, and why does the two-BFS method work?",
             "BFS from any vertex to the farthest x; BFS from x to the farthest y; x-y is a diameter. The farthest vertex from any start is always an endpoint of some diameter (for non-negative weights), by an exchange argument on paths.",
             twists=["Does the two-pass method work with negative edge weights?"], trap=True),
        card("Where would you put one hospital in a tree of villages to minimise the farthest village's distance?",
             "At the tree's centre: the middle vertex (or one of the two middle vertices) of a diameter path. The worst distance is then the radius, ⌈D/2⌉ for unit edges.",
             twists=["How do you find the centre without computing the diameter path explicitly?"]),
    ],
    checks=[
        predict(r"""
            int n = 8, LOG = 4;
            vector<int> par = {0, 0, 0, 1, 1, 2, 4, 4};      // root 0 is its own parent
            vector<int> dep(n, 0);
            for (int v = 1; v < n; v++) dep[v] = dep[par[v]] + 1;
            vector<vector<int>> up(LOG, vector<int>(n));
            up[0] = par;
            for (int j = 1; j < LOG; j++) for (int v = 0; v < n; v++) up[j][v] = up[j - 1][up[j - 1][v]];
            auto lca = [&](int a, int b) {
                if (dep[a] < dep[b]) swap(a, b);
                int diff = dep[a] - dep[b];
                for (int j = 0; j < LOG; j++) if (diff >> j & 1) a = up[j][a];
                if (a == b) return a;
                for (int j = LOG - 1; j >= 0; j--) if (up[j][a] != up[j][b]) { a = up[j][a]; b = up[j][b]; }
                return up[0][a];
            };
            cout << lca(6, 3) << " " << lca(7, 5) << " " << lca(6, 7) << " " << lca(4, 6) << "\n";
            """, ["1 0 4 4", "1 0 4 6", "4 0 4 4", "1 2 4 4"], 0,
                "6 and 3 meet at 1; 7 and 5 only at the root; 6 and 7 are siblings under 4; 4 is an ancestor of 6, so it is their LCA."),
        predict(r"""
            vector<int> par = {0, 0, 0, 1, 1, 2, 4, 4};
            int n = 8;
            vector<int> dep(n, 0);
            for (int v = 1; v < n; v++) dep[v] = dep[par[v]] + 1;
            auto lca = [&](int a, int b) {
                while (dep[a] > dep[b]) a = par[a];
                while (dep[b] > dep[a]) b = par[b];
                while (a != b) { a = par[a]; b = par[b]; }
                return a;
            };
            auto dist = [&](int a, int b) { return dep[a] + dep[b] - 2 * dep[lca(a, b)]; };
            cout << dist(6, 5) << " " << dist(6, 7) << " " << dist(3, 3) << "\n";
            """, ["5 2 0", "5 2 1", "3 2 0", "6 2 0"], 0,
                "6→4→1→0→2→5 has 5 edges; siblings 6 and 7 are 2 apart; a vertex is 0 from itself. (This slow LCA is O(depth), fine for checking.)"),
        predict(r"""
            int n = 8;
            vector<int> par = {-1, 0, 0, 1, 1, 2, 4, 4};
            vector<vector<int>> ch(n);
            for (int v = 1; v < n; v++) ch[par[v]].push_back(v);
            vector<int> tin(n), tout(n), order(n);
            int timer = 0;
            function<void(int)> dfs = [&](int v) {
                tin[v] = timer; order[timer++] = v;
                for (int u : ch[v]) dfs(u);
                tout[v] = timer;
            };
            dfs(0);
            vector<long long> pre(n + 1, 0);
            for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + (order[i] + 1);   // vertex v has value v + 1
            int v = 1;
            cout << pre[tout[v]] - pre[tin[v]] << " " << tout[v] - tin[v] << "\n";
            """, ["26 5", "26 4", "36 8", "21 5"], 0,
                "Subtree of 1 is {1, 3, 4, 6, 7}: values 2 + 4 + 5 + 7 + 8 = 26 in one contiguous block of 5 positions."),
        predict(r"""
            int n = 8, LOG = 4;
            vector<int> par = {0, 0, 0, 1, 1, 2, 4, 4};
            vector<int> dep(n, 0);
            for (int v = 1; v < n; v++) dep[v] = dep[par[v]] + 1;
            vector<vector<int>> up(LOG, vector<int>(n));
            up[0] = par;
            for (int j = 1; j < LOG; j++) for (int v = 0; v < n; v++) up[j][v] = up[j - 1][up[j - 1][v]];
            auto kth = [&](int v, int k) {
                if (k > dep[v]) return -1;
                for (int j = 0; j < LOG; j++) if (k >> j & 1) v = up[j][v];
                return v;
            };
            cout << kth(7, 1) << " " << kth(7, 2) << " " << kth(7, 3) << " " << kth(7, 4) << "\n";
            """, ["4 1 0 -1", "4 1 0 0", "1 0 -1 -1", "4 2 1 0"], 0,
                "7's ancestors are 4, 1, 0. Asking for the 4th goes past the root, so we return -1 instead of silently answering 0."),
        predict(r"""
            int n = 8;
            vector<pair<int,int>> E = {{1,0},{2,0},{3,1},{4,1},{5,2},{6,4},{7,4}};
            vector<vector<int>> g(n);
            for (auto [a, b] : E) { g[a].push_back(b); g[b].push_back(a); }
            auto bfs = [&](int s) {
                vector<int> d(n, -1); queue<int> q; q.push(s); d[s] = 0;
                while (!q.empty()) { int v = q.front(); q.pop(); for (int u : g[v]) if (d[u] == -1) { d[u] = d[v] + 1; q.push(u); } }
                return d;
            };
            auto d0 = bfs(0);
            int x = max_element(d0.begin(), d0.end()) - d0.begin();
            auto dx = bfs(x);
            int y = max_element(dx.begin(), dx.end()) - dx.begin();
            cout << x << " " << y << " " << dx[y] << "\n";
            """, ["6 5 5", "6 7 2", "5 6 5", "6 5 3"], 0,
                "From 0 the farthest (first by index) is 6 at depth 3. From 6 the farthest is 5, at distance 5: the diameter."),
        fill("Fill in the lifting recurrence (prints `0`, the 4th ancestor of vertex 4 in a path 0-1-2-3-4).", r"""
            int n = 5, LOG = 3;
            vector<vector<int>> up(LOG, vector<int>(n));
            up[0] = {0, 0, 1, 2, 3};
            for (int j = 1; j < LOG; j++) for (int v = 0; v < n; v++) up[j][v] = ____;
            cout << up[2][4] << "\n";
            """, ["up[j - 1][up[j - 1][v]]", "up[j - 1][v] * 2", "up[0][up[j - 1][v]]", "up[j - 1][v] + 1"], 0,
             "A 2ʲ jump is two 2ʲ⁻¹ jumps. `up[0][...]` adds only one more step, and `+ 1` treats vertex numbers as if they were depths.",
             expect="0"),
        review("An AI's binary-lifting LCA returns wrong answers on deep trees. Which line?", r"""
            int lca(int a, int b) {
                if (dep[a] < dep[b]) swap(a, b);
                for (int j = LOG - 1; j >= 0; j--) if (dep[a] - (1 << j) >= dep[b]) a = up[a][j];
                if (a == b) return a;
                for (int j = 0; j < LOG; j++) if (up[a][j] != up[b][j]) { a = up[a][j]; b = up[b][j]; }
                return up[a][0];
            }
            """, ["Line 5: j must go from LOG − 1 down to 0; small jumps first can't reach the vertices just below the LCA",
                  "Line 3: depth lifting must go from small j to large", "Line 6: should return a", "Nothing is wrong"], 0,
               "Line 3 is fine in either order. Line 5 needs the greedy largest-first jumps that keep both vertices strictly below the LCA."),
        review("An AI computes the tree diameter for n = 2·10⁵ as below. What's wrong?", r"""
            vector<int> d = bfs(0);                         // distances from vertex 0
            cout << *max_element(d.begin(), d.end()) << "\n";
            """, ["It finds the farthest vertex from 0, not the longest path; BFS again from that vertex",
                  "BFS can't compute distances in a tree", "It should use Dijkstra", "Nothing is wrong"], 0,
               "If 0 is a leaf, this may be right by luck. From the middle of a long path it returns about half the diameter."),
        scenario("A company tree has 2·10⁵ employees. Queries: 'give a bonus of x to everyone under manager v' and 'what is employee u's total bonus'. What's the cleanest approach?",
                 ["Euler tour so each team is a range, then a Fenwick tree with range add and point query", "BFS from v for every bonus query",
                  "Binary lifting from u for every query", "Floyd-Warshall on the hierarchy"], 0,
                 "A subtree is a contiguous tin range. Range add with a difference-array Fenwick tree and point query are both O(log n)."),
        concept("Which is true about LCA by Euler tour + sparse table compared with binary lifting?",
                ["O(1) per query after O(n log n) preprocessing", "O(log n) per query and O(n) memory", "It only works on binary trees",
                 "It needs the tree to be balanced"], 0,
                "The sparse table answers range-minimum in O(1). Binary lifting is O(log n) per query but also gives k-th ancestors and path maxima."),
        order("Put the k-th ancestor function in order (prints `1`).", [
            "vector<int> par = {0, 0, 1, 2}; int LOG = 2;",
            "vector<vector<int>> up(LOG, vector<int>(4)); up[0] = par;",
            "for (int v = 0; v < 4; v++) up[1][v] = up[0][up[0][v]];",
            "int v = 3, k = 2;",
            "for (int j = 0; j < LOG; j++) if (k >> j & 1) v = up[j][v];",
            "cout << v << \"\\n\";",
        ], "Build level 0, then level 1 from level 0, then jump by the bits of k.", expect="1"),
    ],
    hook=hook(
        "Binary lifting is a family WhatsApp tree where everyone saves the number of their parent, grandparent, great-great-grandparent (4 up), 8 up and so on. To find where two cousins' lines meet, both take the biggest jumps that still land on different people.",
        "Store 2ʲ ancestors; level the depths, then jump high to low; subtrees are tin ranges.",
    ),
))

TOPICS.append(topic(
    "cp-gr-hld-centroid", "Heavy-light and centroid decomposition", "mastery", 2, 6, 40,
    covers=[
        "Heavy-light decomposition for path queries",
        "Combining HLD with segment trees (path and subtree in one array)",
        "Centroid decomposition",
        "Counting paths with a property through centroids",
        "Small-to-large merging (DSU on tree)",
        "Choosing between them",
    ],
    brief=md(r"""
        - **HLD:** each vertex's **heavy** child is the one with the largest subtree. Heavy edges form chains; any root-to-vertex path crosses O(log n) light edges, so a path splits into O(log n) chains.
        - Number vertices heavy-child-first: every chain *and* every subtree is a contiguous range. One segment tree then answers path queries in O(log² n) and subtree queries in O(log n).
        - **Centroid:** a vertex whose removal leaves parts of size ≤ n/2; every tree has one. Recursing on the parts gives a centroid tree of depth O(log n).
        - **Counting paths** (length = k, sum ≤ L): every path passes through exactly one top-most centroid; combine depths from *different* child parts. O(n log n) to O(n log² n).
        - **Small-to-large:** merge the smaller set into the larger; each item moves O(log n) times.
        - **Trap:** recomputing sizes from the original root instead of inside the current component gives wrong centroids.
    """),
    deep=md(r"""
        ### Heavy-light decomposition
        Compute subtree sizes, pick each vertex's heavy child (largest subtree), and walk chains. Moving from a vertex to a light child at least halves the subtree size, so any vertex is at most log₂ n light edges from the root.

        ```cpp
        // after sizes and heavy[] are known:
        void decompose(int v, int h) {
            head[v] = h; pos[v] = cur++;
            if (heavy[v] != -1) decompose(heavy[v], h);          // heavy child first: chain stays contiguous
            for (int u : ch[v]) if (u != heavy[v]) decompose(u, u);
        }

        long long pathQuery(int a, int b) {
            long long res = 0;
            while (head[a] != head[b]) {
                if (dep[head[a]] < dep[head[b]]) swap(a, b);
                res += seg.query(pos[head[a]], pos[a]);          // whole piece of a's chain
                a = par[head[a]];
            }
            if (dep[a] > dep[b]) swap(a, b);
            return res + seg.query(pos[a], pos[b]);              // same chain: a is the LCA
        }
        ```

        Each loop iteration jumps past one light edge, so there are O(log n) segment-tree queries per path: O(log² n). Because heavy-first numbering is also a DFS preorder, the subtree of v is `[pos[v], pos[v] + sz[v])`, so "add x to v's subtree" and "max on the path u-v" live in the same segment tree.

        Values on **edges** instead of vertices: store each edge's value at its lower endpoint and skip `pos[a]` (the LCA) in the final same-chain query.

        Recursion depth is the tree height; for n = 2·10⁵ chains are fine on most judges, but sizes should be computed iteratively (for example in reverse BFS order).

        ### Centroid decomposition
        Find a centroid of the current component, process it, mark it removed, and recurse into each remaining part:

        ```cpp
        int calcSize(int v, int p) {
            sz[v] = 1;
            for (int u : g[v]) if (u != p && !removed[u]) sz[v] += calcSize(u, v);
            return sz[v];
        }
        int findCentroid(int v, int p, int total) {
            for (int u : g[v]) if (u != p && !removed[u] && sz[u] * 2 > total) return findCentroid(u, v, total);
            return v;
        }
        void build(int v, int parentCentroid) {
            int c = findCentroid(v, -1, calcSize(v, -1));
            cpar[c] = parentCentroid; removed[c] = 1;
            // ... process all paths through c here ...
            for (int u : g[c]) if (!removed[u]) build(u, c);
        }
        ```

        Each part is at most half the size, so the centroid tree has depth O(log n) and each vertex appears in O(log n) components. Total work is O(n log n) plus whatever processing costs.

        ### Counting paths with a property
        Every path in the tree has exactly one vertex that was chosen first as a centroid among its vertices; count each path at that centroid. At centroid c, collect depths (or sums) from each child part. Combine depths from *different* parts, plus paths that end at c. Two standard ways to avoid pairing two depths from the same part:
        - process parts one at a time, querying a counter built from earlier parts, then adding the current part;
        - count all pairs, then subtract pairs counted inside each part (inclusion-exclusion).

        "Number of pairs at distance exactly k" uses a count array of depths (O(n log n)); "distance ≤ L" uses sorting plus two pointers (O(n log² n)). The centroid tree also answers online queries like "nearest red vertex": paint v by updating `best[c]` for each centroid ancestor c of v, and answer u with `min(best[c] + dist(u, c))` over u's O(log n) centroid ancestors.

        ### Small-to-large merging
        For subtree questions like "how many distinct colours are in each subtree", give each vertex a set and merge children into parents. Always pour the smaller set into the larger one (`swap` the containers first; swapping `std::set`s is O(1)). An element moves only when its set is the smaller one, so the set it lands in is at least twice as big as the one it left; that can happen O(log n) times: O(n log n) moves, O(n log² n) with `set` inserts.

        The **DSU on tree** (sack) variant keeps the heavy child's data, then adds light subtrees vertex by vertex, which reaches O(n log n) with a plain count array.

        ### Choosing between them
        | question shape | tool |
        |---|---|
        | path update/query with a combinable value, online | HLD + segment tree |
        | subtree aggregate only | Euler tour + Fenwick / segment tree |
        | count or optimise over **all** paths | centroid decomposition |
        | online "nearest marked vertex" | centroid tree |
        | per-subtree statistics (distinct values, mode) | small-to-large or DSU on tree |
        | only LCA or k-th ancestor | binary lifting |

        Use it when: paths need range-structure operations (HLD), every pair of vertices matters (centroid), or each subtree needs a merged summary (small-to-large).
    """),
    interview=[
        card("Why does a path cross only O(log n) light edges in HLD?",
             "A light child's subtree is at most half its parent's (otherwise it would be the heavy child). Each light edge on the way down at least halves the size, so there can be at most log₂ n of them.",
             twists=["What would the bound become if you chose the heavy child at random?"]),
        card("How do you answer 'max edge weight on the path u-v' with updates?",
             "HLD with a segment tree over heavy-first positions. Store each edge's weight at its child endpoint. Walk chains until both are on one chain, querying each piece, and exclude the LCA's own position at the end. O(log² n) per query.",
             twists=["Why must the LCA's position be excluded for edge values but not for vertex values?"]),
        card("What is a centroid and why does centroid decomposition have O(log n) depth?",
             "A vertex whose removal leaves components of at most n/2 vertices; one always exists (walk toward any part bigger than n/2). Each recursive part has at most half the vertices, so after O(log n) levels parts are single vertices.",
             twists=["Can a tree have two centroids? When?"]),
        card("How do you count pairs of vertices at distance exactly k in a tree with n = 2·10⁵?",
             "Centroid decomposition. At each centroid, gather depths from each child part; for each part, add cnt[k − d] from earlier parts before inserting its own depths. Each vertex is processed in O(log n) levels: O(n log n).",
             twists=["Why do you process child parts one by one instead of putting all depths in one array first?"]),
        card("Why is small-to-large merging O(n log n) moves?",
             "Each time an element is moved, it joins a set at least as large as the one it came from, so its set size at least doubles. Sizes can double only log₂ n times.",
             twists=["What is the complexity if you always merge the child into the parent regardless of size?"], trap=True),
    ],
    checks=[
        predict(r"""
            int n = 8;
            vector<int> par = {-1, 0, 0, 1, 1, 2, 4, 4};
            vector<vector<int>> ch(n);
            for (int v = 1; v < n; v++) ch[par[v]].push_back(v);
            vector<int> sz(n, 1), heavy(n, -1), head(n);
            for (int v = n - 1; v > 0; v--) sz[par[v]] += sz[v];                  // parents have smaller ids
            for (int v = 0; v < n; v++) for (int u : ch[v]) if (heavy[v] == -1 || sz[u] > sz[heavy[v]]) heavy[v] = u;
            for (int v = 0; v < n; v++) head[v] = (v == 0 || heavy[par[v]] != v) ? v : head[par[v]];
            for (int v = 0; v < n; v++) cout << head[v] << (v + 1 < n ? " " : "\n");
            """, ["0 0 2 3 0 2 0 7", "0 0 0 3 0 2 0 7", "0 1 2 3 4 5 6 7", "0 0 2 3 1 2 4 4"], 0,
                "Heavy edges: 0-1 (size 5), 1-4 (size 3), 4-6 (tie with 7, first wins), 2-5. So chain 0-1-4-6, chain 2-5, and 3 and 7 alone."),
        predict(r"""
            int n = 8;
            vector<int> par = {-1, 0, 0, 1, 1, 2, 4, 4}, dep(n, 0);
            vector<vector<int>> ch(n);
            for (int v = 1; v < n; v++) { ch[par[v]].push_back(v); dep[v] = dep[par[v]] + 1; }
            vector<int> sz(n, 1), heavy(n, -1), head(n), pos(n);
            for (int v = n - 1; v > 0; v--) sz[par[v]] += sz[v];
            for (int v = 0; v < n; v++) for (int u : ch[v]) if (heavy[v] == -1 || sz[u] > sz[heavy[v]]) heavy[v] = u;
            int cur = 0;
            function<void(int,int)> decompose = [&](int v, int h) {
                head[v] = h; pos[v] = cur++;
                if (heavy[v] != -1) decompose(heavy[v], h);
                for (int u : ch[v]) if (u != heavy[v]) decompose(u, u);
            };
            decompose(0, 0);
            vector<long long> pre(n + 1, 0), at(n);
            for (int v = 0; v < n; v++) at[pos[v]] = v + 1;                   // vertex v has value v + 1
            for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + at[i];
            auto query = [&](int a, int b) {
                long long res = 0;
                while (head[a] != head[b]) {
                    if (dep[head[a]] < dep[head[b]]) swap(a, b);
                    res += pre[pos[a] + 1] - pre[pos[head[a]]];
                    a = par[head[a]];
                }
                if (dep[a] > dep[b]) swap(a, b);
                return res + pre[pos[b] + 1] - pre[pos[a]];
            };
            cout << query(7, 5) << " " << query(6, 3) << "\n";
            """, ["25 18", "25 14", "20 18", "24 18"], 0,
                "7-4-1-0-2-5 has values 8 + 5 + 2 + 1 + 3 + 6 = 25, and 6-4-1-3 has 7 + 5 + 2 + 4 = 18. Each loop step adds one chain piece; the LCA is counted once at the end."),
        predict(r"""
            auto centroid = [](int n, vector<pair<int,int>> E) {
                vector<vector<int>> g(n);
                for (auto [a, b] : E) { g[a].push_back(b); g[b].push_back(a); }
                vector<int> sz(n, 1), par(n, -1), order;
                vector<int> st{0}; vector<char> seen(n, 0); seen[0] = 1;
                while (!st.empty()) { int v = st.back(); st.pop_back(); order.push_back(v);
                    for (int u : g[v]) if (!seen[u]) { seen[u] = 1; par[u] = v; st.push_back(u); } }
                for (int i = n - 1; i > 0; i--) sz[par[order[i]]] += sz[order[i]];
                for (int v = 0; v < n; v++) {
                    int worst = n - sz[v];
                    for (int u : g[v]) if (u != par[v]) worst = max(worst, sz[u]);
                    if (worst * 2 <= n) return v;
                }
                return -1;
            };
            cout << centroid(7, {{0,1},{1,2},{2,3},{3,4},{4,5},{5,6}}) << " "
                 << centroid(8, {{1,0},{2,0},{3,1},{4,1},{5,2},{6,4},{7,4}}) << "\n";
            """, ["3 1", "3 0", "0 0", "3 4"], 0,
                "The middle of a 7-path is 3. In the second tree, removing 1 leaves parts of sizes 1, 3 and 3, all ≤ 4; removing 0 leaves a part of 5."),
        predict(r"""
            // centroid decomposition of a path with 15 vertices: how many levels?
            int n = 15;
            vector<vector<int>> g(n);
            for (int i = 0; i + 1 < n; i++) { g[i].push_back(i + 1); g[i + 1].push_back(i); }
            vector<int> sz(n); vector<char> removed(n, 0);
            function<int(int,int)> calc = [&](int v, int p) {
                sz[v] = 1;
                for (int u : g[v]) if (u != p && !removed[u]) sz[v] += calc(u, v);
                return sz[v];
            };
            function<int(int,int,int)> find = [&](int v, int p, int tot) {
                for (int u : g[v]) if (u != p && !removed[u] && sz[u] * 2 > tot) return find(u, v, tot);
                return v;
            };
            int levels = 0;
            function<void(int,int)> build = [&](int v, int lvl) {
                int c = find(v, -1, calc(v, -1));
                removed[c] = 1; levels = max(levels, lvl + 1);
                for (int u : g[c]) if (!removed[u]) build(u, lvl + 1);
            };
            build(0, 0);
            cout << levels << "\n";
            """, ["4", "15", "8", "3"], 0,
                "15 → two parts of 7 → parts of 3 → single vertices: 4 levels, about log₂ 15."),
        predict(r"""
            // distinct colours in every subtree, small-to-large
            int n = 6;
            vector<int> par = {-1, 0, 0, 1, 1, 2}, col = {1, 2, 1, 3, 2, 1};
            vector<set<int>> s(n);
            for (int v = 0; v < n; v++) s[v].insert(col[v]);
            vector<int> ans(n);
            for (int v = n - 1; v > 0; v--) {                                  // children before parents
                ans[v] = s[v].size();
                int p = par[v];
                if (s[v].size() > s[p].size()) swap(s[v], s[p]);
                for (int x : s[v]) s[p].insert(x);
                s[v].clear();
            }
            ans[0] = s[0].size();
            for (int v = 0; v < n; v++) cout << ans[v] << (v + 1 < n ? " " : "\n");
            """, ["3 2 1 1 1 1", "3 3 1 1 1 1", "6 3 2 1 1 1", "3 2 2 1 1 1"], 0,
                "Subtree of 1 is {1, 3, 4} with colours 2, 3, 2 (two distinct); subtree of 2 is {2, 5}, both colour 1; the whole tree has colours 1, 2, 3."),
        fill("Fill in the heavy-child rule (prints `1 4`: the heavy children of 0 and 1).", r"""
            int n = 8;
            vector<int> par = {-1, 0, 0, 1, 1, 2, 4, 4};
            vector<vector<int>> ch(n);
            for (int v = 1; v < n; v++) ch[par[v]].push_back(v);
            vector<int> sz(n, 1), heavy(n, -1);
            for (int v = n - 1; v > 0; v--) sz[par[v]] += sz[v];
            for (int v = 0; v < n; v++) for (int u : ch[v]) if (heavy[v] == -1 || ____) heavy[v] = u;
            cout << heavy[0] << " " << heavy[1] << "\n";
            """, ["sz[u] > sz[heavy[v]]", "sz[u] < sz[heavy[v]]", "u > heavy[v]", "u < heavy[v]"], 0,
             "The heavy child has the largest subtree; that's what gives the O(log n) light-edge bound. Picking by id or the smallest size breaks it.",
             expect="1 4"),
        review("An AI's 'distinct colours per subtree' times out on a path-shaped tree with n = 2·10⁵. Which line?", r"""
            for (int v = n - 1; v > 0; v--) {          // children before parents
                ans[v] = s[v].size();
                for (int x : s[v]) s[par[v]].insert(x);  // pour child into parent
                s[v].clear();
            }
            """, ["Line 3: it always pours the child into the parent; without swapping to merge smaller into larger, a chain costs O(n²)",
                  "Line 4: clear() is O(n²)", "Line 2: size() is O(n)", "Nothing is wrong"], 0,
               "On a path, the big set is poured up one level at a time: 1 + 2 + ... + n moves. Swapping first keeps each element's moves at O(log n)."),
        review("An AI's centroid decomposition produces a deep centroid tree and TLEs on some trees. Which line is the bug?", r"""
            void build(int v) {
                int c = findCentroid(v, -1, sz[v]);       // sz computed once from the original root at start
                removed[c] = 1;
                process(c);
                for (int u : g[c]) if (!removed[u]) build(u);
            }
            """, ["Line 2: sizes must be recomputed inside the current component (ignoring removed vertices) before finding its centroid",
                  "Line 3: removed should be set after the loop", "Line 5: should recurse on c", "Nothing is wrong"], 0,
               "Stale sizes from the original rooting describe the wrong components, so the 'centroid' can be far from the middle and depth stops being O(log n)."),
        scenario("A logistics firm's road network is a tree of 10⁵ depots. Queries: change one road's toll, or report the highest toll on the route between depots u and v. 10⁵ of each, online. What do you use?",
                 ["HLD with a segment tree storing each road's toll at its lower endpoint", "Centroid decomposition with sorting",
                  "Binary lifting with stored maxima, rebuilt after every update", "Dijkstra per query"], 0,
                 "Path max with point updates is the textbook HLD use: O(log² n) per query. Binary lifting can't absorb updates cheaply."),
        scenario("Count unordered pairs of villages in a tree (n = 2·10⁵) whose distance is at most L. What's the standard approach?",
                 ["Centroid decomposition: at each centroid, sort depths and count pairs with two pointers, subtracting pairs from the same part",
                  "BFS from every village", "HLD path queries for every pair", "Floyd-Warshall"], 0,
                 "All pairs is n² ≈ 4·10¹⁰. Through centroids each vertex is handled O(log n) times, O(n log² n) overall."),
        concept("Which statement about heavy-first numbering in HLD is true?",
                ["Each heavy chain and each subtree is a contiguous range of positions", "Only heavy chains are contiguous; subtrees are scattered",
                 "Positions equal BFS order", "It needs the tree to be binary"], 0,
                "It's a DFS preorder that visits the heavy child first, so both chains and subtrees are contiguous."),
        order("Put the centroid search in order (prints `2` for the path 0-1-2-3-4).", [
            "vector<vector<int>> g = {{1}, {0, 2}, {1, 3}, {2, 4}, {3}};",
            "vector<int> sz(5);",
            "function<int(int,int)> calc = [&](int v, int p) { sz[v] = 1; for (int u : g[v]) if (u != p) sz[v] += calc(u, v); return sz[v]; };",
            "function<int(int,int,int)> find = [&](int v, int p, int tot) {",
            "    for (int u : g[v]) if (u != p && sz[u] * 2 > tot) return find(u, v, tot);",
            "    return v; };",
            "cout << find(0, -1, calc(0, -1)) << \"\\n\";",
        ], "Compute sizes first, then walk toward any child part bigger than half until none is.", expect="2"),
    ],
    hook=hook(
        "HLD is Mumbai's local train map: most of your route is on a few fast lines (heavy chains), and you change trains only a handful of times. Centroid decomposition is choosing the junction that splits a city into halves, then halving each half again.",
        "Heavy-first chains for paths, centroids for all pairs, smaller-into-larger for subtree sets.",
    ),
))

DINIC = r"""
#include <bits/stdc++.h>
using namespace std;
struct Dinic {
    struct E { int to; long long cap; };
    vector<E> e; vector<vector<int>> g; vector<int> lvl, it;
    Dinic(int n) : g(n), lvl(n), it(n) {}
    void add(int a, int b, long long c) {
        g[a].push_back(e.size()); e.push_back({b, c});
        g[b].push_back(e.size()); e.push_back({a, 0});        // reverse edge, id ^ 1
    }
    bool bfs(int s, int t) {
        fill(lvl.begin(), lvl.end(), -1); lvl[s] = 0;
        queue<int> q; q.push(s);
        while (!q.empty()) {
            int v = q.front(); q.pop();
            for (int id : g[v]) if (e[id].cap > 0 && lvl[e[id].to] < 0) { lvl[e[id].to] = lvl[v] + 1; q.push(e[id].to); }
        }
        return lvl[t] >= 0;
    }
    long long dfs(int v, int t, long long f) {
        if (v == t) return f;
        for (int& i = it[v]; i < (int)g[v].size(); i++) {
            int id = g[v][i], u = e[id].to;
            if (e[id].cap > 0 && lvl[u] == lvl[v] + 1) {
                long long got = dfs(u, t, min(f, e[id].cap));
                if (got > 0) { e[id].cap -= got; e[id ^ 1].cap += got; return got; }
            }
        }
        return 0;
    }
    long long maxflow(int s, int t) {
        long long flow = 0;
        while (bfs(s, t)) { fill(it.begin(), it.end(), 0); while (long long f = dfs(s, t, LLONG_MAX)) flow += f; }
        return flow;
    }
};
"""

TOPICS.append(topic(
    "cp-gr-flows", "Max flow, matching and min-cost flow", "mastery", 2, 7, 45,
    covers=[
        "Dinic's algorithm (level graph, blocking flow, reverse edges)",
        "Bipartite matching with Kuhn and Hopcroft-Karp",
        "Min-cut and its applications (project selection, vertex splitting)",
        "Min-cost max-flow",
        "König's theorem and vertex covers",
        "Modelling problems as flows (path covers, capacities, super source)",
    ],
    brief=md(r"""
        - **Max flow:** push as much as possible from s to t under edge capacities. Every edge gets a **reverse edge** with capacity 0; pushing f along an edge adds f to its reverse, so flow can be undone.
        - **Dinic:** BFS builds levels, DFS pushes blocking flows along level-increasing edges. O(V²E) in general, O(E√V) on unit-capacity bipartite graphs.
        - **Max-flow = min-cut:** after the flow, vertices reachable from s in the residual graph form the cut's s side.
        - **Matching:** Kuhn's augmenting paths O(VE); Hopcroft-Karp O(E√V).
        - **König:** in a bipartite graph, max matching = min vertex cover; max independent set = V − matching.
        - **Min-cost flow:** repeatedly augment along the cheapest residual path (Bellman-Ford, or Dijkstra with potentials).
        - Modelling: super source/sink, vertex capacities by splitting `v_in → v_out`, min path cover in a DAG = n − matching.
        - **Trap:** forgetting reverse edges gives a greedy flow below the maximum.
    """),
    deep=md(r"""
        ### The residual graph
        Each edge `a → b` with capacity c is stored with a partner `b → a` of capacity 0, at index `id ^ 1`. Sending f units along an edge does `cap[id] -= f; cap[id ^ 1] += f`. A later path may use the reverse edge, which cancels flow sent earlier. Without reverse edges you have a greedy algorithm that can block itself.

        ### Dinic
        ```cpp
        // see the full struct in the checks: add(a, b, c), bfs builds lvl[], dfs pushes with it[] pointers
        long long maxflow(int s, int t) {
            long long flow = 0;
            while (bfs(s, t)) {                          // levels by BFS over edges with cap > 0
                fill(it.begin(), it.end(), 0);           // current-edge pointers
                while (long long f = dfs(s, t, LLONG_MAX)) flow += f;
            }
            return flow;
        }
        ```

        The DFS only follows edges to the next level, and the `it[v]` pointer skips edges already proven useless in this phase; without it, Dinic degrades badly. The number of phases is at most V, and in unit-capacity networks O(√V), which is why Dinic doubles as Hopcroft-Karp on bipartite graphs. In practice Dinic handles 10⁴-10⁵ edges comfortably on contest-style graphs, much faster than its worst-case bound suggests. Use `long long` capacities when sums can exceed 2·10⁹.

        ### Bipartite matching
        Kuhn's algorithm tries, for each left vertex, to find an augmenting path with DFS: take a free right vertex, or a matched one whose partner can be re-routed.

        ```cpp
        function<bool(int)> tryKuhn = [&](int v) {
            for (int u : adj[v]) if (!used[u]) {
                used[u] = 1;
                if (mt[u] == -1 || tryKuhn(mt[u])) { mt[u] = v; return true; }
            }
            return false;
        };
        for (int v = 0; v < nl; v++) { used.assign(nr, 0); if (tryKuhn(v)) matching++; }
        ```

        It's O(VE) but tiny to write and fine for a few thousand vertices. Hopcroft-Karp (BFS layers from all free left vertices, then many disjoint augmenting paths per phase) is O(E√V) for 10⁵-scale inputs; Dinic on the unit network gives the same bound.

        ### Min-cut and what it models
        The **max-flow min-cut theorem**: the maximum flow equals the minimum total capacity of edges whose removal separates s from t. After running max flow, BFS from s over edges with remaining capacity; the reached set S and the rest T define a minimum cut, and the cut edges are the original edges from S to T.

        Min-cut problems usually look like "choose a set, pay penalties":
        - **Project selection:** projects give profit, tools cost money, a project needs some tools. Edges `s → project` (profit), `tool → t` (cost), `project → tool` (∞). Best profit = total profit − min cut.
        - **Vertex cuts:** to cut vertices instead of edges, split each v into `v_in → v_out` with capacity 1 (or its cost).
        - **Disjoint paths:** the number of edge-disjoint s-t paths is the max flow with unit capacities; vertex-disjoint paths use splitting.

        ### Min-cost max-flow
        Each edge also has a cost per unit; the reverse edge has cost −cost. Repeatedly find the cheapest s-t path in the residual graph and push as much as it allows. Bellman-Ford/SPFA finds the path even with negative reverse costs; for speed, keep **potentials** h[v] (Johnson's trick) so reduced costs are non-negative and Dijkstra works. Complexity is about O(F · m log n) where F is the total flow, so it fits when the flow is small or the graph is. The assignment problem (n workers, n jobs, cost matrix) is MCMF or the O(n³) Hungarian algorithm.

        ### König's theorem
        In a bipartite graph, the size of a maximum matching equals the size of a minimum vertex cover. Consequences: maximum independent set = V − matching, and minimum edge cover = V − matching (if no isolated vertex). To output the cover, run an alternating BFS from every free left vertex (left to right on non-matching edges, right to left on matching edges); with Z the visited set, the cover is (left not in Z) ∪ (right in Z). This does not hold in general graphs, where minimum vertex cover is NP-hard.

        ### Modelling checklist
        - Several sources or sinks: add a super source/sink.
        - "Each student takes at most 2 courses": capacity 2 on `s → student`.
        - Vertex capacities: split the vertex.
        - **Minimum path cover in a DAG** (fewest vertex-disjoint paths covering all vertices): make a bipartite copy with an edge `L_a → R_b` for each DAG edge; answer = n − max matching. With transitive closure first, the same counts chains in a partial order (Dilworth).
        - Lower bounds on edges, circulations and "flow with demands" exist too; reach for them only when the statement forces a minimum on an edge.

        Use it when: the statement allocates limited capacity (seats, slots, bandwidth), pairs two kinds of things, asks for a cheapest separation, or asks for the fewest chains or paths covering a structure.
    """),
    interview=[
        card("Why does a max-flow algorithm need reverse edges?",
             "They let later augmenting paths cancel flow pushed earlier. Without them, an early greedy choice can block the optimum; with them, the algorithm explores every way to re-route flow, which is what makes it reach the maximum.",
             twists=["Give a tiny network where greedy augmenting without reverse edges is stuck below the maximum."]),
        card("State the max-flow min-cut theorem and how you recover a min cut.",
             "The maximum s-t flow equals the minimum capacity of an s-t cut. After computing the flow, the vertices reachable from s using edges with positive residual capacity form the s side; original edges from that side to the other are the cut.",
             twists=["Is the minimum cut unique? How would you test whether a specific edge is in every min cut?"]),
        card("What does König's theorem say, and what does it give you?",
             "In bipartite graphs, max matching size = min vertex cover size. So max independent set = V − matching, and the cover can be built from an alternating BFS from free left vertices.",
             twists=["Does max matching = min vertex cover hold for a triangle?"], trap=True),
        card("How do you find the minimum number of paths that cover every vertex of a DAG exactly once?",
             "Split each vertex into a left and right copy, add L_a → R_b for each edge a → b, and find a maximum matching. Each matched edge joins two vertices into one path, so the answer is n − matching.",
             twists=["What changes if paths may share vertices?"]),
        card("How do you solve min-cost max-flow, and when is Dijkstra allowed?",
             "Successive shortest paths: augment along the cheapest residual s-t path each time. Reverse edges have negative cost, so use Bellman-Ford/SPFA, or maintain potentials so reduced costs are non-negative and Dijkstra is valid.",
             twists=["Your MCMF returns a cost lower than the true optimum. What might you have forgotten on reverse edges?"]),
        card("How would you model 'choose projects for profit, but each needs some costly tools'?",
             "Project selection as min cut: s → project with its profit, tool → t with its cost, project → tool with infinite capacity. Max profit = sum of profits − max flow.",
             twists=["Why must the project → tool edges be infinite?"]),
    ],
    checks=[
        predict(DINIC + r"""
int main() {
    Dinic d(6);
    d.add(0, 1, 10); d.add(0, 2, 10); d.add(1, 2, 2); d.add(1, 3, 4); d.add(1, 4, 8);
    d.add(2, 4, 9); d.add(3, 5, 10); d.add(4, 3, 6); d.add(4, 5, 10);
    long long f = d.maxflow(0, 5);
    d.bfs(0, 5);                                   // after the flow: who is still reachable from s?
    cout << f;
    for (int v = 0; v < 6; v++) if (d.lvl[v] >= 0) cout << " " << v;
    cout << "\n";
}
""", ["19 0 2", "20 0 2", "19 0 1 2", "18 0"], 0,
                "The s side is {0, 2}, and the cut edges 0→1 (10) and 2→4 (9) sum to 19, equal to the max flow."),
        predict(DINIC + r"""
int main() {
    // s = 0, projects 1-2, tools 3-5, t = 6
    Dinic d(7);
    const long long INF = 1e18;
    d.add(0, 1, 10); d.add(0, 2, 5);                    // profits
    d.add(3, 6, 4); d.add(4, 6, 3); d.add(5, 6, 6);     // tool costs
    d.add(1, 3, INF); d.add(1, 4, INF);                 // project 1 needs tools 3, 4
    d.add(2, 4, INF); d.add(2, 5, INF);                 // project 2 needs tools 4, 5
    cout << 15 - d.maxflow(0, 6) << "\n";
}
""", ["3", "2", "15", "-2"], 0,
                "Project 1 alone earns 10 − 7 = 3; adding project 2 earns 5 but needs 6 more for tool 5. The min cut is 12, so 15 − 12 = 3."),
        predict(r"""
            int nl = 3, nr = 3;
            vector<vector<int>> adj = {{0}, {0}, {1, 2}};
            vector<int> mt(nr, -1); vector<char> used;
            function<bool(int)> tryKuhn = [&](int v) {
                for (int u : adj[v]) if (!used[u]) {
                    used[u] = 1;
                    if (mt[u] == -1 || tryKuhn(mt[u])) { mt[u] = v; return true; }
                }
                return false;
            };
            int m = 0;
            for (int v = 0; v < nl; v++) { used.assign(nr, 0); if (tryKuhn(v)) m++; }
            cout << m << " " << m << " " << nl + nr - m << "\n";      // matching, min vertex cover, max independent set
            """, ["2 2 4", "3 3 3", "2 3 4", "2 2 3"], 0,
                "Left 0 and 1 both want right 0, so the matching is 2. By König the cover is 2 (right 0 and left 2) and the independent set is 6 − 2 = 4."),
        predict(r"""
            int n = 4, s = 0, t = 3;
            struct E { int to, cap, cost; };
            vector<E> e; vector<vector<int>> g(n);
            auto add = [&](int a, int b, int cap, int cost) {
                g[a].push_back(e.size()); e.push_back({b, cap, cost});
                g[b].push_back(e.size()); e.push_back({a, 0, -cost});
            };
            add(0, 1, 2, 1); add(0, 2, 1, 2); add(1, 3, 1, 3); add(1, 2, 1, 1); add(2, 3, 2, 1);
            int flow = 0, cost = 0;
            while (true) {
                vector<int> dist(n, INT_MAX), pe(n, -1);
                dist[s] = 0;
                for (int it = 0; it < n; it++)
                    for (int v = 0; v < n; v++) if (dist[v] != INT_MAX)
                        for (int id : g[v]) if (e[id].cap > 0 && dist[v] + e[id].cost < dist[e[id].to]) { dist[e[id].to] = dist[v] + e[id].cost; pe[e[id].to] = id; }
                if (dist[t] == INT_MAX) break;
                int push = INT_MAX;
                for (int v = t; v != s; v = e[pe[v] ^ 1].to) push = min(push, e[pe[v]].cap);
                for (int v = t; v != s; v = e[pe[v] ^ 1].to) { e[pe[v]].cap -= push; e[pe[v] ^ 1].cap += push; }
                flow += push; cost += push * dist[t];
            }
            cout << flow << " " << cost << "\n";
            """, ["3 10", "3 9", "2 6", "3 12"], 0,
                "Cheapest first: 0-1-2-3 (cost 3), then 0-2-3 (3), then 0-1-3 (4). Flow 3, cost 10."),
        predict(r"""
            // minimum path cover of a DAG = n - maximum matching on the split graph
            int n = 5;
            vector<vector<int>> adj(n);                    // edge a -> b becomes L_a -> R_b
            adj[0] = {1, 3}; adj[1] = {2}; adj[3] = {4};
            vector<int> mt(n, -1); vector<char> used;
            function<bool(int)> tryKuhn = [&](int v) {
                for (int u : adj[v]) if (!used[u]) {
                    used[u] = 1;
                    if (mt[u] == -1 || tryKuhn(mt[u])) { mt[u] = v; return true; }
                }
                return false;
            };
            int m = 0;
            for (int v = 0; v < n; v++) { used.assign(n, 0); if (tryKuhn(v)) m++; }
            cout << n - m << "\n";
            """, ["2", "3", "1", "5"], 0,
                "Matching 3 (0→1, 1→2, 3→4) leaves 2 paths: 0-1-2 and 3-4. Vertex 0 can continue only one path."),
        fill("Fill in Kuhn's condition so a matched right vertex can be re-routed (prints `2 1 0`: size, then the partners of right 0 and right 1).", r"""
            vector<vector<int>> adj = {{0, 1}, {0}};
            vector<int> mt(2, -1); vector<char> used;
            function<bool(int)> tryKuhn = [&](int v) {
                for (int u : adj[v]) if (!used[u]) {
                    used[u] = 1;
                    if (____) { mt[u] = v; return true; }
                }
                return false;
            };
            int m = 0;
            for (int v = 0; v < 2; v++) { used.assign(2, 0); if (tryKuhn(v)) m++; }
            cout << m << " " << mt[0] << " " << mt[1] << "\n";
            """, ["mt[u] == -1 || tryKuhn(mt[u])", "mt[u] == -1", "true"], 0,
             "Left 1 can only use right 0, so left 0 must move to right 1: that's the augmenting step. `mt[u] == -1` alone is greedy (size 1); `true` steals right 0 and leaves left 0 unmatched.",
             expect="2 1 0"),
        review("An AI's max flow gives 1 on a network whose true maximum is 2. Which line is the bug?", r"""
            void add(int a, int b, long long c) {
                g[a].push_back(e.size());
                e.push_back({b, c});
            }
            // augment: find any s-t path with cap > 0 by DFS, subtract the bottleneck, repeat
            """, ["Lines 2-3: no reverse edge with capacity 0 is added, so earlier flow can never be cancelled",
                  "Line 3: capacity must be int", "Line 5: should use BFS instead of DFS", "Nothing is wrong"], 0,
               "Classic case: s→a, s→b, a→b, a→t, b→t (all 1). If the first path is s→a→b→t, only the reverse of a→b lets s→b→a→t through."),
        review("An AI's Kuhn matching finds fewer pairs than possible. Which line?", r"""
            vector<char> used(nr, 0);
            int m = 0;
            for (int v = 0; v < nl; v++) if (tryKuhn(v)) m++;   // tryKuhn marks used[u] as it explores
            """, ["Line 1/3: used is never cleared between left vertices, so right vertices visited in earlier searches are skipped forever",
                  "Line 2: m should start at 1", "Line 3: should iterate over right vertices", "Nothing is wrong"], 0,
               "Each search needs its own visited marks (resetting only after a successful search is a valid speed-up; never resetting is not)."),
        scenario("A college has 300 interns and 120 projects; each intern lists acceptable projects and each project takes up to its own capacity. Maximise placed interns. What's the model?",
                 ["Flow: s → intern (1), intern → project (1), project → t (capacity); answer = max flow", "Greedy: give each intern their first choice",
                  "MST on interns and projects", "Topological sort of preferences"], 0,
                 "Capacities on project → t handle 'up to k interns'. With unit edges Dinic runs fast."),
        scenario("A delivery app must assign 400 riders to 400 orders, one each, minimising total pickup distance (a 400×400 cost matrix). What do you use?",
                 ["Min-cost perfect matching: Hungarian O(n³) or min-cost max-flow", "Max flow without costs", "Greedy nearest rider for each order",
                  "Bipartite check"], 0,
                 "Greedy can be far from optimal. Hungarian on 400 is 6.4·10⁷ steps; MCMF also works."),
        concept("After computing a max flow, how do you find a minimum s-t cut?",
                ["BFS from s over edges with positive residual capacity; reached vertices form the s side",
                 "Take all edges with zero remaining capacity", "Take the edges on the last augmenting path", "Take edges into t"], 0,
                "Not every saturated edge is in the cut; the residual reachability set defines one minimum cut exactly."),
        order("Put the edge-pair code in order (prints `2 3`: 3 units sent over a 5-capacity edge).", [
            "struct E { int to; long long cap; };",
            "vector<E> e; vector<vector<int>> g(2);",
            "auto add = [&](int a, int b, long long c) {",
            "    g[a].push_back(e.size()); e.push_back({b, c});",
            "    g[b].push_back(e.size()); e.push_back({a, 0});",
            "};",
            "add(0, 1, 5);",
            "e[0].cap -= 3; e[0 ^ 1].cap += 3;",
            "cout << e[0].cap << \" \" << e[1].cap << \"\\n\";",
        ], "The forward edge gets an even index and its reverse the next odd one, so `id ^ 1` finds the partner.", expect="2 3"),
    ],
    hook=hook(
        "Max flow is Mumbai's water supply: pipes have widths, and the city's maximum delivery equals the narrowest total band of pipes you'd have to cut to isolate the reservoir. Reverse edges are the engineer's right to turn a valve back.",
        "Reverse edges make flow undoable; max flow = min cut; bipartite matching = min vertex cover.",
    ),
))

TOPICS.append(topic(
    "cp-gr-special", "Euler paths, functional graphs and other structures", "mastery", 2, 6, 38,
    covers=[
        "Euler path and circuit conditions, and Hierholzer's algorithm",
        "Functional graphs: rho shape, cycle detection and k-th successor",
        "DSU tree / Kruskal reconstruction tree",
        "Shortest paths in grids with portals",
        "Planar and interval graphs at a glance",
        "Graph problems hiding in statements (state graphs, difference constraints)",
    ],
    brief=md(r"""
        - **Euler circuit** (every edge once, back to start): connected, and every degree even (directed: in = out everywhere). **Euler path:** exactly 0 or 2 odd vertices (directed: one start with out = in + 1, one end with in = out + 1).
        - **Hierholzer:** walk until stuck, push stuck vertices to the answer, reverse. O(m).
        - **Functional graph:** every vertex has one outgoing edge, so each component is one cycle with trees hanging into it (ρ shape). k-th successor by binary lifting, or tail plus `k mod cycle`.
        - **Kruskal reconstruction tree:** each Kruskal union makes a new node weighted w. The max edge on the best u-v route is the weight of their LCA.
        - **Portals in grids:** expand each portal group once, then clear it, or the BFS goes O(k²).
        - **Interval graphs:** colours needed = maximum overlap. **Planar:** E ≤ 3V − 6.
        - **Trap:** many "non-graph" statements are BFS on states.
    """),
    deep=md(r"""
        ### Euler paths and circuits
        An Euler path uses every edge exactly once. The conditions (ignoring isolated vertices, and requiring all edges to be in one connected component):
        - Undirected circuit: every vertex has even degree. Undirected path: exactly two odd vertices, which are the endpoints.
        - Directed circuit: in-degree equals out-degree everywhere. Directed path: one vertex with out = in + 1 (start), one with in = out + 1 (end), all others balanced.

        Euler's 1736 answer to the Königsberg bridges puzzle is the original graph-theory result: four land masses with degrees 5, 3, 3 and 3 have four odd vertices, so no walk crosses each bridge exactly once.

        **Hierholzer's algorithm**, iterative:

        ```cpp
        vector<int> st{start}, path;
        while (!st.empty()) {
            int v = st.back();
            if (!adj[v].empty()) { int u = adj[v].back(); adj[v].pop_back(); st.push_back(u); }
            else { path.push_back(v); st.pop_back(); }
        }
        reverse(path.begin(), path.end());     // check path.size() == m + 1, else the edges weren't connected
        ```

        For undirected graphs, store edge ids in both endpoints' lists and skip ids already used. Typical disguises: rebuild a string from all its overlapping length-2 pieces, chain dominoes end to end, a **de Bruijn sequence** (shortest string containing every k-digit code; it's an Euler circuit on (k−1)-digit states), or "draw the figure without lifting the pen".

        ### Functional graphs
        When each vertex has exactly one successor `f[v]` (permutations, "next[i]", "teleport to a[i]", repeated function application), each component is a cycle with in-trees. Useful facts and tools:
        - Find cycles in O(n) with a state array (unvisited / on current walk / done), or with **Floyd's tortoise and hare** in O(1) memory: move one pointer by 1 and the other by 2 until they meet, then find the cycle start. (The same idea finds the repeated number in an array of n + 1 values from 1..n.)
        - **k-th successor** for huge k (10¹⁸): binary lifting `up[j][v] = up[j−1][up[j−1][v]]` with 60 levels, or walk the tail and reduce the rest modulo the cycle length.
        - In a permutation every vertex is on a cycle; applying it k times moves each element k mod (cycle length) steps around its cycle.

        ### Kruskal reconstruction tree (DSU tree)
        Run Kruskal, but whenever edge (a, b, w) joins two components with roots ra and rb, create a new node x with weight w and make ra and rb its children. After n − 1 unions you have a binary tree with 2n − 1 nodes whose weights never decrease going up.
        - The minimum possible maximum edge on a u-v route is the weight of `lca(u, v)` in this tree.
        - "All vertices reachable from v using only edges of weight ≤ L" is the subtree of the highest ancestor of v with weight ≤ L, found by binary lifting. With an Euler tour, that subtree is a range, so you can ask online questions like "the k-th largest population among cities reachable from v under weight limit L".

        ### Grids with portals and other extras
        Portals (all cells with the same letter are linked) break naive BFS: adding an edge between every pair of same-letter cells is O(k²). Instead, when BFS first reaches a letter, push all its cells and then clear that letter's list so it's never expanded again. Alternatively, add one virtual node per letter (entering costs 1, leaving costs 0) and run 0-1 BFS. Other common extras just enlarge the state: keys and doors (state includes a key bitmask), remaining fuel, facing direction.

        ### Planar and interval graphs at a glance
        - **Planar graphs** (drawable without crossings) satisfy Euler's formula V − E + F = 2, so E ≤ 3V − 6 for V ≥ 3. They're always sparse, which bounds work in problems on maps and circuit layouts; four colours always suffice.
        - **Interval graphs** (vertices are intervals, edges join overlapping ones): the minimum number of colours (rooms, platforms, servers) equals the maximum number of intervals covering one point, achieved by a greedy sweep by start time. Maximum independent set is activity selection: sort by end time, take greedily. Hard problems on general graphs become easy here.

        ### Graphs hiding in statements
        - **State graphs:** a 4-digit lock with forbidden codes, a sliding puzzle, "reach number t from s using operations ×2 and −1". Vertices are states, moves are edges; BFS finds the fewest moves. Check that the number of states fits in memory.
        - **Difference constraints:** "x_b − x_a ≤ w" for many pairs. Make an edge a → b with weight w and run Bellman-Ford from a virtual source with 0-edges to all; a negative cycle means no solution, otherwise distances are a valid assignment.
        - **Relations:** "i must come before j" is a DAG; "i and j must be equal" is DSU; "i and j must differ in a two-valued choice" is bipartite or 2-SAT.

        Use it when: every edge or transition must be used once (Euler), each element points to exactly one next one (functional graph), queries ask for routes under a weight limit (reconstruction tree), or the statement describes states and moves rather than a graph.
    """),
    interview=[
        card("When does a graph have an Euler circuit, and an Euler path?",
             "All edges must be in one connected component. Undirected: circuit iff every degree is even; path iff exactly 0 or 2 vertices have odd degree. Directed: circuit iff in = out everywhere; path iff one vertex has out − in = 1, one has in − out = 1, and the rest are balanced.",
             twists=["A connected undirected graph has exactly one odd-degree vertex. Is that possible?"], trap=True),
        card("How does Hierholzer's algorithm build an Euler circuit in O(m)?",
             "Walk along unused edges until stuck; a stuck vertex can only be the end of the remaining walk, so append it to the answer and back up. Each edge is pushed and popped once. Reverse the collected vertices at the end.",
             twists=["How do you avoid using an undirected edge twice?"]),
        card("Each of n towns has one teleporter to some town. Where are you after 10¹⁸ jumps from town x?",
             "It's a functional graph. Either binary lifting over 60 levels (O(n log k) memory) or walk until you hit a repeated vertex, then reduce the remaining jumps modulo the cycle length.",
             twists=["What if there are 2·10⁵ such queries from different starts?"]),
        card("What is a Kruskal reconstruction tree and what does it answer?",
             "During Kruskal, each union creates a new node with the edge's weight whose children are the two merged roots. The tree is heap-ordered by weight. The LCA's weight is the minimax edge between two vertices, and an ancestor with weight ≤ L has as its subtree all vertices reachable using edges ≤ L.",
             twists=["How would you answer 'how many towns can a truck of height h reach from v' online?"]),
        card("How do you find the minimum number of platforms for a set of train arrival-departure intervals?",
             "It's colouring an interval graph, so the answer is the maximum overlap at any moment: sort the 2n events and sweep, counting active trains.",
             twists=["If a train departs at 10:00 and another arrives at 10:00, do they need different platforms? What decides it?"]),
    ],
    checks=[
        predict(r"""
            vector<vector<int>> adj = {{1}, {2, 3}, {0}, {1}};      // 0→1, 1→2, 1→3, 2→0, 3→1
            vector<int> st{0}, path;
            while (!st.empty()) {
                int v = st.back();
                if (!adj[v].empty()) { int u = adj[v].back(); adj[v].pop_back(); st.push_back(u); }
                else { path.push_back(v); st.pop_back(); }
            }
            reverse(path.begin(), path.end());
            for (int i = 0; i < (int)path.size(); i++) cout << path[i] << (i + 1 < (int)path.size() ? " " : "\n");
            """, ["0 1 3 1 2 0", "0 1 2 0 1 3", "0 1 2 0", "0 2 1 3 1 0"], 0,
                "From 1 it first takes the last edge (1→3), returns to 1, then 1→2→0. Reversing the stuck order gives a valid circuit using all 5 edges."),
        predict(r"""
            // Königsberg: land masses A=0, B=1, C=2, D=3 and seven bridges
            vector<pair<int,int>> bridges = {{0,1},{0,1},{0,2},{0,2},{0,3},{1,3},{2,3}};
            vector<int> deg(4, 0);
            for (auto [a, b] : bridges) { deg[a]++; deg[b]++; }
            int odd = 0;
            for (int d : deg) odd += d % 2;
            cout << odd << " " << (odd == 0 ? "circuit" : odd == 2 ? "path" : "none") << "\n";
            """, ["4 none", "2 path", "0 circuit", "3 none"], 0,
                "Degrees are 5, 3, 3, 3: four odd vertices, so no walk uses every bridge exactly once."),
        predict(r"""
            vector<int> f = {1, 2, 3, 4, 2};              // 0→1→2→3→4→2: tail 0,1 then cycle 2,3,4
            int n = 5, LOG = 60;
            vector<vector<int>> up(LOG, vector<int>(n));
            up[0] = f;
            for (int j = 1; j < LOG; j++) for (int v = 0; v < n; v++) up[j][v] = up[j - 1][up[j - 1][v]];
            long long k = 1000000000000000000LL;
            int v = 0;
            for (int j = 0; j < LOG; j++) if (k >> j & 1) v = up[j][v];
            cout << v << "\n";
            """, ["4", "2", "3", "0"], 0,
                "Two steps reach 2. The remaining 10¹⁸ − 2 steps go round a 3-cycle; 10¹⁸ − 2 ≡ 2 (mod 3), so two more steps from 2 land on 4."),
        predict(r"""
            // tail length and cycle length of x -> (x*x + 1) % 11 starting from 0
            auto f = [](int x) { return (x * x + 1) % 11; };
            vector<int> seen(11, -1);
            int x = 0, step = 0;
            while (seen[x] == -1) { seen[x] = step++; x = f(x); }
            cout << seen[x] << " " << step - seen[x] << "\n";
            """, ["4 2", "2 4", "6 0", "4 6"], 0,
                "Sequence 0, 1, 2, 5, 4, 6, 4, ...: four values before the cycle starts, then the cycle 4 → 6 → 4 of length 2."),
        predict(r"""
            // Kruskal reconstruction tree: new node per union, weighted by the edge
            int n = 4;
            vector<array<int,3>> e = {{2,0,1},{5,1,2},{3,2,3},{7,0,3}};
            sort(e.begin(), e.end());
            vector<int> dsu(2 * n - 1), par(2 * n - 1, -1), val(2 * n - 1, 0);
            iota(dsu.begin(), dsu.end(), 0);
            function<int(int)> find = [&](int x) { return dsu[x] == x ? x : dsu[x] = find(dsu[x]); };
            int nxt = n;
            for (auto [w, a, b] : e) {
                int ra = find(a), rb = find(b);
                if (ra == rb) continue;
                val[nxt] = w; par[ra] = par[rb] = nxt; dsu[ra] = dsu[rb] = nxt; nxt++;
            }
            auto depth = [&](int v) { int d = 0; while (par[v] != -1) { v = par[v]; d++; } return d; };
            auto lca = [&](int a, int b) {
                int da = depth(a), db = depth(b);
                while (da > db) { a = par[a]; da--; }
                while (db > da) { b = par[b]; db--; }
                while (a != b) { a = par[a]; b = par[b]; }
                return a;
            };
            cout << val[lca(0, 3)] << " " << val[lca(2, 3)] << " " << val[lca(0, 1)] << "\n";
            """, ["5 3 2", "7 3 2", "5 5 2", "3 3 2"], 0,
                "Unions happen at weights 2 (0,1), 3 (2,3) and 5 (joining both). The best route from 0 to 3 must cross a 5-edge; the 7-edge is never needed."),
        predict(r"""
            vector<string> grid = {"Sa##", "####", "a.bT"};
            int H = 3, W = 4;
            map<char, vector<pair<int,int>>> portal;
            for (int r = 0; r < H; r++) for (int c = 0; c < W; c++) if (islower(grid[r][c])) portal[grid[r][c]].push_back({r, c});
            vector<vector<int>> d(H, vector<int>(W, -1));
            queue<pair<int,int>> q; q.push({0, 0}); d[0][0] = 0;
            int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
            while (!q.empty()) {
                auto [r, c] = q.front(); q.pop();
                vector<pair<int,int>> nb;
                for (int k = 0; k < 4; k++) nb.push_back({r + dr[k], c + dc[k]});
                if (islower(grid[r][c])) { for (auto p : portal[grid[r][c]]) nb.push_back(p); portal[grid[r][c]].clear(); }
                for (auto [nr, nc] : nb) {
                    if (nr < 0 || nr >= H || nc < 0 || nc >= W || grid[nr][nc] == '#' || d[nr][nc] != -1) continue;
                    d[nr][nc] = d[r][c] + 1; q.push({nr, nc});
                }
            }
            cout << d[2][3] << "\n";
            """, ["5", "-1", "4", "3"], 0,
                "S → a (1), teleport to the other a (2), then three steps right to T (5). Walls make T unreachable without the portal."),
        fill("Fill in Hierholzer's step so the walk continues while the current vertex has unused edges (prints `0 1 2 0`).", r"""
            vector<vector<int>> adj = {{1}, {2}, {0}};
            vector<int> st{0}, path;
            while (!st.empty()) {
                int v = st.back();
                if (____) { int u = adj[v].back(); adj[v].pop_back(); st.push_back(u); }
                else { path.push_back(v); st.pop_back(); }
            }
            reverse(path.begin(), path.end());
            for (int i = 0; i < (int)path.size(); i++) cout << path[i] << (i + 1 < (int)path.size() ? " " : "\n");
            """, ["!adj[v].empty()", "adj[v].empty()", "path.empty()"], 0,
             "Keep walking while unused edges remain; a vertex goes to the answer only when it's stuck.",
             expect="0 1 2 0"),
        review("An AI prints an Euler path for an undirected graph with exactly two odd-degree vertices, but sometimes reports 'impossible'. What's wrong?", r"""
            int start = 0;                                  // any vertex works
            vector<int> path = hierholzer(start);
            if ((int)path.size() != m + 1) cout << "impossible\n";
            else print(path);
            """, ["Line 1: with two odd vertices the path must start at one of them; starting elsewhere gets stuck early",
                  "Line 3: the size should be m", "Hierholzer only works for circuits", "Nothing is wrong"], 0,
               "Start at an odd-degree vertex when one exists (and at a vertex with an edge otherwise)."),
        review("An AI's BFS on a 1000×1000 grid with letter portals runs out of memory when one letter covers half the grid. Why?", r"""
            for (auto& [ch, cells] : portal)
                for (auto a : cells) for (auto b : cells)
                    if (a != b) adj[id(a)].push_back(id(b));      // link every pair of same-letter cells
            // then plain BFS over adj
            """, ["Lines 2-4: k cells of one letter create about k² edges; expand each letter once during BFS (then clear it) or use one virtual node",
                  "Line 4: id() should be r + c", "BFS can't handle portals", "Nothing is wrong"], 0,
               "5·10⁵ cells of one letter would need 2.5·10¹¹ edges. Visiting each portal group once keeps BFS O(HW)."),
        scenario("You must build the shortest string that contains every 3-digit code 000-999 as a substring (to try every PIN of a cheap lock). How?",
                 ["An Euler circuit on the 100 two-digit states with 1000 edges (a de Bruijn sequence)", "Concatenate all 1000 codes",
                  "A Hamiltonian path on the codes", "BFS from 000"], 0,
                 "Each code is an edge from its first two digits to its last two. An Euler circuit uses each once, giving 1000 + 2 characters."),
        concept("Which claim about simple planar graphs with V ≥ 3 is true?",
                ["E ≤ 3V − 6, so they are sparse", "They can have any number of edges", "They always need 5 colours", "They have no cycles"], 0,
                "From Euler's formula V − E + F = 2 and each face having at least 3 edges."),
        order("Put cycle detection in a functional graph in order (prints `3 3`: tail 3, cycle length 3).", [
            "vector<int> f = {1, 2, 3, 4, 5, 3};",
            "vector<int> seen(6, -1);",
            "int x = 0, step = 0;",
            "while (seen[x] == -1) { seen[x] = step++; x = f[x]; }",
            "cout << seen[x] << \" \" << step - seen[x] << \"\\n\";",
        ], "Record the step at which each vertex is first seen; the first repeat gives the tail length and the cycle length.", expect="3 3"),
    ],
    hook=hook(
        "Euler's question was a Sunday walk in Königsberg: cross every bridge exactly once. A functional graph is a game of 'pass the parcel' where each child always passes to the same friend: sooner or later the parcel goes round in a circle forever.",
        "Count odd degrees for Euler; one out-edge means a cycle with tails; unions in Kruskal build a tree.",
    ),
))

TOPICS.append(topic(
    "cp-gr-cycles", "Finding cycles and their properties", "core", 3, 4, 24,
    covers=[
        "Cycle detection with three colours in directed graphs",
        "Recovering the cycle from parent pointers",
        "Undirected cycle detection (skip the parent edge)",
        "Shortest cycle (girth) with BFS from every vertex",
        "Negative cycles with Bellman-Ford, and printing one",
        "Odd cycles and bipartiteness",
        "Cycles in functional graphs",
    ],
    brief=md(r"""
        - **Directed graphs:** DFS with colours: 0 = unvisited, 1 = on the current path, 2 = finished. An edge to a colour-1 vertex is a back edge, so a cycle exists.
        - **Recover the cycle:** store `par[]`; on back edge v → u, walk from v up to u and reverse.
        - **Undirected:** any edge to a visited vertex other than via the edge you arrived by closes a cycle.
        - **Girth:** BFS from each vertex; a non-tree edge (v, u) gives a cycle of length at most `d[v] + d[u] + 1`; the minimum over all starts is exact. O(nm).
        - **Negative cycle:** if Bellman-Ford's n-th round relaxes x, step back `par` n times to land on the cycle, then walk it.
        - A graph is bipartite iff it has no odd cycle.
        - **Functional graphs:** walk with a state array; each component has one cycle.
        - **Trap:** a plain `visited` array falsely reports cycles in directed graphs.
    """),
    deep=md(r"""
        ### Directed: three colours
        A directed graph has a cycle iff DFS finds a **back edge**, an edge to a vertex that is still on the recursion stack. A visited-but-finished vertex doesn't count: in the diamond 0→1, 0→2, 1→3, 2→3, reaching 3 a second time is fine.

        ```cpp
        vector<int> col(n, 0), par(n, -1);
        int cyc_start = -1, cyc_end = -1;
        function<bool(int)> dfs = [&](int v) {
            col[v] = 1;
            for (int u : g[v]) {
                if (col[u] == 0) { par[u] = v; if (dfs(u)) return true; }
                else if (col[u] == 1) { cyc_end = v; cyc_start = u; return true; }
            }
            col[v] = 2;
            return false;
        };
        ```

        ### Recovering the cycle
        When the back edge v → u appears, the cycle is u → ... → v → u along tree edges. Walk `par` from v until you reach u, then reverse:

        ```cpp
        vector<int> cyc{cyc_start};
        for (int v = cyc_end; v != cyc_start; v = par[v]) cyc.push_back(v);
        reverse(cyc.begin() + 1, cyc.end());      // now u, ..., v in edge order
        ```

        This is how a build tool reports "circular import: a → b → c → a" instead of just "cycle found". For deep graphs, convert the DFS to an explicit stack; Kahn's algorithm finds *whether* there is a cycle without recursion, but not the cycle itself directly.

        ### Undirected cycles
        In an undirected DFS or BFS, the edge back to your parent is the edge you came by, not a cycle. Any other edge to a visited vertex closes a cycle. With multi-edges, compare edge ids rather than parent vertices: two parallel edges form a cycle of length 2. A DSU works too: if an edge joins two vertices already in one set, it closes a cycle.

        ### Shortest cycle (girth)
        Run BFS from each vertex s. When BFS from s sees an edge (v, u) that isn't the tree edge to v's parent, there is a closed walk through s of length `d[v] + d[u] + 1`, which contains a cycle no longer than that. When s lies on a shortest cycle, the BFS from s finds exactly its length. So the minimum over all s is the girth:

        ```cpp
        int best = INT_MAX;
        for (int s = 0; s < n; s++) {
            vector<int> d(n, -1), p(n, -1);
            queue<int> q; q.push(s); d[s] = 0;
            while (!q.empty()) {
                int v = q.front(); q.pop();
                for (int u : g[v]) {
                    if (d[u] == -1) { d[u] = d[v] + 1; p[u] = v; q.push(u); }
                    else if (p[v] != u) best = min(best, d[v] + d[u] + 1);
                }
            }
        }
        ```

        That's O(nm), fine for n ≤ 3000-5000. For a directed graph, the shortest cycle through s is the shortest path from s back to s; BFS from every s again gives O(nm). With weights, run Dijkstra from each vertex, or for "shortest cycle through edge (a, b)" remove the edge and take dist(a, b) + w.

        ### Negative cycles: finding one
        Initialise every distance to 0 (as if a virtual source had 0-edges to all vertices) so any negative cycle is found, not just those reachable from one vertex. Run n rounds, remembering the last vertex x relaxed in round n. x may hang off the cycle rather than sit on it, so step `x = par[x]` n times: after that many steps you are certainly on the cycle. Then walk `par` until you return.

        ```cpp
        for (int i = 0; i < n; i++) x = par[x];
        vector<int> cyc;
        for (int v = x; ; v = par[v]) { cyc.push_back(v); if (v == x && cyc.size() > 1) break; }
        reverse(cyc.begin(), cyc.end());
        ```

        This is the arbitrage detector from the shortest-paths topic, now printing the actual trades.

        ### Odd cycles
        A graph is bipartite iff it has no odd cycle. BFS 2-colouring finds an edge (v, u) with the same colour if one exists; walking both ends up the BFS tree to their meeting point gives an odd cycle (the two tree paths have equal length, plus the edge). Odd cycles matter in matching (bipartite results stop holding), parity puzzles, and 2-colouring tasks.

        ### Functional graphs
        With one outgoing edge per vertex, walk from each unvisited vertex marking states 0 (new), 1 (on this walk), 2 (done). If the walk hits a state-1 vertex, the part of the walk from that vertex onwards is a new cycle; if it hits a state-2 vertex, the walk joined an old component. Every vertex is processed once: O(n). In a permutation, every vertex is on a cycle, and the cycle lengths give the order of the permutation (their LCM) and the minimum swaps to sort (n − number of cycles).

        Use it when: you must report a dependency loop, prove an order exists, find the shortest loop in a network, print a profitable cycle, or analyse where repeated application of a mapping ends up.
    """),
    interview=[
        card("Why do directed graphs need three colours for cycle detection?",
             "Reaching an already-visited vertex isn't a cycle if that vertex is finished; it may just be a second path to it (a diamond). Only an edge to a vertex still on the current DFS path (grey) closes a cycle.",
             twists=["Why is a plain visited array enough for undirected graphs?"]),
        card("How do you print the cycle you found, not just report one exists?",
             "Keep parent pointers. On back edge v → u, walk parents from v up to u, then reverse to get u → ... → v, and the back edge closes it.",
             twists=["How would you print a cycle of minimum length instead of any cycle?"]),
        card("How do you find the shortest cycle in an undirected unweighted graph?",
             "BFS from every vertex; for each non-tree edge (v, u) take d[v] + d[u] + 1; the minimum over all starts is the girth. O(nm).",
             twists=["Why isn't one BFS from a single vertex enough?", "What changes for a directed graph?"]),
        card("Bellman-Ford tells you a negative cycle exists. How do you output it?",
             "Take a vertex relaxed in the n-th round, follow parent pointers n times to be sure you're on the cycle, then follow parents until you return to that vertex, and reverse.",
             twists=["Why can't you start walking the cycle from the relaxed vertex directly?"], trap=True),
        card("What's the minimum number of swaps to sort a permutation?",
             "n minus the number of cycles of the permutation: each swap can split one cycle into two, and a sorted permutation has n cycles of length 1.",
             twists=["What if only adjacent swaps are allowed?"]),
    ],
    checks=[
        predict(r"""
            auto hasCycle = [](int n, vector<pair<int,int>> E) {
                vector<vector<int>> g(n);
                for (auto [a, b] : E) g[a].push_back(b);
                vector<int> col(n, 0);
                function<bool(int)> dfs = [&](int v) {
                    col[v] = 1;
                    for (int u : g[v]) {
                        if (col[u] == 1) return true;
                        if (col[u] == 0 && dfs(u)) return true;
                    }
                    col[v] = 2;
                    return false;
                };
                for (int v = 0; v < n; v++) if (col[v] == 0 && dfs(v)) return true;
                return false;
            };
            cout << (hasCycle(4, {{0,1},{0,2},{1,3},{2,3}}) ? "yes" : "no") << " "
                 << (hasCycle(4, {{0,1},{0,2},{1,3},{2,3},{3,0}}) ? "yes" : "no") << "\n";
            """, ["no yes", "yes yes", "no no", "yes no"], 0,
                "The diamond reaches 3 twice, but 3 is finished (colour 2) the second time. Adding 3→0 creates a back edge to the grey vertex 0."),
        predict(r"""
            int n = 5;
            vector<vector<int>> g(n);
            g[0] = {1}; g[1] = {2}; g[2] = {3}; g[3] = {1, 4};
            vector<int> col(n, 0), par(n, -1);
            int cs = -1, ce = -1;
            function<bool(int)> dfs = [&](int v) {
                col[v] = 1;
                for (int u : g[v]) {
                    if (col[u] == 0) { par[u] = v; if (dfs(u)) return true; }
                    else if (col[u] == 1) { ce = v; cs = u; return true; }
                }
                col[v] = 2;
                return false;
            };
            dfs(0);
            vector<int> cyc{cs};
            for (int v = ce; v != cs; v = par[v]) cyc.push_back(v);
            reverse(cyc.begin() + 1, cyc.end());
            for (int x : cyc) cout << x << " ";
            cout << cs << "\n";
            """, ["1 2 3 1", "3 2 1 3", "0 1 2 3 0", "1 3 2 1"], 0,
                "The back edge is 3 → 1. Walking parents from 3 gives 3, 2 (stopping at 1), so after the reverse the cycle reads 1 → 2 → 3 → 1."),
        predict(r"""
            int n = 7;
            vector<vector<int>> g(n);
            auto add = [&](int a, int b) { g[a].push_back(b); g[b].push_back(a); };
            add(0, 1); add(1, 2); add(2, 3); add(3, 4); add(4, 0);      // a 5-cycle
            add(2, 5); add(5, 6); add(6, 3);                            // 2-3-6-5 is a 4-cycle
            int best = INT_MAX;
            for (int s = 0; s < n; s++) {
                vector<int> d(n, -1), p(n, -1);
                queue<int> q; q.push(s); d[s] = 0;
                while (!q.empty()) {
                    int v = q.front(); q.pop();
                    for (int u : g[v]) {
                        if (d[u] == -1) { d[u] = d[v] + 1; p[u] = v; q.push(u); }
                        else if (p[v] != u) best = min(best, d[v] + d[u] + 1);
                    }
                }
            }
            cout << best << "\n";
            """, ["4", "5", "3", "6"], 0,
                "The shortest cycle is 2-3-6-5. BFS from a vertex on it (say 2) finds length 4 exactly."),
        predict(r"""
            int n = 5;
            vector<array<int,3>> edges = {{0,1,1},{1,2,-3},{2,3,1},{3,1,1},{3,4,2}};
            vector<long long> d(n, 0); vector<int> par(n, -1);
            int x = -1;
            for (int it = 0; it < n; it++) {
                x = -1;
                for (auto [a, b, w] : edges) if (d[a] + w < d[b]) { d[b] = d[a] + w; par[b] = a; x = b; }
            }
            if (x == -1) { cout << "none\n"; return 0; }
            for (int i = 0; i < n; i++) x = par[x];
            vector<int> cyc;
            for (int v = x; ; v = par[v]) { cyc.push_back(v); if (v == x && cyc.size() > 1) break; }
            reverse(cyc.begin(), cyc.end());
            set<int> on(cyc.begin(), cyc.end());
            cout << on.size() << " " << (on.count(1) && on.count(2) && on.count(3) ? "1-2-3" : "other") << "\n";
            """, ["3 1-2-3", "4 other", "none", "5 other"], 0,
                "1 → 2 → 3 → 1 weighs −3 + 1 + 1 = −1. Stepping back n times lands inside it, and walking parents prints exactly those three vertices."),
        predict(r"""
            vector<int> f = {1, 2, 0, 0, 5, 4, 4};
            int n = 7, onCycle = 0, cycles = 0;
            vector<int> state(n, 0);
            for (int s = 0; s < n; s++) {
                vector<int> walk; int v = s;
                while (state[v] == 0) { state[v] = 1; walk.push_back(v); v = f[v]; }
                if (state[v] == 1) {
                    cycles++;
                    for (int i = (int)walk.size() - 1; ; i--) { onCycle++; if (walk[i] == v) break; }
                }
                for (int w : walk) state[w] = 2;
            }
            cout << onCycle << " " << cycles << "\n";
            """, ["5 2", "7 2", "3 1", "5 3"], 0,
                "Cycles 0→1→2→0 and 4→5→4. Vertices 3 and 6 are on tails, so 5 vertices lie on 2 cycles."),
        fill("Fill in the back-edge test for a directed graph (prints `no`: the diamond has no cycle).", r"""
            int n = 4;
            vector<vector<int>> g = {{1, 2}, {3}, {3}, {}};
            vector<int> col(n, 0);
            function<bool(int)> dfs = [&](int v) {
                col[v] = 1;
                for (int u : g[v]) {
                    if (____) return true;
                    if (col[u] == 0 && dfs(u)) return true;
                }
                col[v] = 2;
                return false;
            };
            cout << (dfs(0) ? "yes" : "no") << "\n";
            """, ["col[u] == 1", "col[u] != 0", "col[u] == 2"], 0,
             "Only a grey (on-stack) vertex closes a cycle. Treating a finished vertex as a cycle reports one for the diamond.",
             expect="no"),
        review("An AI's dependency checker says every project with shared libraries has a circular import. Which line is wrong?", r"""
            vector<char> visited(n, 0);
            bool dfs(int v) {
                visited[v] = 1;
                for (int u : g[v]) {
                    if (visited[u]) return true;          // seen before: cycle!
                    if (dfs(u)) return true;
                }
                return false;
            }
            """, ["Line 5: a visited vertex may be finished (a shared dependency), not on the current path; use three colours",
                  "Line 3: visited should be set after the loop", "Line 6: the recursion is too deep", "Nothing is wrong"], 0,
               "Two modules both importing `utils` reach it twice without any cycle. Only an edge to a vertex still on the stack is a cycle."),
        review("An AI finds the shortest cycle of an undirected graph like this. Why is it sometimes too large?", r"""
            int best = INT_MAX;
            bfs(0);                                    // fills d[] and p[] from vertex 0 only
            for (int v = 0; v < n; v++)
                for (int u : g[v]) if (d[v] != -1 && d[u] != -1 && p[v] != u && p[u] != v)
                    best = min(best, d[v] + d[u] + 1);
            """, ["Line 2: one BFS only measures cycles through vertex 0's tree well; run BFS from every vertex and take the minimum",
                  "Line 5: should be d[v] + d[u] − 1", "Line 4: p[u] != v is wrong", "Nothing is wrong"], 0,
               "From far away, a short cycle's two sides can be counted via long tree paths. The minimum over all starts is exact."),
        scenario("A package manager must refuse to install when dependencies are circular, and must print the loop like `a → b → c → a`. n = 10⁵. What do you implement?",
                 ["Iterative three-colour DFS with parent pointers; on a back edge, walk parents to print the cycle", "Kahn's algorithm and print the leftovers in any order",
                  "BFS from every package", "DSU over the dependency edges"], 0,
                 "Kahn tells you a cycle exists, and its leftovers include vertices that only depend on the cycle. Parent pointers give the exact loop."),
        scenario("A trading desk's Bellman-Ford check says some sequence of currency swaps is profitable. The desk wants the actual sequence. What's the key step?",
                 ["Take a vertex relaxed in round n, follow parents n times to get onto the cycle, then follow parents around it", "Print the vertex relaxed last",
                  "Rerun Dijkstra from that vertex", "Print all vertices with negative distance"], 0,
                 "The last relaxed vertex can be on a tail leading out of the cycle; n parent steps guarantee you're inside it."),
        concept("Which statement is true?",
                ["A graph is bipartite iff it has no odd cycle", "Every graph with a cycle is not bipartite", "Trees can have odd cycles",
                 "A graph with an even cycle can't be bipartite"], 0,
                "Even cycles are fine for 2-colouring; only odd cycles force a clash."),
        order("Put negative-cycle recovery in order (prints `2 1 2`: the cycle 2 → 1 → 2 of weight −1).", [
            "vector<array<int,3>> edges = {{0,1,1},{1,2,-2},{2,1,1}};",
            "int n = 3; vector<long long> d(n, 0); vector<int> par(n, -1); int x = -1;",
            "for (int it = 0; it < n; it++) { x = -1; for (auto [a, b, w] : edges) if (d[a] + w < d[b]) { d[b] = d[a] + w; par[b] = a; x = b; } }",
            "for (int i = 0; i < n; i++) x = par[x];",
            "vector<int> cyc; for (int v = x; ; v = par[v]) { cyc.push_back(v); if (v == x && cyc.size() > 1) break; }",
            "reverse(cyc.begin(), cyc.end());",
            "cout << cyc[0] << \" \" << cyc[1] << \" \" << cyc[2] << \"\\n\";",
        ], "Relax n rounds, step back n times onto the cycle, walk it, reverse into edge order, print.", expect="2 1 2"),
    ],
    hook=hook(
        "Grey vertices are people currently in a relay of favours: if someone still waiting asks a person who is also still waiting, the favour loops forever. Finished (black) people already settled their part, so asking them again is no loop at all.",
        "Grey means on the path; walk parents to print; BFS from every vertex for the shortest loop.",
    ),
))


MEDIA = {
    "cp-gr-traversal": [
        diagram(
            "Multi-source BFS in layers",
            "All sources start at distance 0, as if one virtual source fed them; each layer is one step farther from the nearest source.",
            [
                box("v", "virtual source", 0, 1, "distance -1", "muted"),
                box("a", "source A", 1, 0, "d = 0", "accent"),
                box("b", "source B", 1, 2, "d = 0", "accent"),
                box("l1", "layer 1", 2, 1, "d = 1", "plain"),
                box("l2", "layer 2", 3, 1, "d = 2", "plain"),
                box("l3", "layer 3", 4, 1, "d = 3", "plain"),
            ],
            [arrow("v", "a", "0", dashed=True), arrow("v", "b", "0", dashed=True), arrow("a", "l1"), arrow("b", "l1"),
             arrow("l1", "l2"), arrow("l2", "l3")],
        ),
    ],
    "cp-gr-dag": [
        diagram(
            "Kahn's algorithm layer by layer",
            "Edges 5→2, 5→0, 4→0, 4→1, 2→3, 3→1. Each column holds vertices freed once the previous columns are output.",
            [
                box("v4", "4", 0, 0, "in-degree 0", "accent"),
                box("v5", "5", 0, 2, "in-degree 0", "accent"),
                box("v2", "2", 1, 2, "freed by 5", "plain"),
                box("v0", "0", 1, 0, "freed by 4 and 5", "plain"),
                box("v3", "3", 2, 2, "freed by 2", "plain"),
                box("v1", "1", 3, 1, "freed by 4 and 3", "plain"),
            ],
            [arrow("v5", "v2"), arrow("v5", "v0"), arrow("v4", "v0"), arrow("v4", "v1"), arrow("v2", "v3"), arrow("v3", "v1")],
        ),
    ],
    "cp-gr-scc": [
        diagram(
            "SCCs shrink to a DAG",
            "Each strongly connected component becomes one vertex of the condensation. Two sources and one sink here, so two new edges make the graph strongly connected.",
            [
                box("a", "{0, 1, 2}", 0, 0, "source SCC", "name"),
                box("c", "{6, 7}", 0, 2, "source SCC", "name"),
                box("b", "{3, 4, 5}", 2, 1, "sink SCC", "accent"),
            ],
            [arrow("a", "b", "2 → 3"), arrow("c", "b", "6 → 5")],
        ),
    ],
    "cp-gr-trees": [
        diagram(
            "Binary lifting jumps",
            "up[v][j] stores the 2^j-th ancestor. Any k-th ancestor is a few jumps, one per set bit of k.",
            [
                box("v", "v", 0, 4, "depth d", "accent"),
                box("p1", "parent", 0, 3, "up[v][0]", "plain"),
                box("p2", "2nd ancestor", 0, 2, "up[v][1]", "plain"),
                box("p4", "4th ancestor", 0, 0, "up[v][2]", "plain"),
                box("k", "k = 6 = 4 + 2", 2, 2, "jump 2, then 4", "muted"),
            ],
            [arrow("v", "p1", "2^0"), arrow("v", "p2", "2^1", dashed=True), arrow("v", "p4", "2^2", dashed=True)],
        ),
    ],
    "cp-gr-hld-centroid": [
        diagram(
            "Heavy chains in the example tree",
            "Heavy edges (solid) follow the largest subtree: chain 0-1-4-6 and chain 2-5. Light edges (dashed) start new chains; a path crosses O(log n) of them.",
            [
                box("n0", "0", 1, 0, "size 8, head 0", "accent"),
                box("n1", "1", 1, 1, "size 5, head 0", "accent"),
                box("n4", "4", 1, 2, "size 3, head 0", "accent"),
                box("n6", "6", 1, 3, "size 1, head 0", "accent"),
                box("n2", "2", 3, 1, "size 2, head 2", "name"),
                box("n5", "5", 3, 2, "size 1, head 2", "name"),
                box("n3", "3", 0, 2, "head 3", "plain"),
                box("n7", "7", 2, 3, "head 7", "plain"),
            ],
            [arrow("n0", "n1"), arrow("n1", "n4"), arrow("n4", "n6"), arrow("n2", "n5"),
             arrow("n0", "n2", dashed=True), arrow("n1", "n3", dashed=True), arrow("n4", "n7", dashed=True)],
        ),
    ],
    "cp-gr-flows": [
        diagram(
            "Project selection as a min cut",
            "Profits on edges out of s, tool costs on edges into t, infinite edges for 'needs'. Best profit = total profit − min cut = 15 − 12 = 3.",
            [
                box("s", "s", 0, 1, None, "name"),
                box("p1", "project 1", 1, 0, "profit 10", "accent"),
                box("p2", "project 2", 1, 2, "profit 5", "accent"),
                box("t0", "tool A", 3, 0, "cost 4", "plain"),
                box("t1", "tool B", 3, 1, "cost 3", "plain"),
                box("t2", "tool C", 3, 2, "cost 6", "plain"),
                box("t", "t", 4, 1, None, "name"),
            ],
            [arrow("s", "p1", "10"), arrow("s", "p2", "5"), arrow("p1", "t0", "∞"), arrow("p1", "t1", "∞"),
             arrow("p2", "t1", "∞"), arrow("p2", "t2", "∞"), arrow("t0", "t", "4"), arrow("t1", "t", "3"), arrow("t2", "t", "6")],
        ),
    ],
    "cp-gr-special": [
        diagram(
            "A functional graph is a ρ",
            "f = {1, 2, 3, 4, 2}: a tail 0 → 1 runs into the cycle 2 → 3 → 4 → 2. After the tail, k steps reduce to k mod 3.",
            [
                box("v0", "0", 0, 1, "tail", "muted"),
                box("v1", "1", 1, 1, "tail", "muted"),
                box("v2", "2", 2, 1, "cycle start", "accent"),
                box("v3", "3", 3, 0, "cycle", "plain"),
                box("v4", "4", 3, 2, "cycle", "plain"),
            ],
            [arrow("v0", "v1"), arrow("v1", "v2"), arrow("v2", "v3"), arrow("v3", "v4"), arrow("v4", "v2")],
        ),
    ],
}
