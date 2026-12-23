# Competitive programming roadmap outline

Contest C++ from Codeforces Div 3 to ICPC regionals, plus the puzzle-style coding and probability that
quant firms test. Topic ids start with `cp-`. Snippets are C++20 (g++ -O2), the contest default.
Problems are our own: never copy statements from Codeforces, AtCoder, CodeChef or ICPC sets.
Format as in content-src/roadmaps/cpp/OUTLINE.md.

## s00_start · Getting started in contests
Goal: Set up a contest environment, read constraints, and get your first Accepted verdicts.

### cp-start-what · What competitive programming is and why it helps · core
- contests: Codeforces, AtCoder, CodeChef, LeetCode contests, ICPC
- ratings and divisions
- how CP skill maps to interviews and quant firms
- the loop: solve, upsolve, learn the technique
- choosing C++ for speed and the STL
- realistic progress over months

### cp-start-setup · A contest template, fast I/O and compiling · core
- a minimal template: includes, fast I/O, main with test cases
- ios::sync_with_stdio(false) and cin.tie(nullptr)
- long long by default for sums
- compiling with warnings and sanitizers locally
- reading until end of input
- printing with "\n" not endl

### cp-start-verdicts · Judges, verdicts and constraints · core
- AC, WA, TLE, MLE, RE and what each usually means
- about 10⁸ simple operations per second
- reading n ≤ 10⁵ as "O(n log n) is fine"
- memory limits and array sizes
- multiple test cases and the sum-of-n guarantee
- hacks and uphacks

## s01_implementation · Implementation and brute force
Goal: Turn statements into correct code quickly, and know when brute force is enough.

### cp-impl-simulation · Simulation and careful implementation · core
- reading the statement twice
- simulating exactly what is described
- grids, directions arrays and bounds checks
- string processing
- off-by-one and overflow checks
- writing helper functions to stay clear

### cp-impl-brute · Brute force, complete search and bitmasks · core
- iterating over all subsets with bitmasks
- next_permutation for all orders
- nested loops within the limits
- pruning a search
- brute force as a checker for faster solutions
- meet in the middle preview

### cp-impl-constructive · Constructive problems · interview
- building an answer that satisfies conditions
- small cases first and finding a pattern
- parity and invariants
- printing any valid answer
- proving the construction works
- typical Div 2 A/B constructions

### cp-impl-stress · Stress testing and debugging under time · core
- a brute-force solution and a random test generator
- comparing outputs in a loop
- shrinking a failing test
- debug prints that don't reach the judge
- assertions in local runs
- common causes of WA on test 2

### cp-impl-stl · The STL for contests: sort, bounds, unique and compression · core
- sorting with lambdas and pairs
- lower_bound and upper_bound on vectors
- sort + unique + erase for distinct values
- coordinate compression
- accumulate, iota, max_element
- map and set when values are huge

### cp-impl-cpp-traps · C++ speed tricks and traps in contests · interview
- int overflow and when to use long long
- recursion depth and stack size
- vector<bool> and bitset
- endl, cin without sync and slow I/O
- global arrays vs vectors
- undefined behaviour that passes samples and fails tests

## s02_math · Number theory and combinatorics
Goal: Use the number theory and counting that most contest maths needs.

### cp-math-primes · Primes, sieves and factorisation · core
- trial division up to √n
- sieve of Eratosthenes and linear sieve
- smallest prime factor sieve for fast factorisation
- counting divisors and sum of divisors
- primes up to 10⁷ in memory
- Miller-Rabin and Pollard's rho at a glance

### cp-math-gcd · GCD, LCM and the extended Euclid algorithm · core
- gcd and lcm without overflow
- extended Euclid: ax + by = gcd(a, b)
- linear Diophantine equations
- gcd of a range and prefix gcds
- std::gcd and std::lcm
- gcd tricks in array problems

### cp-math-modular · Modular arithmetic and inverses · core
- arithmetic mod 10⁹+7 and 998244353
- fast exponentiation
- inverse by Fermat's little theorem
- inverse by extended Euclid
- negative numbers and mod
- a modint struct

