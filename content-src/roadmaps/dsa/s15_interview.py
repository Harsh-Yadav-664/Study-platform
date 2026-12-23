from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 15,
    "id": "algo-iv",
    "title": "Interview rounds and practice",
    "goal": "Turn knowledge into offers: pattern recognition, practice plans and round-specific tactics.",
}

TOPICS = [
    topic(
        "algo-iv-patterns", "Pattern recognition cheat sheet", "interview", 3, 5, 24,
        covers=[
            "Sorted input → two pointers or binary search",
            "Subarray/substring → sliding window or prefix sums",
            "Top k → heap; all combinations → backtracking",
            "Shortest path → BFS/Dijkstra; dependencies → topological sort",
            "Optimal value over choices → DP or greedy",
            "Connectivity → union-find",
            "Reading the constraints to confirm the pattern",
            "When two patterns fit, and how to tell them apart",
        ],
        brief=md("""
            - **Sorted input** (or "find a value / boundary"): two pointers or binary search. Also binary search *on the answer* when "smallest x that works" is monotonic.
            - **Contiguous subarray/substring:** sliding window if every value is non-negative or the condition is "at most k distinct"; **prefix sums + hash map** when negatives are allowed or you count sums equal to k.
            - **Top k / k-th / running best:** heap. **All subsets, permutations, placements:** backtracking.
            - **Fewest steps, unweighted:** BFS. **Weighted, non-negative:** Dijkstra. **"A before B" rules:** topological sort.
            - **Best value over choices:** DP; greedy only if you can argue the local choice is always safe.
            - **"Are these connected?" with merges arriving over time:** union-find.
            - Confirm with constraints: n ≤ 20 allows 2ⁿ, n ≤ 10⁵ wants O(n log n).
            - **Trap:** sliding window on arrays with negative numbers. Shrinking the window no longer makes the sum smaller.
        """),
        deep=md("""
            Patterns are not a substitute for thinking; they are a shortlist. You read the problem, the shape suggests two or three candidates, the constraints pick one, and a small example confirms it.

            ### The signal table
            | What the problem says | First candidate | Typical cost |
            |---|---|---|
            | sorted array, pair/triple with a sum | two pointers | O(n) after sorting |
            | "find position / first that satisfies" | binary search | O(log n) |
            | "minimum capacity so that..." | binary search on the answer | O(n log range) |
            | longest/shortest contiguous block, all values ≥ 0 | sliding window | O(n) |
            | count subarrays with sum k, negatives allowed | prefix sum + hash map | O(n) |
            | k largest, k closest, merge k sorted | heap of size k | O(n log k) |
            | every subset / permutation / board placement | backtracking | O(2ⁿ) or O(n!) |
            | fewest moves on a grid or unweighted graph | BFS | O(V + E) |
            | cheapest route, non-negative weights | Dijkstra | O(E log V) |
            | tasks with prerequisites, build order | topological sort | O(V + E) |
            | max/min/count over choices with overlap | DP | states × transitions |
            | "is it always safe to take the biggest/earliest?" | greedy + proof | usually O(n log n) |
            | groups that merge, "same network?" | union-find | ≈ O(α(n)) per op |
            | next greater/smaller element | monotonic stack | O(n) |
            | prefix lookups over many words | trie | O(length) |

            ### Constraints are the second signal
            The input size tells you the budget. About 10⁸ simple steps per second in C++ (Python is roughly 10 to 50 times slower):

            - n ≤ 12: n! is fine (permutations).
            - n ≤ 20-25: 2ⁿ, bitmask DP or meet-in-the-middle.
            - n ≤ 500: O(n³) (Floyd-Warshall, interval DP).
            - n ≤ 5000: O(n²) DP.
            - n ≤ 10⁶: O(n) or O(n log n).
            - n ≤ 10¹⁸: O(log n) maths or binary search; you can't even read that many items.

            ### When two patterns fit
            Most confusion is between near neighbours. Ask one deciding question each time:

            - **Window vs prefix sums:** "if I extend the window, does the quantity only go one way?" Yes (non-negative values) → window. No → prefix sums.
            - **Greedy vs DP:** try to break the greedy with a tiny counter-example. Coins {1, 3, 4}, amount 6: greedy takes 4+1+1 (three coins), DP finds 3+3 (two). One counter-example means DP.
            - **BFS vs Dijkstra:** are all edges the same cost? Yes → BFS. Costs 0 or 1 only → 0-1 BFS with a deque. Anything else non-negative → Dijkstra. Negative edges → Bellman-Ford.
            - **Union-find vs DFS:** a fixed graph asked once → DFS/BFS is simpler. Edges arriving over time with "connected yet?" queries → union-find.
            - **Heap vs sort:** need all elements ordered → sort. Need only the top k of a stream or a huge input → heap of size k.

            ### Worked example: count subarrays with sum k
            Transactions `[3, 4, -7, 3, 1, 3, 1, -4]`, k = 7. Negatives rule out the window. Running sum `s`: a subarray ending here sums to k exactly when an earlier prefix equals `s - k`.

            ```python
            def count_k(nums, k):
                seen = {0: 1}          # prefix sum -> how many times
                s = total = 0
                for x in nums:
                    s += x
                    total += seen.get(s - k, 0)
                    seen[s] = seen.get(s, 0) + 1
                return total

            print(count_k([3, 4, -7, 3, 1, 3, 1, -4], 7))   # 3
            ```

            ```cpp
            long long countK(const vector<int>& nums, long long k) {
                unordered_map<long long, long long> seen{{0, 1}};
                long long s = 0, total = 0;
                for (int x : nums) {
                    s += x;
                    if (auto it = seen.find(s - k); it != seen.end()) total += it->second;
                    seen[s]++;
                }
                return total;
            }
            ```

            ```java
            long countK(int[] nums, long k) {
                Map<Long, Long> seen = new HashMap<>();
                seen.put(0L, 1L);
                long s = 0, total = 0;
                for (int x : nums) {
                    s += x;
                    total += seen.getOrDefault(s - k, 0L);
                    seen.merge(s, 1L, Long::sum);
                }
                return total;
            }
            ```

            The `{0: 1}` seed counts subarrays that start at index 0. Forgetting it is the most common bug.

            ### Patterns that hide
            - "The earliest day by which at least m market stalls can open" is binary search on the answer: if day d works, day d + 1 also works.
            - "Can these meetings fit in one room?" is sort by start, then a sweep.
            - "Fewest single-letter edits to turn one dictionary word into another" is BFS on an implicit graph: neighbours are one-letter changes.
            - "Cheapest train route with at most k changes" is a Bellman-Ford style DP over the number of changes, not plain Dijkstra.

            Use it when: the first two minutes after clarifying, to shortlist approaches. Then prove the choice with an example and the constraints.
        """),
        interview=[
            card("How do you decide between sliding window and prefix sums for a subarray problem?",
                 "Ask whether extending the window always moves the quantity in one direction. With non-negative values the sum only grows, so a window can shrink safely. With negatives, or when counting subarrays with an exact sum, use prefix sums with a hash map.",
                 twists=["Why does 'longest subarray with sum ≤ k' break the sliding window when one value is −5?",
                         "Which seed value does the prefix-sum hash map need, and what goes wrong without it?"]),
            card("When is greedy enough and when do you need DP?",
                 "Greedy works when an exchange argument shows the local choice is always part of some optimal answer (interval scheduling by earliest end). If a tiny counter-example breaks it, like coins {1, 3, 4} for 6, you need DP.",
                 twists=["Give a coin system where greedy change-making fails.",
                         "An interviewer says 'just sort and pick the biggest'. How do you check before agreeing?"], trap=True),
            card("A grid has cells that cost 0 or 1 to enter. What finds the cheapest path fastest?",
                 "0-1 BFS: a deque where zero-cost moves go to the front and cost-1 moves to the back. It is O(V + E), cheaper than Dijkstra's O(E log V), and plain BFS would be wrong because it counts steps, not cost.",
                 twists=["What changes if a few cells cost 5?"]),
            card("n ≤ 20. What does that suggest?",
                 "2ⁿ ≈ 10⁶ fits easily, so bitmask DP, brute force over subsets, or backtracking with pruning. With n ≤ 40, meet-in-the-middle splits into two halves of 2²⁰ each.",
                 twists=["Why is n ≤ 20 often a hint and not an accident?"]),
            card("How would you find connected friend groups if friendships arrive one at a time and you must answer 'same group?' after each?",
                 "Union-find with path compression and union by size: each union or find is near O(1) amortised, so m operations cost about O(m α(n)). Re-running DFS after each new edge would be O(m(V + E)).",
                 twists=["What can union-find NOT do that DFS can? (Hint: deleting an edge.)"]),
        ],
        checks=[
            concept("The array is sorted and you need two values that sum to a target with O(1) extra space. Which pattern?",
                    ["Two pointers from both ends", "Hash set of seen values", "Sliding window", "Backtracking"], 0,
                    "Sorted order means moving the left pointer raises the sum and moving the right lowers it. The hash set also works but uses O(n) space."),
            concept("Count subarrays whose sum is exactly k. Values can be negative. Which pattern?",
                    ["Prefix sums with a hash map of counts", "Sliding window", "Two pointers after sorting", "Binary search"], 0,
                    "Negatives break the window's 'shrink to lower the sum' rule, and sorting destroys contiguity."),
            predict("""
                def count_k(nums, k):
                    seen = {0: 1}
                    s = total = 0
                    for x in nums:
                        s += x
                        total += seen.get(s - k, 0)
                        seen[s] = seen.get(s, 0) + 1
                    return total

                print(count_k([1, 2, 3], 3), count_k([1, -1, 1, -1], 0))
                """, ["2 4", "1 4", "2 2", "2 3"], 0,
                    "[1,2] and [3] sum to 3. For the zero case the four zero-sum subarrays are [1,-1], [-1,1], [1,-1] and the whole array."),
            predict("""
                vector<int> a{1, 2, 4, 6, 8, 9};
                int target = 10, lo = 0, hi = (int)a.size() - 1, pairs = 0;
                while (lo < hi) {
                    int s = a[lo] + a[hi];
                    if (s == target) { pairs++; lo++; hi--; }
                    else if (s < target) lo++;
                    else hi--;
                }
                cout << pairs << "\\n";
                """, ["3", "2", "1", "0"], 0,
                    "(1, 9), (2, 8) and (4, 6) each hit 10, and both pointers move inward after every match.",
                    lang="cpp"),
            review("An AI wrote this for 'longest subarray with sum at most k'. Which input breaks it?", """
                def longest_at_most(nums, k):
                    best = s = left = 0
                    for right, x in enumerate(nums):
                        s += x
                        while s > k and left <= right:
                            s -= nums[left]
                            left += 1
                        best = max(best, right - left + 1)
                    return best
                """, ["nums = [5, -10, 5], k = 0: the answer is 3 but it returns 2", "nums = [1, 2, 3], k = 3", "An empty list", "Nothing breaks it"], 0,
                   "With a negative value, dropping 5 from the left was wrong: the full array sums to 0. Sliding window needs non-negative values."),
            scenario("A university portal must list courses in an order where every prerequisite comes first, and report if that's impossible. What do you reach for?",
                     ["Topological sort (Kahn's algorithm), and a cycle means impossible", "Dijkstra from the first course", "Union-find on prerequisite pairs", "Sort courses by name"], 0,
                     "'A before B' rules form a directed graph; topological order exists exactly when there's no cycle."),
            concept("Coins {1, 3, 4}, amount 6. Why is this a DP problem and not greedy?",
                    ["Greedy picks 4+1+1 (3 coins) but 3+3 uses 2", "Greedy can't handle the coin 1", "DP is always faster", "The amount is even"], 0,
                    "One counter-example is enough to reject greedy."),
            fill("Fill in the line that keeps only the k largest values in a min-heap (prints `[7, 9]` sorted).", """
                import heapq

                def top_k(nums, k):
                    h = []
                    for x in nums:
                        heapq.heappush(h, x)
                        if len(h) > k:
                            ____
                    return sorted(h)

                print(top_k([4, 9, 1, 7, 3], 2))
                """, ["heapq.heappop(h)", "h.pop()", "h.pop(0)", "heapq.heappush(h, -x)"], 0,
                 "Popping the smallest keeps the k largest. `h.pop()` removes an arbitrary leaf, not the minimum.", expect="[7, 9]"),
            predict("""
                int[] parent = {0, 1, 2, 3, 4, 5};
                int[][] edges = {{0, 1}, {2, 3}, {1, 3}, {4, 4}};
                int groups = 6;
                for (int[] e : edges) {
                    int a = e[0], b = e[1];
                    while (parent[a] != a) a = parent[a];
                    while (parent[b] != b) b = parent[b];
                    if (a != b) { parent[a] = b; groups--; }
                }
                System.out.println(groups);
                """, ["3", "2", "4", "6"], 0,
                    "Three merges ({0,1}, {2,3}, then both together) take 6 groups to 3; the self-loop 4-4 changes nothing.", lang="java"),
            scenario("An app must print every way to split a ₹500 voucher into items from a menu, each item used at most once. What's the natural approach?",
                     ["Backtracking over items, pruning when the running total exceeds 500", "A heap of prices", "BFS from 0", "Binary search on price"], 0,
                     "'List every combination' means you must generate them; backtracking with pruning is the standard way."),
            order("Put the lower-bound binary search in order so it prints the first index with value ≥ 7.", [
                "a = [2, 4, 7, 7, 9]",
                "lo, hi = 0, len(a)",
                "while lo < hi:",
                "    mid = (lo + hi) // 2",
                "    if a[mid] < 7: lo = mid + 1",
                "    else: hi = mid",
                "print(lo)",
            ], "Half-open [lo, hi): move lo past values that are too small, otherwise shrink hi to mid.", expect="2"),
            concept("Edges cost only 0 or 1. Which shortest-path method is both correct and fastest?",
                    ["0-1 BFS with a deque", "Plain BFS with a queue", "Bellman-Ford", "DFS"], 0,
                    "Plain BFS counts edges, not cost. A deque gives Dijkstra's correctness in O(V + E)."),
        ],
        hook=hook(
            "A doctor hears 'fever, rash, joint pain' and thinks of three likely illnesses before running tests. Problem statements have symptoms too: 'sorted', 'contiguous', 'k largest', 'fewest moves'. The constraints are the blood test that confirms one.",
            "Read the shape, check the constraints, try to break your choice with a tiny example.",
        ),
    ),
    topic(
        "algo-iv-communication", "Communicating in a coding round", "interview", 3, 4, 18,
        covers=[
            "Thinking out loud without rambling",
            "Asking clarifying questions",
            "Explaining complexity",
            "Testing with examples and edge cases",
            "Handling hints and getting unstuck",
            "Finishing cleanly when time is short",
            "Phrases that work in English and in mixed-language rounds",
        ],
        brief=md("""
            - **Think aloud about decisions, not keystrokes:** "I'll use a hash map because I keep asking 'have I seen this?'" beats reading your code out letter by letter.
            - It's fine to say "give me thirty seconds to think" and go quiet. Silence you announced is not silence.
            - **Clarify** size, edge cases (empty, duplicates, negatives) and output format before choosing an approach.
            - **Complexity:** name the variables (n, m, k), give time and space separately, and say *why*: "each element is pushed and popped once".
            - **Test** by dry-running one normal case and two edge cases on your own code, aloud.
            - **Hints are gifts:** repeat the hint, connect it to the problem, then act on it. Never argue with it.
            - **Short on time:** say what's left, finish the core logic, and describe the remaining tests.
            - **Trap:** coding for ten minutes in silence. The interviewer can't give credit for reasoning they never heard.
        """),
        deep=md("""
            A coding round is a conversation with a colleague who already knows one answer. They grade four things together: understanding, approach, code, and how you got there. Only the last needs you to talk.

            ### Thinking out loud, the useful kind
            Narrate the **why** at each decision point, then stay quiet while you type the obvious parts.

            - Good: "Values can be negative, so a sliding window won't work. I'll keep prefix sums in a hash map."
            - Rambling: "Okay so now I'm writing a for loop, i equals zero, i less than..."
            - Good while stuck: "My brute force is O(n²) because for each element I scan the rest. The question I keep asking is 'what's the nearest bigger value to my right?' That sounds like a monotonic stack."

            If you need a moment, say so: "Let me think about this for half a minute." Interviewers are comfortable with announced silence.

            ### Clarifying questions that change the answer
            Ask the ones whose answers change your solution, not a checklist of twenty.

            | Ask about | Why it matters |
            |---|---|
            | input size | picks the complexity class |
            | empty input, one element | base cases |
            | duplicates, negatives, zeros | breaks windows, binary search, products |
            | sorted or not | two pointers / binary search become possible |
            | return what: index, value, count, all answers | changes code and output size |
            | can I modify the input? | in-place tricks save memory |
            | integer range | overflow in C++/Java |

            Then confirm with one example: "So for `[2, 2, 3]` and k = 4 you'd expect 1, the pair (2, 2)?"

            ### Explaining complexity
            State it in one sentence with the reason:

            - "O(n log n) time for the sort, then O(n) for one pass, so O(n log n) overall. O(n) extra space for the output."
            - "Each index enters and leaves the deque at most once, so the loop is O(n) total even though there's a while inside."
            - For recursion, count the **call stack**: DFS on a tree is O(h) space, which is O(n) for a skewed tree.
            - With two inputs, keep both: O(n + m), not O(n).
            - Say "amortised" when a single operation can be slow but the total is bounded (dynamic array append, monotonic stack).

            ### Testing out loud
            Pick a small input, write the variables as a little table in a comment, and step through your actual code, not the code you meant to write. Then try the edge cases you asked about at the start. When you find a bug, say "here's a bug: when the array is empty, `nums[0]` crashes. I'll add a guard," and fix it. Finding your own bug is a positive signal.

            ### Hints and getting unstuck
            A hint means you've drifted from the answer the interviewer has in mind. Take it immediately:

            1. Repeat it: "So if the array were sorted..."
            2. Connect it: "...then equal values would sit next to each other, so I could skip duplicates easily."
            3. Act on it, and say what changed in your plan.

            When stuck without a hint, try in this order: go back to a hand example and watch what you do; state the brute force and find the repeated work; solve a simpler version (sorted input, n = 2, no duplicates); ask "which data structure answers the question I keep asking?"

            ### When time is running out
            With five minutes left and code half-written: say exactly what remains ("the merge step and the empty-input check"), write the core loop, leave clear comments for the rest, then spend the last minute on complexity and the tests you would run. A clear partial solution with the plan spoken aloud scores better than a rushed full one riddled with bugs.

            ### Useful phrases
            - "Before I code, let me check I've understood: ..."
            - "The simple approach is ..., which is O(n²). Can I look for something better?"
            - "I'm choosing X over Y because ..."
            - "Let me dry-run this on the example."
            - "If I had more time I'd also handle ..."

            In Indian campus rounds you may switch between English and Hindi; that's fine. What matters is that every decision is spoken in some language the interviewer follows.

            Use it when: every live round, including phone screens where the interviewer can only hear you.
        """),
        interview=[
            card("The interviewer says nothing while you think. What do you do?",
                 "Announce it: 'I'm going to think for about thirty seconds about how to avoid the nested loop.' Then share the first useful thought, even partial. Announced silence is fine; unexplained silence reads as being stuck.",
                 twists=["You've been silent for two minutes. What's the best sentence to say now?"]),
            card("How do you explain the complexity of a loop with a while inside it?",
                 "Count total work, not nesting depth. If each element is pushed and popped at most once (monotonic stack, two pointers, sliding window), the inner loop runs at most n times overall, so it's O(n) amortised.",
                 twists=["Your interviewer insists a for-with-a-while is O(n²). How do you convince them it isn't?"], trap=True),
            card("The interviewer hints 'what if you sorted first?'. How do you respond?",
                 "Repeat and connect the hint ('after sorting, equal values are adjacent and I can use two pointers'), state the new complexity including the sort, and continue. Don't defend the old approach.",
                 twists=["What if you believe the hint leads to a worse solution?"]),
            card("Which clarifying questions are worth asking for 'merge overlapping booking slots'?",
                 "Are slots sorted? Do touching slots like [1, 3] and [3, 5] count as overlapping? Can the list be empty? Should I return a new list or modify in place? Each answer changes the code.",
                 twists=["Why is 'do touching intervals overlap?' a classic hidden edge case?"]),
            card("Five minutes left and your code isn't finished. What now?",
                 "Say what's left, finish the core logic, write comments for the rest, then state complexity and the tests you'd run. Clear partial work with the plan spoken scores better than a rushed, buggy finish.",
                 twists=["Should you switch to the brute force with five minutes left?"]),
        ],
        checks=[
            scenario("You've proposed an O(n²) solution and the interviewer just says 'okay'. What's the best next move?",
                     ["Ask 'should I code this or look for something faster?' and mention the repeated work you see", "Start coding immediately in silence", "Ask for the answer", "Say you can't do better"], 0,
                     "'Okay' is ambiguous. Checking direction costs ten seconds and shows you know the brute force isn't the end."),
            scenario("Halfway through, the interviewer asks 'what if the input had duplicates?'. Your code assumes it doesn't. What do you do?",
                     ["Treat it as a hint: trace a duplicate case, find what breaks, and fix it aloud", "Say duplicates weren't mentioned", "Rewrite everything from scratch", "Ignore it and finish"], 0,
                     "Questions like that usually mean a hidden test fails. Tracing it aloud turns a bug into a plus."),
            concept("Which clarifying question changes the solution most for 'find the k-th largest number in a list'?",
                    ["How big is n, and is it a fixed list or a stream?", "What should the variable names be?", "Which IDE do you use?", "Can I use comments?"], 0,
                    "A fixed list allows quickselect in O(n) average; a stream needs a size-k heap."),
            concept("A recursive DFS visits every node of a binary tree once. What space should you state?",
                    ["O(h) for the call stack, which is O(n) for a skewed tree", "O(1), since there are no extra data structures", "O(log n) always", "O(n²)"], 0,
                    "The call stack counts. Only a balanced tree gives O(log n)."),
            predict("""
                def second_largest(a):
                    s = sorted(set(a))
                    return s[-2] if len(s) >= 2 else None

                print(second_largest([5, 5, 3]), second_largest([7]), second_largest([2, 9, 9]))
                """, ["3 None 2", "5 None 9", "3 Error 2", "5 7 9"], 0,
                    "Testing aloud with duplicates and a single element shows the function handles both."),
            predict("""
                int ops = 0;
                for (int i = 1; i <= 16; i *= 2)
                    for (int j = 0; j < i; j++) ops++;
                cout << ops << "\\n";
                """, ["31", "80", "16", "64"], 0,
                    "1 + 2 + 4 + 8 + 16 = 31, under 2n. Explaining that this is O(n), not O(n log n), is exactly the kind of reasoning to say aloud.",
                    lang="cpp"),
            review("An AI explained its solution as 'one loop, so O(n)'. Is the explanation right?", """
                def first_repeat(nums):
                    seen = []
                    for x in nums:
                        if x in seen:
                            return x
                        seen.append(x)
                    return None
                """, ["No: `x in seen` scans a list, so it's O(n²); use a set for O(n)", "Yes, it's O(n)", "No: `append` is O(n)", "No: the return inside the loop makes it O(n log n)"], 0,
                   "Hidden work inside one line counts. Membership in a list is linear; in a set it's O(1) on average."),
            fill("Add the guard you'd mention when testing edge cases aloud (prints `0 0 6`).", """
                def max_gap(nums):
                    ____
                    nums = sorted(nums)
                    return max(b - a for a, b in zip(nums, nums[1:]))

                print(max_gap([]), max_gap([4]), max_gap([1, 9, 3]))
                """, ["if len(nums) < 2: return 0", "if not nums: return 0", "if nums is None: return 0", "nums = nums or [0]"], 0,
                 "With one element there are no gaps and `max` of an empty generator raises. Guarding `len < 2` covers both empty and single.", expect="0 0 6"),
            concept("Which is the most useful sentence while you're stuck?",
                    ["'For each element I keep asking for the nearest bigger value to the right, so maybe a stack can answer that.'", "'Hmm.'", "'This problem is hard.'", "'Can you tell me the answer?'"], 0,
                    "Naming the question you keep asking points at the data structure, and lets the interviewer nudge you."),
            order("Put the get-unstuck steps in the order this lesson recommends.", [
                "step1 = 'redo a small example by hand'",
                "step2 = 'state the brute force and its repeated work'",
                "step3 = 'solve a simpler version of the problem'",
                "step4 = 'ask which structure answers the repeated question'",
                "print('example, brute force, simplify, structure')",
            ], "Start concrete, find the waste, simplify, then match the waste to a data structure.", expect="example, brute force, simplify, structure"),
            scenario("You find a bug while dry-running your code. The interviewer hasn't noticed. What should you do?",
                     ["Say 'here's a bug for empty input' and fix it", "Hope they don't notice", "Delete the code and start over", "Blame the problem statement"], 0,
                     "Catching your own bug shows testing skill, one of the things being graded."),
        ],
        hook=hook(
            "A cricket commentator doesn't describe every step of the bowler's run-up. They explain why the field changed and what the batter is planning. Commentate your code the same way: decisions, not keystrokes.",
            "Say why at every decision, announce silences, take hints at once.",
        ),
    ),
    topic(
        "algo-iv-practice", "A practice plan from startup screens to FAANG onsites", "interview", 3, 5, 20,
        covers=[
            "How many problems and in what order",
            "Spaced practice and re-solving",
            "Timed practice and mock interviews",
            "Online assessments (OA) vs live rounds",
            "Company styles: service companies, startups, product companies, FAANG",
            "Tracking weak patterns",
            "Sample 4-week and 12-week plans",
        ],
        brief=md("""
            - **Order by pattern, then difficulty:** arrays and hashing → two pointers and windows → stacks → binary search → linked lists → trees → heaps → graphs → backtracking → DP → greedy. Easy to medium inside each.
            - **Count understood problems, not attempts.** A rough target: 60-80 for service-company tests, 150-250 for product companies, more plus contests for FAANG and quant.
            - **Re-solve** each problem from a blank editor after about 1, 7 and 21 days. If you can't, it wasn't learnt.
            - **Time yourself:** about 20-25 minutes for a medium. Do weekly mock interviews out loud.
            - **OAs** reward speed and hidden-test correctness; **live rounds** reward communication too. Practise both.
            - **Log every problem:** pattern, solved alone or not, time, mistake. Weak patterns get the next week.
            - **Trap:** grinding 500 problems once each. Without re-solving, most are forgotten in a month.
        """),
        deep=md("""
            ### How many, in what order
            Interviews test whether you can recognise and apply about fifteen patterns under pressure. So practise by pattern: do 5-10 problems of one pattern in a row until its shape is obvious, then mix.

            A sensible order, each step using the previous:

            1. Arrays, strings, hashing (frequency maps, two-sum family)
            2. Two pointers, sliding window, prefix sums
            3. Stacks and queues, monotonic stack
            4. Binary search, including on the answer
            5. Linked lists
            6. Recursion, then trees (traversals, BST, LCA)
            7. Heaps
            8. Graphs: BFS, DFS, topological sort, union-find, Dijkstra
            9. Backtracking
            10. Dynamic programming (1-D, 2-D, knapsack, strings, intervals)
            11. Greedy, then tries, segment trees and bit tricks for product and quant firms

            "Understood" means: you can explain why the approach works, its complexity, and re-solve it a week later without notes.

            ### Spaced practice
            Memory fades on a curve; reviewing just before you forget resets it for longer. For coding, the review is **re-solving from scratch**:

            - Day 0: solve (or learn the solution if stuck for 40 minutes, then type it yourself).
            - Day 1: re-solve without looking.
            - Day 7: re-solve, timed.
            - Day 21: re-solve, or just outline it aloud if it was easy.

            A problem you needed a hint for goes back to day 1. This turns 150 problems into a library you actually own.

            ```python
            from datetime import date, timedelta

            GAPS = [1, 7, 21]

            def next_review(solved_on, times_reviewed, needed_hint):
                if needed_hint:
                    return solved_on + timedelta(days=1)
                if times_reviewed >= len(GAPS):
                    return None                     # retired
                return solved_on + timedelta(days=GAPS[times_reviewed])

            print(next_review(date(2026, 1, 10), 1, False))   # 2026-01-17
            ```

            ### Timed practice and mocks
            Untimed practice builds understanding; timed practice builds the skill you're tested on. From the second month, do most mediums with a 25-minute timer. Once a week, do a **mock**: a friend or a peer platform plays interviewer, you talk throughout, they score you on the rubric in the mock-round topic. Record audio once; you'll hear the long silences and filler.

            ### OA vs live round
            | | Online assessment | Live round |
            |---|---|---|
            | graded by | hidden test cases, sometimes time taken | a person |
            | talking | none | essential |
            | partial credit | per test case passed | for approach and reasoning |
            | typical | 2-4 problems in 60-120 minutes | 1-2 problems in 45-60 minutes |
            | skill to practise | speed, edge cases, I/O | clarity, testing aloud |

            ### Company styles in India
            | Company type | Coding difficulty | Other rounds |
            |---|---|---|
            | Service companies (mass hiring) | 1-2 easy to medium problems after aptitude | OOP, DBMS, OS basics, HR |
            | Startups | medium DSA, practical code | often a machine-coding round: build a small working app in 90-120 minutes |
            | Product companies | OA plus 2-4 medium/hard rounds | low-level design, CS fundamentals, projects |
            | FAANG-level | medium/hard, follow-ups that change the problem | behavioural rounds; Amazon's are built around its Leadership Principles |
            | Quant / HFT | hard, fast, maths-heavy | probability puzzles, C++ depth, low-latency thinking |

            Prepare for the hardest level you're targeting; easier rounds then feel comfortable. But don't skip the non-DSA rounds: many candidates clear the coding and fail on DBMS or projects.

            ### Track weak patterns
            Keep a sheet with one row per attempt: date, problem, pattern, solved alone (yes/no), minutes, mistake type (idea, edge case, off-by-one, complexity, syntax). Every Sunday, compute the fail rate per pattern and give the worst two most of next week.

            ### Plans
            **4 weeks, 2-3 hours a day (crash):** week 1 arrays, hashing, two pointers, windows; week 2 stacks, binary search, linked lists, trees; week 3 heaps, graphs, backtracking; week 4 core DP plus two mocks and a full re-solve of your log's failures.

            **12 weeks, 1.5-2 hours a day:** weeks 1-8 one or two patterns per week (5 new problems a day, re-solves first), weeks 9-10 mixed sets and weekly contests, weeks 11-12 company-tagged practice, two mocks a week, and fundamentals revision.

            Use it when: planning placement season. Put the plan in a calendar; a plan that lives in your head slips.
        """),
        interview=[
            card("How do you know you've really learnt a problem?",
                 "You can re-solve it from a blank editor a week later, explain why it works, and state its complexity without notes. Recognising the solution when you read it doesn't count.",
                 twists=["You solved 300 problems but blank on a medium in the interview. What went wrong in the practice?"]),
            card("How is an online assessment different from a live round?",
                 "An OA is scored by hidden test cases (and sometimes time), with no one to talk to, so speed and edge cases dominate. A live round is scored by a person on understanding, communication, testing and code together.",
                 twists=["Why can a brute force score well in an OA but badly in a live round?"]),
            card("What should a startup machine-coding round prep look like?",
                 "Practise building a small, working, well-structured program in 90-120 minutes: clear classes, separation of concerns, simple in-memory storage, and a few tests. Correct, readable and extensible beats clever.",
                 twists=["What do machine-coding rounds penalise that DSA rounds don't?"]),
            card("You have four weeks before placements. How do you split the time?",
                 "Cover the highest-yield patterns first (arrays, hashing, windows, trees, graphs, basic DP), re-solve failures every few days, and add at least two timed mocks in the last fortnight. Keep 20% for DBMS, OS, OOP and projects.",
                 twists=["Which pattern would you drop first if you only had two weeks, and why?"]),
            card("How do you find your weak areas?",
                 "Log every attempt with its pattern and whether you solved it alone, then compute the fail rate per pattern weekly. The patterns with the highest rate get next week's focus.",
                 twists=["Why is 'I feel weak at graphs' worse than a fail rate?"]),
        ],
        checks=[
            concept("Which practice habit best predicts solving a familiar-looking problem in an interview?",
                    ["Re-solving problems from scratch days later", "Reading many editorials", "Solving each problem once quickly", "Watching solution videos at 2x"], 0,
                    "Retrieval from memory, spaced out, is what makes patterns stick."),
            predict("""
                from datetime import date, timedelta

                GAPS = [1, 7, 21]

                def next_review(solved_on, times_reviewed, needed_hint):
                    if needed_hint:
                        return solved_on + timedelta(days=1)
                    if times_reviewed >= len(GAPS):
                        return None
                    return solved_on + timedelta(days=GAPS[times_reviewed])

                d = date(2026, 1, 28)
                print(next_review(d, 1, False), next_review(d, 2, True), next_review(d, 3, False))
                """, ["2026-02-04 2026-01-29 None", "2026-02-18 2026-01-29 None", "2026-02-04 2026-02-18 None", "2026-01-29 2026-01-29 2026-02-18"], 0,
                    "One review done → the 7-day gap (into February). A hint resets to 1 day. Three reviews done retires the problem."),
            predict("""
                log = [("graphs", False), ("dp", True), ("graphs", False), ("graphs", True), ("dp", True), ("heaps", False)]
                fails, total = {}, {}
                for pattern, solved in log:
                    total[pattern] = total.get(pattern, 0) + 1
                    fails[pattern] = fails.get(pattern, 0) + (not solved)
                rate = {p: fails[p] / total[p] for p in total}
                print(sorted(rate, key=lambda p: (-rate[p], p)))
                """, ["['heaps', 'graphs', 'dp']", "['graphs', 'heaps', 'dp']", "['dp', 'graphs', 'heaps']", "['graphs', 'dp', 'heaps']"], 0,
                    "heaps fails 1/1, graphs 2/3, dp 0/2. Sorting by fail rate, not raw fail count, puts heaps first."),
            review("An AI wrote this to report the fail rate per pattern from your log. What's wrong?", """
                def fail_rates(log, patterns):
                    rates = {}
                    for p in patterns:
                        tries = [solved for pat, solved in log if pat == p]
                        rates[p] = tries.count(False) / len(tries)
                    return rates
                """, ["Line 5: a pattern you haven't tried yet divides by zero", "Line 4: the comprehension is O(n²)", "Line 5: `count(False)` counts True values", "Nothing is wrong"], 0,
                   "A planned-but-untried pattern gives `len(tries) == 0` and a ZeroDivisionError. Untried patterns should be flagged, not crash the report."),
            scenario("You're aiming at both a mass-hiring service company and a product company next month. How do you prepare?",
                     ["Prepare to the product-company level, and also revise aptitude, OOP, DBMS and OS for the service test", "Only aptitude", "Only hard DP problems", "Only the service company's pattern; product companies are luck"], 0,
                     "Preparing for the harder bar covers the easier coding round, but each company type also has non-DSA rounds."),
            scenario("A friend has solved 400 problems but freezes in live rounds. What should they add?",
                     ["Weekly timed mock interviews, solving out loud", "Another 400 problems", "Only reading editorials", "Switching languages"], 0,
                     "Live rounds test talking while solving under time. Only mocks practise that."),
            concept("In a typical online assessment, how is partial credit usually given?",
                    ["By the fraction of hidden test cases passed", "By the interviewer's impression", "Only for a fully correct answer", "By lines of code"], 0,
                    "Most OA platforms score each problem by how many test cases pass, so a correct brute force still earns points on small tests."),
            fill("Fill in the condition so a problem needing a hint is reviewed again tomorrow (prints `1 7`).", """
                GAPS = [1, 7, 21]

                def gap(times_reviewed, needed_hint):
                    if ____:
                        return 1
                    return GAPS[times_reviewed]

                print(gap(2, True), gap(1, False))
                """, ["needed_hint", "not needed_hint", "times_reviewed == 0", "times_reviewed > 2"], 0,
                 "A hint means the pattern isn't owned yet, so the spacing restarts at one day.", expect="1 7"),
            order("Put the weekly routine in order for a 12-week plan.", [
                "mon = 're-solve the problems due today'",
                "tue_fri = 'new problems in the pattern of the week'",
                "sat = 'timed mixed set or a contest'",
                "sun = 'mock interview, then update the weak-pattern sheet'",
                "print('re-solve, new, timed, mock + review')",
            ], "Old problems first, new pattern through the week, timing and mocks at the weekend, review last.", expect="re-solve, new, timed, mock + review"),
            concept("Which ordering of topics makes each step build on the previous one?",
                    ["Hashing → two pointers → trees → graphs → DP", "DP → arrays → graphs → hashing", "Graphs → recursion → trees → arrays", "Tries → arrays → DP → stacks"], 0,
                    "Trees need recursion, graphs reuse tree traversal, and DP is easiest after recursion and memoisation are comfortable."),
            predict("""
                int[] minutes = {18, 32, 24, 40, 21};
                int under = 0;
                for (int m : minutes) if (m <= 25) under++;
                System.out.println(under + "/" + minutes.length);
                """, ["3/5", "2/5", "4/5", "5/5"], 0,
                    "18, 24 and 21 are within the 25-minute target for a medium.", lang="java"),
        ],
        hook=hook(
            "Learning a raga isn't playing it once in front of the teacher. You practise it daily, then weekly, then perform it for others. Problems are the same: solve, re-solve, then perform them in a mock.",
            "Learn by pattern, re-solve on a schedule, perform in mocks.",
        ),
    ),
    topic(
        "algo-iv-review", "Reviewing and debugging code in interviews", "interview", 3, 5, 22,
        covers=[
            "Dry running your own code",
            "Common bugs: off-by-one, overflow, mutation, wrong base case",
            "Reading someone else's (or AI-written) code for bugs",
            "Writing quick tests",
            "Refactoring for readability",
            "Complexity mistakes in plausible code",
            "Stress testing a fast solution against a brute force",
        ],
        brief=md("""
            - **Dry run** your actual code on a small input with a trace table of variables. Read what you wrote, not what you meant.
            - **Off-by-one:** check loop bounds, `<` vs `<=`, and the last element. **Overflow:** `int * int` in C++/Java, `(lo + hi) / 2`.
            - **Mutation:** `[[0] * m] * n` shares rows; removing from a list while looping skips items; default `[]` arguments persist.
            - **Base cases:** test n = 0, 1 and the empty input against every recursion.
            - **Reviewing code** (a colleague's or an AI's): read the contract, then hunt edge cases, hidden O(n) calls and unchecked assumptions.
            - **Quick tests:** a few asserts, then compare against a brute force on all small inputs.
            - **Refactor** with clear names, early returns and small helpers once it works.
            - **Trap:** code that looks O(n) but hides O(n) work per step: `x in list`, `list.pop(0)`, slicing in recursion, `String +=` in a Java loop.
        """),
        deep=md("""
            More rounds now include a "here's some code, what's wrong?" part, and AI-written code makes this a daily skill at work. The same checklist finds bugs in your code and in anyone else's.

            ### Dry running
            Write a trace table and step through **the code on screen**:

            ```python
            def last_index(a, t):
                for i in range(len(a) - 1, 0, -1):   # bug: stops before index 0
                    if a[i] == t:
                        return i
                return -1
            # trace a = [7, 3], t = 7:  i = 1 → a[1] = 3, loop ends → -1 (wrong, expected 0)
            ```

            A two-element case caught it. Always include one case where the answer sits at the very first and very last position.

            ### The usual suspects
            **Off-by-one.** Inclusive or exclusive bounds, mixed: `range(len(a) - 1)` skips the last element; `while lo < hi` with `hi = len(a) - 1` misses a target left alone in the range.

            **Overflow (C++ and Java).** `int` holds about ±2.1·10⁹. Products of two values up to 10⁵ already exceed it, and so does `lo + hi` for large indices.

            ```python
            lo, hi = 2_000_000_000, 2_100_000_000
            print((lo + hi) // 2)          # 2050000000: Python ints don't overflow
            ```

            ```cpp
            int lo = 2'000'000'000, hi = 2'100'000'000;
            int mid = lo + (hi - lo) / 2;            // safe; (lo + hi) / 2 overflows (UB)
            long long area = 1LL * 100000 * 100000;  // widen BEFORE multiplying
            ```

            ```java
            int lo = 2_000_000_000, hi = 2_100_000_000;
            System.out.println((lo + hi) / 2);       // -97483648: wraps around
            System.out.println(lo + (hi - lo) / 2);  // 2050000000
            ```

            In C++ signed overflow is undefined behaviour; in Java it wraps. Both are wrong answers.

            **Mutation and aliasing.** `grid = [[0] * 3] * 2` makes two references to one row. Removing items from a list while iterating it skips elements. A mutable default argument is created once and shared across calls. In C++, a reference into a `vector` dangles after `push_back` reallocates.

            **Wrong base case.** `fib(0)` returning 1, recursion with no case for an empty list, or a DP table whose row 0 isn't initialised.

            ### Reading code you didn't write
            AI assistants produce code that looks finished. Review it in this order:

            1. **Contract:** what should it return for empty input, ties, duplicates, no answer?
            2. **Edge cases:** first/last element, one element, all equal, negatives, huge values.
            3. **Hidden costs:** membership on lists, slicing, sorting inside loops, `pop(0)`, string building.
            4. **Assumptions:** sorted input, distinct values, positive numbers, ASCII text.
            5. **State:** shared mutable objects, globals, variables not reset between test cases.

            State what you found as "line 5 divides by zero when the list is empty", with a failing input. That's what interviewers and code reviewers want.

            ### Quick tests and stress tests
            A few asserts cover the cases you thought of. A **stress test** finds the ones you didn't: compare your fast solution with an obviously correct brute force on every small input.

            ```python
            from itertools import product

            def brute(a):
                return max(sum(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))

            def fast(a):                      # Kadane
                best = cur = a[0]
                for x in a[1:]:
                    cur = max(x, cur + x)
                    best = max(best, cur)
                return best

            bad = [a for n in range(1, 5) for a in product([-2, -1, 0, 3], repeat=n) if brute(a) != fast(a)]
            print(len(bad))                    # 0
            ```

            In an interview you won't run this, but saying "I'd check it against the O(n²) version on small arrays" is a strong signal. In OAs and contests, run it.

            ### Refactoring for readability
            Once it's correct: rename `i, j, k, t` to `left, right, window_sum`; replace nested `if`s with early returns; pull a repeated block into a helper (`in_bounds(r, c)` for grids); delete dead code. Don't refactor before it passes your tests.

            ### Complexity mistakes that look innocent
            | Looks like | Actually | Fix |
            |---|---|---|
            | `if x in seen_list` | O(n) per check | use a set |
            | `queue.pop(0)` on a list | O(n) per pop | `collections.deque` |
            | `solve(a[1:])` recursion | O(n) copy per call → O(n²) | pass an index |
            | `s += ch` in a Java loop | new String each time → O(n²) | `StringBuilder` |
            | `sorted()` inside a loop | O(n log n) per iteration | sort once, or use a heap |

            Use it when: before saying "done", when handed code in a review round, and every time you accept code from an AI assistant.
        """),
        interview=[
            card("How do you dry-run code in an interview?",
                 "Pick a small input that hits the tricky path, write a table of the variables, and step through the code exactly as written, line by line. Then repeat for an edge case such as empty input or the answer at index 0.",
                 twists=["Why should the dry-run input be small but not trivial?"]),
            card("Why is `mid = (lo + hi) / 2` a bug in Java and C++ but not in Python?",
                 "In Java and C++ `lo + hi` can exceed the int range: Java wraps to a negative number, C++ has undefined behaviour. Python ints are unbounded. Use `lo + (hi - lo) / 2`.",
                 twists=["Which value of lo and hi first breaks it for 32-bit ints?", "Is `(lo + hi) >>> 1` safe in Java?"], trap=True),
            card("You're handed an AI-written function and asked to review it. What do you check?",
                 "The contract (empty input, ties, no answer), edge cases (first/last, one element, negatives, extremes), hidden costs inside loops, unstated assumptions such as sorted input, and shared mutable state. Report each bug with a failing input.",
                 twists=["The code passes the sample tests. Why isn't that enough?"]),
            card("What is a stress test and when would you use one?",
                 "Run a fast solution and a simple brute force on many small inputs (all of them, or random ones) and compare outputs. It finds edge cases you didn't think of; use it in contests and OAs whenever a hidden test fails.",
                 twists=["What if your brute force is wrong too?"]),
            card("This recursion sums a list: `return a[0] + total(a[1:])`. What's wrong with it at scale?",
                 "Each slice copies the rest of the list, so it's O(n²) time and O(n²) memory churn, and the recursion depth is n, which hits Python's default limit of about 1000. Pass an index or use a loop.",
                 twists=["It's correct. Why would an interviewer still reject it?"]),
        ],
        checks=[
            predict("""
                grid = [[0] * 3] * 2
                grid[0][0] = 1
                print(grid)
                """, ["[[1, 0, 0], [1, 0, 0]]", "[[1, 0, 0], [0, 0, 0]]", "[[1, 1, 1], [0, 0, 0]]", "Error: TypeError"], 0,
                    "Both rows are the same list object. Use `[[0] * 3 for _ in range(2)]`."),
            predict("""
                int lo = 2_000_000_000, hi = 2_100_000_000;
                System.out.println((lo + hi) / 2 + " " + (lo + (hi - lo) / 2));
                """, ["-97483648 2050000000", "2050000000 2050000000", "Error: ArithmeticException", "-194967296 2050000000"], 0,
                    "Java int addition wraps silently: 4.1·10⁹ becomes −194,967,296, then halves. No exception is thrown.", lang="java"),
            review("An AI wrote this binary search. Which input exposes the bug?", """
                def search(a, t):
                    lo, hi = 0, len(a) - 1
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if a[mid] == t:
                            return mid
                        elif a[mid] < t:
                            lo = mid + 1
                        else:
                            hi = mid - 1
                    return -1
                """, ["a = [1, 3, 5], t = 5: returns -1", "a = [1, 3, 5], t = 3", "a = [], t = 1", "Nothing is wrong"], 0,
                   "With an inclusive `hi`, the loop must be `lo <= hi`. Here it stops when lo == hi == 2 without checking a[2]."),
            review("An AI computes rectangle areas where width and height go up to 10⁵. What's wrong?", """
                long long totalArea(const vector<pair<int,int>>& rects) {
                    long long total = 0;
                    for (auto [w, h] : rects) {
                        int area = w * h;
                        total += area;
                    }
                    return total;
                }
                """, ["Line 4: `w * h` overflows int before it's stored; use `1LL * w * h` into a long long", "Line 2: total should be int", "Line 3: structured bindings don't work on pairs", "Nothing is wrong"], 0,
                   "10⁵ · 10⁵ = 10¹⁰, beyond int's ~2.1·10⁹. A `long long` total doesn't help if the product overflowed first.", lang="cpp"),
            predict("""
                nums = [2, 4, 4, 5]
                for x in nums:
                    if x % 2 == 0:
                        nums.remove(x)
                print(nums)
                """, ["[4, 5]", "[5]", "[4, 4, 5]", "Error: RuntimeError"], 0,
                    "Removing shifts items left while the loop index moves right, so the second 4 is skipped. Build a new list instead."),
            fill("Fill in the base case so fast power works for every exponent (prints `1 1024`).", """
                def power(b, e):
                    if e == ____:
                        return 1
                    h = power(b, e // 2)
                    return h * h if e % 2 == 0 else h * h * b

                print(power(2, 0), power(2, 10))
                """, ["0", "1", "2"], 0,
                 "Every call halves e until it reaches 0, so 0 must be the base case. With 1 or 2, `power(2, 0)` recurses forever (RecursionError).", expect="1 1024"),
            predict("""
                vector<int> v{5, 1, 2};
                int sum = 0;
                for (int i = 1; i < (int)v.size(); i++) sum += v[i];
                cout << sum << "\\n";
                """, ["3", "8", "7", "6"], 0,
                    "Starting at 1 skips the first element: a classic off-by-one that a dry run on a 3-element array catches.", lang="cpp"),
            review("An AI wrote this to sum a list recursively for n up to 10⁵. What's the main problem?", """
                def total(a):
                    if not a:
                        return 0
                    return a[0] + total(a[1:])
                """, ["Slicing copies the list each call (O(n²)) and depth n exceeds Python's recursion limit", "The base case is wrong", "It returns the wrong sum for negative numbers", "Nothing is wrong"], 0,
                   "It's correct on small inputs but too slow and crashes with RecursionError on large ones. Use `sum(a)` or a loop."),
            review("An AI builds a CSV line of n numbers in Java. What's wrong for n = 10⁵?", """
                String join(int[] nums) {
                    String out = "";
                    for (int i = 0; i < nums.length; i++) {
                        if (i > 0) out += ",";
                        out += nums[i];
                    }
                    return out;
                }
                """, ["Each `+=` copies the whole string, so it's O(n²); use a StringBuilder", "Line 4 adds a trailing comma", "`out += nums[i]` doesn't compile", "Nothing is wrong"], 0,
                   "Strings are immutable; each concatenation creates a new one. StringBuilder appends in amortised O(1).", lang="java"),
            concept("Your fast solution fails a hidden test. What's the most reliable way to find the failing case yourself?",
                    ["Compare it with a brute force on all small inputs (a stress test)", "Re-read the code once more", "Increase the time limit", "Submit again"], 0,
                    "A stress test finds a concrete counter-example you can then dry-run."),
            order("Put the corrected Kadane's algorithm in order (prints `-1 4`).", [
                "def fast(a):",
                "    best = cur = a[0]",
                "    for x in a[1:]:",
                "        cur = max(x, cur + x)",
                "        best = max(best, cur)",
                "    return best",
                "print(fast([-3, -1, -2]), fast([2, -1, 3]))",
            ], "Update the running sum first, then the best. Starting from a[0] (not 0) handles all-negative arrays.", expect="-1 4"),
            scenario("Your OA solution passes the samples but fails 3 of 15 hidden tests, all of them the largest inputs, with 'wrong answer' (not timeout). What do you suspect first?",
                     ["Integer overflow in a sum or product", "The algorithm is too slow", "The output format is wrong", "The platform is broken"], 0,
                     "Wrong answers only on big inputs point at overflow. A slow algorithm would show 'time limit exceeded' instead."),
        ],
        hook=hook(
            "A proofreader doesn't read for the story; they read each word as printed, looking for the typos they know writers make. Debugging is proofreading: read what's on screen and hunt the usual suspects.",
            "Trace the real code; suspect bounds, overflow, aliasing, base cases and hidden O(n).",
        ),
    ),
    topic(
        "algo-iv-oa", "Online assessments: timed tests and hidden cases", "interview", 3, 5, 20,
        covers=[
            "How campus and off-campus OAs are scored",
            "Reading constraints to choose complexity",
            "Partial credit and brute force fallbacks",
            "Hidden test cases: edge cases to always try",
            "Managing time across 2-4 problems",
            "Platform quirks: input/output formats",
            "Fast input and output in Python, C++ and Java",
        ],
        brief=md("""
            - **Scoring:** usually per hidden test case passed; some platforms also record time taken, and campus drives shortlist by a cutoff score. Proctoring and plagiarism checks are common.
            - **Constraints pick the algorithm:** about 10⁸ simple steps per second in C++/Java, roughly 10⁷ in Python. n = 2·10⁵ needs O(n log n).
            - **Partial credit:** if the optimal idea won't come, submit a correct brute force; it passes the small tests.
            - **Always try:** n = 1, all equal, sorted and reverse sorted, maximum values (overflow), negatives and zero, "no answer" output, disconnected graphs.
            - **Time:** read every problem first, solve the easiest, timebox the rest, return with what's left.
            - **I/O:** match the format exactly; read fast (`sys.stdin`, `BufferedReader`, `ios::sync_with_stdio(false)`); reset state between test cases.
            - **Trap:** spending 50 of 90 minutes perfecting problem 1 while problems 2 and 3 score zero.
        """),
        deep=md("""
            Most Indian campus and off-campus hiring starts with an online assessment (OA) on platforms such as HackerRank, HackerEarth, CodeSignal, Mettl or a company's own portal. Nobody watches you think; a judge runs your code on hidden inputs.

            ### How you're scored
            - Each problem has many hidden tests, often weighted. You score the fraction you pass, so a half-right solution still earns points.
            - A test fails with **wrong answer**, **time limit exceeded** (TLE), **runtime error** (crash, recursion depth, out of memory) or **compile error**.
            - Some platforms record when you submitted, used to break ties.
            - Campus drives usually shortlist everyone above a cutoff for interviews; the exact score matters less than clearing it.
            - Proctoring (webcam, tab switching) and plagiarism detection are common. Copying is caught more often than people think.

            ### Constraints are the spec
            Read the limits before the story. With a 1-2 second limit:

            | n up to | C++ / Java can afford | Python can afford |
            |---|---|---|
            | 10³ | O(n²), even O(n² log n) | O(n²) |
            | 10⁵ | O(n log n) | O(n log n), with care |
            | 10⁶ | O(n) or O(n log n) | O(n), fast I/O |
            | 10⁹ and above | O(log n) or O(√n) | O(log n) |

            Values matter too: if they go up to 10⁹ and you add or multiply them, use 64-bit integers in C++ and Java.

            ### Partial credit is a strategy
            When the optimal idea isn't coming after 15-20 minutes on a problem, write the brute force, submit it, and bank the small tests. Then try to optimise with the remaining time. A clean O(n²) often passes 30-60% of tests. If the problem lists **subtasks** ("for 40% of tests n ≤ 1000"), that's an explicit invitation.

            ### Edge cases to try before submitting
            - smallest input: n = 1, empty string, single node
            - all elements equal; strictly increasing and decreasing
            - maximum n and maximum values (time and overflow)
            - zeros and negatives (products, division, prefix sums)
            - no valid answer: print exactly what's asked (`-1`, `NO`, `0`)
            - duplicates and ties: which answer is expected?
            - graphs: disconnected parts, self-loops, repeated edges, 1-indexed nodes
            - deep recursion: a chain of 10⁵ nodes crashes a recursive Python DFS; use an explicit stack

            ### Time across 2-4 problems
            Spend the first five minutes reading all problems and ranking them by how sure you are. Solve the surest first. Give each a time box; when it runs out, submit whatever passes and move on. Keep ten minutes at the end to return to the problem closest to full marks. Difficulty usually rises, but not always: problem 3 is sometimes the easy one.

            ### Platform quirks
            - **Function stub vs full program:** some problems give you a function to fill; others want a whole program reading stdin. Don't print extra prompts like "Enter n".
            - **Exact output:** spaces between numbers, one answer per line, `YES` vs `Yes`. Trailing spaces are usually tolerated, missing newlines sometimes aren't.
            - **Multiple test cases** in one input (first line T): reset every global array, counter and map per test.
            - **Language versions** can be older than yours; avoid the newest syntax unless you've checked.

            ### Fast input and output
            Read all input at once and split into tokens:

            ```python
            import sys
            data = sys.stdin.buffer.read().split()   # every token as bytes
            t = int(data[0]); pos = 1
            out = []
            for _ in range(t):
                n = int(data[pos]); pos += 1
                arr = list(map(int, data[pos:pos + n])); pos += n
                out.append(str(sum(arr)))
            print("\\n".join(out))                      # one print, not t prints
            ```

            ```cpp
            #include <bits/stdc++.h>
            int main() {
                std::ios::sync_with_stdio(false);
                std::cin.tie(nullptr);
                int t; std::cin >> t;
                while (t--) {
                    int n; std::cin >> n;
                    long long sum = 0;
                    for (int i = 0, x; i < n; i++) { std::cin >> x; sum += x; }
                    std::cout << sum << '\\n';             // '\\n', not std::endl (which flushes)
                }
            }
            ```

            ```java
            import java.io.*;
            import java.util.*;

            public class Main {
                public static void main(String[] args) throws IOException {
                    BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                    StringBuilder sb = new StringBuilder();
                    int t = Integer.parseInt(br.readLine().trim());
                    while (t-- > 0) {
                        int n = Integer.parseInt(br.readLine().trim());
                        StringTokenizer st = new StringTokenizer(br.readLine());
                        long sum = 0;
                        for (int i = 0; i < n; i++) sum += Long.parseLong(st.nextToken());
                        sb.append(sum).append('\\n');
                    }
                    System.out.print(sb);
                }
            }
            ```

            `Scanner` is convenient but slow for 10⁶ numbers; `BufferedReader` with a tokenizer is the usual fix. In Java, also compare boxed `Integer` values with `.equals`, not `==`.

            Use it when: any timed, auto-graded test, campus drives, hiring challenges and contests.
        """),
        interview=[
            card("How are most online coding assessments scored?",
                 "By the share of hidden test cases each solution passes, sometimes weighted per test and with submission time as a tie-break. Campus drives typically shortlist everyone above a cutoff.",
                 twists=["Why can a brute force be the right submission in an OA but not in a live round?"]),
            card("n ≤ 2·10⁵ and you're coding in Python. Is O(n²) acceptable?",
                 "No. That's 4·10¹⁰ steps; even C++ couldn't finish. You need O(n log n) or O(n), plus fast input reading in Python.",
                 twists=["n ≤ 2000 instead. Now what?"]),
            card("Your Python solution gets TLE only on the biggest tests, and it's O(n). What do you check?",
                 "Input and output speed: calling `input()` or `print()` per line for 10⁶ lines is slow. Read everything with `sys.stdin.buffer.read().split()` and write once with `'\\n'.join`. Then check for hidden O(n) operations like `list.pop(0)`.",
                 twists=["The same code passes in C++. Why might Python still TLE?"]),
            card("Which edge cases do you always try before submitting?",
                 "n = 1 and empty input, all-equal values, sorted and reverse-sorted input, maximum sizes and values (overflow and time), zeros and negatives, the 'no answer' case, and for graphs disconnected parts and 1-indexed nodes.",
                 twists=["Your recursive DFS passes everything except one test with a long chain. What happened?"]),
            card("In Java, two `Integer` counts read from a HashMap are both 1000, but `a == b` is false. Why?",
                 "`==` compares references for boxed objects. Java caches Integer values from −128 to 127, so small values happen to compare equal, larger ones usually don't. Use `.equals` or unbox to `int`.",
                 twists=["Why does the same code pass all the small tests?"], trap=True),
        ],
        checks=[
            predict("""
                import io
                stdin = io.StringIO("2\\n3\\n1 2 3\\n2\\n5 5\\n")
                data = stdin.read().split()
                t, pos, out = int(data[0]), 1, []
                for _ in range(t):
                    n = int(data[pos]); pos += 1
                    out.append(str(sum(map(int, data[pos:pos + n])))); pos += n
                print("\\n".join(out))
                """, ["6\n10", "6 10", "3\n2", "Error: ValueError"], 0,
                    "Token-based reading ignores line breaks, so the same code works however the input is wrapped."),
            concept("n ≤ 2·10⁵, time limit 1 second, Python. Which approach is realistic?",
                    ["O(n log n) with input read in one go", "O(n²) with careful loops", "O(n³) with memoisation", "Any approach; Python is fast enough"], 0,
                    "4·10¹⁰ steps for O(n²) is far beyond any language; Python manages roughly 10⁷ simple steps per second."),
            scenario("An OA has 3 problems in 90 minutes. After 25 minutes on problem 2 you have only a brute-force idea. What do you do?",
                     ["Submit the brute force for partial credit, move to problem 3, return if time remains", "Keep thinking until you find the optimal idea", "Skip to the end and wait", "Rewrite problem 1 to be faster"], 0,
                     "Banking partial points and seeing problem 3 usually scores more than chasing one optimal solution."),
            review("An AI's OA solution passes the first test case but fails later ones in the same input. What's wrong?", """
                import sys
                seen = set()

                def main():
                    data = sys.stdin.read().split()
                    t, pos = int(data[0]), 1
                    for _ in range(t):
                        n = int(data[pos]); pos += 1
                        dup = False
                        for x in data[pos:pos + n]:
                            if x in seen:
                                dup = True
                            seen.add(x)
                        pos += n
                        print("YES" if dup else "NO")

                main()
                """, ["`seen` is global and never cleared, so values leak between test cases", "Reading all input at once is wrong", "`print` should be `sys.stdout.write`", "Nothing is wrong"], 0,
                   "With multiple test cases in one input, every structure must be reset per test. Move `seen = set()` inside the loop."),
            predict("""
                istringstream in("3\\n4 1 9 2 7\\n");
                int t; in >> t;
                vector<int> a;
                for (int i = 0, x; i < 5 && in >> x; i++) a.push_back(x);
                cout << t << " " << *max_element(a.begin(), a.end()) << "\\n";
                """, ["3 9", "3 7", "4 9", "Error: RuntimeError"], 0,
                    "`>>` skips whitespace and newlines alike, so the 5 numbers are read wherever they sit.", lang="cpp"),
            predict("""
                Integer a = 100, b = 100, c = 1000, d = 1000;
                System.out.println((a == b) + " " + (c == d) + " " + c.equals(d));
                """, ["true false true", "true true true", "false false true", "true false false"], 0,
                    "Values −128 to 127 come from Java's Integer cache, so `==` happens to work; 1000 creates two objects. `.equals` compares values.",
                    lang="java"),
            fill("The judge expects the answers on one line separated by spaces. Fill in the print (prints `1 2 3`).", """
                ans = [1, 2, 3]
                ____
                """, ["print(*ans)", "print(ans)", "print(''.join(map(str, ans)))", "print(*ans, sep=',')"], 0,
                 "`print(*ans)` prints the items separated by spaces; `print(ans)` adds brackets and commas.", expect="1 2 3"),
            concept("Which hidden test most often breaks a solution that passed the samples?",
                    ["The smallest case, like n = 1 or an empty string", "A test identical to the sample", "A medium-sized random test", "A test with only positive numbers"], 0,
                    "Samples rarely include extremes. n = 1, empty input and maximum values catch most hidden failures."),
            review("An AI solves 'count connected components' on n ≤ 10⁵ nodes. It crashes on one hidden test. Why?", """
                def components(n, adj):
                    seen = [False] * n
                    def dfs(u):
                        seen[u] = True
                        for v in adj[u]:
                            if not seen[v]:
                                dfs(v)
                    count = 0
                    for u in range(n):
                        if not seen[u]:
                            dfs(u)
                            count += 1
                    return count
                """, ["A long chain makes recursion 10⁵ deep, beyond Python's default limit; use an explicit stack", "The `seen` list is too small", "`count` is incremented in the wrong place", "Nothing is wrong"], 0,
                   "Python's default recursion limit is about 1000. A path graph is the classic hidden test; iterative DFS or BFS avoids it."),
            scenario("Your Python O(n) solution reads 10⁶ lines with `input()` and gets TLE. What's the first fix?",
                     ["Read all input with `sys.stdin.buffer.read().split()` and print once", "Switch to O(log n)", "Add `sys.setrecursionlimit`", "Use more variables"], 0,
                     "Per-line `input()` calls are slow; bulk reading is usually several times faster."),
            order("Put the multi-test-case reader in order (prints `7` then `3`).", [
                "data = '2 3 1 4 2 1 3'.split()",
                "t, pos = int(data[0]), 1",
                "for _ in range(t):",
                "    n = int(data[pos])",
                "    nums = list(map(int, data[pos + 1:pos + 1 + n]))",
                "    pos += 1 + n",
                "    print(sum(nums))",
            ], "Read T, then for each case read n, take the next n tokens, and advance past them.", expect="7\n3"),
            predict("""
                def first_negative(nums):
                    for i, x in enumerate(nums):
                        if x < 0:
                            return i
                    return -1

                print(first_negative([3, 0, 2]), first_negative([-1]), first_negative([]))
                """, ["-1 0 -1", "None 0 None", "-1 0 Error", "0 0 -1"], 0,
                    "Printing exactly what the statement asks for when there's no answer (here −1) is a common hidden test."),
        ],
        hook=hook(
            "A board exam paper: you skim every question first, answer the ones you're sure of, write what you can for the hard ones to collect step marks, and keep ten minutes to revise. OAs are marked the same way, by a machine.",
            "Read limits first, bank partial marks, test the extremes, match the format exactly.",
        ),
    ),
    topic(
        "algo-iv-quant", "What quant firms ask in coding rounds", "mastery", 2, 6, 28,
        covers=[
            "Speed and correctness under tight limits",
            "Probability and expected value in code",
            "Streaming data: running medians, moving averages",
            "Order book style data structures",
            "Optimisation and maths-heavy problems",
            "How preparation differs from FAANG",
            "Exact arithmetic: integer ticks and fractions instead of floats",
        ],
        brief=md("""
            - Trading firms (market makers, HFT, quant funds) hire developers through harder OAs and live rounds where **correct on the first run** matters more than talking style.
            - **Expected value in code:** compute it exactly with DP over states or `Fraction`, using linearity of expectation; simulate only to sanity-check.
            - **Streaming:** running median with two heaps (O(log n) per value); moving average with a deque and a running sum (O(1) per value).
            - **Order book:** sorted price levels (`std::map`, `TreeMap`) with FIFO queues per level, plus an id → order map for O(1) cancels.
            - **Maths-heavy:** number theory, combinatorics, binary search on real values, careful precision.
            - **Prep differs:** more probability, mental maths and C++ depth; fewer "recognise the pattern" mediums.
            - **Trap:** storing prices as floats. Use integer ticks or paise; 0.1 + 0.2 is not 0.3.
        """),
        deep=md("""
            Quant and HFT firms (Jane Street, Optiver, IMC, Citadel Securities, Hudson River Trading, Jump, Tower Research, Graviton, Quadeye, Two Sigma, D. E. Shaw and others) hire software engineers and quant developers alongside researchers and traders. Their coding rounds share the FAANG basics but push in specific directions.

            ### Speed and correctness
            OAs are shorter and harder: two or three problems that would be "hard" elsewhere, sometimes with tight limits that reject an O(n log n) when O(n) exists. Live rounds often ask you to write code that runs correctly the first time, then extend it as the interviewer adds requirements. Many firms let you choose your language, but low-latency roles expect C++ depth: memory layout, move semantics, why `vector` beats `list` for cache locality, avoiding allocation on the hot path. Some firms also run a timed mental-arithmetic test.

            ### Probability and expected value, in code
            Expect puzzles that turn into small programs. Example: roll a die; you may reroll once and keep the second roll. What's the expected value with the best strategy? Reroll when the first roll is below the expected value of a fresh roll (3.5):

            ```python
            from fractions import Fraction as F

            reroll = F(sum(range(1, 7)), 6)                       # 7/2
            ev = sum(max(F(r), reroll) for r in range(1, 7)) / 6
            print(ev)                                             # 17/4
            ```

            Tools that come up again and again:

            - **Linearity of expectation:** E[X + Y] = E[X] + E[Y] even when X and Y are dependent. The expected number of fixed points of a random permutation is n · (1/n) = 1.
            - **DP over states:** expected rolls until a six is E = 1 + (5/6)E, so E = 6. Write E[state] in terms of E[next states] and solve backwards.
            - **Exact answers:** use `Fraction` or integers; print floats only at the end.
            - **Simulation** checks an answer, but never replaces it in an interview.

            ### Streaming data
            Market data arrives one tick at a time, and you can't re-sort history each tick.

            **Running median:** a max-heap holds the lower half and a min-heap the upper half, sizes differing by at most one. Each value costs O(log n); the median is at the tops.

            ```python
            import heapq

            def medians(stream):
                lo, hi, out = [], [], []          # lo is a max-heap (negated)
                for x in stream:
                    heapq.heappush(lo, -x)
                    heapq.heappush(hi, -heapq.heappop(lo))   # largest of lo moves up
                    if len(hi) > len(lo):
                        heapq.heappush(lo, -heapq.heappop(hi))
                    out.append(-lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2)
                return out

            print(medians([5, 15, 1, 3]))         # [5, 10.0, 5, 4.0]
            ```

            ```cpp
            std::vector<double> medians(const std::vector<int>& stream) {
                std::priority_queue<int> lo;                                   // max-heap
                std::priority_queue<int, std::vector<int>, std::greater<>> hi; // min-heap
                std::vector<double> out;
                for (int x : stream) {
                    lo.push(x);
                    hi.push(lo.top()); lo.pop();
                    if (hi.size() > lo.size()) { lo.push(hi.top()); hi.pop(); }
                    out.push_back(lo.size() > hi.size() ? lo.top() : (lo.top() + (double)hi.top()) / 2);
                }
                return out;
            }
            ```

            ```java
            List<Double> medians(int[] stream) {
                PriorityQueue<Integer> lo = new PriorityQueue<>(Comparator.reverseOrder());
                PriorityQueue<Integer> hi = new PriorityQueue<>();
                List<Double> out = new ArrayList<>();
                for (int x : stream) {
                    lo.add(x);
                    hi.add(lo.poll());
                    if (hi.size() > lo.size()) lo.add(hi.poll());
                    out.add(lo.size() > hi.size() ? lo.peek() : (lo.peek() + (double) hi.peek()) / 2);
                }
                return out;
            }
            ```

            **Moving average over the last k ticks:** keep a deque of the window and a running sum; add the new value, subtract the one that falls out. O(1) per tick. A **sliding-window maximum** uses a monotonic deque, also O(1) amortised. An **exponential moving average** needs only the previous value: `ema = a * price + (1 - a) * ema`.

            ### Order books
            An order book holds buy orders (bids) and sell orders (asks) at price levels. The classic design:

            - **Price levels:** bids sorted high → low, asks low → high: `std::map<int, Level, std::greater<>>` and `std::map<int, Level>`, or Java `TreeMap`. Best bid and ask are the first entries, O(1) to read, O(log L) to add a level.
            - **Time priority:** each level is a FIFO queue, so earlier orders at the same price fill first.
            - **Cancels:** a hash map from order id to its location makes cancel O(1) to find instead of scanning levels.
            - **Matching:** an incoming buy at price p fills against asks while the best ask ≤ p, then rests on the book with any leftover quantity.
            - **Prices as integer ticks:** ₹101.25 with a tick of 0.05 is 2025 ticks. Floats make equal prices compare unequal.

            Python has no built-in sorted map; in an interview use a dict of levels plus heaps with lazy deletion, or `bisect` on a sorted list of prices (O(L) insert, fine when there are few levels).

            ### Optimisation and maths
            Expect number theory (modular inverse, gcd), combinatorics (counting paths, ballot-style problems), DP over probabilities, binary search on a real-valued answer (iterate a fixed number of times rather than until two floats are equal), and bit manipulation. Know when floating point lies: compare with a tolerance, or keep everything integral.

            ### How preparation differs from FAANG
            | | FAANG-style | Quant / HFT |
            |---|---|---|
            | problem style | known patterns, medium-hard | fewer templates, more maths and invention |
            | grading | communication + correctness | correctness, speed, rigour |
            | language depth | any language, basics | often C++ internals and performance |
            | extra rounds | system design, behavioural | probability puzzles, mental maths, market sense |
            | practice | pattern lists, mocks | contests, probability books, timed hard sets |

            Use it when: you're applying to trading firms. Build the FAANG base first, then add probability, contests and C++ performance.
        """),
        interview=[
            card("Design a structure that returns the median of all prices seen so far after each new tick.",
                 "Two heaps: a max-heap for the lower half and a min-heap for the upper half, rebalanced so their sizes differ by at most one. Insert is O(log n) and the median is read from the tops in O(1).",
                 twists=["Now the median of only the last k ticks. What changes?", "What if prices are integers in [0, 1000]?"]),
            card("You may roll a die and reroll once, keeping the second result. What's the expected value with the best strategy?",
                 "Reroll when the first roll is 1, 2 or 3 (below 3.5). EV = (4 + 5 + 6)/6 + (3/6)·3.5 = 2.5 + 1.75 = 4.25.",
                 twists=["With two rerolls allowed, what's the threshold for the first roll?"]),
            card("How would you store an order book for fast best-price lookups and cancels?",
                 "Sorted maps of price → FIFO queue of orders (bids descending, asks ascending) for best price and time priority, plus a hash map from order id to its node for O(1) cancels. Store prices as integer ticks.",
                 twists=["Why might a flat array indexed by tick beat a tree map in a real HFT system?"]),
            card("What is the expected number of people who get their own hat back when n hats are handed out at random?",
                 "1, for every n. Each person gets their own hat with probability 1/n, and linearity of expectation adds n of those regardless of dependence.",
                 twists=["Why doesn't the dependence between people matter?"], trap=True),
            card("Why are floating-point prices dangerous in trading code?",
                 "Values like 0.1 aren't exact in binary, so two equal prices can compare unequal and sums drift. Use integer ticks or paise and convert only for display.",
                 twists=["Where is a float still acceptable in such a system?"]),
            card("How does preparing for a quant developer role differ from FAANG prep?",
                 "Same DSA base, plus more probability and expected value, harder and less templated problems under time pressure, and for low-latency roles real C++ performance knowledge. Communication still matters, but correctness and speed weigh more.",
                 twists=["Which FAANG-style round is usually missing at trading firms?"]),
        ],
        checks=[
            predict("""
                from fractions import Fraction as F
                reroll = F(sum(range(1, 7)), 6)
                ev = sum(max(F(r), reroll) for r in range(1, 7)) / 6
                print(ev)
                """, ["17/4", "7/2", "4", "21/4"], 0,
                    "Keep 4, 5, 6; reroll 1, 2, 3 for 3.5. (15 + 3·3.5)/6 = 4.25 = 17/4."),
            predict("""
                import heapq

                def medians(stream):
                    lo, hi, out = [], [], []
                    for x in stream:
                        heapq.heappush(lo, -x)
                        heapq.heappush(hi, -heapq.heappop(lo))
                        if len(hi) > len(lo):
                            heapq.heappush(lo, -heapq.heappop(hi))
                        out.append(-lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2)
                    return out

                print(medians([5, 15, 1, 3]))
                """, ["[5, 10.0, 5, 4.0]", "[5, 10.0, 5, 2.0]", "[5, 15, 5, 3]", "[5, 10, 5, 4]"], 0,
                    "After 1, 3, 5, 15 the halves are {1, 3} and {5, 15}, so the median is (3 + 5)/2 = 4.0."),
            predict("""
                map<int, int, greater<int>> bids{{101, 5}, {100, 3}, {103, 2}};
                map<int, int> asks{{105, 1}, {104, 7}};
                int bestBid = bids.begin()->first, bestAsk = asks.begin()->first;
                cout << bestBid << " " << bestAsk << " " << bestAsk - bestBid << "\\n";
                """, ["103 104 1", "100 105 5", "101 104 3", "103 105 2"], 0,
                    "The bid map is ordered high to low and the ask map low to high, so both best prices are at `begin()`.", lang="cpp"),
            predict("""
                int[] prices = {10, 20, 30, 40};
                int k = 3;
                ArrayDeque<Integer> win = new ArrayDeque<>();
                long sum = 0;
                StringBuilder sb = new StringBuilder();
                for (int p : prices) {
                    win.addLast(p); sum += p;
                    if (win.size() > k) sum -= win.pollFirst();
                    if (win.size() == k) sb.append((double) sum / k).append(" ");
                }
                System.out.println(sb.toString().trim());
                """, ["20.0 30.0", "20 30", "10.0 15.0 20.0 30.0", "25.0"], 0,
                    "Windows (10, 20, 30) and (20, 30, 40) average 20 and 30; each tick is O(1).", lang="java"),
            review("An AI wrote a moving average for a feed of 10⁶ ticks with k = 10⁴. What's the problem?", """
                from collections import deque

                def moving_avgs(ticks, k):
                    win, out = deque(), []
                    for t in ticks:
                        win.append(t)
                        if len(win) > k:
                            win.popleft()
                        if len(win) == k:
                            out.append(sum(win) / k)
                    return out
                """, ["Line 10: `sum(win)` is O(k) per tick, so O(n·k) ≈ 10¹⁰; keep a running sum", "Line 8: `popleft` is O(k)", "It averages the wrong window", "Nothing is wrong"], 0,
                   "The deque operations are O(1), but re-summing the window each tick isn't. Add the new value and subtract the evicted one."),
            review("An AI keeps a running median by sorting after each tick. What's wrong for a live feed?", """
                import bisect

                def running_median(stream):
                    seen, out = [], []
                    for x in stream:
                        seen.append(x)
                        seen.sort()
                        n = len(seen)
                        out.append(seen[n // 2] if n % 2 else (seen[n // 2 - 1] + seen[n // 2]) / 2)
                    return out
                """, ["Sorting every tick is O(n log n) per value; two heaps give O(log n)", "The even-length median is wrong", "`bisect` should replace the heaps", "Nothing is wrong"], 0,
                   "It's correct but O(n² log n) overall. Even `bisect.insort` is O(n) per insert because of shifting; two heaps are the standard answer."),
            concept("Ten guests leave umbrellas and pick one at random each. What's the expected number who get their own?",
                    ["1", "0.1", "10", "It depends on n in a complicated way"], 0,
                    "Each guest has probability 1/10; by linearity of expectation, 10 · 1/10 = 1."),
            scenario("Your backtest compares `price == 101.3` to find fills and misses some trades that clearly happened. What's the likely cause and fix?",
                     ["Float rounding; store prices as integer ticks (or paise) and compare integers", "The exchange data is wrong", "Use `>=` instead", "Sort the prices first"], 0,
                     "Values read from text and computed values can differ in the last bit. Integer ticks make equality exact."),
            fill("Fill in the rebalancing condition so the lower half never has fewer elements than the upper (prints `[1, 1.5, 2]`).", """
                import heapq

                def medians(stream):
                    lo, hi, out = [], [], []
                    for x in stream:
                        heapq.heappush(lo, -x)
                        heapq.heappush(hi, -heapq.heappop(lo))
                        if ____:
                            heapq.heappush(lo, -heapq.heappop(hi))
                        out.append(-lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2)
                    return out

                print(medians([1, 2, 3]))
                """, ["len(hi) > len(lo)", "len(lo) > len(hi)", "len(hi) == len(lo)", "False"], 0,
                 "Every value passes through `lo` into `hi`, so `hi` can grow too big; moving one back keeps `lo` the same size or one larger.", expect="[1, 1.5, 2]"),
            predict("""
                from fractions import Fraction
                total = sum(max(a, b) for a in range(1, 7) for b in range(1, 7))
                print(Fraction(total, 36))
                """, ["161/36", "7/2", "91/36", "4"], 0,
                    "Max = k happens in 2k − 1 of 36 outcomes; Σ k(2k − 1) = 161. Exact fractions avoid float noise."),
            concept("Which is the biggest difference between quant-firm and FAANG coding preparation?",
                    ["More probability, maths and speed on less templated problems", "Quant firms never ask data structures", "FAANG asks harder problems", "Quant firms don't care about correctness"], 0,
                    "The DSA base is shared; quant rounds add probability, maths and stricter correctness under time."),
            order("Put the O(1)-per-tick moving average in order (prints `[20.0, 30.0]`).", [
                "from collections import deque",
                "win, total, out = deque(), 0, []",
                "for p in [10, 20, 30, 40]:",
                "    win.append(p); total += p",
                "    if len(win) > 3: total -= win.popleft()",
                "    if len(win) == 3: out.append(total / 3)",
                "print(out)",
            ], "Add the new tick, evict the oldest when the window is too big, then record the average of a full window.", expect="[20.0, 30.0]"),
        ],
        hook=hook(
            "A busy sabzi mandi at dawn: buyers shout bids, sellers shout asks, and the deal happens where the highest bid meets the lowest ask. Quant coding is building that mandi so it never loses an order and never miscounts a paisa.",
            "Exact numbers, streaming structures, expected value by states: correct first, then fast.",
        ),
    ),
    topic(
        "algo-iv-mock", "A full mock round, minute by minute", "interview", 3, 5, 25,
        covers=[
            "The first five minutes: clarify and plan",
            "Brute force, then the better idea",
            "Coding cleanly with good names",
            "Testing and fixing bugs aloud",
            "Complexity and follow-up questions",
            "A scoring rubric to self-review",
            "Questions to ask the interviewer at the end",
        ],
        brief=md("""
            - **0-5 min, clarify:** restate, ask about size, value ranges, empty input and output format, agree on one example.
            - **5-12 min, plan:** say the brute force and its cost, find the repeated work, propose the better idea and its complexity, get a nod before coding.
            - **12-27 min, code:** clear names (`window_total`, not `s`), small helpers, comments only where the logic is subtle.
            - **27-35 min, test aloud:** dry-run the example, then edge cases; fix bugs out loud.
            - **35-42 min, follow-ups:** complexity, then the twist the interviewer adds (negative values, a stream, return the indices).
            - **42-45 min:** ask a real question about the team or the work.
            - **Self-review** each mock on a rubric: understanding, approach, code, testing, communication, complexity.
            - **Trap:** spending 15 minutes polishing code and leaving no time to test.
        """),
        deep=md("""
            Here is a 45-minute round played out on an original problem, the way a strong candidate runs it. Use it as a script for your own mocks.

            **Problem:** A payments app shows a user's UPI payments for the day in time order, as amounts in rupees. Given a budget B, return the length of the longest run of consecutive payments whose total is at most B.

            ### Minutes 0-5: clarify and plan
            > "Let me restate: consecutive payments, total ≤ B, return the longest length. A few questions. Are amounts always positive, or can refunds appear as negatives? How many payments, and how large? If no payment fits, do I return 0? Empty list possible?"

            Interviewer: positive integers, up to 10⁵ payments of up to ₹10⁵ each, return 0 if none fit, empty is possible.

            > "Then a total can reach 10¹⁰, so in C++ or Java I'll use 64-bit sums. Example: `[200, 500, 100, 300, 900, 50]` with B = 900 gives 3, from 200 + 500 + 100 or 500 + 100 + 300."

            ### Minutes 5-12: brute force, then the better idea
            > "Brute force: from every start, extend while the total stays ≤ B. That's O(n²), 10¹⁰ steps at worst, too slow. The waste is re-adding the same middle payments for each start. Because amounts are positive, extending a run only increases its total and dropping from the left only decreases it. So a sliding window works: grow on the right, shrink from the left while over budget. Each payment enters and leaves once: O(n) time, O(1) space. Shall I code that?"

            ### Minutes 12-27: code it cleanly
            ```python
            def longest_within(amounts, budget):
                best = window_total = left = 0
                for right, amount in enumerate(amounts):
                    window_total += amount
                    while window_total > budget:          # shrink until valid
                        window_total -= amounts[left]
                        left += 1
                    best = max(best, right - left + 1)
                return best
            ```

            ```cpp
            int longestWithin(const std::vector<int>& amounts, long long budget) {
                int best = 0, left = 0;
                long long windowTotal = 0;                    // up to 1e10: needs 64 bits
                for (int right = 0; right < (int)amounts.size(); right++) {
                    windowTotal += amounts[right];
                    while (windowTotal > budget) windowTotal -= amounts[left++];
                    best = std::max(best, right - left + 1);
                }
                return best;
            }
            ```

            ```java
            int longestWithin(int[] amounts, long budget) {
                int best = 0, left = 0;
                long windowTotal = 0;                         // up to 1e10: needs 64 bits
                for (int right = 0; right < amounts.length; right++) {
                    windowTotal += amounts[right];
                    while (windowTotal > budget) windowTotal -= amounts[left++];
                    best = Math.max(best, right - left + 1);
                }
                return best;
            }
            ```

            Narrate only decisions: "the while loop restores the invariant that the window is within budget", "when one payment alone exceeds B the window empties, `left` becomes `right + 1` and the length is 0, which is what we want".

            ### Minutes 27-35: test aloud and fix
            Trace the example with a small table:

            | right | amount | total after shrink | left | best |
            |---|---|---|---|---|
            | 0 | 200 | 200 | 0 | 1 |
            | 1 | 500 | 700 | 0 | 2 |
            | 2 | 100 | 800 | 0 | 3 |
            | 3 | 300 | 900 | 1 | 3 |
            | 4 | 900 | 900 | 4 | 3 |
            | 5 | 50 | 950 → 50 | 5 | 3 |

            At right = 5 the total 950 is over budget, so 900 drops out and left = 5. Then edge cases aloud: empty list → loop doesn't run, returns 0. Every amount > B → each step empties the window, returns 0. B larger than the sum of everything → returns n. If you find a bug here, say it and fix it; that's part of the score.

            ### Minutes 35-42: complexity and follow-ups
            > "O(n) time: `left` and `right` each move at most n times. O(1) extra space."

            Typical follow-ups and strong answers:

            - **"Refunds appear as negative amounts."** The window breaks: shrinking no longer lowers the total. Use prefix sums P: for each end j we want the earliest i with P[i] ≥ P[j] − B. Prefix maxima are non-decreasing, so binary search over them gives O(n log n).
            - **"Payments arrive as a live stream."** The same window works online with a deque holding the current run; memory is the window size.
            - **"Return the actual payments, not the length."** Record `left` and `right` whenever `best` improves.
            - **"Count how many runs fit the budget."** For each right, every start from `left` to `right` works: add `right - left + 1`.

            ### Minutes 42-45: your questions
            Ask something you actually want to know: what the team is building, how code review works, what a new graduate's first three months look like.

            ### Self-review rubric
            Score each mock from 1 (weak) to 4 (strong), and practise the lowest row next time.

            | Area | 4 looks like |
            |---|---|
            | Understanding | asked the questions that changed the solution; agreed an example |
            | Approach | brute force stated, waste found, better idea justified before coding |
            | Code | correct, readable names, no dead code, handled overflow |
            | Testing | traced real code, tried edge cases, fixed bugs aloud |
            | Communication | decisions explained, silences announced, took hints quickly |
            | Complexity | correct time and space with the reason; handled follow-ups |

            Rough reading: mostly 4s is a hire at most companies; any 1 is a likely reject, whatever the rest says. Most candidates lose points in testing, not in the idea.

            Use it when: running mocks with a friend, or alone with a timer and a voice recorder.
        """),
        interview=[
            card("Walk me through how you'd use the first five minutes of this round.",
                 "Restate the problem, ask the questions that change the solution (size, value ranges, empty input, output format, negatives), agree on an example, and only then outline the approach.",
                 twists=["The interviewer answers 'your choice' to every question. What do you do?"]),
            card("Why does the sliding window work for 'longest run of payments within budget'?",
                 "All amounts are positive, so adding on the right only raises the total and removing on the left only lowers it. That monotonicity lets each pointer move forward only, giving O(n).",
                 twists=["Which single change to the input breaks this argument?"]),
            card("Refunds can now be negative. How do you find the longest run within budget?",
                 "Use prefix sums: a run (i, j] fits if P[i] ≥ P[j] − B. Keep the running prefix maxima, which never decrease, and binary-search the earliest index reaching P[j] − B for each j: O(n log n).",
                 twists=["Why is the earliest such i the right one to pick?"], trap=True),
            card("How do you self-review a mock interview?",
                 "Score understanding, approach, code, testing, communication and complexity from 1 to 4, write down the moments that cost points, and make the lowest row next week's focus.",
                 twists=["Your idea and code were perfect but you weren't hired. Which rows were probably low?"]),
            card("What should you ask the interviewer at the end?",
                 "A genuine question about the team, the work or how engineers grow there. It shows interest and gives you information; avoid salary or anything you could have read on the careers page.",
                 twists=["Is 'no questions' ever a good answer?"]),
        ],
        checks=[
            predict("""
                def longest_within(amounts, budget):
                    best = window_total = left = 0
                    for right, amount in enumerate(amounts):
                        window_total += amount
                        while window_total > budget:
                            window_total -= amounts[left]
                            left += 1
                        best = max(best, right - left + 1)
                    return best

                print(longest_within([200, 500, 100, 300, 900, 50], 900), longest_within([], 5), longest_within([7, 8], 5))
                """, ["3 0 0", "4 0 0", "3 0 1", "3 Error 0"], 0,
                    "Two runs of length 3 fit ₹900; the empty list and amounts all over budget both give 0."),
            predict("""
                vector<int> amounts{100000, 100000, 100000};
                long long budget = 250000, total = 0;
                int best = 0, left = 0;
                for (int right = 0; right < (int)amounts.size(); right++) {
                    total += amounts[right];
                    while (total > budget) total -= amounts[left++];
                    best = max(best, right - left + 1);
                }
                cout << best << "\\n";
                """, ["2", "3", "1", "0"], 0,
                    "Three payments total 3·10⁵ > 2.5·10⁵, so the best run is 2. The `long long` total is what keeps larger inputs safe.", lang="cpp"),
            predict("""
                int[] amounts = {50, 50, 50, 50};
                long budget = 1000, total = 0;
                int best = 0, left = 0, runs = 0;
                for (int right = 0; right < amounts.length; right++) {
                    total += amounts[right];
                    while (total > budget) total -= amounts[left++];
                    best = Math.max(best, right - left + 1);
                    runs += right - left + 1;
                }
                System.out.println(best + " " + runs);
                """, ["4 10", "4 4", "4 16", "1 10"], 0,
                    "The whole list fits, so best is 4. Counting `right − left + 1` per step gives 1 + 2 + 3 + 4 = 10 runs that fit: the 'count' follow-up.", lang="java"),
            review("An AI coded the mock problem. Which input shows the bug?", """
                def longest_within(amounts, budget):
                    best = total = left = 0
                    for right, amt in enumerate(amounts):
                        total += amt
                        best = max(best, right - left + 1)
                        while total > budget:
                            total -= amounts[left]
                            left += 1
                    return best
                """, ["[1, 1, 9] with budget 2: returns 3 instead of 2", "[] with budget 5", "[1, 2] with budget 10", "Nothing is wrong"], 0,
                   "`best` is updated before the window is shrunk, so an over-budget window gets counted. Update it after the while loop."),
            scenario("Minute 2. The interviewer has read the problem aloud. What's the strongest next sentence?",
                     ["'Can amounts be negative, how many payments are there, and should I return 0 when none fit?'", "'I'll use dynamic programming.'", "'Let me start coding.'", "'Is this a sliding window problem?'"], 0,
                     "Clarifying the facts that decide the approach comes before naming any technique."),
            concept("Why is the sliding window correct for the positive-amounts version?",
                    ["Adding a payment only raises the total and removing one only lowers it", "Because the list is sorted", "Because the budget is an integer", "Because n is at most 10⁵"], 0,
                    "That monotonic behaviour lets both pointers move only forward."),
            concept("Follow-up: refunds can be negative. Which approach still works?",
                    ["Prefix sums with binary search over prefix maxima, O(n log n)", "The same sliding window", "Sorting the amounts first", "A max-heap of amounts"], 0,
                    "With negatives the window's shrink rule fails; prefix sums turn 'run total ≤ B' into a comparison between two prefixes."),
            fill("Fill in the loop condition that restores the invariant (prints `3`).", """
                def longest_within(amounts, budget):
                    best = total = left = 0
                    for right, amt in enumerate(amounts):
                        total += amt
                        while ____:
                            total -= amounts[left]
                            left += 1
                        best = max(best, right - left + 1)
                    return best

                print(longest_within([1, 2, 3, 9], 6))
                """, ["total > budget", "total >= budget", "left < right", "total < budget"], 0,
                 "Shrink only while over budget; a total equal to the budget is allowed, so [1, 2, 3] fits exactly.", expect="3"),
            order("Put the phases of a 45-minute round in order.", [
                "a = 'clarify and agree an example'",
                "b = 'brute force, waste, better idea'",
                "c = 'code with clear names'",
                "d = 'test aloud and fix bugs'",
                "e = 'complexity and follow-ups'",
                "f = 'your questions for them'",
                "print('clarify, plan, code, test, follow-ups, questions')",
            ], "Understanding and plan first, then code, then testing; follow-ups and your questions close the round.",
                  expect="clarify, plan, code, test, follow-ups, questions"),
            scenario("Follow-up: 'payments now arrive one at a time from a live feed; report the longest run so far after each one.' What changes?",
                     ["Nothing fundamental: keep the window in a deque and update after each payment", "You must re-sort all payments each time", "Switch to DP over all pairs", "It becomes impossible to answer online"], 0,
                     "The window only ever looks at the newest payment and drops the oldest, so it already works online."),
            concept("In self-review your rows read: understanding 4, approach 4, code 3, testing 1, communication 3, complexity 4. What should you practise next?",
                    ["Dry-running your code and edge cases aloud before saying done", "More hard DP problems", "Faster typing", "Nothing; the average is above 3"], 0,
                    "One weak row can sink a round. Testing is the most common weak row and the cheapest to fix."),
            predict("""
                def best_run(amounts, budget):
                    best, total, left, span = 0, 0, 0, (0, -1)
                    for right, amt in enumerate(amounts):
                        total += amt
                        while total > budget:
                            total -= amounts[left]
                            left += 1
                        if right - left + 1 > best:
                            best, span = right - left + 1, (left, right)
                    return amounts[span[0]:span[1] + 1]

                print(best_run([300, 700, 100, 50, 900], 900))
                """, ["[700, 100, 50]", "[300, 700]", "[100, 50]", "[900]"], 0,
                    "Recording the span when `best` improves answers the 'return the payments' follow-up; 700 + 100 + 50 = 850 is the first length-3 run within ₹900."),
        ],
        hook=hook(
            "A cricket net session before a match: the bowling machine is set to match speed, you face a fixed number of overs, and the coach marks every shot. A mock interview is the same rehearsal, with a scoresheet, before the real game.",
            "Clarify, plan, code, test aloud, follow up, ask: then score yourself honestly.",
        ),
    ),
]

