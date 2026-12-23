from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {
    "no": 0,
    "id": "algo-start",
    "title": "How to think about problems",
    "goal": "Read a problem, estimate the complexity you need from the limits, and plan before coding.",
}

TOPICS = [
    topic(
        "algo-start-approach", "A method for solving any coding problem", "core", 3, 4, 15,
        covers=[
            "Restate the problem and ask about input sizes and edge cases",
            "Work two small examples by hand",
            "Brute force first, then find the bottleneck",
            "Pick a pattern from the shape of the problem",
            "Code, then test with edge cases out loud",
            "What interviewers score: communication, correctness, complexity",
        ],
        brief=md("""
            - **Understand:** restate the problem in your own words. Ask: how big is the input? Can it be empty? Negative numbers? Duplicates? Is it sorted?
            - **Examples:** solve one normal and one tricky example by hand. Your hand method is often the algorithm.
            - **Brute force:** say the simplest correct idea and its cost, even if it's slow. It proves you understand the problem.
            - **Optimise:** find the repeated work in the brute force. Patterns remove it: hashing, two pointers, sorting, a heap, DP.
            - **Code** cleanly with good names, then **test** by walking through your examples and edge cases line by line.
            - **State the complexity** of your final answer, time and space.
            - Interviewers score how you think and talk as much as the final code.
            - **Trap:** coding the first idea in silence. A wrong idea coded quickly still fails.
        """),
        deep=md("""
            ### Step 1: understand before you solve
            Most failed rounds go wrong in the first two minutes. Repeat the problem back, then ask the questions whose answers change the solution:

            - **Size:** is n 10, 10⁵ or 10⁹? That decides the complexity you can afford.
            - **Shape:** sorted? distinct? negative numbers allowed? can the input be empty?
            - **Output:** any valid answer, or the first, or all of them? Indices or values?

            Interviewers often leave these out on purpose, to see if you ask.

            ### Step 2: examples by hand
            Take "return the indices of two numbers that add up to a target". Try `[2, 7, 11, 15]`, target 9: you look at 2, think "I need a 7", and find it. That sentence, "I need target − x", is the hash-map solution. Then try an edge case: `[3, 3]`, target 6, which shows you mustn't use the same element twice.

            ### Step 3: brute force, out loud
            Check every pair: two loops, O(n²) time, O(1) space. Saying this does three things: it proves you understood, it gives a fallback, and it shows where the waste is (for each x we scan the whole array looking for its partner).

            ### Step 4: remove the repeated work
            The waste is the inner search. A hash map answers "have I seen target − x?" in O(1), so one pass is enough:

            ```python
            def two_sum(nums, target):
                seen = {}                      # value -> index
                for i, x in enumerate(nums):
                    if target - x in seen:
                        return [seen[target - x], i]
                    seen[x] = i
                return []
            ```

            ```cpp
            vector<int> twoSum(const vector<int>& nums, int target) {
                unordered_map<int, int> seen;  // value -> index
                for (int i = 0; i < (int)nums.size(); i++) {
                    auto it = seen.find(target - nums[i]);
                    if (it != seen.end()) return {it->second, i};
                    seen[nums[i]] = i;
                }
                return {};
            }
            ```

            ```java
            int[] twoSum(int[] nums, int target) {
                Map<Integer, Integer> seen = new HashMap<>();   // value -> index
                for (int i = 0; i < nums.length; i++) {
                    Integer j = seen.get(target - nums[i]);
                    if (j != null) return new int[]{j, i};
                    seen.put(nums[i], i);
                }
                return new int[0];
            }
            ```

            Now O(n) time, O(n) space. Notice the check happens **before** storing x, which handles `[3, 3]` correctly.

            ### Patterns are the shortcut
            After enough problems you'll recognise shapes: "pairs in a sorted array" → two pointers; "longest substring with a property" → sliding window; "k largest" → heap; "fewest steps" → BFS; "count the ways" or "best total" → DP. The last stage of this roadmap is a cheat sheet of these signals.

            ### Step 5: test like a reviewer
            Don't just say "looks right". Walk the example through your code, writing the variables down. Then try: empty input, one element, all equal, the answer at the very start or end, very large values (overflow in C++ and Java).

            ### Step 6: complexity
            Finish with "O(n) time and O(n) space, because we visit each number once and store at most n of them." If there's a trade-off (sort first for O(1) space but O(n log n) time), mention it.

            Use it when: every problem, in practice and in interviews. The same six steps work on day one and at FAANG onsites.
        """),
        interview=[
            card("What do you do in the first two minutes of a coding interview?",
                 "Restate the problem, ask about input size, edge cases (empty, negatives, duplicates, sorted) and output format, and work a small example by hand before suggesting any approach.",
                 twists=["The interviewer says 'just assume whatever'. What do you still state out loud?"]),
            card("Why say the brute force first?",
                 "It proves you understand the problem, gives a correct fallback, and exposes the repeated work that the better solution removes. It takes under a minute.",
                 twists=["When is the brute force actually the final answer?"]),
            card("How do you test your code in an interview without running it?",
                 "Dry-run a normal example through the code, tracking variables, then check edge cases: empty input, one element, duplicates, extremes, and overflow.",
                 twists=["Which edge case does two-sum's 'check before insert' handle?"]),
            card("What are interviewers scoring?",
                 "Problem understanding, communication while solving, a correct and clean solution, testing, and knowing its time and space complexity. A silent perfect answer scores lower than a talked-through good one.",
                 twists=["You realise halfway that your approach is wrong. What do you say?"]),
        ],
        checks=[
            concept("The constraints say n ≤ 10⁵. Which complexity is a safe target?", ["O(n log n)", "O(n²)", "O(2ⁿ)", "O(n³)"], 0,
                    "n² would be 10¹⁰ steps. About 10⁸ simple steps per second makes n log n (≈1.7·10⁶) comfortable."),
            predict("""
                def two_sum(nums, target):
                    seen = {}
                    for i, x in enumerate(nums):
                        if target - x in seen:
                            return [seen[target - x], i]
                        seen[x] = i
                    return []

                print(two_sum([3, 3], 6), two_sum([2, 7, 11, 15], 9))
                """, ["[0, 1] [0, 1]", "[1, 1] [0, 1]", "[] [0, 1]", "[0, 0] [0, 1]"], 0,
                    "Checking before inserting means 3 finds the earlier 3, never itself."),
            predict("""
                vector<int> nums{2, 7, 11, 15};
                unordered_map<int, int> seen;
                for (int i = 0; i < (int)nums.size(); i++) {
                    if (seen.count(9 - nums[i])) { cout << seen[9 - nums[i]] << " " << i << "\\n"; break; }
                    seen[nums[i]] = i;
                }
                """, ["0 1", "1 0", "0 0", "2 3"], 0, "The same idea in C++: 7 finds 2 at index 0.", lang="cpp"),
            review("An AI wrote two-sum. Which input breaks it?", """
                def two_sum(nums, target):
                    seen = {x: i for i, x in enumerate(nums)}
                    for i, x in enumerate(nums):
                        if target - x in seen:
                            return [i, seen[target - x]]
                    return []
                """, ["[3, 4] with target 6: it returns [0, 0], using 3 twice", "[2, 7] with target 9", "An empty list", "Nothing breaks it"], 0,
                     "Storing everything first lets an element find itself. Check `seen[target - x] != i`, or check before inserting."),
            scenario("The interviewer gives 'find the longest substring without repeating characters' and stops talking. What do you say first?",
                     ["Ask about the character set, empty strings and what to return, then work an example", "Start typing a sliding window immediately",
                      "Say it's impossible in O(n)", "Ask to switch languages"], 0,
                     "Clarify the input and output, then do an example. The pattern comes after that."),
            concept("Which signal points to a heap?", ["'Return the k largest elements'", "'Is this string a palindrome?'", "'Reverse the list'", "'Sum all values'"], 0,
                    "Top-k problems are the classic heap shape."),
            concept("Which signal points to BFS?", ["'Fewest moves to reach the exit in a grid'", "'Sort these names'", "'Count vowels'", "'Find the maximum'"], 0,
                    "Shortest path in an unweighted graph or grid is BFS."),
            fill("Fill in the check so the function finds a pair summing to the target (prints `True`).", """
                def has_pair(nums, target):
                    seen = set()
                    for x in nums:
                        if ____ in seen:
                            return True
                        seen.add(x)
                    return False

                print(has_pair([4, 1, 9, 6], 10))
                """, ["target - x", "x", "target", "x - target"], 0, "We need the partner target − x to have appeared already.", expect="True"),
            predict("""
                int[] nums = {2, 7, 11, 15};
                Map<Integer, Integer> seen = new HashMap<>();
                for (int i = 0; i < nums.length; i++) {
                    Integer j = seen.get(9 - nums[i]);
                    if (j != null) { System.out.println(j + " " + i); break; }
                    seen.put(nums[i], i);
                }
                """, ["0 1", "1 0", "0 0", "Error: NullPointerException"], 0, "The Java version: `get` returns null when absent.", lang="java"),
            scenario("Your O(n) solution is correct on the example. What do you do before saying 'done'?",
                     ["Dry-run edge cases: empty, one element, duplicates, extremes", "Ask the interviewer to run it", "Rewrite it in another language", "Nothing; correct on the example is enough"], 0,
                     "Edge cases are where most bugs hide and where interviewers look."),
            order("Put the problem-solving steps in order.", [
                "clarify = 'ask about size, edge cases, output'",
                "examples = 'solve two small cases by hand'",
                "brute = 'state the simple correct idea and its cost'",
                "optimise = 'remove the repeated work with a pattern'",
                "test = 'dry-run code on examples and edge cases'",
                "print('clarify, examples, brute, optimise, test')",
            ], "Understand first, then examples, brute force, optimise, and test last.", expect="clarify, examples, brute, optimise, test"),
        ],
        hook=hook(
            "A doctor doesn't operate on the first symptom. They ask questions, examine, try the safe treatment, and only then the clever one, checking the patient afterwards. Coding rounds reward the same order.",
            "Clarify, examples, brute force, optimise, test, state complexity.",
        ),
    ),
    topic(
        "algo-start-big-o", "Big-O, Big-Theta and Big-Omega", "core", 3, 4, 16,
        covers=[
            "Counting how work grows with n",
            "Dropping constants and lower-order terms",
            "Best, average and worst case",
            "Common classes: 1, log n, n, n log n, n², 2ⁿ, n!",
            "Nested loops vs loops one after another",
            "The rule of thumb: about 10⁸ simple steps per second",
        ],
        brief=md("""
            - **Big-O** describes how running time (or memory) grows as the input size n grows, ignoring constants: 3n + 10 is **O(n)**.
            - Keep only the fastest-growing term: n² + n log n + 5 is **O(n²)**.
            - Formally O is an upper bound, Ω a lower bound, Θ both; in interviews "O" usually means the tight bound.
            - Say which case: hash lookups are O(1) on average, O(n) in the worst case.
            - Common growth, slowest to fastest: 1 < log n < n < n log n < n² < 2ⁿ < n!.
            - Loops **one after another** add (O(n + m)); loops **inside each other** multiply (O(n·m)).
            - Budget: about 10⁸ simple operations per second. n ≤ 10⁵ allows O(n log n); n ≤ 5000 allows O(n²); n ≤ 20 allows O(2ⁿ).
            - **Trap:** calling an O(n) operation inside a loop (like `x in list` or `list.remove`) makes the loop O(n²).
        """),
        deep=md("""
            ### Why count growth, not seconds
            Seconds depend on the machine, the language and the moment. What doesn't change is how the work grows: if you double the input, does the work stay the same, double, or quadruple? Big-O captures that.

            ### The rules
            1. **Drop constants.** 3n and n/2 are both O(n). A loop that does 5 things per element is still linear.
            2. **Keep the dominant term.** For large n, n² swamps 1000n: O(n² + 1000n) = O(n²).
            3. **Different inputs keep their own letters.** Looping over a list of n users and then a list of m orders is O(n + m), not O(n).

            ### Upper, lower and tight bounds
            Strictly, O(f) means "grows no faster than f", Ω(f) means "at least as fast as f", and Θ(f) means both. Linear search is O(n) and Ω(1) (it might find the item first); comparison sorting is Ω(n log n). In interviews, "it's O(n)" is understood as the tight bound.

            ### Best, average, worst
            - Linear search: best O(1), worst O(n).
            - Quick sort: average O(n log n), worst O(n²) with bad pivots.
            - Hash map lookup: average O(1), worst O(n) when everything collides.

            Unless asked, give the worst case, and say "on average" for hashing.

            ### The common classes
            - **O(1):** array index, hash lookup, push to a stack.
            - **O(log n):** binary search; halving each step.
            - **O(n):** one pass over the data.
            - **O(n log n):** good sorting; divide and conquer.
            - **O(n²):** all pairs; nested loops over the same data.
            - **O(2ⁿ):** all subsets.
            - **O(n!):** all orderings.

            ### Loops add or multiply
            ```python
            for x in a:          # n
                print(x)
            for y in b:          # m
                print(y)         # total O(n + m)

            for x in a:          # n
                for y in a:      # n for each x
                    pair(x, y)   # total O(n²)
            ```

            ### Hidden costs inside a loop
            The line that looks cheap often isn't:

            ```python
            seen = []
            for x in data:
                if x not in seen:     # 'in' on a list scans it: O(n)
                    seen.append(x)    # whole loop O(n²)
            ```

            Using a `set` makes `in` O(1) on average and the loop O(n). The same trap exists in C++ (`std::find` in a loop, `vector::erase` from the front) and Java (`ArrayList.contains`, `ArrayList.remove(0)`).

            ### From limits to algorithm
            A computer does roughly 10⁸ simple steps per second (C++ a bit more, Python a lot less). Typical online limits of 1-2 seconds give:

            - n ≤ 10-11 → O(n!) is fine
            - n ≤ 20-25 → O(2ⁿ)
            - n ≤ 500 → O(n³)
            - n ≤ 5000 → O(n²)
            - n ≤ 10⁶ → O(n log n) or O(n)
            - n ≤ 10¹⁸ → O(log n) or O(1), maths

            Reading the limits first tells you which family of solutions to look for.

            Use it when: before coding anything, to rule out approaches that can't fit, and at the end of every interview answer.
        """),
        interview=[
            card("What does O(n) mean?",
                 "The work grows at most linearly with the input size, ignoring constant factors: doubling n roughly doubles the work for large n.",
                 twists=["Is an algorithm that does 100n steps O(n)? Is it always faster than an n² one?"]),
            card("What's the difference between O, Ω and Θ?",
                 "O is an upper bound on growth, Ω a lower bound, Θ a tight bound (both). Interviewers usually use O to mean the tight worst-case bound.",
                 twists=["Is linear search Θ(n)? In which case?"], trap=True),
            card("What is the complexity of checking `x in my_list` inside a loop over n items?",
                 "O(n) per check, so O(n²) overall. A set or hash map makes each check O(1) on average and the loop O(n).",
                 twists=["Same question for `ArrayList.contains` in Java and `std::find` in C++."], trap=True),
            card("How do you choose an algorithm from the constraints?",
                 "Assume about 10⁸ simple operations per second. n ≤ 10⁵ needs about O(n log n); n ≤ 5000 allows O(n²); n ≤ 20 allows O(2ⁿ); a huge n like 10¹⁸ needs O(log n) or a formula.",
                 twists=["n ≤ 18 and you need every subset. Is that OK?"]),
        ],
        checks=[
            concept("Simplify O(3n² + 50n + 1000).", ["O(n²)", "O(3n²)", "O(n³)", "O(50n)"], 0, "Drop constants and lower-order terms."),
            concept("Two loops one after the other, over n users and then m orders. Complexity?", ["O(n + m)", "O(n·m)", "O(n)", "O(max(n, m)²)"], 0,
                    "Sequential loops add; only nested loops multiply."),
            predict("""
                steps = 0
                n = 16
                while n > 1:
                    n //= 2
                    steps += 1
                print(steps)
                """, ["4", "16", "8", "5"], 0, "Halving 16 reaches 1 after 4 steps: log₂ 16 = 4. That's O(log n)."),
            predict("""
                count = 0
                n = 5
                for i in range(n):
                    for j in range(i + 1, n):
                        count += 1
                print(count)
                """, ["10", "25", "5", "15"], 0, "n(n-1)/2 = 10 pairs. Half of n² is still O(n²)."),
            predict("""
                long long ops = 0;
                for (int i = 1; i <= 1000; i *= 2) ops++;
                cout << ops << "\\n";
                """, ["10", "1000", "500", "9"], 0, "i takes 1, 2, 4, ..., 512: 10 values. Doubling loops are O(log n).", lang="cpp"),
            review("An AI wrote this de-duplication. Why is it slow for 10⁵ items?", """
                def unique(items):
                    seen = []
                    out = []
                    for x in items:
                        if x not in seen:
                            seen.append(x)
                            out.append(x)
                    return out
                """, ["Line 5: `in` on a list is O(n), so the loop is O(n²); use a set", "Line 6: append is O(n)",
                      "Line 3: two lists double the memory, which is the slowdown", "Nothing; it's O(n)"], 0,
                     "Membership in a list scans it. A set makes the check O(1) on average."),
            scenario("A problem says n ≤ 2·10⁵ and your plan checks all pairs. What do you conclude?",
                     ["About 2·10¹⁰ pair checks won't fit in time; find an O(n log n) idea", "It's fine in C++", "It's fine if you use long long",
                      "Ask for more time"], 0, "Pairs are O(n²); at this size you need sorting, hashing or similar."),
            concept("What's the average and worst case of a hash map lookup?", ["Average O(1), worst O(n)", "Always O(1)", "Average O(log n), worst O(n)", "Always O(n)"], 0,
                    "Collisions can put many keys in one bucket; with a good hash that's rare."),
            fill("Fill in the loop step so this is O(log n) (prints 7 for n = 100).", """
                n = 100
                i = 1
                steps = 0
                while i < n:
                    i ____ 2
                    steps += 1
                print(steps)
                """, ["*=", "+=", "<<="], 0, "Doubling each step reaches 100 in 7 steps (1→128). `+=` takes 50 steps and `<<= 2` takes 4.", expect="7"),
            concept("n ≤ 20 and you must try every subset. Is 2ⁿ OK?", ["Yes: about 10⁶ subsets", "No: 2²⁰ is about 10¹²", "Only in C++", "Only with memoisation"], 0,
                    "2²⁰ ≈ 1.05·10⁶, easily fast enough."),
            order("Order these from slowest-growing to fastest-growing (it prints the order).", [
                "order = ['1']",
                "order.append('log n')",
                "order.append('n')",
                "order.append('n log n')",
                "order.append('n^2')",
                "order.append('2^n')",
                "print(' < '.join(order))",
            ], "1 < log n < n < n log n < n² < 2ⁿ.", expect="1 < log n < n < n log n < n^2 < 2^n"),
        ],
        hook=hook(
            "Big-O is how a recipe scales for a wedding. Boiling water takes the same time for 2 or 200 guests (O(1)); chopping is per guest (O(n)); making every guest shake hands with every other guest is O(n²), and that's the step that ruins the party.",
            "Drop constants, keep the biggest term, and check the limits before you code.",
        ),
    ),
    topic(
        "algo-start-analysis", "Analysing loops, recursion and amortised cost", "core", 3, 5, 18,
        covers=[
            "Loops with halving (log n) and doubling",
            "Recursion trees and the master theorem in practice",
            "Amortised analysis: dynamic arrays and two pointers",
            "Space complexity, including the call stack",
            "From input limits to the expected complexity",
            "Hidden costs: string slicing, list copying, hashing",
        ],
        brief=md("""
            - A loop whose variable **halves or doubles** runs O(log n) times.
            - For recursion, draw the **recursion tree**: total work = sum over levels. T(n) = 2T(n/2) + n (merge sort) is O(n log n); T(n) = T(n/2) + 1 (binary search) is O(log n); T(n) = 2T(n−1) + 1 is O(2ⁿ).
            - **Amortised O(1):** a dynamic array occasionally copies everything when it grows, but the total cost over n appends is O(n).
            - Two pointers that only move forward are O(n) total even with nested `while` loops.
            - **Space** counts extra memory *and* the recursion stack: recursive DFS on a path of n nodes uses O(n) stack.
            - Hidden O(n) work: slicing (`s[1:]`, `substr`), copying a list, concatenating strings in a loop, hashing a long string.
            - **Trap:** recursion that slices its input (`f(arr[1:])`) is O(n²), not O(n).
        """),
        deep=md("""
            ### Loops that halve or double
            ```python
            i = n
            while i > 1:
                i //= 2        # runs about log₂ n times
            ```

            Any loop that multiplies or divides its variable by a constant runs O(log n) times. A loop from 1 to n with an inner loop that halves is O(n log n).

            ### Recursion trees
            Write the cost as a recurrence and picture the tree.

            - **Binary search**, T(n) = T(n/2) + O(1): one call per level, log n levels → O(log n).
            - **Merge sort**, T(n) = 2T(n/2) + O(n): every level does O(n) total work across its calls, and there are log n levels → O(n log n).
            - **Naive Fibonacci**, T(n) = T(n−1) + T(n−2) + O(1): the tree doubles each level → about O(1.6ⁿ), usually quoted as O(2ⁿ). Memoisation cuts it to O(n), because each value is computed once.

            The master theorem packages the divide-and-conquer cases: for T(n) = a·T(n/b) + O(nᵈ), compare a with bᵈ. Equal gives O(nᵈ log n), a smaller gives O(nᵈ), a bigger gives O(n^(log_b a)). In interviews, drawing the tree is usually clearer than quoting the theorem.

            ### Amortised cost
            A dynamic array (Python `list`, C++ `vector`, Java `ArrayList`) has spare capacity. When it fills up, it allocates a bigger block (about 1.5x-2x) and copies everything. One append can cost O(n), but copies happen at sizes 1, 2, 4, 8, ..., so n appends cost at most about 2n copies in total: **amortised O(1)** per append.

            The same reasoning applies to two pointers:

            ```python
            left = 0
            for right in range(len(a)):          # right moves n times
                while window_bad(left, right):   # left also moves at most n times in total
                    left += 1
            ```

            The inner `while` looks nested, but `left` never moves back, so both pointers together move at most 2n times: O(n).

            ### Space complexity
            Count the extra memory you allocate (arrays, maps, the output if asked) **and** the call stack. A recursive DFS on a tree of height h uses O(h) stack; on a degenerate tree (a path), h = n. Python's default recursion limit is about 1000 and C++/Java stacks are a few MB, so very deep recursion crashes. Converting to an explicit stack avoids it.

            ### Hidden costs
            These look like O(1) and aren't:

            - **Slicing and substrings:** `s[1:]`, `arr[:k]`, C++ `s.substr(1)`, Java `s.substring(1)` copy the data: O(length).
            - **Recursion on slices:** `def total(a): return a[0] + total(a[1:]) if a else 0` copies n, n−1, n−2, ... elements: O(n²). Pass an index instead.
            - **String building in loops:** `s += piece` in Java creates a new String each time (use `StringBuilder`). Python's `+=` on strings is not guaranteed fast; join a list.
            - **Hashing:** hashing a string key costs O(length) each time.
            - **Sorting inside a loop:** O(n log n) per iteration.

            ### Putting it together
            When you state a complexity, name what dominates: "Sorting is O(n log n); the sweep after it is O(n); so O(n log n) time and O(n) extra space for the sorted copy."

            Use it when: you've written a solution and must state its cost, or a correct solution times out and you need to find where the time goes.
        """),
        interview=[
            card("Why is appending to a dynamic array O(1) if it sometimes copies everything?",
                 "Copies happen only when capacity runs out and the capacity grows geometrically, so over n appends the total copying is O(n). Spread over n operations that's amortised O(1) each, even though a single append can be O(n).",
                 twists=["What if the array grew by +10 slots each time instead of doubling?"], trap=True),
            card("What's the time complexity of merge sort and why?",
                 "O(n log n): the recursion halves the array, giving log n levels, and each level does O(n) total merging work.",
                 twists=["What's its space complexity, and can it be O(1)?"]),
            card("A sliding window has a while loop inside a for loop. Why is it O(n)?",
                 "Both pointers only move forward, each at most n times, so the total number of inner-loop steps across the whole run is at most n. Nested loops don't automatically mean O(n²).",
                 twists=["What change to the code would make it O(n²)?"]),
            card("What's the space complexity of recursive DFS?",
                 "O(h) for the call stack, where h is the maximum depth; that's O(n) in the worst case (a path), plus any visited set.",
                 twists=["Your recursive DFS crashes on a 10⁵-node chain in Python. Why, and how do you fix it?"]),
            card("Why is `sum(a[1:])`-style recursion O(n²)?",
                 "Each call copies the rest of the list, n−1, n−2, ... elements, which adds up to about n²/2. Passing an index avoids the copies and makes it O(n).",
                 twists=["Is `s.substring(1)` in Java free?"], trap=True),
        ],
        checks=[
            predict("""
                calls = 0
                def fib(n):
                    global calls
                    calls += 1
                    return n if n < 2 else fib(n - 1) + fib(n - 2)
                fib(10)
                print(calls)
                """, ["177", "10", "11", "55"], 0, "Naive Fibonacci recomputes subproblems: 177 calls for n = 10, growing exponentially."),
            predict("""
                from functools import lru_cache
                calls = 0
                @lru_cache(maxsize=None)
                def fib(n):
                    global calls
                    calls += 1
                    return n if n < 2 else fib(n - 1) + fib(n - 2)
                fib(10)
                print(calls)
                """, ["11", "177", "10", "55"], 0, "With memoisation each value 0..10 is computed once: 11 calls, O(n)."),
            predict("""
                import sys
                a = []
                sizes = set()
                for i in range(64):
                    a.append(i)
                    sizes.add(sys.getsizeof(a))
                print(len(sizes) < 64)
                """, ["True", "False", "Error: AttributeError", "64"], 0,
                    "The list's memory grows in occasional jumps, not on every append: that's the spare capacity behind amortised O(1)."),
            predict("""
                vector<int> v;
                int reallocations = 0;
                size_t cap = v.capacity();
                for (int i = 0; i < 1000; i++) {
                    v.push_back(i);
                    if (v.capacity() != cap) { reallocations++; cap = v.capacity(); }
                }
                cout << (reallocations < 20) << "\\n";
                """, ["1", "0", "1000", "Error: CompileError"], 0,
                    "Capacity grows geometrically, so 1000 push_backs reallocate only about 11 times.", lang="cpp"),
            review("An AI wrote a recursive sum. What's its real complexity?", """
                def total(a):
                    if not a:
                        return 0
                    return a[0] + total(a[1:])
                """, ["O(n²): each call copies the rest of the list with a[1:]", "O(n): one call per element", "O(log n): it halves the list",
                      "O(1): slicing is free"], 0,
                     "Slicing copies. Pass an index (total(a, i)) to make it O(n), and beware Python's recursion limit."),
            concept("Recurrence T(n) = 2T(n/2) + O(n). Complexity?", ["O(n log n)", "O(n)", "O(n²)", "O(log n)"], 0,
                    "log n levels, each doing O(n) total work. That's merge sort."),
            concept("Recurrence T(n) = T(n/2) + O(1). Complexity?", ["O(log n)", "O(n)", "O(1)", "O(n log n)"], 0, "One cheap call per level: binary search."),
            scenario("Your recursive DFS passes all small tests but crashes with a RecursionError on a chain of 10⁵ nodes in Python. What do you do?",
                     ["Rewrite it with an explicit stack (or raise the limit carefully)", "Switch to a hash map", "Sort the nodes first", "Use a bigger visited set"], 0,
                     "Python's default recursion limit is about 1000. An explicit stack avoids the call stack entirely."),
            fill("Fill in so the window loop stays O(n) and prints the longest run of distinct characters (3).", """
                s = "abcabcbb"
                seen = set()
                left = best = 0
                for right, ch in enumerate(s):
                    while ch in seen:
                        seen.remove(s[left])
                        ____
                    seen.add(ch)
                    best = max(best, right - left + 1)
                print(best)
                """, ["left += 1", "left = 0", "right -= 1", "seen.clear()"], 0,
                 "Moving left forward only keeps both pointers monotonic: O(n) total.", expect="3"),
            predict("""
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < 5; i++) sb.append(i);
                System.out.println(sb.toString());
                """, ["01234", "0 1 2 3 4", "5", "Error: CompileError"], 0,
                    "StringBuilder appends in amortised O(1); building with s += i would copy the string every time.", lang="java"),
            order("Put the lines in order: an O(n) prefix-sum function that prints `[0, 1, 3, 6]`.", [
                "def prefix(a):",
                "    out = [0]",
                "    for x in a:",
                "        out.append(out[-1] + x)",
                "    return out",
                "print(prefix([1, 2, 3]))",
            ], "One pass, each step O(1) amortised.", expect="[0, 1, 3, 6]"),
        ],
        hook=hook(
            "A dynamic array is a family that moves to a house twice as big every time they run out of rooms. Moving day is painful, but it happens so rarely that, averaged over every new baby, each one costs almost nothing.",
            "Draw the recursion tree, watch for hidden copies, and average rare big costs over many cheap ones.",
        ),
    ),
]