### cp-math-combinatorics · nCr, factorials and counting · interview
- precomputing factorials and inverse factorials
- nCr mod p in O(1)
- stars and bars
- inclusion-exclusion
- Catalan numbers
- Lucas theorem for small primes

### cp-math-advanced-nt · Euler's totient, CRT and multiplicative functions · mastery
- Euler's totient and its sieve
- Euler's theorem for exponents mod m
- Chinese remainder theorem
- Möbius function and inversion
- discrete logarithm (baby-step giant-step)
- primitive roots

### cp-math-matrix · Matrix exponentiation and linear recurrences · interview
- writing a recurrence as a matrix
- fast matrix power
- Fibonacci in O(log n)
- counting paths of length k
- linear recurrences of order k
- Berlekamp-Massey at a glance

### cp-math-probability · Probability and expected value in contests · interview
- linearity of expectation
- expected value DP
- probabilities modulo a prime
- geometric distribution and "expected tries"
- random walks
- contribution technique

### cp-math-floor · Floor sums and the harmonic lemma · interview
- n/i takes O(√n) distinct values
- iterating blocks of equal floor(n/i)
- sum of divisors up to n
- harmonic series bounds: n/1 + n/2 + ... is O(n log n)
- floor and ceil with negatives
- divisor enumeration tricks

### cp-math-bits · Bitwise mathematics · interview
- XOR properties and prefix XOR
- AND/OR over ranges
- bit-by-bit counting arguments
- maximum XOR pair
- sums of XOR over all pairs
- lowbit tricks

### cp-math-linear · Gaussian elimination and the XOR basis · mastery
- solving linear systems
- elimination mod p
- rank and determinant
- linear basis over GF(2)
- maximum subset XOR
- counting reachable XOR values

## s03_greedy_search · Greedy, sorting and search techniques
Goal: Use greedy arguments, sorting, binary search and two pointers the contest way.

### cp-gs-greedy · Greedy with proofs · interview
- exchange arguments
- sorting by a key or a ratio
- greedy with a priority queue
- scheduling with deadlines
- counterexamples that kill a greedy idea
- regret greedy

### cp-gs-binary-search · Binary search on the answer and parallel binary search · interview
- monotonic predicates
- binary search over answers in big ranges
- precision with doubles
- parallel binary search at a glance
- binary search on prefix structures
- off-by-one templates that don't break

### cp-gs-two-pointers · Two pointers and sliding windows in contests · core
- two pointers on sorted arrays
- windows with a condition maintained by counts
- counting subarrays with a property
- two pointers on two arrays
- monotonic deque windows
- amortised analysis

### cp-gs-ternary · Ternary search and convexity · mastery
- unimodal functions
- ternary search on integers and reals
- golden-section search
- convexity proofs
- when binary search on the derivative is better
- slope trick at a glance

### cp-gs-meet-middle · Meet in the middle and bitset tricks · mastery
- splitting a 2ⁿ search into two 2^(n/2) halves
- subset sums with sorting and two pointers
- std::bitset for 64x speed-ups
- bitset knapsack
- bitset reachability
- when n ≤ 40 means meet in the middle

### cp-gs-sweep · Sweep line and events · interview
- turning intervals into start and end events
- sorting ties correctly
- maximum overlap
- sweep with a multiset
- coordinate compression with sweeps
- 2D problems reduced to 1D sweeps

### cp-gs-contribution · Counting by contribution · interview
- counting each element's share of the answer
- sum over all subarrays of min or max
- pairs counting with sorting
- contribution of each bit
- contribution in trees (edges)
- avoiding double counting

## s04_ds · Data structures for contests
Goal: Answer range queries and updates quickly with the standard contest data structures.

