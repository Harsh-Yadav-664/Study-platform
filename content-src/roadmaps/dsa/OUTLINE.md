# DSA roadmap outline

Every data structure and pattern coding rounds ask, from startup screens to FAANG onsites, plus the
system-design basics SDE interviews expect. Topic ids start with `algo-` (the practice skills keep
their `dsa-` ids). Code is Python by default; key snippets also come in C++ and Java as tabbed
fences (```python then ```cpp then ```java). Checks may set lang="cpp" or lang="java".
Format as in content-src/roadmaps/cpp/OUTLINE.md.

## s00_start · How to think about problems
Goal: Read a problem, estimate the complexity you need from the limits, and plan before coding.

### algo-start-approach · A method for solving any coding problem · core
- restate the problem and ask about input sizes and edge cases
- work two small examples by hand
- brute force first, then find the bottleneck
- pick a pattern from the shape of the problem
- code, then test with edge cases out loud
- what interviewers score: communication, correctness, complexity

### algo-start-big-o · Big-O, Big-Theta and Big-Omega · core
- counting how work grows with n
- dropping constants and lower terms
- best, average and worst case
- common classes: 1, log n, n, n log n, n², 2ⁿ, n!
- nested loops vs sequential loops
- the rule of thumb: about 10⁸ simple steps per second

### algo-start-analysis · Analysing loops, recursion and amortised cost · core
- loops with halving (log n) and doubling
- recursion trees and the master theorem in practice
- amortised analysis: dynamic arrays, two pointers
- space complexity, including the call stack
- input size limits to the expected complexity
- hidden costs: string slicing, list copying, hashing

## s01_arrays · Arrays and strings
Goal: Solve the array and string problems that open most interviews.

### algo-arr-basics · Array fundamentals and in-place tricks · core
- indexing, traversal and in-place swaps
- reversing and rotating an array
- removing duplicates in place
- matrix traversal: rows, columns, diagonals, spiral
- rotating a matrix 90 degrees
- off-by-one discipline

### algo-arr-prefix · Prefix sums and difference arrays · core
- building a prefix sum and range-sum queries in O(1)
- subarray sum equals k with a hash map
- 2D prefix sums
- difference arrays for range updates
- prefix XOR and prefix products
- product of array except self

### algo-arr-two-pointers · Two pointers · core
- opposite ends on a sorted array (pair sum)
- slow and fast pointers in an array
- three sum and k-sum reductions
- container with most water style reasoning
- merging two sorted arrays
- partitioning (Dutch national flag)

### algo-arr-sliding-window · Sliding window: fixed and variable · core
- fixed-size windows with running sums
- variable windows: grow right, shrink left
- longest substring without repeats
- minimum window containing all characters
- at most k distinct and the "exactly k = at most k − at most k−1" trick
- when sliding window fails (negative numbers)

### algo-arr-kadane · Kadane's algorithm and subarray problems · interview
- maximum subarray sum
- tracking start and end indices
- maximum product subarray
- circular maximum subarray
- maximum sum with one deletion
- subarray vs subsequence

### algo-str-basics · String manipulation patterns · core
- frequency counts with arrays of size 26
- palindromes: check, expand around centre
- anagrams and character signatures
- string building costs in each language
- parsing numbers and tokens
- comparing and sorting strings

### algo-str-matching · String matching: KMP, Z and rolling hash · interview
- the naive O(nm) search
- KMP and the prefix function
- the Z-function
- Rabin-Karp rolling hash and collisions
- repeated-substring and period problems
- when to use built-in find

### algo-arr-matrix · Matrix problems · interview
- searching a row- and column-sorted matrix
- setting matrix zeroes in O(1) extra space
- game of life in place
- island perimeter and grid counting
- diagonal and anti-diagonal traversal
- flattening 2D indices to 1D

### algo-arr-cyclic · Cyclic sort and index-as-hash tricks · interview
- placing each value at its index
- missing number and first missing positive
- finding the duplicate (Floyd on arrays)
- marking with negation
- sum and XOR formulas
- when modifying the input is allowed

### algo-arr-voting · Majority element and Boyer-Moore voting · interview
- the Boyer-Moore voting algorithm
- majority element II (more than n/3)
- verifying the candidate
- counting with a map vs O(1) space
- leaders in an array
- streaming counts

### algo-str-advanced · Advanced strings: Manacher and suffix structures · mastery
- longest palindromic substring in O(n) with Manacher
- suffix arrays at a glance
- longest repeated substring
- minimum rotation
- when interviews expect these (rarely, but at the top end)
- simpler O(n²) alternatives to say first

## s02_hashing · Hashing
Goal: Use hash maps and sets to turn quadratic searches into linear ones.

### algo-hash-basics · Hash maps and hash sets · core
- how hashing gives average O(1)
- collisions and worst cases
- choosing keys: tuples, sorted strings, counts
- dict/unordered_map/HashMap in the three languages
- counting with Counter, map[x]++, merge
- iteration order differences

### algo-hash-patterns · Hashing patterns: two sum, grouping, seen-before · core
- two sum with a complement map
- grouping anagrams
- longest consecutive sequence
- first unique character
- subarrays with a given sum or XOR
- detecting duplicates within k distance

### algo-hash-design · Designing a hash map · interview
- hash functions and buckets
- separate chaining vs open addressing
- load factor and resizing
- deletion with tombstones
- implementing a hash map from scratch
- why bad hashes make O(1) into O(n)

## s03_linked_lists · Linked lists
Goal: Manipulate pointers in linked lists without losing nodes.

### algo-ll-basics · Singly and doubly linked lists · core
- nodes and pointers
- traversal, insertion, deletion
- dummy head nodes
- reversing a list iteratively and recursively
- doubly linked lists
- arrays vs linked lists

### algo-ll-patterns · Fast/slow pointers and classic list problems · interview
- middle of the list
- cycle detection (Floyd) and the cycle start
- merging two sorted lists
- removing the nth node from the end
- reversing in groups of k
- copying a list with random pointers

### algo-ll-more · More list problems: reorder, palindrome, add numbers, intersection · interview
- reorder list (split, reverse, merge)
- palindrome linked list
- adding two numbers stored as lists
- intersection of two lists
- rotating a list
- sorting a list with merge sort

## s04_stacks_queues · Stacks, queues and deques
Goal: Recognise when last-in-first-out or a monotonic structure solves the problem.

### algo-sq-basics · Stacks and queues · core
- stack operations and uses: undo, parsing, DFS
- queue operations and uses: BFS, scheduling
- implementing a queue with two stacks
- balanced brackets
- evaluating expressions (postfix, basic calculator)
- min stack

### algo-sq-monotonic · Monotonic stacks and queues · interview
- next greater element
- daily temperatures style problems
- largest rectangle in a histogram
- trapping rain water
- sliding window maximum with a deque
- sum of subarray minimums

### algo-sq-parsing · Stack-based parsing and design: decode string, simplify path, circular queue · interview
- decode string with nested counts
- simplifying a file path
- asteroid collision style simulations
- design a circular queue
- browser history with two stacks
- removing adjacent duplicates

## s05_search_sort · Searching and sorting
Goal: Binary search anything monotonic and know sorting algorithms well enough to adapt them.

### algo-bs-basics · Binary search done right · core
- the invariant and loop bounds
- lower bound and upper bound
- first and last occurrence
- searching a rotated sorted array
- avoiding overflow in mid
- bisect, lower_bound, Arrays.binarySearch

### algo-bs-answer · Binary search on the answer · interview
- monotonic predicates
- minimum capacity, Koko eating bananas style problems
- splitting an array to minimise the largest sum
- search on real numbers with precision
- median of two sorted arrays
- proving the predicate is monotonic

### algo-sort-algorithms · Sorting algorithms and their trade-offs · core
- bubble, insertion, selection and why they are O(n²)
- merge sort and its stability
- quick sort, pivots and the worst case
- heap sort
- counting, radix and bucket sort
- what the built-in sorts use (Timsort, introsort, dual-pivot quicksort)

### algo-sort-applications · Sorting as a tool: custom orders, quickselect, inversions · interview
- sorting with custom comparators
- sorting pairs and intervals
- quickselect for the k-th element
- counting inversions with merge sort
- largest number from an array
- sort then sweep

### algo-bs-variants · Binary search variants: peaks, matrices, nearest values · interview
- finding a peak element
- searching in a 2D matrix
- k closest elements
- search in an infinite or unknown-size array
- square root and nth root
- minimum in a rotated array

## s06_recursion · Recursion and backtracking
Goal: Write recursive solutions confidently and explore choices with backtracking.

### algo-rec-basics · Recursion and the call stack · core
- base case and recursive case
- tracing recursion
- recursion vs iteration
- tail recursion and language limits
- divide and conquer
- memoisation preview

### algo-rec-backtracking · Backtracking: subsets, permutations, combinations · interview
- the choose-explore-unchoose template
- subsets and the power set
- permutations with and without duplicates
- combination sum
- pruning the search
- complexity of backtracking

### algo-rec-constraint · Constraint search: N-queens, sudoku, word search · interview
- N-queens with column and diagonal sets
- sudoku solver
- word search in a grid
- palindrome partitioning
- generating valid parentheses
- bitmask state for speed

### algo-rec-divide · Divide and conquer · interview
- split, solve, combine
- merge sort as divide and conquer
- fast power and its recursion
- majority element by divide and conquer
- maximum subarray by divide and conquer
- the master theorem on these examples

## s07_trees · Trees
Goal: Traverse, build and reason about binary trees and BSTs.

### algo-tree-basics · Binary trees and traversals · core
- nodes, height, depth, levels
- preorder, inorder, postorder (recursive and iterative)
- level order with a queue
- height, diameter, balanced check
- symmetric and same tree
- tree problems as "what does each node return"

### algo-tree-bst · Binary search trees · core
- the BST property
- search, insert, delete
- validating a BST
- k-th smallest with inorder
- lowest common ancestor in a BST
- balanced BSTs and why they matter

### algo-tree-problems · Classic tree problems: LCA, paths, views, serialisation · interview
- lowest common ancestor in a binary tree
- path sums and maximum path sum
- right side view, vertical order, zigzag
- serialising and deserialising a tree
- building a tree from traversals
- tree to linked list conversions

### algo-tree-nary · N-ary trees and tree construction · interview
- n-ary tree traversals
- building trees from parent arrays
- level order of n-ary trees
- serialising n-ary trees
- maximum depth and diameter
- trees as graphs without cycles

### algo-tree-iterative · Iterative traversals, BST iterators and Morris traversal · mastery
- iterative inorder with a stack
- BST iterator in O(h) memory
- Morris traversal in O(1) space
- recovering a BST with two swapped nodes
- converting sorted arrays and lists to BSTs
- successor and predecessor

### algo-tree-dp · Tree DP and rerooting · mastery
- each node returns a summary to its parent
- binary tree cameras
- house robber III
- sum of distances in a tree (rerooting)
- longest path through any node
- avoiding recursion depth limits

## s08_heaps · Heaps and priority queues
Goal: Use heaps for top-k, scheduling and merging problems.

### algo-heap-basics · Binary heaps · core
- the heap property and array layout
- push and pop in O(log n), heapify in O(n)
- min-heaps and max-heaps in each language
- heap of tuples and custom ordering
- heap sort
- why there's no fast search in a heap

### algo-heap-patterns · Heap patterns: top-k, two heaps, k-way merge · interview
- k largest or most frequent elements
- running median with two heaps
- merging k sorted lists
- task scheduling and meeting rooms
- k closest points
- lazy deletion

### algo-heap-design · Heaps in depth: indexed heaps and decrease-key · mastery
- implementing a binary heap
- sift up and sift down
- indexed priority queues for decrease-key
- why Dijkstra uses lazy deletion instead
- d-ary heaps
- heap vs balanced BST for scheduling

## s09_graphs · Graphs
Goal: Model problems as graphs and pick the right traversal or shortest-path algorithm.

### algo-graph-basics · Representing graphs · core
- vertices, edges, directed and undirected
- adjacency list vs matrix
- grids as implicit graphs
- degrees and connected components
- weighted graphs
- reading graph input fast

### algo-graph-bfs-dfs · BFS and DFS · core
- BFS for shortest paths in unweighted graphs
- DFS recursive and iterative
- counting islands
- multi-source BFS (rotting oranges)
- cycle detection in undirected and directed graphs
- visited sets and their timing

### algo-graph-topo · Topological sort and DAGs · interview
- Kahn's algorithm
- DFS-based topological order
- course schedule problems
- detecting cycles with in-degrees
- longest path in a DAG
- alien dictionary

### algo-graph-union-find · Union-find (disjoint set union) · interview
- find with path compression
- union by rank or size
- connected components and redundant connections
- accounts merge style problems
- union-find vs BFS
- near-constant time per operation

### algo-graph-shortest · Shortest paths: Dijkstra, Bellman-Ford, Floyd-Warshall · interview
- Dijkstra with a heap
- why Dijkstra fails with negative edges
- Bellman-Ford and negative cycles
- 0-1 BFS
- Floyd-Warshall for all pairs
- network delay and cheapest flights with k stops

### algo-graph-mst · Minimum spanning trees · interview
- Kruskal with union-find
- Prim with a heap
- the cut property
- connecting cities at minimum cost
- MST vs shortest path tree
- complexity of each

### algo-graph-advanced · Bipartite graphs, SCCs, bridges and articulation points · mastery
- bipartite check by colouring
- strongly connected components (Kosaraju, Tarjan)
- bridges and articulation points
- Euler paths
- grid graphs with states
- when interviews go this deep

### algo-graph-grids · Grid graphs with state: obstacles, keys and multi-step BFS · interview
- BFS over (row, col, state)
- shortest path with obstacle elimination
- keys and locks with bitmask states
- bidirectional BFS
- word ladder
- cloning a graph

### algo-graph-flow · Max flow and bipartite matching at a glance · mastery
- what a flow network is
- Ford-Fulkerson and Edmonds-Karp ideas
- bipartite matching with augmenting paths
- min-cut = max-flow
- where it appears in interviews (rarely, top firms)
- recognising matching problems

## s10_dp · Dynamic programming
Goal: Turn recursive solutions into DP and recognise every common DP family.

### algo-dp-intro · From recursion to memoisation to tabulation · core
- overlapping subproblems and optimal substructure
- top-down memoisation
- bottom-up tables
- defining the state in words first
- space optimisation with rolling arrays
- Fibonacci, climbing stairs, house robber

### algo-dp-1d · 1D DP: decisions on a line · core
- coin change (ways and minimum coins)
- decode ways
- word break
- jump game
- longest increasing subsequence in O(n²) and O(n log n)
- maximum sum of non-adjacent elements

### algo-dp-2d · 2D DP: grids and two sequences · interview
- unique paths and minimum path sum
- longest common subsequence
- edit distance
- longest palindromic subsequence and substring
- interleaving strings
- reconstructing the answer from the table

### algo-dp-knapsack · Knapsack family · interview
- 0/1 knapsack
- unbounded knapsack
- subset sum and partition equal subset
- target sum
- bounded counts
- iterating capacity in the right direction

### algo-dp-intervals · Interval and partition DP · mastery
- matrix chain multiplication
- burst balloons
- minimum cost to cut a stick
- palindrome partitioning II
- choosing the split point
- O(n³) and when it is acceptable

### algo-dp-states · DP on states: bitmask, trees and state machines · mastery
- bitmask DP (travelling salesman for small n)
- DP on trees (house robber III, tree diameter)
- buy and sell stock with cooldown and fees as a state machine
- digit DP at a glance
- counting paths with constraints
- how to spot DP in disguise

### algo-dp-lis · The LIS family · interview
- LIS with patience sorting
- number of LIS
- Russian doll envelopes
- longest chain of pairs
- longest bitonic subsequence
- reconstructing the sequence

### algo-dp-counting · Counting DP: paths, ways and partitions · interview
- counting paths with obstacles
- ways to make change (order matters vs not)
- counting with modulo
- integer partitions
- dice roll sums
- avoiding double counting

### algo-dp-stocks · Stock problems as one state machine · interview
- one transaction, unlimited transactions
- at most k transactions
- cooldown and fees
- states: holding vs not holding
- reducing to O(1) space
- explaining the state diagram

### algo-dp-strings-hard · Hard string DP: regex, wildcard, distinct subsequences · mastery
- regular expression matching with . and *
- wildcard matching
- distinct subsequences
- shortest common supersequence
- scramble strings
- careful base cases

### algo-dp-games · Game DP and minimax · mastery
- predict the winner
- stone game variants
- minimax with memoisation
- winning and losing positions
- Nim and Grundy numbers preview
- proving optimal play

### algo-dp-optimise · Optimising DP: space, monotonic queues and binary search · mastery
- rolling arrays
- monotonic deque for sliding-window DP
- binary search inside DP
- prefix sums inside DP transitions
- bitset speed-ups
- recognising when O(n²) DP needs O(n log n)

## s11_greedy · Greedy and intervals
Goal: Know when a greedy choice is safe and solve interval problems quickly.

### algo-greedy-basics · Greedy choices and how to prove them · interview
- the exchange argument
- activity selection
- jump game greedy
- gas station
- greedy vs DP: when greedy fails (coin change)
- sorting as the first step of greedy

### algo-greedy-intervals · Interval problems · interview
- merging intervals
- inserting an interval
- meeting rooms (minimum rooms)
- non-overlapping intervals
- sweep line with events
- interval lists intersections

### algo-greedy-heaps · Greedy with heaps: scheduling and rearranging · interview
- task scheduler
- reorganise a string so no two neighbours match
- IPO (maximise capital)
- minimum cost to connect ropes
- course schedule III
- why the heap keeps the greedy choice correct

### algo-greedy-strings · Greedy on strings with monotonic stacks · interview
- remove k digits for the smallest number
- smallest subsequence of distinct characters
- partition labels
- valid parenthesis string with ranges
- largest number by swaps
- proving these greedy steps

### algo-greedy-arrays · Greedy on arrays: candy, platforms, two-city scheduling · interview
- candy distribution with two passes
- minimum platforms with sorted arrivals and departures
- two-city scheduling by cost difference
- boats to save people with two pointers
- assign cookies
- when two passes beat one

## s12_advanced_ds · Advanced data structures
Goal: Use tries, range-query structures and design data structures in interviews.

### algo-ads-trie · Tries · interview
- prefix tree structure
- insert, search, starts-with
- word search II with a trie
- autocomplete
- binary trie for maximum XOR
- memory trade-offs

### algo-ads-range · Segment trees and Fenwick trees · mastery
- range queries with point updates
- Fenwick tree (binary indexed tree)
- segment tree with lazy propagation
- counting smaller numbers after self
- sparse tables for static range minimum
- when a prefix sum is enough

### algo-ads-design · Design a data structure: LRU, LFU, randomized set · interview
- LRU cache with a hash map and doubly linked list
- LFU cache
- insert, delete, get-random in O(1)
- min stack and max stack
- time-based key-value store
- iterators: flatten nested lists, peeking iterator

### algo-ads-bits · Bit manipulation · interview
- AND, OR, XOR, shifts in each language
- single number and XOR tricks
- counting bits
- subsets as bitmasks
- power of two checks
- Gray code and bit DP

### algo-ads-ordered · Ordered sets and maps in practice · interview
- TreeMap, std::map and sortedcontainers
- floor, ceiling and range queries
- calendar booking problems
- sliding window median with ordered multisets
- contains duplicate III
- what to do in Python without a built-in ordered set

## s13_math · Maths for coding rounds
Goal: Handle number theory, combinatorics and geometry that show up in coding rounds.

### algo-math-number · GCD, primes and modular arithmetic · interview
- Euclid's GCD and LCM
- sieve of Eratosthenes
- modular addition, multiplication and the 10⁹+7 convention
- fast exponentiation
- modular inverse
- integer overflow in each language

### algo-math-combinatorics · Counting and probability basics · interview
- permutations and combinations
- Pascal's triangle and nCr mod p
- pigeonhole principle
- expected value basics
- random sampling: reservoir sampling, shuffle
- Catalan numbers

### algo-math-geometry · Geometry and matrix tricks · mastery
- points, distances and slopes
- cross product and orientation
- points on a line with fractions as keys
- rectangle overlap
- matrix exponentiation for recurrences
- spiral and rotation index maths

### algo-math-numbers · Integer and string-number problems · interview
- reversing an integer with overflow checks
- palindrome numbers
- base conversion
- adding and multiplying numbers stored as strings
- Roman numerals
- fraction to recurring decimal

## s14_system_design · System design basics for SDE interviews
Goal: Talk through scalable designs clearly in a 45-minute round.

### algo-sd-basics · How a system design round works · interview
- requirements: functional and non-functional
- back-of-the-envelope estimates
- high-level design, then deep dives
- trade-offs out loud
- what's expected at new grad vs senior level
- a repeatable template

### algo-sd-building-blocks · Building blocks: load balancers, caches, databases, queues · interview
- load balancing and horizontal scaling
- caching layers and eviction, cache invalidation
- SQL vs NoSQL and indexing
- replication and sharding
- message queues and async processing
- CDNs and object storage

### algo-sd-concepts · Consistency, availability and reliability · interview
- CAP and PACELC in plain words
- strong vs eventual consistency
- idempotency and retries
- rate limiting algorithms
- consistent hashing
- monitoring, SLOs and failure modes

### algo-sd-classics · Classic designs: URL shortener, feed, chat, rate limiter · interview
- URL shortener
- news feed
- chat system
- rate limiter
- notification system
- ride matching at a high level

### algo-sd-lld · Low-level design and object-oriented design rounds · interview
- classes, interfaces and responsibilities
- parking lot and elevator designs
- design patterns that show up
- concurrency in LLD answers
- writing clean, extensible code under time
- language choice: Python, C++ or Java

### algo-sd-storage · Storage internals interviewers ask about · interview
- indexes and B-trees
- LSM trees and write-heavy stores
- ACID transactions and isolation levels
- read replicas and replication lag
- choosing keys for sharding
- caching database reads safely

### algo-sd-api · API design and data modelling · interview
- REST resources and verbs
- pagination, filtering and versioning
- idempotency keys
- schema design for a feature
- choosing between SQL tables and documents
- rate limits and auth at the API edge

## s15_interview · Interview rounds and practice
Goal: Turn knowledge into offers: pattern recognition, practice plans and round-specific tactics.

### algo-iv-patterns · Pattern recognition cheat sheet · interview
- sorted input → two pointers or binary search
- subarray/substring → sliding window or prefix sums
- top k → heap; all combinations → backtracking
- shortest path → BFS/Dijkstra; dependencies → topological sort
- optimal value over choices → DP or greedy
- connectivity → union-find

### algo-iv-communication · Communicating in a coding round · interview
- thinking out loud without rambling
- asking clarifying questions
- explaining complexity
- testing with examples and edge cases
- handling hints and getting unstuck
- finishing cleanly when time is short

### algo-iv-practice · A practice plan from startup screens to FAANG onsites · interview
- how many problems and in what order
- spaced practice and re-solving
- timed practice and mock interviews
- online assessments (OA) vs live rounds
- company styles: service companies, startups, product companies, FAANG
- tracking weak patterns

### algo-iv-review · Reviewing and debugging code in interviews · interview
- dry running your own code
- common bugs: off-by-one, overflow, mutation, wrong base case
- reading someone else's (or AI-written) code for bugs
- writing quick tests
- refactoring for readability
- complexity mistakes in plausible code

### algo-iv-oa · Online assessments: timed tests and hidden cases · interview
- how campus and off-campus OAs are scored
- reading constraints to choose complexity
- partial credit and brute force fallbacks
- hidden test cases: edge cases to always try
- managing time across 2-4 problems
- platform quirks: input/output formats

### algo-iv-quant · What quant firms ask in coding rounds · mastery
- speed and correctness under tight limits
- probability and expected value in code
- streaming data: running medians, moving averages
- order book style data structures
- optimisation and maths-heavy problems
- how preparation differs from FAANG

### algo-iv-mock · A full mock round, minute by minute · interview
- the first five minutes: clarify and plan
- brute force, then the better idea
- coding cleanly with good names
- testing and fixing bugs aloud
- complexity and follow-up questions
- a scoring rubric to self-review
