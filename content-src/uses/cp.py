from lib import use

USES = {
    "cp-start-what": use(
        where=[
            "Campus placement online assessments: two or three timed problems on a HackerRank-style judge are basically a short contest, so contest practice is direct practice for the cut-off round.",
            "Quant and HFT coding rounds reward the same habits: read constraints, pick the complexity, code it right first time under a clock.",
            "At work, the upsolve loop (try, read the fix, redo it alone) is how you learn any new library or codebase quickly instead of copying answers.",
        ],
        try_it="Pick one past Div 3 or beginner round, give yourself 90 minutes on your laptop with no tags or hints, then spend 20 minutes upsolving the first problem you missed and write one line on the technique you lacked.",
    ),
    "cp-start-setup": use(
        where=[
            "A log-processing script at work that reads millions of lines: turning off stdio sync and avoiding `endl` flushes is the same fix that turns a slow C++ tool fast.",
            "Online assessments where reading 10^6 numbers with default `cin` and `endl` gets TLE, while the same logic with fast I/O passes comfortably.",
            "Compiling with `-Wall -fsanitize=address,undefined` catches out-of-bounds reads in any C++ project before they turn into random crashes in production.",
        ],
        try_it="Write a C++ program that reads 10^6 integers and prints their sum. Generate the input with a Python one-liner, then time four versions: plain `cin` with `endl`, then with sync off, `cin.tie(nullptr)` and `\"\\n\"`. Note the seconds for each.",
    ),
    "cp-start-verdicts": use(
        where=[
            "Sizing a backend job: knowing a machine does roughly 10^8 simple steps a second tells you whether an O(n^2) loop over 10^5 users finishes in time or times out.",
            "In an online assessment, a TLE on the last hidden tests with n up to 2*10^5 tells you to drop the nested loop for sorting or a map.",
            "A runtime error that only shows on large tests usually means an array sized too small or recursion too deep, the same bugs that crash services under load.",
        ],
        try_it="Write a C++ loop doing 10^8, 10^9 additions and an O(n^2) pair loop with n = 10^5. Time each with `chrono` on your laptop and write down your own machine's operations-per-second figure.",
    ),
    "cp-impl-simulation": use(
        where=[
            "Game logic such as a snake or a robot on a grid uses direction arrays and bounds checks exactly like a contest simulation.",
            "Business rules like order discounts or leave balances are simulations of a written spec: reading the spec twice and testing first, last and largest cases avoids costly billing bugs.",
            "Online assessments often open with an implementation-heavy problem, and clean helper functions are what keep you from losing 30 minutes to an off-by-one.",
        ],
        try_it="Simulate Conway's Game of Life on a 50 by 50 grid in Python or C++ using an 8-direction array and bounds checks. Seed it with a glider and print generation 0, 1 and 4 to confirm the glider moved one cell diagonally.",
    ),
    "cp-impl-brute": use(
        where=[
            "Choosing which 5 of 15 features to ship within a budget: with n this small, trying all 2^15 subsets by bitmask gives the exact best answer in milliseconds.",
            "Testing a scheduling heuristic at work by comparing it with the true optimum from `next_permutation` over all orders of 8 jobs.",
            "In contests and assessments, n up to 20 is a strong signal to iterate over subsets, and the same brute force later checks your faster solution.",
        ],
        try_it="List 15 things you might buy this month with prices and how much you want each (1-10). With a budget, loop over all 2^15 masks in Python or C++ and print the subset with the highest total want that fits. Time it.",
    ),
    "cp-impl-constructive": use(
        where=[
            "Building test data that must satisfy rules, such as a timetable where no teacher has two classes at once, is a constructive problem: find a pattern that always works.",
            "Generating a valid seating or tournament pairing, where any valid answer is fine, mirrors contest problems that accept any correct construction.",
            "Div 2 A and B problems and many online assessment questions are constructive, and trying n = 1..6 by hand is the fastest way to spot the pattern.",
        ],
        try_it="Construct a permutation of 1..n where no two adjacent numbers differ by exactly 1. Brute force n = 1..8 to see which n are impossible, guess a pattern (evens then odds, for example), then write a checker that verifies your construction up to n = 1000.",
    ),
    "cp-impl-stress": use(
        where=[
            "Property-based testing at work: a slow obviously-correct function compared against the optimised one on thousands of random inputs catches bugs unit tests miss.",
            "Refactoring a pricing or tax calculation safely by running the old and new versions side by side on random orders until they always agree.",
            "In contests, WA on test 2 with no idea why is solved by a brute force, a random generator and a compare loop that finds a tiny failing case.",
        ],
        try_it="Take any fast solution you have written, write a brute force and a random generator for small inputs, and run them in a Python loop that compares outputs and stops on the first mismatch. Plant a bug on purpose and see how many tries it takes to catch.",
    ),
    "cp-impl-stl": use(
        where=[
            "Mapping huge user ids or timestamps to 0..k-1 with sort, unique and `lower_bound` lets you use plain arrays in analytics code instead of slow maps.",
            "Finding how many prices fall inside a range, or the next available slot, with `lower_bound` and `upper_bound` on a sorted vector in O(log n).",
            "Many contest and assessment problems with values up to 10^9 but only 2*10^5 items are solved by coordinate compression before a Fenwick tree or prefix sums.",
        ],
        try_it="Generate 10^6 random timestamps in C++, then sort, unique and erase them and compress each to its rank with `lower_bound`. Answer 10^5 queries of how many timestamps lie in [a, b] using `upper_bound` minus `lower_bound`, and time the whole thing.",
    ),
    "cp-impl-cpp-traps": use(
        where=[
            "Revenue totals in a C++ service that silently wrap around past 2.1 billion because two `int`s were multiplied before being cast to `long long`.",
            "Deep recursion over a long linked chain or a big tree crashing with a stack overflow in production, fixed by an explicit stack.",
            "Contest code that passes samples and fails test 17 because of undefined behaviour, an `size_t` underflow in `v.size() - 1`, or a float `sqrt` off by one.",
        ],
        try_it="Write four tiny C++ programs: multiply two `int`s of 10^5, loop `i < v.size() - 1` on an empty vector, recurse 10^6 deep, and `memset` an int array to 1. Run each with `-fsanitize=address,undefined` and note what the sanitizer or output shows.",
    ),
    "cp-math-primes": use(
        where=[
            "RSA and similar cryptography need large primes, found with Miller-Rabin tests; the sieve and trial division are the small-scale versions of the same ideas.",
            "Hash table sizes and hash moduli are often chosen as primes so keys spread evenly, and a sieve gives you a table of candidates instantly.",
            "Contest problems with many factorisation queries up to 10^7 signal a smallest-prime-factor sieve, giving each factorisation in O(log n).",
        ],
        try_it="Build a smallest-prime-factor sieve up to 10^7 in C++ and time it. Then factorise 10^6 random numbers with it and compare the time against trial division up to the square root for the same numbers.",
    ),
    "cp-math-gcd": use(
        where=[
            "Simplifying fractions or aspect ratios, like turning 1920 by 1080 into 16:9, is a gcd; computing when two repeating jobs next run together is an lcm.",
            "Extended Euclid is how RSA computes the private key as a modular inverse of the public exponent.",
            "Problems asking whether amounts like 6 and 10 can make exactly c, or about gcds of subarrays, are linear Diophantine and gcd-property questions in contests.",
        ],
        try_it="Write a Python script that reads your screen and phone resolutions and prints each aspect ratio by dividing by the gcd. Then use extended Euclid to find how many 7-litre and 11-litre fills make exactly 100 litres, allowing pouring out.",
    ),
    "cp-math-modular": use(
        where=[
            "Diffie-Hellman and RSA encryption rest on fast modular exponentiation, the same binary power you write for 10^9+7 problems.",
            "Rolling hashes used for duplicate detection keep numbers small by reducing modulo a prime after each step.",
            "Any contest problem saying print the answer modulo 10^9+7 needs reduction after every operation, negative fixes, and division done through a modular inverse.",
        ],
        try_it="Implement binary power in Python and C++ and compute 3^(10^18) mod 10^9+7. Check it against Python's built-in `pow(3, 10**18, 10**9+7)`, then verify that `a * inverse(a) % p == 1` for 1000 random values of `a`.",
    ),
    "cp-math-combinatorics": use(
        where=[
            "Estimating how many test configurations a feature matrix creates, or how many ways to split a team, uses nCr and stars and bars before you decide what to test.",
            "Lottery and card-game odds are ratios of binomial coefficients, which is how people check whether a game or promotion is fair.",
            "Counting problems with an answer mod 10^9+7 in contests and quant interviews nearly always start with precomputed factorials and inverse factorials.",
        ],
        try_it="Precompute factorials and inverse factorials mod 10^9+7 up to 10^6 in C++. Answer 10^5 random nCr queries in O(1) each, then check 100 small ones against Python's `math.comb` reduced mod 10^9+7.",
    ),
    "cp-math-advanced-nt": use(
        where=[
            "RSA decryption works because exponents can be reduced modulo phi(n), Euler's theorem in action; faster implementations also split work with the Chinese remainder theorem.",
            "Calendars and repeating schedules, like finding a day that is 3 mod 7 and 5 mod 30, are solved by combining congruences with CRT.",
            "Contest problems counting coprime pairs up to n, or huge towers of exponents mod m, signal the totient sieve, Mobius inversion or the generalised Euler theorem.",
        ],
        try_it="Write a totient sieve up to 10^6 in C++ and use it to count coprime pairs (a, b) with 1 <= a, b <= 1000. Check the count with a brute-force double loop using `std::gcd`.",
    ),
    "cp-math-matrix": use(
        where=[
            "Forecasting a population or loan balance that follows a fixed linear rule for a billion steps: put the state in a vector, the rule in a matrix, and square.",
            "Counting how many routes of exactly k hops exist between two stops in a small transit or network graph uses powers of the adjacency matrix.",
            "Contest problems with a linear recurrence and n up to 10^18 are a clear signal for matrix exponentiation in O(k^3 log n).",
        ],
        try_it="Compute the n-th Fibonacci number mod 10^9+7 for n = 10^18 with 2 by 2 matrix power in Python. Check your function against a simple loop for n up to 1000, and time both for n = 10^6.",
    ),
    "cp-math-probability": use(
        where=[
            "Estimating expected load on servers or the expected number of failed disks uses linearity of expectation over indicator variables, even when the failures are linked.",
            "Product questions like how many packs to open to collect all cards are the coupon collector, which explains why the last few items take so long.",
            "Quant interviews and contests ask expected-value questions that collapse once you split them into indicators and add probabilities.",
        ],
        try_it="Simulate the coupon collector for 50 types in Python 10^5 times and compare the average with the formula 50 times the 50th harmonic number. Then compute the expected number of fixed points in a random permutation by simulation and by indicators.",
    ),
    "cp-math-floor": use(
        where=[
            "Pagination and batching code computes ceil(n/k) everywhere, and getting floor and ceil right for negative offsets avoids off-by-one pages and lost items.",
            "Summing a quantity like n/i over all i, which shows up in sieve-style analytics and harmonic loops, drops from O(n) to O(sqrt n) by grouping equal values.",
            "Contest problems with n up to 10^12 asking for sums of floor(n/i) or divisor sums are solved with the r = n / (n / l) block jump.",
        ],
        try_it="Compute the sum of floor(n/i) for i = 1..n with n = 10^12 using the block jump in C++. Check it against a plain loop for n up to 10^6, and print how many distinct blocks there were.",
    ),
    "cp-math-bits": use(
        where=[
            "File permissions, feature flags and database bitmap indexes store many yes or no values in one integer and test them with AND, OR and shifts.",
            "RAID parity and simple error detection rely on XOR: XOR of all blocks lets you rebuild any single lost one.",
            "Contest and assessment problems asking for maximum XOR of a pair or the sum of XOR over all pairs are solved bit by bit or with a binary trie.",
        ],
        try_it="Write a Python script that splits a file into 4 chunks, stores their XOR as a parity chunk, deletes one chunk in memory, and rebuilds it from the others with XOR. Check the rebuilt bytes match the original.",
    ),
    "cp-math-linear": use(
        where=[
            "Fitting a line or solving a small circuit or chemistry balance at work is solving a linear system, which is Gaussian elimination underneath library calls.",
            "Error-correcting codes and some puzzles like Lights Out are linear systems over GF(2), solved with XOR elimination on bitsets.",
            "Contest problems asking for the maximum XOR of any subset, or how many distinct subset XORs exist, signal an XOR linear basis.",
        ],
        try_it="Implement Gaussian elimination with partial pivoting in Python and solve a random 5 by 5 system; compare with `numpy.linalg.solve`. Then build an XOR basis for 20 random numbers and check its maximum subset XOR against a brute force over all subsets.",
    ),
    "cp-gs-greedy": use(
        where=[
            "Ordering jobs on one machine to cut total waiting time, shortest first, is an exchange-argument greedy that schedulers and support queues use.",
            "Picking which paid tasks to accept before their deadlines with a priority queue, dropping the least valuable when you overflow, mirrors freelancing and ad slot selection.",
            "Greedy questions are common in online assessments and interviews, and the interviewer will ask why it works: the swap-two-neighbours proof is that answer.",
        ],
        try_it="List your tasks for the week with a duration and a deadline. Write a Python script that schedules them by earliest deadline, drops the longest task whenever you would be late (Moore-Hodgson), and prints which tasks fit. Check it against brute force over all orders for 8 tasks.",
    ),
    "cp-gs-binary-search": use(
        where=[
            "`git bisect` finds the commit that broke a build by binary searching a predicate that flips once: good, good, then bad.",
            "Capacity planning, such as the smallest number of servers that keeps latency under a limit, is binary search on the answer with a simulation as the check.",
            "Problems saying minimise the maximum or maximise the minimum, with answers up to 10^18, are a strong contest and assessment signal for binary search on the answer.",
        ],
        try_it="Write a Python function that checks whether a monthly saving amount reaches a goal within 24 months at a given interest rate. Binary search the smallest such amount to the nearest rupee, and print how many checks it took.",
    ),
    "cp-gs-two-pointers": use(
        where=[
            "Rate limiters and monitoring alerts count events in the last 60 seconds with a sliding window that adds on the right and drops from the left.",
            "Finding the longest stretch of days your spending stayed under a budget, or the shortest log window containing all error types, is a two-pointer window.",
            "Subarray counting problems in assessments, like at most k distinct values, signal two pointers, and exactly k becomes at most k minus at most k-1.",
        ],
        try_it="Export a month of transactions or step counts as CSV. Use a two-pointer window in Python to find the longest run of consecutive days whose total stays under a limit you choose, then check it against an O(n^2) loop.",
    ),
    "cp-gs-ternary": use(
        where=[
            "Tuning one knob that has a single best value, like a cache size or a price where profit rises then falls, can be found with ternary or golden-section search.",
            "Finding when two moving objects, such as a drone and a delivery van moving in straight lines, are closest is a convex distance function minimised by ternary search.",
            "Contest problems where the cost is a sum of convex pieces ask you to prove convexity, then search the slope on integers or iterate 100 times on reals.",
        ],
        try_it="Write a Python function for profit = units sold times margin, where units drop linearly as price rises. Use ternary search on price to find the best one, count the evaluations, and compare with golden-section search for the same precision.",
    ),
    "cp-gs-meet-middle": use(
        where=[
            "Checking whether some subset of up to 40 invoice amounts adds up exactly to a bank payment is a 2^40 search cut to two 2^20 halves.",
            "Bitsets speed up set-heavy work such as checking which users share permissions or reachability in small graphs, by doing 64 booleans per machine instruction.",
            "n up to 40 in a contest or assessment signals meet in the middle; many booleans with n up to 10^5 signals a bitset trick.",
        ],
        try_it="Generate 40 random amounts and a target in C++. Solve whether a subset sums to the target with meet in the middle (sort one half, binary search from the other), time it, and confirm on a 22-item version against a full 2^22 brute force.",
    ),
    "cp-gs-sweep": use(
        where=[
            "Finding the peak number of simultaneous users or calls from start and end times in logs is a sweep over events, sorted with ties handled on purpose.",
            "Booking systems answer the minimum number of meeting rooms needed by the same maximum-overlap sweep.",
            "Interval and rectangle union problems in contests, and meeting-room questions in interviews, are sweeps over sorted events.",
        ],
        try_it="Export your calendar or make a CSV of start and end times for a week. Write a Python sweep that prints the maximum number of overlapping events and when it happens. Decide whether an event ending at 10:00 overlaps one starting at 10:00, and test both.",
    ),
    "cp-gs-contribution": use(
        where=[
            "Computing total pairwise distance between all delivery points on a road, or all salary gaps in a team, by sorting and counting each value's share instead of looping over pairs.",
            "In networks and trees, the load on each link equals size times (n minus size) pairs passing through it, which is how traffic per edge is estimated.",
            "Contest problems asking for sums over all subarrays or all pairs, with n up to 2*10^5, signal counting each element's contribution.",
        ],
        try_it="Generate 10^5 random numbers in Python. Compute the sum of |a_i - a_j| over all pairs by sorting and counting each value's contribution, then compare it with a double loop on the first 2000 numbers and time both.",
    ),
    "cp-ds-prefix-sparse": use(
        where=[
            "Dashboards answering total sales between any two dates read two prefix sums instead of adding every row each time.",
            "Image processing uses 2D prefix sums (summed-area tables) to get the average brightness of any rectangle in O(1), for blurs and face detection.",
            "Static range minimum or gcd queries in contests are a sparse table: O(n log n) build, O(1) per query.",
        ],
        try_it="Export your daily step counts or expenses. Build a prefix-sum array in Python and answer total between day a and day b in O(1); build a sparse table for the minimum day in any range, and check 100 random queries against slicing.",
    ),
    "cp-ds-fenwick": use(
        where=[
            "Live leaderboards and ranking systems use a Fenwick tree over scores to answer how many players are below a score while scores keep changing.",
            "Counting inversions measures how differently two people ranked the same list, as in comparing recommendation orders.",
            "Contest problems with point updates and prefix queries, or counting smaller elements to the left, are a short Fenwick tree with coordinate compression.",
        ],
        try_it="Write a Fenwick tree in Python or C++ and count inversions in a random permutation of 10^6. Check against an O(n^2) count on a 3000-element prefix, and time both methods.",
    ),
    "cp-ds-segment-tree": use(
        where=[
            "Analytics dashboards that show the maximum or sum over any time range while new data keeps arriving use segment trees over time buckets.",
            "Games and simulations track the strongest unit or highest terrain in a range of cells, updated every frame, with a segment tree.",
            "Range query plus point update problems are a staple of contests and harder assessments, and descending the tree finds the first index meeting a condition.",
        ],
        try_it="Implement an iterative segment tree for range minimum in C++ on 10^6 random values. Run 10^6 mixed updates and queries, time it, and verify 1000 random queries against a direct scan.",
    ),
    "cp-ds-lazy": use(
        where=[
            "Applying a discount to every item in a price range, or adding a bonus to every employee in a band, then querying totals, is range update and range query.",
            "Timeline and booking tools that mark a whole range of slots as taken and ask for the free capacity of any window use lazy segment trees.",
            "Contest problems with range add or range assign plus range sum or min need lazy propagation, with tags composed in the right order.",
        ],
        try_it="Write a lazy segment tree in C++ supporting range add and range sum on n = 10^5. Stress test it against a plain array doing the same operations on 10^4 random small cases, and stop on the first mismatch.",
    ),
    "cp-ds-dsu": use(
        where=[
            "Grouping duplicate customer records that share an email, phone or address is union-find: union whenever two records match, then each root is one person.",
            "Image tools label connected regions of the same colour, and network tools check if two machines are connected, with a DSU.",
            "Kruskal's MST, offline connectivity and dynamic merging problems in contests all reduce to a DSU with path compression and union by size.",
        ],
        try_it="Make a CSV of 20 contacts where some share a phone or email. Write a Python DSU that unions rows sharing any field and prints the merged groups. Then time 10^6 random unions and finds on 10^6 items.",
    ),
    "cp-ds-ordered": use(
        where=[
            "A sliding median of response times, or the k-th best score in a live league, needs order statistics that `std::set` alone cannot give in O(log n).",
            "Calendar and memory allocators keep a map of free intervals, merging neighbours when a slot is freed.",
            "Contest problems asking for the rank of x or the k-th smallest while inserting and deleting are solved with a pbds `ordered_set` or a multiset with care.",
        ],
        try_it="Use a pbds `ordered_set` in C++ to maintain 10^6 random inserts and, after every insert, the current median with `find_by_order`. Check medians against sorting for the first 2000 steps.",
    ),
    "cp-ds-sqrt": use(
        where=[
            "Batching database writes and rebuilding an index every few hundred updates is the same idea as rebuilding a structure every sqrt(q) updates.",
            "Counting distinct visitors in many arbitrary date ranges of a log, all known in advance, can be answered offline with Mo's ordering.",
            "Contest problems with offline range queries like distinct counts, where a segment tree does not combine easily, signal Mo's algorithm.",
        ],
        try_it="Generate 10^5 random values from 1 to 1000 and 10^5 random ranges in C++. Answer distinct-count queries with Mo's algorithm, check 200 against a direct set count, and try block sizes 100, 300 and 1000 to see the time change.",
    ),
    "cp-ds-hashing": use(
        where=[
            "Deduplicating millions of rows or detecting near-identical files by hashing their contents, where a weak hash creates false matches.",
            "Web servers have been knocked over by crafted inputs that collide in a predictable hash table, which is why seeded hashes like splitmix64 matter.",
            "On Codeforces-style judges, an `unordered_map` with the default hash can be hacked to TLE, and a seeded custom hash or a sorted vector avoids that.",
        ],
        try_it="In C++, make an `unordered_map<long long,int>`, call `reserve(200000)`, read its `bucket_count()` B, then insert keys i*B for i up to 2*10^5 with the default hash and time it. Repeat with a seeded splitmix64 hash and compare the times.",
    ),
    "cp-ds-monotonic": use(
        where=[
            "Stock tools showing how many days since a higher price, or the next day it gets warmer, use a monotonic stack for previous and next greater values.",
            "Monitoring systems show the maximum CPU over the last 5 minutes for every second with a monotonic deque in O(1) amortised.",
            "Largest rectangle in a histogram and sum of subarray minimums are classic interview and contest problems for a monotonic stack.",
        ],
        try_it="Take a CSV of daily temperatures or prices. Use a monotonic stack in Python to print, for each day, how many days until a higher value, and a deque for the 7-day max. Check both against a brute force.",
    ),
    "cp-ds-treap": use(
        where=[
            "Text editors and rope structures need to cut, paste and reverse pieces of a long sequence quickly, which an implicit treap does in O(log n).",
            "A playlist where you move or reverse a block of songs and ask for the k-th song is a split and merge on an implicit treap.",
            "Contest problems with reverse a range, move a block or insert at position k need an implicit treap rather than a segment tree.",
        ],
        try_it="Implement an implicit treap in C++ with split, merge and range reverse. Run 10^5 random reversals on a sequence of 10^5 and check the final result against `std::reverse` on a vector for a 2000-element case.",
    ),
    "cp-dp-classic": use(
        where=[
            "Spell checkers and `diff` tools use edit distance and LCS to suggest corrections and show which lines changed between two files.",
            "Packing the most valuable items into a fixed budget or truck weight is a knapsack, used in cargo loading and ad budget allocation.",
            "Knapsack, LIS, LCS and grid paths are the most common DP questions in online assessments and interviews, and their variants fill contest sets.",
        ],
        try_it="Write edit distance in Python and use it to suggest the closest word from a list of 5000 words for 10 misspellings you type. Then compute the LCS of two versions of one of your own code files.",
    ),
    "cp-dp-bitmask": use(
        where=[
            "Planning the shortest route that visits up to 15 shops or delivery stops and returns home is a travelling salesman DP over subsets.",
            "Assigning n workers to n tasks with the lowest total cost, when n is about 20, is a bitmask assignment DP using popcount.",
            "n up to 20 with a which-items-are-used state is the contest and assessment signal for bitmask DP; watch the 2^n memory.",
        ],
        try_it="Pick 10 places you visit in your city and write a rough travel time between each pair. Run a bitmask TSP DP in Python to find the fastest round trip from home, and check it against trying all 9! orders.",
    ),
    "cp-dp-digit": use(
        where=[
            "Counting how many ids or ticket numbers in a range have a property, such as digit sum divisible by 7 or no digit 4, without looping over billions of numbers.",
            "Validating how many numbers in a range pass a check-digit rule, like those used on cards and product codes, is a digit DP with a remainder state.",
            "Contest problems asking how many numbers in [L, R] up to 10^18 satisfy a digit condition signal digit DP with the tight flag.",
        ],
        try_it="Write a digit DP in Python that counts numbers in [1, 10^18] whose digit sum is divisible by 9, using f(R) - f(L-1). Check it against brute force for ranges up to 10^6.",
    ),
    "cp-dp-tree": use(
        where=[
            "Choosing which employees in an org chart to invite so no one is with their direct manager, while maximising fun, is a maximum independent set on a tree.",
            "Placing the fewest monitoring agents so every link in a tree-shaped network has one end covered is a tree DP.",
            "Contest problems asking for an answer for every root, like the sum of distances from each node, signal rerooting DP.",
        ],
        try_it="Generate a random tree of 10^5 nodes in Python. Compute the sum of distances from every node with rerooting in O(n), using an iterative DFS order, and check 5 nodes against a BFS from each.",
    ),
    "cp-dp-sos": use(
        where=[
            "Counting, for each set of skills, how many people have at least those skills (a superset sum) is what job-matching or permission tools need for fast filters.",
            "Market-basket analysis counts how many receipts contain each set of items, computed for all sets at once with sum over subsets.",
            "Contest problems counting pairs with a_i AND a_j = 0, or answering queries over all submasks with values up to 2^20, signal SOS DP.",
        ],
        try_it="Generate 10^5 random 20-bit masks in C++. Use SOS DP to count, for every mask, how many inputs are its submasks, and check 100 random masks against a direct loop over the inputs.",
    ),
    "cp-dp-optimisations": use(
        where=[
            "Splitting a long sequence of tasks among k workers or days to minimise the worst load is a partition DP that divide and conquer optimisation makes fast.",
            "Pricing problems where each option is a line, cost = slope times x plus intercept, query the best line for many x, which is the convex hull trick.",
            "Contest DP with O(n^2) transitions and n up to 10^5 often hides lines or monotone split points, signalling CHT, Li Chao or divide and conquer.",
        ],
        try_it="Write a Li Chao tree in Python or C++, insert 10^5 random lines and query the minimum at 10^5 random x values. Check 1000 queries against a brute-force scan of all lines and compare the times.",
    ),
    "cp-dp-expectation": use(
        where=[
            "Estimating the expected number of retries until a flaky network call succeeds, when each retry state has its own odds, is an expectation DP.",
            "Board games like snakes and ladders have an expected number of turns you can compute exactly with a Markov chain over squares.",
            "Contest problems asking for an expected number of steps modulo a prime use E[s] = 1 + sum p E[next] with self-loops solved by moving them left.",
        ],
        try_it="Model a snakes and ladders board with 100 squares in Python. Compute the expected number of dice rolls to finish by solving the linear equations with numpy, then check it with a 10^5-game simulation.",
    ),
    "cp-dp-intervals": use(
        where=[
            "Choosing the cheapest order to multiply a chain of matrices, which `numpy.linalg.multi_dot` works out for you, is an interval DP over split points.",
            "Building an optimal binary search tree for a keyword table whose lookup frequencies you know uses interval DP, sped up by Knuth's optimisation.",
            "Merging stones, bursting balloons and palindrome segment problems in contests and interviews are interval DP filled by length.",
        ],
        try_it="Pick 6 matrix shapes and write an interval DP in Python for the cheapest multiplication order. Print the order and its cost, then time `numpy.linalg.multi_dot` against plain left-to-right multiplication for those shapes.",
    ),
    "cp-dp-counting": use(
        where=[
            "Counting how many valid passwords or codes satisfy rules like at least one digit and no repeats, to judge their strength, is a counting DP.",
            "Counting the ways to make an amount from coin types, or to split a budget into parts, uses partitions and compositions.",
            "Contest problems that count sequences modulo 10^9+7 need one canonical path per object, prefix sums for range transitions, and + MOD after subtraction.",
        ],
        try_it="Write a Python DP that counts the ways to pay 500 rupees using coins of 1, 2, 5 and 10 and notes of 20, 50, 100, where order does not matter. Check a smaller amount by listing all combinations.",
    ),
    "cp-dp-strings": use(
        where=[
            "Content filters that must never produce a banned word, such as random username or code generators, count or build strings that avoid an automaton end state.",
            "Bioinformatics counts how often a short DNA motif occurs as a subsequence of a long read, a subsequence-counting DP.",
            "Contest problems counting length-n strings that avoid a pattern, with n up to 10^18, combine a KMP automaton DP with matrix power.",
        ],
        try_it="Count binary strings of length 30 that do not contain 0110 with a DP over KMP states in Python. Check lengths up to 16 by brute force over all strings.",
    ),
    "cp-gr-traversal": use(
        where=[
            "Social apps compute degrees of separation and friend suggestions with BFS layers from a user.",
            "Paint bucket fill, maze solvers and flood detection on a map grid use BFS or DFS with direction arrays.",
            "Grid and shortest-unweighted-path questions are very common in online assessments; edges of weight 0 and 1 signal 0-1 BFS with a deque.",
        ],
        try_it="Draw a 20 by 20 maze in a text file with # for walls. Write a Python BFS that prints the shortest path length from S to E and marks the path with dots. Add multi-source BFS from several exits.",
    ),
    "cp-gr-shortest": use(
        where=[
            "Maps and ride apps find fastest routes on road graphs with Dijkstra and its speed-ups.",
            "Currency arbitrage detection looks for a negative cycle after taking minus log of exchange rates, which is Bellman-Ford.",
            "Contest problems with extra rules like one free edge or k discounts add a layer to the state and run Dijkstra on the layered graph.",
        ],
        try_it="Make a small graph of 10 places you travel between with times in minutes. Run Dijkstra in Python to print fastest times and routes from home, then add a rule that one ride is free and solve it with a layered state.",
    ),
    "cp-gr-mst": use(
        where=[
            "Laying the cheapest cable, pipe or road network that connects every building is a minimum spanning tree.",
            "Clustering points by cutting the longest edges of their MST is single-linkage clustering, used in data analysis.",
            "Contest problems asking to connect everything cheaply, or for the path whose largest edge is smallest, signal Kruskal and the bottleneck property.",
        ],
        try_it="Pick 15 random points, or the coordinates of places you know, in Python. Build the MST with Kruskal and a DSU, print its total length, then remove the 3 longest MST edges and print the 4 clusters you get.",
    ),
    "cp-gr-dag": use(
        where=[
            "Build tools, package managers and spreadsheet recalculation order tasks by dependencies with a topological sort and fail on cycles.",
            "Project planning finds the critical path, the longest chain of dependent tasks, with a longest-path DP on a DAG.",
            "Course-schedule questions are frequent in interviews, and many contest DPs are just a DP over a DAG in topological order.",
        ],
        try_it="List 10 steps of a real chore or project you have, with what each depends on and how long it takes. Topologically sort them with Kahn's algorithm in Python and print the critical path and its total time.",
    ),
    "cp-gr-scc": use(
        where=[
            "Finding groups of web pages or microservices that all reach each other, so a change in one affects all, is strongly connected components.",
            "Network engineers find single points of failure, a link or router whose loss splits the network, with bridges and articulation points.",
            "Contest problems with either-or constraints on boolean choices, like each person picks one of two slots, signal 2-SAT on an implication graph.",
        ],
        try_it="Write Tarjan's algorithm in Python and run it on the import graph of one of your own projects, listing which files import which. Print any group of files that import each other in a cycle.",
    ),
    "cp-gr-trees": use(
        where=[
            "Version control finds the merge base of two branches, their lowest common ancestor in the commit history, before a three-way merge.",
            "Org charts and file systems answer who is the nearest common manager or folder, and whether one node is inside another's subtree, with LCA and Euler tour times.",
            "Contest problems with many distance or k-th ancestor queries on a tree of 2*10^5 nodes signal binary lifting.",
        ],
        try_it="Build a tree from your own project folder with Python `os.walk`. Compute Euler tour times and binary lifting, then answer the deepest common folder for 5 file pairs and check each against comparing their path prefixes.",
    ),
    "cp-gr-hld-centroid": use(
        where=[
            "In a tree-shaped power or water network, updating capacity along a path and asking the weakest link on another path is heavy-light decomposition with a segment tree.",
            "Counting pairs of locations in a tree-shaped road system within distance k of each other is solved by centroid decomposition.",
            "Contest problems with path updates and path queries signal HLD; counting all paths with a property signals centroids or small-to-large merging.",
        ],
        try_it="Generate a random tree of 10^5 nodes in C++ with random edge weights. Use heavy-light decomposition and a segment tree to answer 10^5 path-maximum queries, and check 200 of them by walking the path with parent pointers.",
    ),
    "cp-gr-flows": use(
        where=[
            "Matching students to internship slots or reviewers to papers, with capacities and preferences, is bipartite matching or min-cost flow.",
            "Image segmentation splits foreground from background with a minimum cut on a pixel graph.",
            "Contest problems about assignments, disjoint paths or choosing projects with prerequisites are modelled as flow, and max flow equals min cut proves the answer.",
        ],
        try_it="List 8 friends and 8 tasks with who can do which. Write Kuhn's matching in Python to assign the most tasks, then add a cost for each pair and solve it with `scipy.optimize.linear_sum_assignment` to compare.",
    ),
    "cp-gr-special": use(
        where=[
            "Genome assembly glues DNA fragments by finding an Euler path in a de Bruijn graph of overlaps.",
            "Route planning for snow ploughs or mail delivery that must cover every street once uses Euler circuit conditions and Hierholzer's algorithm.",
            "Contest problems where each node points to exactly one next node, asking the state after 10^18 steps, signal functional graphs and cycle detection.",
        ],
        try_it="Write Hierholzer's algorithm in Python and use it to find a binary de Bruijn sequence of order 4 (every 4-bit string appears once as a window). Verify all 16 windows appear in your output.",
    ),
    "cp-gr-cycles": use(
        where=[
            "Deadlock detection in databases and operating systems looks for a cycle in the wait-for graph and reports it so one transaction can be cancelled.",
            "Package managers and spreadsheets report circular dependencies by recovering the cycle from parent pointers during a three-colour DFS.",
            "Contest problems asking to print a cycle, find the shortest cycle, or detect a negative cycle are graded on exactly this recovery.",
        ],
        try_it="Write a three-colour DFS in Python that finds and prints one cycle in a directed graph. Feed it the import graph of one of your projects, or a hand-made list of 10 tasks that wait on each other, and print the cycle if one exists.",
    ),
    "cp-str-prefix-z": use(
        where=[
            "Text editors and `grep` style search find every occurrence of a pattern in a long file in linear time, the job KMP and the Z-function do.",
            "Detecting that a log line or a DNA string is a repeated block uses the smallest period n minus the last prefix function value.",
            "Pattern-matching and border questions in contests and assessments, with strings up to 10^6, signal KMP or the Z-function over hashing.",
        ],
        try_it="Implement the prefix function in Python and count occurrences of a word in a large text file you have, such as a downloaded book. Compare the count and time with `str.count` and a naive double loop.",
    ),
    "cp-str-hashing": use(
        where=[
            "Plagiarism checkers and dedupe tools hash every window of text with a rolling hash to find shared passages quickly, the idea behind Rabin-Karp and fingerprinting.",
            "Sync tools find changed chunks of large files by comparing rolling hashes of blocks instead of whole files.",
            "Contest problems comparing many substrings or finding the longest common substring signal prefix hashes, with double hashing to survive anti-hash tests.",
        ],
        try_it="Take two essays or code files of yours. In Python, rolling-hash every 8-word window of both and print the shared windows to find copied passages. Verify each hit by comparing the actual words.",
    ),
    "cp-str-palindromes": use(
        where=[
            "DNA analysis looks for palindromic sequences that mark where enzymes cut, which is a longest-palindrome search on long strings.",
            "Text tools that find the longest mirrored phrase, or count palindromic substrings in a large corpus, need Manacher's O(n) instead of O(n^2).",
            "Contest problems on palindromic substrings with n up to 10^6, or splitting a string into palindromes, signal Manacher or an eertree.",
        ],
        try_it="Write Manacher's algorithm in Python and run it on a 10^6-character random string over two letters. Count palindromic substrings, check it against expand-around-centre on a 3000-character prefix, and time both.",
    ),
    "cp-str-trie-aho": use(
        where=[
            "Search boxes autocomplete from a trie of words or past queries, walking the prefix and listing children in order.",
            "Spam and content filters scan each message once for thousands of banned phrases at the same time with Aho-Corasick.",
            "Contest problems with many patterns in one text, or maximum XOR of a pair, signal Aho-Corasick or a binary trie.",
        ],
        try_it="Build a trie in Python from a word list or your browser history titles, and make a tiny autocomplete that prints the top 5 completions for a prefix you type. Count how many nodes the trie uses.",
    ),
    "cp-str-suffix": use(
        where=[
            "Full-text search indexes and compression tools like bzip2 rely on sorted suffixes; the Burrows-Wheeler transform is built from a suffix array.",
            "Bioinformatics finds repeated or shared regions between genomes with suffix arrays and LCP arrays.",
            "Contest problems on distinct substrings, longest repeated substrings or occurrence counts of every substring signal a suffix array or suffix automaton.",
        ],
        try_it="Build a suffix array and Kasai LCP in Python for a text file you have. Print its longest repeated substring and the number of distinct substrings, and check the count on a 200-character slice with a set of all substrings.",
    ),
    "cp-str-basics": use(
        where=[
            "Grouping anagrams or near-duplicate product names in a catalogue by a 26-letter frequency key or a sorted-letters key.",
            "Parsing numbers from user input or CSV safely, where `stoi` on a large value or a stray character throws or overflows in production code.",
            "Assessment string problems often want the lexicographically smallest result built greedily with a monotonic stack, like removing k digits.",
        ],
        try_it="Load a word list in Python and group all anagrams using a 26-count tuple as the dictionary key. Print the five largest anagram groups and time it against sorting each word's letters as the key.",
    ),
    "cp-geo-basics": use(
        where=[
            "Maps and delivery apps test whether a location is inside a delivery zone polygon with a point-in-polygon check.",
            "Games and drawing tools decide if two line segments cross, for collisions or lasso selection, with cross-product orientation tests.",
            "Contest geometry problems with integer coordinates are solved with exact cross products in `long long`, avoiding floating point entirely.",
        ],
        try_it="Write down the corner coordinates of a park or campus from a map as a polygon. In Python, test whether 10 points are inside, outside or on the boundary using ray casting with integer cross products.",
    ),
    "cp-geo-hull": use(
        where=[
            "GIS tools compute the area of a land plot from its corner coordinates with the shoelace formula.",
            "Robotics and games wrap objects in a convex hull for fast collision checks, and rotating calipers give the object's widest span.",
            "Contest problems asking for the smallest enclosing convex shape, the farthest pair or polygon area signal Andrew's monotone chain and the shoelace formula.",
        ],
        try_it="Generate 10^5 random points in Python and compute the convex hull with Andrew's monotone chain. Print the hull area with the shoelace formula, check it against `scipy.spatial.ConvexHull`, and test duplicates and collinear points.",
    ),
    "cp-geo-sweep": use(
        where=[
            "Chip and PCB design tools check that no two wires cross with a sweep line over segment endpoints.",
            "Finding the two nearest stores, drones or sensors among a million points uses the O(n log n) closest-pair algorithm instead of comparing every pair.",
            "Contest problems on rectangle union area or closest pairs signal a sweep over sorted x with a segment tree or a set over y.",
        ],
        try_it="Generate 10^5 random points in Python and find the closest pair with a sweep keeping points sorted by y in a window. Check against brute force on 3000 points and compare the times.",
    ),
    "cp-geo-grid": use(
        where=[
            "City-block distances for taxis or warehouse robots are Manhattan distances, and rotating to x+y and x-y turns farthest-pair questions into simple max minus min.",
            "Counting how many shops or incidents fall inside map rectangles uses 2D prefix sums or an offline sweep with a Fenwick tree.",
            "Contest problems with Manhattan or king-move distance on large grids signal the 45-degree rotation and integer-only geometry.",
        ],
        try_it="Generate 10^5 random grid points in Python. Find the largest Manhattan distance between any two with the u = x+y, v = x-y trick, and check it against brute force on 2000 points.",
    ),
    "cp-geo-circles": use(
        where=[
            "Phone location services estimate position from distances to towers or Wi-Fi points by intersecting circles, where precision choices matter.",
            "Radar-style game views and lidar scans sort points by angle around the viewer, and `atan2` edge cases cause visible glitches.",
            "Contest geometry with circles needs careful epsilons or exact integer tests, and many such problems are easier once you avoid floating point entirely.",
        ],
        try_it="Write a Python function that intersects two circles and returns 0, 1 or 2 points. Test it on touching, separate, nested and identical circles, then sort 20 points by angle exactly with half-plane plus cross product and compare with `atan2`.",
    ),
    "cp-game-basics": use(
        where=[
            "Designing a fair two-player board or party game means checking small cases for a forced win, so the first player does not always win.",
            "Game AI for simple games like tic-tac-toe labels every position winning or losing by backward induction from the end positions.",
            "Contest and quant-interview puzzles of the form who wins with perfect play are cracked by simulating small n, spotting the pattern, then proving it.",
        ],
        try_it="Write a Python program for the game where players remove 1, 3 or 4 coins and whoever cannot move loses. Label positions 0..50 as winning or losing by backward induction, print the pattern and state the rule you see.",
    ),
    "cp-game-grundy": use(
        where=[
            "Puzzle and game designers use Grundy values to check whether a combined game made of independent boards is balanced.",
            "Quant interviews ask Nim-style puzzles where the key insight is that the XOR of pile sizes decides the winner.",
            "Contest problems made of several independent games, or a pile that splits into two, signal Sprague-Grundy: XOR the parts' Grundy values.",
        ],
        try_it="Write a Python brute force that computes Grundy numbers for a game where you may split a pile into two unequal non-empty piles, for sizes 1..60. Print them and look for a pattern, then play a few positions against your own program.",
    ),
    "cp-game-dp": use(
        where=[
            "Chess and board-game engines score positions with minimax, written as negamax, and cache positions they have already seen.",
            "Endgame tablebases solve every position of a small endgame by retrograde analysis from finished positions, marking win, loss or draw.",
            "Interval games like taking coins from either end of a row are a frequent DP question in interviews and contests.",
        ],
        try_it="Write a memoised negamax in Python for tic-tac-toe, storing the board as a string key. Confirm perfect play is a draw, count how many distinct positions it visited, and print the best first move.",
    ),
    "cp-adv-fft": use(
        where=[
            "Audio effects, image blurs and signal filters apply a convolution, done with FFT when the filter is long.",
            "Big-number libraries multiply numbers with millions of digits by treating digits as polynomial coefficients and using FFT.",
            "Contest problems counting how many pairs give each possible sum, with values up to 10^6, signal one convolution with FFT or NTT mod 998244353.",
        ],
        try_it="Multiply two random 10^5-digit numbers in Python with `numpy.fft` by treating digits as coefficients, carry the result, and check it against Python's built-in big integers. Time both.",
    ),
    "cp-adv-randomised": use(
        where=[
            "Load balancers and A/B testing tools pick random samples or shuffle traffic so no fixed pattern of requests can overload one server.",
            "Checking that a large matrix product computed by a library or GPU is correct with Freivalds' random test in O(n^2) instead of recomputing it.",
            "On judges with hacks, shuffling input, random pivots and mt19937 seeded from time stop an adversary from building a worst-case test for you.",
        ],
        try_it="Write Freivalds' check in Python with numpy: multiply two 1000 by 1000 matrices, flip one entry of the result, and run 10 random vector checks to detect it. Compare its time against recomputing the full product.",
    ),
    "cp-adv-offline": use(
        where=[
            "Batch analytics jobs that collect every query first, then sort them by time or threshold and answer in one pass, are much cheaper than answering each live.",
            "Network planners asking, for each budget, which sites are connected using only links below that cost sort links and queries together and grow a DSU.",
            "Contest problems with edge deletions, or queries that do not depend on earlier answers, signal reversing time or sorting queries offline.",
        ],
        try_it="Generate a random graph with 10^5 weighted edges and 10^5 queries asking whether u and v are connected using edges of weight at most w. Answer them offline in Python by sorting both and using a DSU, then print in input order.",
    ),
    "cp-adv-interactive": use(
        where=[
            "Talking to a server over a socket or pipe, where you must flush each request before reading the reply, has the same deadlock risk as an interactive judge.",
            "Debugging a hardware or network fault in the fewest tests, such as halving a range of suspects each time, is a query-limited binary search.",
            "Interactive contest problems fail with Idleness limit exceeded when output is not flushed, and query limits like ceil(log2 n) point to binary search.",
        ],
        try_it="Write a Python fake judge that picks a hidden number from 1 to 10^6 and answers higher or lower, and a C++ solution that guesses it. Connect them with pipes, then remove the flush and watch it hang.",
    ),
    "cp-adv-heuristic": use(
        where=[
            "Delivery route planning, exam timetabling and warehouse layout have no exact fast answer, so companies run greedy starts improved by local search or simulated annealing.",
            "Tuning a game AI or a scheduling tool under a fixed time budget uses beam search and checks the clock to stop with a margin.",
            "Heuristic contests score your answer on each test, and a greedy baseline plus simulated annealing with a fast score delta usually beats a clever greedy alone.",
        ],
        try_it="Generate 200 random city points in Python. Build a nearest-neighbour tour, then improve it with 2-opt moves and simulated annealing for 10 seconds. Print the tour length before and after.",
    ),
    "cp-quant-probability": use(
        where=[
            "Reading medical test results or spam filter scores correctly needs Bayes' rule: a positive result with a rare condition is often still unlikely to be real.",
            "Product and A/B decisions rely on conditional probability, such as the chance a user converts given they clicked an ad.",
            "Quant interview rounds open with coin, dice, card and birthday questions where symmetry arguments give the answer fast and a quick simulation confirms it.",
        ],
        try_it="Simulate the birthday problem in Python for groups of 10 to 60 people with 10^5 trials each, and print the group size where the chance of a shared birthday first passes 50 percent. Compare with the exact formula.",
    ),
    "cp-quant-expectation": use(
        where=[
            "Estimating the expected time until a system hits a failure state, such as a queue overflowing, uses Markov chains and expected hitting times.",
            "Deciding when to stop searching, like taking a flat or a job offer from a stream of options, is an optimal stopping problem.",
            "Quant interviews ask expected waiting times for coin patterns like HH versus HT, gambler's ruin and why variance matters to a trader.",
        ],
        try_it="Simulate in Python the expected number of fair coin flips until HH appears and until HT appears, 10^5 runs each. Then solve both exactly with a 3-state Markov chain and compare the four numbers.",
    ),
    "cp-quant-mental": use(
        where=[
            "Checking a bill, discount or EMI on the spot, such as whether 18 percent GST on a sale price is right, needs quick percentages and fractions.",
            "Fermi estimates and order-of-magnitude checks catch wrong dashboard numbers or impossible forecasts in meetings before anyone acts on them.",
            "Trading-firm tests and interviews time your arithmetic and estimation directly, and practised tricks raise both speed and accuracy.",
        ],
        try_it="Write a Python quiz that gives you 20 random two-digit multiplications, percentage and compounding questions, times each answer and logs your accuracy to a CSV. Run it daily for a week and plot the trend.",
    ),
    "cp-quant-simulation": use(
        where=[
            "Risk teams estimate the chance a portfolio loses more than a threshold by simulating thousands of random market paths.",
            "Project managers estimate a realistic delivery date by simulating random task durations instead of adding best guesses.",
            "In quant interviews and take-homes, a quick seeded Monte Carlo with error bars checks a puzzle answer before you defend it.",
        ],
        try_it="List 6 tasks of a real project with optimistic and pessimistic durations. In Python with numpy, simulate 10^5 random project totals with a fixed seed, and print the median, the 90th percentile and the standard error of the mean.",
    ),
    "cp-quant-orderbook": use(
        where=[
            "Exchanges and broker systems match buy and sell orders with price-time priority in a limit order book, handling cancels and modifies.",
            "Market-data dashboards show VWAP, moving averages and running medians over a stream of trades without storing everything.",
            "Trading-firm take-homes often ask for a small matching engine, where integer ticks, ordered maps and clear tests matter as much as speed.",
        ],
        try_it="Write a tiny limit order book in C++ or Python with add, cancel and match using price-time priority and integer ticks. Feed it 10^5 random orders, print the best bid and ask every 10^4 orders, and time it.",
    ),
    "cp-quant-games": use(
        where=[
            "Sizing a bet or position so you do not go broke on a run of losses uses Kelly criterion thinking.",
            "Auctions for ads, spectrum or freelance bids are bidding games where understanding the winner's curse stops you from overpaying.",
            "Quant interviews run market-making and betting games where the score is your expected profit and how clearly you explain your reasoning aloud.",
        ],
        try_it="Simulate in Python a coin with 55 percent win chance at even odds, betting fixed fractions of 0.05, 0.10, 0.20 and 0.50 of your bankroll for 1000 rounds, 2000 runs each. Print the median final bankroll per fraction and compare with Kelly's 0.10.",
    ),
    "cp-quant-combinatorics": use(
        where=[
            "Working out how many unique seating plans, password patterns or test cases a set of rules allows tells you whether checking them all is possible.",
            "Grid path counts are used to count routes in a city block layout or ways a robot can move without backtracking.",
            "Quant interviews ask derangements, ballot problems, pigeonhole and stars and bars, often solved fastest by complementary counting.",
        ],
        try_it="Write a Python brute force that counts derangements of n items for n up to 9 with `itertools.permutations`, and compare with the formula n! times the sum of (-1)^k/k!. Print how close the ratio gets to 1/e.",
    ),
    "cp-quant-stats": use(
        where=[
            "Deciding whether a new feature really increased sign-ups uses a hypothesis test, and sampling bias explains why survey results can mislead.",
            "Correlation and regression intuition stops wrong conclusions, such as treating two correlated metrics as cause and effect, in data reports.",
            "Quant interviews ask about variance, covariance, the central limit theorem and order statistics of uniforms, like the expected maximum of n uniform draws.",
        ],
        try_it="Simulate in Python the mean of 30 dice rolls 10^5 times and plot a histogram to see the central limit theorem. Then estimate the expected maximum of 5 uniform draws by simulation and compare with 5/6.",
    ),
    "cp-quant-coding": use(
        where=[
            "Backend work often means implementing a small cache or rate limiter quickly and correctly, with tests, which is what these rounds simulate.",
            "Processing a large stream of market or sensor data with tight memory needs one-pass statistics instead of loading everything.",
            "Quant coding rounds grade correctness, complexity, constant factors and how you test as you go, and you choose C++ or Python by the task.",
        ],
        try_it="Implement an LRU cache in Python with a dict and a doubly linked list, write 10 asserts for edge cases, then replay 10^6 random gets and puts and compare its hit rate and time with `functools.lru_cache`.",
    ),
    "cp-quant-oa": use(
        where=[
            "Aptitude rounds for many graduate jobs, not only trading, use timed arithmetic, sequences and logic puzzles as the first filter.",
            "Knowing when guessing pays under negative marking is the same expected-value reasoning used for any decision with uncertain payoffs.",
            "Trading-firm online tests measure speed and accuracy together, so practising with a timer and tracking errors matters more than learning new topics.",
        ],
        try_it="Work out with a short Python calculation whether guessing pays on a test with 4 options and minus one-third marks, then when one option is eliminated. Then time yourself on 20 number-sequence questions and log your accuracy.",
    ),
    "cp-strat-contest": use(
        where=[
            "Campus online assessments reward reading every problem first and taking the easy points, since partial credit and hidden tests decide the cut-off.",
            "At work, time-boxing a stuck bug and moving to another task, then coming back, is the same skill as moving on in a contest.",
            "Knowing how penalties work on Codeforces, ICPC, AtCoder and LeetCode changes whether you submit early, test more, or skip a hard problem.",
        ],
        try_it="Do one virtual contest with a 15-minute time box per problem before you move on. After it, list each problem with time spent, wrong submissions and why, and upsolve the first one you skipped.",
    ),
    "cp-strat-practice": use(
        where=[
            "Learning any skill at work, a new framework or system design, improves fastest just above your level with a log of mistakes reviewed later.",
            "Interview preparation works better with mixed problems and hidden tags, since real rounds do not tell you the topic.",
            "Rating growth on Codeforces comes from problems about 100-300 above your rating, virtual contests and re-solving editorials after a time box.",
        ],
        try_it="Make a mistakes notebook as a CSV with columns problem, topic, mistake and fix. Solve 3 problems rated slightly above your level with tags hidden, log every mistake, and set a reminder to re-solve one a week later.",
    ),
    "cp-strat-icpc": use(
        where=[
            "Software teams with one shared deploy window split roles like ICPC teams: one person codes, one reviews on paper, one writes tests.",
            "A team reference document is like a runbook: tested snippets and checklists that save time when everyone is under pressure.",
            "ICPC rounds rank teams by problems solved and penalty time with one computer, so roles, a notebook and post-mortems decide results.",
        ],
        try_it="With two friends, run a 2-hour practice set on one laptop with fixed roles. Keep a shared log of who did what and when, then hold a 15-minute post-mortem and write three rule changes for next time.",
    ),
    "cp-strat-library": use(
        where=[
            "Engineering teams keep internal utility libraries with tests and usage notes so tricky code is written once and trusted.",
            "Checking each snippet against a brute force with random and edge-case inputs is the same regression testing used before shipping a shared library.",
            "In contests, a tested library of DSU, segment trees and modint saves minutes; in interviews you still must write it from scratch, so understand each piece.",
        ],
        try_it="Pick one snippet you rely on, such as a DSU or a modint, put it in its own file with a usage line, complexity and indexing note, and write a random stress test against a brute force that runs before you add it to your library.",
    ),
}