### cp-ds-prefix-sparse · Prefix sums, difference arrays and sparse tables · core
- 1D and 2D prefix sums
- difference arrays for offline range updates
- sparse table for idempotent range queries (min, gcd)
- O(1) range minimum after O(n log n) build
- binary lifting on arrays
- choosing the simplest structure that works

### cp-ds-fenwick · Fenwick trees (BIT) · interview
- point update, prefix query
- range update, point query
- counting inversions
- order statistics with a BIT
- 2D Fenwick
- coordinate compression

### cp-ds-segment-tree · Segment trees · interview
- building, point update, range query
- any associative combine: sum, min, gcd, matrix
- iterative vs recursive implementations
- finding the first index satisfying a condition (descent)
- merging nodes with extra information
- memory and constant factors

### cp-ds-lazy · Lazy propagation and segment tree beats · mastery
- range add, range assign
- composing lazy tags in the right order
- range chmin with segment tree beats at a glance
- persistent segment trees
- dynamic (sparse) segment trees
- debugging lazy trees

### cp-ds-dsu · Disjoint set union in depth · interview
- path compression and union by size
- DSU with extra data (sizes, sums, parity)
- DSU with rollback
- offline connectivity tricks
- DSU on edges sorted by weight
- small-to-large merging

### cp-ds-ordered · Ordered sets, multisets and policy-based structures · interview
- std::set and multiset for order statistics by iteration
- erasing one copy from a multiset
- __gnu_pbds ordered_set with find_by_order and order_of_key
- map of intervals
- priority queues with deletion
- custom comparators

### cp-ds-sqrt · Square-root decomposition and Mo's algorithm · mastery
- blocks of size √n
- Mo's ordering for offline range queries
- add/remove operations
- Mo's with updates at a glance
- sqrt tricks on queries
- choosing the block size

### cp-ds-hashing · Hashing in contests and anti-hash tests · interview
- unordered_map pitfalls and custom hashes (splitmix64)
- polynomial string hashing with two mods
- hashing sets and multisets (XOR or sum hashing)
- birthday paradox and collision odds
- gp_hash_table
- when to use a sorted vector instead

### cp-ds-monotonic · Monotonic stacks and deques in contests · core
- previous and next smaller elements
- counting subarrays where an element is the minimum
- sliding window min and max
- histogram-type problems
- monotonic queues in DP
- amortised O(n)

### cp-ds-treap · Treaps and implicit treaps · mastery
- random priorities and expected depth
- split and merge
- implicit keys for sequence operations
- reversing a range
- order statistics
- treaps vs pbds vs segment trees

## s05_dp · Dynamic programming for contests
Goal: Recognise DP families fast and apply the standard optimisations.

### cp-dp-classic · Classic DP refresher: knapsack, LIS, LCS, grids · core
- state, transition, base case, answer
- 0/1 and unbounded knapsack
- LIS in O(n log n)
- LCS and edit distance
- grid paths
- iterative DP to avoid stack overflow

### cp-dp-bitmask · Bitmask DP · interview
- states over subsets
- travelling salesman in O(2ⁿ n²)
- assignment problems
- iterating submasks in O(3ⁿ)
- profile DP on broken grids
- memory limits for 2ⁿ states

### cp-dp-digit · Digit DP · interview
- counting numbers in [L, R] with a property
- the tight flag
- leading zeros
- memoising on (position, state, tight)
- sum of digits and divisibility states
- turning [L, R] into f(R) − f(L−1)

### cp-dp-tree · DP on trees and rerooting · interview
- subtree DP with DFS
- independent sets and matchings on trees
- knapsack on trees and its O(n²) bound
- rerooting to get answers for every root
- iterative DFS orders
- small-to-large on trees

### cp-dp-sos · SOS DP and subset transforms · mastery
- sum over subsets in O(2ⁿ n)
- superset sums
- counting pairs with AND/OR conditions
- zeta and Möbius transforms
- XOR transforms (Walsh-Hadamard) at a glance
- applications to counting

