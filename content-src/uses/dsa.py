from lib import use

USES = {
    "algo-start-approach": use(
        where=[
            "In a live coding round, saying the brute force first and stating its cost earns credit even if time runs out before the optimal version is written.",
            "Debugging a failing data job at work: restating what the input really looks like and working two tiny examples by hand usually exposes the wrong assumption.",
            "Writing a ticket fix with an AI assistant: clarifying sizes and edge cases first stops you from accepting code that only handles the happy path.",
        ],
        try_it="Pick one problem from this track you have not seen. Set a 20-minute timer and, before coding, write in a text file: the restated problem, two hand-worked examples, the brute force and its Big-O. Then code it and list three edge cases you tested out loud.",
    ),
    "algo-start-big-o": use(
        where=[
            "Reading an online assessment's limits: n up to 2·10⁵ tells you an O(n²) loop will time out and you need O(n log n) or better.",
            "A backend endpoint that was fine with 100 rows crawls with 100,000 because of a nested loop over two lists; Big-O tells you why before you profile.",
            "Choosing between checking membership in a list or a set inside a loop when cleaning a large CSV of customer records.",
        ],
        try_it="Generate a list of 1 million random integers. Time checking 10,000 lookups with `x in list` versus `x in set` (or a vector scan versus `unordered_set`). Then double the list size and see which timing doubles and which barely moves.",
    ),
    "algo-start-analysis": use(
        where=[
            "Explaining in an interview why appending to a Python list or `ArrayList` is O(1) on average even though it sometimes copies everything when it resizes.",
            "Finding a hidden O(n²) in production code where a loop builds a string with `+=` or slices a list on every step.",
            "Estimating memory for a recursive file-tree walker on a deep folder structure, where the call stack itself can overflow.",
        ],
        try_it="Write a loop that builds a 200,000-character string two ways: repeated `s = s + ch` and collecting pieces then joining once. Time both. Then write a recursive function that recurses 100,000 deep and note where your language stops it.",
    ),
    "algo-arr-basics": use(
        where=[
            "Rotating an image 90 degrees in a photo tool is the same transpose-then-reverse-rows trick on a matrix of pixels.",
            "Removing duplicate readings from a sorted sensor log in place on a small device that cannot afford a second copy of the array.",
            "Interview questions phrased as 'do it in place with O(1) extra space' on arrays almost always want a read and a write pointer or the reversal trick.",
        ],
        try_it="Take a small grayscale image (or make a 5x5 grid of numbers in code), load its pixels as a 2D array and rotate it 90 degrees clockwise using transpose then reverse each row. Save or print the result and compare with your photo app's rotate.",
    ),
    "algo-arr-prefix": use(
        where=[
            "A dashboard showing total sales between any two dates answers each query instantly from a running total array instead of re-adding every day.",
            "Booking systems that add seats or price changes across date ranges use a difference array, then one pass to get the final value per day.",
            "Interview questions asking for the count of subarrays summing to k, with negative numbers allowed, signal a prefix-sum hash map.",
        ],
        try_it="Export your bank or UPI statement as CSV. Build a prefix sum of daily spending, then write a small function that answers 'how much did I spend between day a and day b' in O(1). Test it on three ranges you check by hand.",
    ),
    "algo-arr-two-pointers": use(
        where=[
            "Merging two sorted lists of timestamps, such as app logs from two servers, into one ordered timeline in a single pass.",
            "Finding two items whose prices add up to a gift card value from a sorted price list, without trying every pair.",
            "Interview prompts with a sorted array and 'find a pair or triple with sum X' are the classic signal for opposite-end pointers.",
        ],
        try_it="Export two sorted lists you own, like dates of photos from two folders or two sorted CSV columns. Write a two-pointer merge that outputs one combined sorted list and counts items that appear in both. Compare its time with sorting the concatenation on 1 million generated numbers.",
    ),
    "algo-arr-sliding-window": use(
        where=[
            "An API rate limiter counts requests in the last 60 seconds by adding new timestamps and dropping old ones, which is a sliding window.",
            "Monitoring tools compute a moving average of CPU or latency over the last N samples with a running sum, not by re-adding N values.",
            "Interview questions asking for the longest or shortest substring or subarray meeting a condition usually want a variable window.",
        ],
        try_it="Export your step count, screen time or daily spending as a CSV. Compute a 7-day moving average with a running sum that adds the new day and drops the old one, then find the 7-day stretch with the highest total.",
    ),
    "algo-arr-kadane": use(
        where=[
            "Finding the best stretch of days to have held a stock or the most profitable run of a shop's daily profit and loss.",
            "Spotting the longest bad patch in a server's error-minus-success counts to locate when an incident really started and ended.",
            "Interview questions on maximum sum or product of a contiguous subarray, including the circular version, are Kadane in disguise.",
        ],
        try_it="Take a CSV of daily gains and losses you have, such as your monthly income minus spending per day, or generate one. Run Kadane's algorithm with start and end indices to print the best contiguous stretch and its total.",
    ),
    "algo-str-basics": use(
        where=[
            "Checking whether two product codes or usernames are anagrams or near-duplicates during data cleaning with a 26-letter count array.",
            "Parsing amounts like ' -1,200 ' from a messy form or spreadsheet export needs careful handling of signs, spaces and overflow.",
            "Building a large report string in a loop is fast only with `join`, `StringBuilder` or `ostringstream`, which matters in log formatters.",
        ],
        try_it="Take a text file you wrote, such as notes or a chat export. Group all words that are anagrams of each other using a sorted-letters key, and print groups with more than one word. Then time building the output with `+=` versus a join.",
    ),
    "algo-str-matching": use(
        where=[
            "Search-in-file and grep-like tools need fast pattern matching so a search over a big log never backs up the text pointer.",
            "Plagiarism and duplicate-content checkers compare rolling hashes of text chunks to find copied passages quickly.",
            "Interview questions about the shortest period of a string, or whether a string is a repeated pattern, come straight from the prefix function.",
        ],
        try_it="Generate a 1-million-character string of mostly 'a' with one 'b' near the end, and search for 'aaaa...ab' of length 1,000. Time a naive double loop against your own KMP, and against your language's built-in find.",
    ),
    "algo-arr-matrix": use(
        where=[
            "Spreadsheet-style tools and game boards store a grid in one flat array and convert row and column with idx = r · cols + c.",
            "Simulating cellular systems like Game of Life, or spreading heat across a map, needs in-place updates that remember the old state.",
            "Interview questions on a matrix sorted by rows and columns signal the staircase search from the top-right corner.",
        ],
        try_it="Write a 20x20 Game of Life in your terminal that updates the grid in place by encoding old and new state in each cell. Seed it with a glider and print ten generations.",
    ),
    "algo-arr-cyclic": use(
        where=[
            "Finding which roll numbers are missing from an attendance list of 1..n in O(n) time without sorting or extra memory.",
            "Detecting the one duplicated ticket or invoice ID in a batch numbered 1..n, without changing the original records.",
            "Interview questions saying 'values are in 1..n' and 'O(1) extra space' are hinting that the index can act as the hash.",
        ],
        try_it="Generate numbers 1..1,000,000, shuffle them, then delete one and duplicate another. Find both with cyclic sort or sign marking in O(1) extra space, and check your answer against a set-based version. Time both.",
    ),
    "algo-arr-voting": use(
        where=[
            "Finding the item that shows up in more than half of a huge stream, like the dominant error code in logs, using two variables instead of a map.",
            "Network monitoring tools use heavy-hitter counting to spot the few IPs sending most traffic with a small fixed memory budget.",
            "Interview questions for an element appearing more than n/2 or n/3 times in O(1) space want Boyer-Moore voting.",
        ],
        try_it="Export a chat or a long text file and stream through its words with Boyer-Moore voting to get a candidate, then do a second pass to check if it really is a majority. Compare with a hash map count of the top word.",
    ),
    "algo-str-advanced": use(
        where=[
            "Bioinformatics and log-analysis tools use suffix arrays to find long repeated sequences in DNA or repeated blocks in huge files.",
            "Text compression tools look for long repeated substrings to replace with references, which suffix arrays plus LCP find quickly.",
            "At top-end interviews, longest palindromic substring in O(n) shows up as a follow-up after you give the expand-around-centre answer.",
        ],
        try_it="Paste a long text you own, like a chapter of notes, into a file. Find its longest repeated substring with a simple sorted-suffixes approach, and its longest palindromic substring by expanding around centres. Time both on the whole file.",
    ),
    "algo-hash-basics": use(
        where=[
            "Deduplicating email addresses or phone numbers across signup exports in one pass with a hash set instead of comparing every pair.",
            "Caching results of slow database or API calls keyed by their input, so a repeated request is answered instantly.",
            "A bug where a custom object used as a dictionary key is never found again because its hash and equality were defined inconsistently.",
        ],
        try_it="Collect every file path in your Downloads folder with its size. Use a hash map from size to paths to find candidate duplicate files, then confirm by comparing contents. Print the duplicates and how much space they waste.",
    ),
    "algo-hash-patterns": use(
        where=[
            "Matching each payment in a bank statement with an invoice for the remaining amount is a two-sum lookup with a complement map.",
            "Grouping customer complaints or product names that are the same words in a different order by a canonical sorted key.",
            "Interview questions where a nested loop searches for a partner value are usually asking you to store that value in a map.",
        ],
        try_it="Take your expenses CSV and a target amount like a refund you got. Use a complement map to find two transactions that add up to exactly that amount. Then time it against a nested loop on 100,000 generated amounts.",
    ),
    "algo-hash-design": use(
        where=[
            "Database and cache engines pick chaining or open addressing and a resize threshold based on load factor to keep lookups fast.",
            "An attacker sending many keys that collide can turn a web server's form parsing into O(n²), which is why runtimes randomise hash seeds.",
            "Low-level design rounds ask you to implement a hash map from scratch with put, get, remove and resizing.",
        ],
        try_it="Implement a small hash map with separate chaining and doubling at load factor 0.75. Insert 1 million random keys, then repeat with a deliberately bad hash like `key % 8` and time both runs to see O(1) turn into O(n).",
    ),
    "algo-ll-basics": use(
        where=[
            "An LRU cache moves a recently used item to the front in O(1) by unlinking and relinking its node in a doubly linked list.",
            "Music and video playlists with next and previous, where you insert or remove songs in the middle without shifting everything.",
            "Memory allocators and operating system kernels keep free blocks and ready tasks in linked lists to splice them cheaply.",
        ],
        try_it="Build a tiny playlist manager in your language with a doubly linked list of your favourite song names: add, remove the current song, next and previous. Use a dummy head so removing the first song needs no special case.",
    ),
    "algo-ll-patterns": use(
        where=[
            "Detecting a loop in a chain of redirects or linked records, where following next pointers never ends, uses Floyd's cycle detection.",
            "Merging two sorted streams of events, like two sorted feeds of notifications, with a dummy node and a tail pointer.",
            "Interview questions about the middle, the nth node from the end, or a cycle in a linked list want slow and fast pointers.",
        ],
        try_it="Write a function that follows 'next' links in a dictionary, like page to redirect target, and uses slow and fast pointers to detect and report the start of a loop. Test it with a small map of your own made-up redirects that contains one cycle.",
    ),
    "algo-ll-more": use(
        where=[
            "Arbitrary-precision calculators add very long numbers stored digit by digit in lists, carrying exactly like the add-two-numbers problem.",
            "Sorting a large linked structure that cannot be indexed, such as a list of records in an embedded system, uses merge sort on the list.",
            "Interview questions on reordering or palindrome-checking a list test whether you can split, reverse the second half and weave.",
        ],
        try_it="Store two 50-digit numbers as linked lists of digits, add them with a carry, and print the result. Check it against your language's big integer support (Python ints, Java BigInteger or a string version in C++).",
    ),
    "algo-sq-basics": use(
        where=[
            "Undo and redo in editors keep past actions on one stack and undone actions on another.",
            "Print queues, order queues in a food delivery backend and job runners process the oldest request first with a queue.",
            "Code linters and calculators check brackets and evaluate expressions with a stack of open symbols and operands.",
        ],
        try_it="Write a bracket checker that reads one of your own code files and reports the line and column of the first unmatched `(`, `[` or `{`. Skip characters inside string literals for a bonus.",
    ),
    "algo-sq-monotonic": use(
        where=[
            "Stock and crypto charts compute 'days until a higher price' or the span of a price using a monotonic stack over daily closes.",
            "Monitoring dashboards show the maximum latency over the last N seconds with a deque that keeps only useful candidates.",
            "Interview questions about the next greater element, histograms or trapped rain water all want a monotonic stack.",
        ],
        try_it="Download or type a month of daily temperatures or prices into a CSV. For each day, compute how many days until a higher value using a monotonic stack. Then run the stack version and a nested-loop version on 1 million random values and time both.",
    ),
    "algo-sq-parsing": use(
        where=[
            "Shells and file managers normalise paths like `a/./b/../c//d` with a stack of folder names.",
            "Audio and network drivers use a fixed-size ring buffer, a circular queue, to pass data between a producer and a consumer without allocating.",
            "Browsers implement back and forward history with two stacks, and interviewers ask you to design exactly that.",
        ],
        try_it="Write a `simplify_path` function and run it on 10 messy paths from your own machine, built by hand with `.`, `..` and extra slashes. Compare the results to what your language's path-normalising function returns.",
    ),
    "algo-bs-basics": use(
        where=[
            "Finding the first log line after a given timestamp in a huge sorted log file without reading it all.",
            "`git bisect` finds the commit that introduced a bug by binary searching the history between a good and a bad commit.",
            "Databases and libraries use lower and upper bound to count values in a range on sorted indexes.",
        ],
        try_it="Generate a sorted list of 10 million timestamps. Write lower_bound yourself and use it to count entries between two times. Compare speed and results with a linear scan and with `bisect`, `std::lower_bound` or `Arrays.binarySearch`.",
    ),
    "algo-bs-answer": use(
        where=[
            "Capacity planning: finding the smallest number of servers or smallest truck size that finishes all jobs within a deadline by testing a guess.",
            "Splitting a long video course into k days so the longest day is as short as possible, which is the split-array-largest-sum shape.",
            "Interview questions asking for the minimum speed, capacity or maximum minimum distance usually hide binary search on the answer.",
        ],
        try_it="List your pending study topics with estimated hours each, in order. Binary search the smallest daily hour limit that lets you finish them all, in order, within your number of days left. Print the plan for each day.",
    ),
    "algo-sort-algorithms": use(
        where=[
            "Sorting exam marks from 0 to 100 for lakhs of students is fastest with counting sort because the value range is tiny.",
            "Sorting files too big for memory uses merge sort on chunks written to disk, then merges the sorted chunks.",
            "Stable sorting matters when you sort a table by date then by name and expect same-name rows to keep date order.",
        ],
        try_it="Generate 1 million random marks between 0 and 100. Time your own insertion sort on 20,000 of them, your own counting sort on all of them, and your language's built-in sort on all of them. Write down which one wins and why.",
    ),
    "algo-sort-applications": use(
        where=[
            "Calendar apps sort meetings by start time and merge overlaps to show your busy blocks.",
            "Finding the median or 95th-percentile response time from a big list of latencies with quickselect, without fully sorting.",
            "Ranking-similarity tools count inversions between two orderings to measure how much two leaderboards disagree.",
        ],
        try_it="Export a week of your calendar or write your class timetable as start and end times. Sort the intervals and merge overlaps to print your real busy blocks and your free gaps longer than an hour.",
    ),
    "algo-bs-variants": use(
        where=[
            "Finding a peak in a signal or the best price point when values rise and then fall, without scanning every sample.",
            "Reading from a stream or API with unknown length uses exponential search to find a range before binary searching inside it.",
            "Interview questions like integer square root, minimum in a rotated array or k closest elements test whether you can define the right condition.",
        ],
        try_it="Write an integer square root with binary search that works up to 10¹⁸ without overflow. Check it against your language's `isqrt` or `sqrt` for 1,000 random values, including the perfect squares near the top.",
    ),
    "algo-rec-basics": use(
        where=[
            "Walking a folder tree to total file sizes, or walking a JSON config of unknown depth, is naturally recursive.",
            "Rendering nested comments or menu trees on a website recurses into each child list.",
            "A deep recursion crash in production, like a stack overflow on a very nested JSON, is why you must know your language's limits.",
        ],
        try_it="Write a recursive function that walks a real folder on your laptop and prints the total size of each subfolder, largest first. Then convert it to an iterative version with an explicit stack and confirm both give the same numbers.",
    ),
    "algo-rec-backtracking": use(
        where=[
            "Generating all test case combinations of settings, like browser, language and screen size, to check a feature thoroughly.",
            "Choosing a set of expenses or items that exactly matches a budget or a refund total uses combination-sum style backtracking.",
            "Interview questions asking for all subsets, permutations or combinations signal choose, explore, unchoose.",
        ],
        try_it="List 10 to 12 of your own expenses from last month. Use backtracking to find every subset that adds up exactly to a given amount, such as a refund, and prune when the running total goes over.",
    ),
    "algo-rec-constraint": use(
        where=[
            "Timetable and exam-seating generators place one item at a time and undo the placement as soon as a rule like 'no clash' breaks.",
            "Puzzle solvers for sudoku or crosswords check row, column and box rules the moment a value is placed.",
            "Interview questions on word search in a grid or N-queens test marking visited cells and restoring them on the way back.",
        ],
        try_it="Type a hard sudoku from a newspaper or app into a 9x9 array. Write a backtracking solver using row, column and box sets, count how many placements it tries, and print the solved grid.",
    ),
    "algo-rec-divide": use(
        where=[
            "Encryption code such as RSA computes huge modular powers with fast exponentiation, using about log n multiplications instead of n.",
            "Parallel data processing splits a big file into halves, processes them on different cores and combines the results, the same split, solve, combine shape.",
            "Interview questions asking for pow(x, n) or counting inversions check whether you compute the repeated half only once.",
        ],
        try_it="Write fast modular power for (a^b) mod 10⁹+7 and a naive loop version. Time both for b = 10⁷, then try b = 10¹⁸ with only the fast one, and check small cases against your language's built-in pow with a modulus.",
    ),
    "algo-tree-basics": use(
        where=[
            "Website menus, folder views and HTML documents are trees, and showing them level by level or nested uses these traversals.",
            "Calculators and compilers evaluate an expression tree with a postorder walk, children before the operator.",
            "Interview tree questions are mostly 'what should each node return to its parent', such as height or a balanced flag.",
        ],
        try_it="Run `tree` or write a script to load one of your project folders as a tree. Print it in preorder with indentation, in level order with a queue, and report its height and the deepest file path.",
    ),
    "algo-tree-bst": use(
        where=[
            "Ordered maps like `std::map` and `TreeMap` are balanced BSTs, used for leaderboards and price levels that must stay sorted while changing.",
            "Finding the next free appointment slot after a given time is a successor query on a BST of booked times.",
            "Interview questions that validate a BST or find its k-th smallest test whether you know the property covers whole subtrees.",
        ],
        try_it="Insert 100,000 sorted numbers into your own plain BST and into a balanced one (`TreeMap`, `std::set` or `sortedcontainers`). Measure the height of yours and the time of 10,000 searches in both to see a BST turn into a list.",
    ),
    "algo-tree-problems": use(
        where=[
            "Org-chart and file-system tools find the lowest common ancestor of two people or folders, such as their shared manager or parent directory.",
            "Saving a tree to a file or sending it over a network, like a comment thread or a decision tree model, needs serialise and deserialise.",
            "Interview tree problems on path sums, side views and building from traversals are the most common medium-level tree rounds.",
        ],
        try_it="Take a folder on your laptop and write a function that, given two file paths, returns their lowest common folder by walking parent links. Then serialise the folder tree to a text file and rebuild it from that file.",
    ),
    "algo-tree-nary": use(
        where=[
            "Company hierarchies stored as an employee table with a manager column are turned into a tree from parent pointers before reporting.",
            "Network engineers find the two farthest nodes of a tree-shaped network, its diameter, with two BFS runs.",
            "Interview questions give a tree as an edge list or parent array and expect you to build children lists first.",
        ],
        try_it="Write a small CSV of your family or a club with name and parent columns. Build children lists from it, print each generation with BFS, and find the two people farthest apart in the tree with two BFS passes.",
    ),
    "algo-tree-iterative": use(
        where=[
            "Database index scans walk a sorted tree one step at a time with an iterator, so results can be paged without loading everything.",
            "Iterative traversals avoid stack overflow on very deep trees, such as a skewed tree built from sorted input.",
            "Interview questions ask for a BST iterator with next and hasNext in O(h) memory, or inorder in O(1) space with Morris traversal.",
        ],
        try_it="Build a BST from 100,000 sorted numbers so it is very deep. Show that recursive inorder crashes or needs a raised limit, then write an iterative stack version and a Morris version that both print the first 10 values correctly.",
    ),
    "algo-tree-dp": use(
        where=[
            "Placing the fewest monitoring agents or cameras on a tree-shaped network so every node is covered is the binary-tree-cameras problem.",
            "Planning which team members to invite when no one wants their direct manager there is the house-robber-on-a-tree shape.",
            "Interview questions asking a value for every possible root, like sum of distances, signal rerooting instead of n separate DFS runs.",
        ],
        try_it="Take a folder tree on your laptop. In one post-order pass, compute for each folder the total size and the largest single file under it, returning a small tuple to its parent. Print the five folders with the biggest totals.",
    ),
    "algo-heap-basics": use(
        where=[
            "Operating system and job schedulers pick the next highest-priority task with a heap.",
            "Hospital or support-ticket queues where urgent cases jump ahead are priority queues, often a binary heap underneath.",
            "Finding the cheapest next option repeatedly, such as the next earliest delivery slot, is a min-heap pop.",
        ],
        try_it="List your pending tasks with a priority and a due date. Push them into a min-heap keyed by (priority, due date, name) and pop them one by one to get your work order for the week. Add a new urgent task and see it come out first.",
    ),
    "algo-heap-patterns": use(
        where=[
            "Trending-topic features keep the k most frequent hashtags with a min-heap of size k instead of sorting every tag.",
            "Merging sorted log files from many servers into one timeline keeps one head per file in a heap.",
            "Meeting-room and server-allocation problems track the earliest finishing job in a heap of end times.",
        ],
        try_it="Export a chat history or use a big text file. Count words, then use a min-heap of size 10 to print the 10 most frequent. Time it against sorting all counts on a file with millions of words.",
    ),
    "algo-heap-design": use(
        where=[
            "Navigation and routing code runs Dijkstra with a heap and lazy deletion, pushing a new entry instead of updating an old one.",
            "Exchange order books and timer systems use a balanced tree when they need both the best and worst entry, or to cancel orders by id.",
            "Interview design questions ask you to implement a heap from scratch and get sift up and sift down right.",
        ],
        try_it="Implement a binary min-heap with push, pop and peek from scratch. Push 1 million random numbers, pop them all and check the output is sorted. Compare its speed with your language's built-in heap.",
    ),
    "algo-graph-basics": use(
        where=[
            "Social networks store who follows whom as adjacency lists because each person links to a few hundred others out of millions.",
            "Metro and railway route planners model stations as vertices and connections as weighted edges.",
            "Grid-based games and warehouse robots treat each cell as a vertex with up to four neighbours, an implicit graph.",
        ],
        try_it="Write your city's metro or bus lines you know as an edge list in a text file. Load it into an adjacency list, print each station's degree and the number of connected components.",
    ),
    "algo-graph-bfs-dfs": use(
        where=[
            "Finding the fewest metro changes between two stations, or degrees of connection between two people, is BFS on an unweighted graph.",
            "Paint bucket fill in image editors and counting islands on a map are flood fill with DFS or BFS.",
            "Web crawlers and dependency checkers use DFS or BFS with a visited set to avoid visiting the same page or package twice.",
        ],
        try_it="Draw a maze in a text file with `#` walls and `.` paths. Load it as a grid, run BFS from start to end, and print the maze with the shortest path marked. Count the steps.",
    ),
    "algo-graph-topo": use(
        where=[
            "Build tools and package managers decide which modules to compile or install first with a topological order of dependencies.",
            "Planning which courses to take each semester from prerequisites is Kahn's algorithm, and a leftover course means a circular prerequisite.",
            "Spreadsheets recalculate cells in dependency order and report a circular reference when a cycle exists.",
        ],
        try_it="List the topics you still need to study with what each depends on. Run Kahn's algorithm to get a study order, grouping topics that become free at the same step, and add one fake cycle to see it detected.",
    ),
    "algo-graph-union-find": use(
        where=[
            "Merging customer accounts that share any email or phone number into one person is union-find over the shared fields.",
            "Image tools label connected regions of pixels, and network tools check whether two machines are already connected, with union-find.",
            "Kruskal's minimum spanning tree uses union-find to skip edges that would close a cycle.",
        ],
        try_it="Export your phone contacts as CSV. Use union-find to merge entries that share any phone number or email, then print the groups that look like duplicates of the same person.",
    ),
    "algo-graph-shortest": use(
        where=[
            "Maps and ride apps find the fastest route with Dijkstra or its variants over roads weighted by travel time.",
            "Flight search with at most k stops is a shortest-path problem with a limit, often solved with Bellman-Ford rounds.",
            "Currency arbitrage detection looks for a negative cycle in a graph of exchange rates using Bellman-Ford.",
        ],
        try_it="Write 10 to 15 places you travel between with the minutes each trip takes as a weighted edge list. Run Dijkstra from home and print the fastest time and route to every place.",
    ),
    "algo-graph-mst": use(
        where=[
            "Laying fibre cable, pipelines or power lines to connect all towns at the lowest total length is a minimum spanning tree.",
            "Clustering similar items by building an MST and cutting its longest edges is used in image segmentation and data analysis.",
            "Interview questions about connecting all points or cities at minimum cost want Kruskal with union-find or Prim with a heap.",
        ],
        try_it="Pick 10 places you know and write their rough coordinates. Treat every pair as an edge weighted by distance, run Kruskal with union-find, and print the cheapest set of roads connecting all of them and its total length.",
    ),
    "algo-graph-advanced": use(
        where=[
            "Network reliability checks find bridges and articulation points, the single links or routers whose failure splits the network.",
            "Grouping tasks or students into two teams with no conflicts inside a team is a bipartite check by colouring.",
            "Finding groups of web pages or modules that all reach each other uses strongly connected components and the condensation DAG.",
        ],
        try_it="Write your friend group or class as an undirected 'knows' graph. Find the bridges, the friendships that alone hold two groups together, with low-link values, and check if the graph is bipartite.",
    ),
    "algo-graph-grids": use(
        where=[
            "Game AI that must pick up keys before opening doors searches over position plus a bitmask of keys held.",
            "Warehouse robots and delivery routing with a limited number of wall breaks or fuel units add that count to the BFS state.",
            "Interview questions like word ladder or shortest path with obstacle elimination test whether you put the full state in visited.",
        ],
        try_it="Draw a small grid maze with two keys `a`, `b` and doors `A`, `B` in a text file. Run BFS over (row, col, keys bitmask) to find the fewest steps from start to exit, and print how many states you visited.",
    ),
    "algo-graph-flow": use(
        where=[
            "Assigning interns to projects or students to exam slots, where each person accepts only some options, is bipartite matching.",
            "Estimating how much traffic a network or road system can carry between two points, and finding its bottleneck cut, is max flow and min cut.",
            "In top-end interviews, recognising a matching problem behind a scheduling story is often what is really being tested.",
        ],
        try_it="List five to eight friends and which of a few tasks each is willing to do. Code Kuhn's augmenting-path matching to assign as many tasks as possible, one per person, and print who does what.",
    ),
    "algo-dp-intro": use(
        where=[
            "Caching results of an expensive recursive calculation, like pricing options or computing scores, is memoisation and can turn minutes into milliseconds.",
            "Spell checkers, diff tools and route counters all fill tables of smaller answers before using them for bigger ones.",
            "Interview questions with 'count the ways' or 'minimum cost' over choices that repeat subproblems are asking for DP.",
        ],
        try_it="Write plain recursive Fibonacci and time n = 35. Add memoisation and time n = 35 and n = 10,000 with an increased limit or iteration. Then write a bottom-up version with two variables and compare memory use.",
    ),
    "algo-dp-1d": use(
        where=[
            "A vending machine or cash counter making change with the fewest coins for odd denominations needs coin-change DP, not greedy.",
            "Splitting text without spaces into dictionary words, as some search boxes and hashtag tools do, is the word-break DP.",
            "Interview questions where dp[i] depends on a few earlier positions, like decode ways or LIS, are the 1D DP family.",
        ],
        try_it="Write coin-change DP for both minimum coins and number of ways. Test it with Indian denominations 1, 2, 5, 10, 20, 50 for amounts up to 1,000, then with odd coins 1, 3, 4 for amount 6 and compare with a greedy answer.",
    ),
    "algo-dp-2d": use(
        where=[
            "`diff` and code review tools find the longest common subsequence of lines to show what changed between two versions of a file.",
            "Spell checkers and search suggestions use edit distance to offer the closest real word to a typo.",
            "DNA and protein comparison tools align two sequences by filling a table over both strings.",
        ],
        try_it="Take two versions of an essay or code file you wrote. Compute the edit distance between them line by line, then reconstruct the list of added and removed lines from the table and compare it with `git diff` or a diff tool.",
    ),
    "algo-dp-knapsack": use(
        where=[
            "Packing a bag or cargo with a weight limit to carry the most value is the 0/1 knapsack.",
            "Choosing which features or tasks to fit into a sprint with limited hours to maximise impact is a knapsack over effort.",
            "Interview questions about splitting an array into two equal-sum halves or assigning plus and minus signs reduce to subset sum.",
        ],
        try_it="List 10 to 15 things you want to do this week with hours needed and how much each matters to you from 1 to 10. Run 0/1 knapsack with your free hours as capacity and print the best set.",
    ),
    "algo-dp-intervals": use(
        where=[
            "Database query planners and numeric libraries pick the cheapest order to multiply or join several tables, the matrix-chain problem.",
            "Splitting a long text into lines or chunks at the best break points, with a cost per chunk, chooses a split point inside each interval.",
            "Interview questions like burst balloons or cutting a stick at the lowest cost want you to think about which choice happens last.",
        ],
        try_it="Generate five random matrix sizes that chain together. Use interval DP to find the cheapest multiplication order and its cost, then actually multiply with NumPy or loops in the best and the worst order and time both.",
    ),
    "algo-dp-states": use(
        where=[
            "Delivery route planning for a handful of stops tries the best visiting order with bitmask DP, the travelling salesman for small n.",
            "Counting numbers up to N with a property, like how many bills under a limit have no digit 4, uses digit DP.",
            "Interview questions with a hidden mode, like holding stock or in cooldown, become clear once you write it as a state machine.",
        ],
        try_it="Pick 8 to 10 places you go to with rough distances between them. Use bitmask DP to find the shortest route starting and ending at home that visits all of them, and print the order.",
    ),
    "algo-dp-lis": use(
        where=[
            "Finding the longest stretch of steadily improving test scores or prices in a history, not necessarily consecutive, is LIS.",
            "Stacking boxes or nesting envelopes where both sides must be smaller is the Russian-doll envelopes problem.",
            "Version-control and patience-diff tools use the longest increasing subsequence to match unique lines between two files.",
        ],
        try_it="Take your marks from every test or semester, or a month of a stock's closing prices. Find the longest increasing subsequence with patience sorting in O(n log n), reconstruct it, and compare the time with the O(n²) version on 100,000 random values.",
    ),
    "algo-dp-counting": use(
        where=[
            "Board-game and probability tools count how many ways dice rolls reach each total to compute odds.",
            "Counting how many ways a robot or delivery agent can cross a grid around blocked cells is the paths-with-obstacles DP.",
            "Interview and contest problems that say 'print the answer modulo 10⁹ + 7' are almost always counting DP.",
        ],
        try_it="Write a DP that counts the ways to reach each total from 1 to 60 with 10 dice. Convert counts to probabilities, then check a few against a simulation of 1 million random rolls.",
    ),
    "algo-dp-stocks": use(
        where=[
            "Backtesting simple trading rules with a limit on trades and a fee per trade uses holding and not-holding states per day.",
            "Any process with states and costs per switch, like a machine that is on, off or cooling down, follows the same state-machine DP.",
            "Interview stock questions come as a family, and one state diagram handles one, k, unlimited, cooldown and fee versions.",
        ],
        try_it="Download a year of daily closing prices for an index or stock as a CSV from a free source. Run the state-machine DP for unlimited trades with a fee per trade, and print the best profit and the buy and sell days. This is a learning exercise, not trading advice.",
    ),
    "algo-dp-strings-hard": use(
        where=[
            "File search with patterns like `*.log` and `report_??.csv` uses wildcard matching, a DP over text and pattern.",
            "Regex engines and input validators match `.` and `*` patterns, and the DP shows why some patterns get slow.",
            "Interview questions on regex or wildcard matching test careful base cases for an empty string and an empty pattern.",
        ],
        try_it="Write a wildcard matcher with `?` and `*` using DP. Run it on every file name in one of your folders with three patterns, and check the results against your language's `glob` or `fnmatch`.",
    ),
    "algo-dp-games": use(
        where=[
            "Chess and board-game engines use minimax with caching to pick the move that is best assuming the opponent also plays well.",
            "Simple two-player games like Nim or picking coins from either end can be solved exactly, which is how game designers check a game is fair.",
            "Interview questions asking whether the first player can win with optimal play want game DP on the score difference.",
        ],
        try_it="Code tic-tac-toe in your terminal with a minimax opponent that memoises board states. Count how many distinct positions it stores, then try to beat it.",
    ),
    "algo-dp-optimise": use(
        where=[
            "Scheduling paid jobs that cannot overlap to earn the most uses weighted interval scheduling with binary search inside the DP.",
            "Large DP tables that run out of memory, like edit distance on long DNA strings, keep only two rows with rolling arrays.",
            "Interview follow-ups ask to cut an O(n²) DP to O(n log n) or O(n) with a deque or binary search when n reaches 10⁵.",
        ],
        try_it="List freelance gigs or events you could attend with start, end and value. Solve weighted interval scheduling with sorting plus binary search, then compare its time with the O(n²) DP on 50,000 generated jobs.",
    ),
    "algo-greedy-basics": use(
        where=[
            "Fitting the most talks or classes into one room by always picking the one that ends earliest is activity selection.",
            "A road trip or delivery route deciding where to refuel uses the gas-station greedy over the tank balance.",
            "Interviewers often ask you to prove your greedy choice, and an exchange argument or a counterexample like odd coin sets is the answer.",
        ],
        try_it="List the events or lectures you could attend on one day with start and end times. Pick by earliest end time to fit the most, then try picking by shortest duration and find a case where it gives fewer.",
    ),
    "algo-greedy-intervals": use(
        where=[
            "Meeting-room booking tools find the minimum rooms needed as the peak overlap with a +1/-1 sweep over start and end times.",
            "Finding times when two people are both free intersects their two sorted lists of free intervals.",
            "Merging overlapping IP ranges, date ranges in a booking table, or ad slots is the merge-intervals pattern.",
        ],
        try_it="Write a week of your and a friend's busy times as intervals. Merge each person's overlaps, find shared free slots of at least an hour, and run a sweep to find the busiest moment across both calendars.",
    ),
    "algo-greedy-heaps": use(
        where=[
            "File compression builds a Huffman tree by always merging the two smallest frequencies from a heap.",
            "CPU and job schedulers that must leave a cooldown between same-type tasks use a heap of remaining counts.",
            "Picking the most courses or projects that finish before their deadlines swaps out the longest one from a max-heap when time runs over.",
        ],
        try_it="Count character frequencies in one of your text files and build a Huffman code with a heap. Print each character's code and compare the encoded size in bits with 8 bits per character.",
    ),
    "algo-greedy-strings": use(
        where=[
            "Shortening an ID or code to the smallest possible value by removing k digits is a monotonic-stack greedy.",
            "Text editors and chat apps splitting a message into the most parts where no character crosses parts use last-occurrence partitioning.",
            "Interview questions on removing digits or duplicate letters for the smallest result test whether you know the leftmost difference decides.",
        ],
        try_it="Generate 1,000 random 12-digit numbers. Write remove-k-digits with a monotonic stack and check every answer for k = 3 against a brute force that tries every way to remove 3 digits.",
    ),
    "algo-greedy-arrays": use(
        where=[
            "Railway and bus station planners compute the minimum platforms needed from sorted arrival and departure times.",
            "Sending people to two offices or two cities to minimise travel cost sorts by the cost difference.",
            "Pairing people into boats, cabs or rooms with a weight or size limit uses two pointers on a sorted list.",
        ],
        try_it="Write a day's train timings at a station you know, or make up 20, with arrival and departure. Sort both lists and sweep to find the minimum number of platforms, then check one busy moment by hand.",
    ),
    "algo-ads-trie": use(
        where=[
            "Search boxes and phone keyboards suggest completions by walking a trie to the typed prefix and listing the top words below it.",
            "Routers match an IP address against the longest matching network prefix stored in a binary trie.",
            "Interview questions on searching many words in a grid at once, or maximum XOR of two numbers, want a trie.",
        ],
        try_it="Load all words from your own notes or a word list into a trie with a count per word. Write an autocomplete that prints the 5 most frequent words for any prefix you type, in your terminal.",
    ),
    "algo-ads-range": use(
        where=[
            "Leaderboards that show a player's rank as scores keep changing count how many scores are above theirs with a Fenwick tree.",
            "Analytics dashboards answering sums or minimums over any time range while new data keeps arriving use segment trees.",
            "Interview and contest questions mixing range queries and point updates signal that plain prefix sums are no longer enough.",
        ],
        try_it="Generate 1 million random daily values. Build a Fenwick tree and run 100,000 mixed updates and range-sum queries, checking a sample against a slow loop. Then time the same workload with a rebuilt prefix sum after every update.",
    ),
    "algo-ads-design": use(
        where=[
            "Web and database caches keep hot items in memory and evict the least recently used one with a hash map plus doubly linked list.",
            "Config and feature-flag stores that keep many versions over time answer 'value at time t' with per-key timestamps and binary search.",
            "Low-level design rounds commonly ask you to build an LRU cache, an O(1) random set or a time-based key-value store.",
        ],
        try_it="Build an LRU cache with capacity 100 and wrap a slow function, such as one that reads a file or sleeps 50 ms. Replay 10,000 requests with some repeats and print the hit rate and time saved.",
    ),
    "algo-ads-bits": use(
        where=[
            "File permissions like `chmod 755` and feature flags store many yes or no options in one integer as bits.",
            "Network code checks whether an IP belongs to a subnet by AND-ing it with a mask.",
            "Interview questions like finding the single non-repeated number or generating all subsets lean on XOR and bitmasks.",
        ],
        try_it="Write a tool that takes a permission like 755 and prints, for owner, group and others, which of read, write and execute are set using bit masks. Check it against the permissions your file manager or `ls -l` shows.",
    ),
    "algo-ads-ordered": use(
        where=[
            "Booking systems check if a new slot clashes by finding its floor and ceiling neighbours in an ordered set of bookings.",
            "Trading and auction systems keep price levels in an ordered map to read the best bid and ask in O(log n).",
            "Interview questions on sliding-window median or nearby-almost-duplicates want an ordered multiset or two heaps.",
        ],
        try_it="Write a booking checker using `TreeMap`, `std::map` or a sorted list with `bisect`: for each new booking from a small CSV of your own appointments, check the neighbours before and after and reject clashes.",
    ),
    "algo-math-number": use(
        where=[
            "Encryption and signing code relies on modular exponentiation and modular inverses with very large numbers.",
            "Scheduling two repeating events, like buses every 12 and 18 minutes, uses LCM to find when they next meet.",
            "Contest and OA problems that print answers modulo 10⁹+7 expect correct modular arithmetic and no overflow.",
        ],
        try_it="Write a sieve that lists all primes below 10 million and time it. Then write a modular inverse with Fermat's little theorem and check that (a · inverse(a)) mod 10⁹+7 equals 1 for 1,000 random values.",
    ),
    "algo-math-combinatorics": use(
        where=[
            "Music apps shuffle a playlist fairly with Fisher-Yates so every order is equally likely.",
            "Sampling a fixed number of lines from a huge log or dataset you cannot load fully uses reservoir sampling.",
            "Quant and contest questions on expected value, like expected tosses or expected matches, become easy with linearity of expectation.",
        ],
        try_it="Write a reservoir sampler that picks 10 random lines from a large text file in one pass. Run it 10,000 times on a small file and count how often each line is chosen to check it is fair.",
    ),
    "algo-math-geometry": use(
        where=[
            "Map and delivery apps check whether a location lies inside a delivery zone polygon with cross products.",
            "Game and UI code checks if two rectangles, like sprites or windows, overlap before handling a collision or click.",
            "Computing the nth term of a recurrence, like Fibonacci mod 10⁹+7 for n near 10¹⁸, uses matrix exponentiation.",
        ],
        try_it="Write the corners of your locality or campus as rough coordinates to form a polygon. Compute its area with the shoelace formula and write a point-in-polygon test for a few places you know are inside or outside.",
    ),
    "algo-math-numbers": use(
        where=[
            "Spreadsheet tools convert column numbers to names like A, Z, AA and back with bijective base 26.",
            "Billing and banking code adds amounts stored as strings so very large values or exact decimals never lose precision.",
            "Interview questions on reversing an integer test whether you check for 32-bit overflow before it happens.",
        ],
        try_it="Write functions that convert between column numbers and spreadsheet column names. Check 1, 26, 27, 52, 702, 703 and 16384 against what a spreadsheet app shows, then run a round trip on 1 to 1 million.",
    ),
    "algo-sd-basics": use(
        where=[
            "Design rounds for new grads and seniors both start with requirements and quick estimates of users, requests per second and storage.",
            "At work, a design doc for a new feature follows the same flow: requirements, rough numbers, high-level boxes, then deep dives and trade-offs.",
            "Choosing a hosting plan for a side project needs back-of-the-envelope estimates of traffic and database size.",
        ],
        try_it="Pick an app you use daily, such as a food delivery or UPI app. In a text file, write its functional and non-functional requirements, estimate daily users, peak requests per second and yearly storage, and sketch the main boxes in 20 minutes.",
    ),
    "algo-sd-building-blocks": use(
        where=[
            "A college results website that crashes on result day needs a load balancer, more stateless servers and a cache for the same popular pages.",
            "Sending emails or processing uploads in the background through a message queue keeps the main request fast.",
            "Serving images and videos from object storage behind a CDN keeps them close to users in every city.",
        ],
        try_it="Write a tiny web endpoint in your language that sleeps 200 ms to fake a slow database. Add an in-memory cache with a TTL of 30 seconds and measure the average response time of 100 repeated requests before and after.",
    ),
    "algo-sd-concepts": use(
        where=[
            "Payment apps make 'pay' requests idempotent so a retry after a network drop never charges twice.",
            "APIs protect themselves with token-bucket or sliding-window rate limiters that return 429 when a client sends too much.",
            "Distributed caches use consistent hashing so adding a server moves only a small share of keys.",
        ],
        try_it="Write a token-bucket rate limiter allowing 5 requests per second with a burst of 10. Fire 100 requests in a loop with small sleeps, print which were allowed, then add retry with exponential backoff and jitter for the rejected ones.",
    ),
    "algo-sd-classics": use(
        where=[
            "Link shorteners used in SMS and marketing turn a numeric ID into a short base62 code and redirect with 301 or 302.",
            "Chat apps show sent, delivered and read ticks by tracking each message's state per receiver over WebSockets.",
            "Social feeds decide between pushing posts to followers on write and pulling on read, with special handling for accounts with millions of followers.",
        ],
        try_it="Build a tiny URL shortener in your language that stores links in a dictionary or SQLite, turns an auto-increment ID into a base62 code, and expands it back. Shorten 20 links from your own bookmarks file and check each round trip.",
    ),
    "algo-sd-lld": use(
        where=[
            "Machine-coding rounds ask for a working parking lot, elevator or splitwise-style expense sharer in 60 to 90 minutes with clean classes.",
            "Payment or notification modules at work use the strategy pattern so a new provider is a new class, not a new if-else branch.",
            "Booking a seat or the last item in stock has a check-then-act race that needs a lock or an atomic update.",
        ],
        try_it="Design a small expense splitter for your friend group: classes for User, Expense and Group, a strategy for equal or exact splits, and a method that prints who owes whom. Test it with last weekend's real expenses.",
    ),
    "algo-sd-storage": use(
        where=[
            "A slow page that filters orders by user and date becomes fast with a composite B-tree index on those two columns.",
            "Write-heavy systems like logging and metrics stores use LSM trees with a write-ahead log and compaction.",
            "Read replicas with replication lag can show a user stale data right after they edit, which read-your-writes routing fixes.",
        ],
        try_it="Create a SQLite table with 1 million fake orders with user id and date. Time a query filtering by both, add an index on (user_id, date), time it again, and read the query plan with `EXPLAIN QUERY PLAN`.",
    ),
    "algo-sd-api": use(
        where=[
            "Mobile apps scrolling a long list of orders or posts use cursor pagination so new items do not cause duplicates or skips.",
            "Payment and order APIs accept an idempotency key so a retried request creates only one order.",
            "Backend interviews ask you to design endpoints and tables for a feature, then defend the status codes and auth checks.",
        ],
        try_it="Take a side project or a small SQLite table of your own data. Write one list endpoint with offset pagination and one with cursor pagination, insert rows while paging, and see which version shows duplicates or skips.",
    ),
    "algo-iv-patterns": use(
        where=[
            "In an online assessment, spotting 'sorted input' or 'top k' in the first minute saves the time you would spend trying a wrong approach.",
            "Reading constraints like n up to 10⁵ quickly rules out O(n²) and narrows the pattern before you code.",
            "When an AI tool suggests a solution at work, recognising the pattern helps you judge whether its complexity is right.",
        ],
        try_it="Take 15 problems from this track you have not solved. For each, give yourself 2 minutes to write only the pattern you would use and the expected complexity from the constraints. Then check the topic each belongs to and score yourself.",
    ),
    "algo-iv-communication": use(
        where=[
            "Live coding rounds score how you explain your thinking, so a correct but silent solution can still fail.",
            "Asking whether input can be empty or have duplicates before coding avoids rewriting half your solution later.",
            "Stand-ups and code reviews at work need the same skill: explaining an approach, its cost and its edge cases briefly.",
        ],
        try_it="Record yourself on your phone solving one medium problem out loud in 20 minutes. Play it back and note every long silence, every unexplained jump, and whether you stated the complexity and tested an edge case.",
    ),
    "algo-iv-practice": use(
        where=[
            "Campus placement season needs a plan that moves from easy patterns to timed mixed sets in the weeks before online assessments start.",
            "Re-solving problems you got wrong a few days and then a week later, spaced practice, is what makes patterns stick.",
            "Switching from a service company to a product company role needs a plan that adds harder patterns and mock interviews.",
        ],
        try_it="Make a spreadsheet with columns for problem, pattern, date, time taken, solved alone or not, and next review date. Log your last 10 problems and schedule re-solves for the ones you needed hints on.",
    ),
    "algo-iv-review": use(
        where=[
            "Reviewing AI-written code at work for off-by-one errors, shared mutable state or a hidden O(n²) before it ships.",
            "Some interview rounds hand you buggy code and ask you to find and fix the bugs while explaining them.",
            "Stress testing a fast solution against a brute force on random inputs finds wrong answers before a hidden test case does.",
        ],
        try_it="Take a solution you wrote recently, plus a brute force for the same problem. Write a loop that generates 1,000 small random inputs, runs both and stops at the first mismatch, printing the input. Fix any bug it finds.",
    ),
    "algo-iv-oa": use(
        where=[
            "Campus and off-campus online assessments give 2 to 4 problems in 60 to 90 minutes with hidden tests, so time split and edge cases decide the score.",
            "A brute force that passes small hidden cases often earns partial credit when the optimal idea does not come.",
            "Slow input reading in Python or Java can time out a correct solution on large inputs.",
        ],
        try_it="Generate a file with 1 million integers. Time reading and summing them in your language the slow way, like `input()` in a loop or `Scanner`, and the fast way, like `sys.stdin.buffer` or `BufferedReader`, and note the difference.",
    ),
    "algo-iv-quant": use(
        where=[
            "Quant coding rounds expect fast, exact code for streaming data like running medians and moving averages over prices.",
            "Storing prices as integer ticks or paise instead of floats avoids rounding errors that add up across many trades.",
            "Order book style questions ask you to maintain the best bid and ask as orders are added and cancelled.",
        ],
        try_it="Simulate 1 million random prices in paise as integers. Compute a running median with two heaps and a 50-step moving average with a running sum. Then add 0.1 to a float 1 million times and compare with integer arithmetic.",
    ),
    "algo-iv-mock": use(
        where=[
            "A full timed mock before real rounds shows where your minutes really go: clarifying, coding or debugging.",
            "Self-reviewing a mock with a rubric of communication, correctness and complexity turns one practice session into a list of fixes.",
            "Questions you ask the interviewer at the end, about the team or the work, leave a better last impression.",
        ],
        try_it="Run a 45-minute mock with a friend or by recording yourself on one problem from this track. Note the time at each phase, then score yourself 1 to 4 on clarifying, approach, code quality, testing and complexity, and write two fixes for next time.",
    ),
}