MEDIA = {
    "algo-iv-patterns": [
        diagram(
            "From problem shape to pattern",
            "The wording suggests a shortlist, the constraints pick one, and a tiny example tries to break the choice before you code.",
            [
                box("read", "read the problem", 0, 2, "restate, clarify", "name"),
                box("sorted", "sorted / search?", 1, 0, "two pointers, bin. search", "plain"),
                box("block", "contiguous block?", 1, 1, "window or prefix sums", "plain"),
                box("topk", "top k / all combos?", 1, 2, "heap / backtracking", "plain"),
                box("graph", "graph-shaped?", 1, 3, "BFS, topo sort, union-find", "plain"),
                box("best", "best over choices?", 1, 4, "DP, or greedy + proof", "plain"),
                box("limits", "check constraints", 3, 2, "n decides the budget", "accent"),
                box("tiny", "try a tiny example", 4, 2, "try to break the choice", "object"),
            ],
            [
                arrow("read", "sorted"), arrow("read", "block"), arrow("read", "topk"), arrow("read", "graph"), arrow("read", "best"),
                arrow("sorted", "limits"), arrow("block", "limits"), arrow("topk", "limits"), arrow("graph", "limits"), arrow("best", "limits"),
                arrow("limits", "tiny"),
            ],
        ),
    ],
    "algo-iv-oa": [
        diagram(
            "Spending 90 minutes on three problems",
            "Rank first, bank sure points, timebox the rest, and keep the last minutes for the problem closest to full marks.",
            [
                box("read", "read all problems", 0, 0, "5 min, rank by certainty", "accent"),
                box("sure", "solve the surest", 1, 0, "test edge cases, submit", "object"),
                box("next", "next problem", 2, 0, "time box ~25 min", "plain"),
                box("partial", "box ran out?", 2, 1, "submit brute force", "muted"),
                box("last", "last problem", 3, 0, "same rule", "plain"),
                box("back", "final 10 min", 3, 1, "improve the closest one", "accent"),
            ],
            [arrow("read", "sure"), arrow("sure", "next"), arrow("next", "partial", dashed=True), arrow("next", "last"),
             arrow("partial", "last"), arrow("last", "back")],
        ),
    ],
    "algo-iv-quant": [
        diagram(
            "Running median with two heaps",
            "Every new tick goes into the lower half, its largest value moves up, and the halves are rebalanced. The median sits at the two tops.",
            [
                box("x", "new tick x", 1, 0, "O(log n) per tick", "name"),
                box("lo", "lower half", 0, 1, "max-heap, top = 3", "object"),
                box("hi", "upper half", 2, 1, "min-heap, top = 5", "object"),
                box("med", "median", 1, 2, "(3 + 5) / 2 = 4.0", "accent"),
            ],
            [arrow("x", "lo", "push"), arrow("lo", "hi", "move largest"), arrow("hi", "lo", "if hi is bigger", dashed=True),
             arrow("lo", "med"), arrow("hi", "med")],
        ),
        diagram(
            "An order book",
            "Asks sorted low to high, bids high to low, each level a FIFO queue. A buy at 104 fills against the best ask; a hash map finds any order for cancel in O(1).",
            [
                box("a105", "ask 105 × 1", 2, 0, None, "muted"),
                box("a104", "ask 104 × 7", 2, 1, "best ask", "accent"),
                box("b103", "bid 103 × 2", 2, 2, "best bid", "accent"),
                box("b101", "bid 101 × 5", 2, 3, None, "muted"),
                box("b100", "bid 100 × 3", 2, 4, None, "muted"),
                box("buy", "incoming buy 104 × 3", 0, 1, "price in integer ticks", "name"),
                box("ids", "order id → node", 4, 2, "O(1) cancel", "object"),
            ],
            [arrow("buy", "a104", "fills 3"), arrow("ids", "b103", dashed=True), arrow("ids", "b101", dashed=True)],
        ),
    ],
    "algo-iv-mock": [
        diagram(
            "A 45-minute coding round",
            "Rough timings for one problem. Testing gets its own slot; it's where most candidates lose points.",
            [
                box("clar", "0-5 clarify", 0, 0, "questions + one example", "accent"),
                box("plan", "5-12 plan", 1, 0, "brute force → better idea", "plain"),
                box("code", "12-27 code", 2, 0, "clear names, helpers", "object"),
                box("test", "27-35 test aloud", 3, 0, "trace, edge cases, fix", "accent"),
                box("follow", "35-42 follow-ups", 3, 1, "complexity, twists", "plain"),
                box("ask", "42-45 your questions", 3, 2, "team, work, growth", "muted"),
            ],
            [arrow("clar", "plan"), arrow("plan", "code"), arrow("code", "test"), arrow("test", "follow"), arrow("follow", "ask")],
        ),
    ],
}