### cp-dp-optimisations · DP optimisations: CHT, Li Chao, divide and conquer, Knuth · mastery
- convex hull trick for linear transitions
- Li Chao tree
- divide and conquer optimisation and the monotone split point
- Knuth's optimisation
- aliens trick (Lagrangian relaxation)
- recognising when each applies

### cp-dp-expectation · Probability and expected-value DP · interview
- expected steps with a DP over states
- states with self-loops and solving for E
- probabilities mod p
- DP over permutations
- inclusion-exclusion with DP
- Markov chains and matrix methods

### cp-dp-intervals · Interval DP · interview
- dp[l][r] over segments
- merging stones style problems
- palindromic segment DP
- O(n³) and Knuth for O(n²)
- iterating by length
- reconstructing the split

### cp-dp-counting · Counting DP with combinatorics · interview
- counting sequences with constraints
- partitions and compositions
- DP with prefix sums for speed
- counting modulo a prime
- inclusion-exclusion with DP
- states that count, not optimise

### cp-dp-strings · DP on strings and automata · mastery
- DP over KMP or Aho-Corasick states
- counting strings avoiding patterns
- edit-distance style variants
- subsequence counting
- lexicographic k-th answers
- matrix power on automaton DPs

## s06_graphs · Graph algorithms
Goal: Apply the full contest graph toolkit, from BFS to flows.

### cp-gr-traversal · BFS, DFS, 0-1 BFS and grid graphs · core
- adjacency lists with vectors
- BFS distances and multi-source BFS
- iterative DFS to avoid deep recursion
- 0-1 BFS with a deque
- bipartite checks
- connected components and cycles

### cp-gr-shortest · Shortest paths in contests · interview
- Dijkstra with a priority queue and stale-entry skip
- Bellman-Ford and negative cycles
- Floyd-Warshall
- shortest paths with extra state (layers)
- counting shortest paths
- SPFA and why it can be hacked

### cp-gr-mst · Minimum spanning trees and their properties · interview
- Kruskal and Prim
- unique MST and second-best MST
- MST with forced edges
- minimum bottleneck paths
- Boruvka at a glance
- DSU in Kruskal

### cp-gr-dag · DAGs, topological order and DP on DAGs · core
- topological sort (Kahn, DFS)
- longest and shortest paths in DAGs
- counting paths in DAGs
- lexicographically smallest topological order
- detecting cycles
- DAG DP as general DP

### cp-gr-scc · Strongly connected components and 2-SAT · interview
- Tarjan and Kosaraju
- the condensation DAG
- 2-SAT with implication graphs
- reading a 2-SAT assignment
- bridges and articulation points
- biconnected components

### cp-gr-trees · Tree techniques: LCA, binary lifting and Euler tours · interview
- LCA with binary lifting
- distances on trees
- Euler tour and subtree ranges
- LCA with RMQ
- k-th ancestor queries
- tree diameter and centre

### cp-gr-hld-centroid · Heavy-light and centroid decomposition · mastery
- heavy-light decomposition for path queries
- combining HLD with segment trees
- centroid decomposition
- counting paths with a property
- small-to-large merging
- choosing between them

### cp-gr-flows · Max flow, matching and min-cost flow · mastery
- Dinic's algorithm
- bipartite matching (Kuhn, Hopcroft-Karp)
- min-cut and its applications
- min-cost max-flow
- König's theorem and vertex covers
- modelling problems as flows

### cp-gr-special · Euler paths, functional graphs and other structures · mastery
- Euler path and circuit (Hierholzer)
- functional graphs and cycle detection
- DSU tree / Kruskal reconstruction tree
- shortest paths in grids with portals
- planar and interval graphs at a glance
- graph problems hiding in statements

### cp-gr-cycles · Finding cycles and their properties · core
- cycle detection with colours in directed graphs
- recovering the cycle
- shortest cycle (girth) with BFS
- negative cycles with Bellman-Ford
- odd cycles and bipartiteness
- cycles in functional graphs

## s07_strings · String algorithms
Goal: Match, hash and index strings with the contest-standard algorithms.

### cp-str-prefix-z · Prefix function, Z-function and KMP · interview
- the prefix function
- KMP matching
- Z-function and its uses
- periods and borders
- counting occurrences
- automaton from the prefix function

### cp-str-hashing · String hashing · interview
- polynomial hashing and choosing bases
- double hashing
- comparing substrings in O(1)
- longest common substring with binary search
- palindromes with forward and backward hashes
- anti-hash cases

### cp-str-palindromes · Manacher and palindromic trees · mastery
- Manacher in O(n)
- counting palindromic substrings
- eertree (palindromic tree)
- palindrome partitioning
- hashing alternatives
- edge cases with even lengths

### cp-str-trie-aho · Tries and Aho-Corasick · interview
- tries for prefixes
- binary trie for XOR queries
- Aho-Corasick for many patterns
- failure links
- DP on the automaton
- memory layouts

### cp-str-suffix · Suffix arrays and suffix automata · mastery
- suffix array in O(n log n)
- LCP array (Kasai)
- distinct substrings
- suffix automaton construction
- counting occurrences with the automaton
- choosing between them

### cp-str-basics · String basics for contests · core
- frequency arrays and counting
- lexicographic order and its tricks
- palindromes by two pointers
- substrings vs subsequences
- string to number and back
- building answers greedily character by character

## s08_geometry · Computational geometry
Goal: Solve the geometry that contests ask without precision bugs.

### cp-geo-basics · Points, vectors and the cross product · interview
- points as integer pairs
- dot and cross products
- orientation test
- segment intersection
- point in polygon
- integer arithmetic over floating point

### cp-geo-hull · Convex hull and polygon area · interview
- Andrew's monotone chain
- shoelace formula
- Pick's theorem
- rotating calipers for the diameter
- convex hull of points in a stream
- degenerate cases

### cp-geo-sweep · Sweep line and closest pair · mastery
- events sorted by x
- rectangle union area
- closest pair of points
- segment intersection detection
- angular sweep
- precision and epsilon choice

### cp-geo-grid · Lattice points and distance tricks · interview
- Manhattan distance and the 45-degree rotation trick
- Chebyshev distance
- lattice points on a segment (gcd)
- counting points in rectangles
- grid geometry without floating point
- squared distances to stay in integers

### cp-geo-circles · Circles, angles and precision · mastery
- circle-circle and line-circle intersections
- angles with atan2
- sorting points by angle
- epsilon choice and comparisons
- long double vs double
- avoiding geometry when algebra works

## s09_games · Game theory
Goal: Decide who wins impartial games and compute Grundy values.

### cp-game-basics · Winning and losing positions · core
- terminal positions
- backward induction on small states
- symmetry strategies
- parity arguments
- simulating small cases to find patterns
- proofs by strategy stealing

### cp-game-grundy · Nim and Sprague-Grundy · interview
- Nim and XOR of piles
- Grundy numbers (mex)
- sums of games
- misère Nim
- games on graphs
- finding Grundy patterns by brute force

### cp-game-dp · Game DP and minimax on states · interview
- win/lose DP over states
- minimax with scores
- games on DAGs
- retrograde analysis for cyclic games
- memoising game states
- proving the pattern found by brute force

## s10_advanced · Advanced techniques
Goal: Recognise the heavier techniques that decide the top of a contest.

### cp-adv-fft · FFT and NTT for polynomial multiplication · mastery
- multiplying polynomials fast
- FFT with complex numbers and precision
- NTT modulo 998244353
- counting sums of pairs
- convolution in combinatorics
- big-number multiplication

### cp-adv-randomised · Randomised algorithms and hashing tricks · mastery
- random shuffles to beat adversarial inputs
- randomised pivot and treaps
- probabilistic checks (Freivalds)
- random sampling for majority and modes
- mt19937 seeded from time
- expected vs worst-case running time

### cp-adv-offline · Offline processing and divide and conquer on queries · mastery
- sorting queries
- CDQ divide and conquer
- offline DSU tricks
- processing in reverse
- time-split segment trees
- when online is required

### cp-adv-interactive · Interactive problems · interview
- flushing output
- query limits and binary search
- adaptive interactors
- testing interactive solutions locally
- common verdicts in interactive problems
- examples: guess the number, find the hidden element

### cp-adv-heuristic · Heuristic contests: greedy plus local search · mastery
- scoring-based problems
- greedy starting solutions
- hill climbing and simulated annealing
- beam search
- time management in long contests
- AtCoder Heuristic Contest style

## s11_quant · Quant-firm puzzles, probability and trading coding
Goal: Handle the puzzles, probability questions and coding tasks quant and HFT firms set.

### cp-quant-probability · Probability brainteasers · interview
- conditional probability and Bayes
- coins, dice and cards
- symmetry arguments
- the birthday problem
- geometric probability
- checking answers by simulation

### cp-quant-expectation · Expected value puzzles and Markov chains · interview
- linearity of expectation tricks
- expected waiting times (patterns in coin flips)
- states and Markov chains
- gambler's ruin
- optimal stopping
- variance and why it matters to traders

### cp-quant-mental · Mental maths and estimation · core
- fast multiplication and fractions
- percentages and compounding
- Fermi estimates
- order-of-magnitude checks
- sequences and number puzzles
- practising under time

### cp-quant-simulation · Monte Carlo simulation in code · interview
- simulating a random process
- seeding and reproducibility
- estimating probabilities and error bars
- vectorising simulations
- checking a puzzle answer by simulation
- biased simulations and how to spot them

### cp-quant-orderbook · Order books and market-data coding tasks · mastery
- limit order book operations
- matching engine rules: price-time priority
- best bid and ask with ordered maps
- handling cancels and modifies
- streaming statistics: VWAP, moving averages, medians
- correctness and speed in a take-home

### cp-quant-games · Strategy and game puzzles in quant interviews · mastery
- betting games and Kelly criterion basics
- market-making games
- two-player strategy puzzles
- auction and bidding puzzles
- expected profit of a strategy
- explaining reasoning out loud

### cp-quant-combinatorics · Combinatorics puzzles · interview
- arrangements with restrictions
- derangements
- the ballot problem
- handshakes and pigeonhole
- counting paths on grids
- symmetry and complementary counting

### cp-quant-stats · Statistics questions quant firms ask · interview
- mean, variance, covariance and correlation
- normal distribution and the central limit theorem
- linear regression intuition
- sampling bias
- hypothesis testing basics
- order statistics of uniforms

### cp-quant-coding · Typical quant coding rounds · interview
- implementing a data structure fast and correctly
- streaming problems with tight memory
- simulation and parsing tasks
- complexity and constant factors
- testing as you go
- choosing C++ or Python for the round

### cp-quant-oa · Trading-firm online tests: speed maths, sequences and logic · core
- timed arithmetic tests
- number sequences
- logic and pattern puzzles
- probability under time pressure
- practising speed without losing accuracy
- what these tests measure

## s12_strategy · Contest strategy and growth
Goal: Improve your rating steadily and perform under contest pressure.

### cp-strat-contest · During a contest · core
- reading all problems quickly
- ordering by difficulty and points
- when to move on
- penalties and wrong submissions
- last-minute submissions
- after the contest: upsolve

### cp-strat-practice · A practice system for rating growth · core
- solving slightly above your level
- topic-wise practice vs mixed practice
- virtual contests
- keeping a mistakes notebook
- reading editorials well
- reaching the next colour

### cp-strat-icpc · ICPC and team contests · mastery
- team roles
- one computer, three people
- a team notebook (library)
- regional and world finals format
- practising as a team
- Indian ICPC regionals at a glance

### cp-strat-library · Building and testing your own library · interview
- what belongs in a template library
- testing each snippet against brute force
- naming and documenting for speed
- keeping it in sync with your notebook
- not over-relying on copy-paste
- online libraries and their licences
