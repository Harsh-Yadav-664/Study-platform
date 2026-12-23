from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 6,
    "id": "algo-rec",
    "title": "Recursion and backtracking",
    "goal": "Write recursive solutions confidently and explore choices with backtracking.",
}

TOPICS = [
    # ------------------------------------------------------------------ recursion basics
    topic(
        "algo-rec-basics", "Recursion and the call stack", "core", 3, 4, 20,
        covers=[
            "Base case and recursive case",
            "Tracing recursion with the call stack and a call tree",
            "Recursion vs iteration, and converting one to the other",
            "Tail recursion and language limits (Python, Java, C++)",
            "Divide and conquer as a recursion shape",
            "Memoisation preview: caching repeated calls",
            "The leap of faith: trust the smaller call",
        ],
        brief=md("""
            - A **base case** answers directly; a **recursive case** calls itself on a smaller input. Every call must move toward a base case.
            - Each call gets its own **stack frame**. Frames pop in reverse, so code *after* the recursive call runs on the way back.
            - Trace with a call tree: `fact(3)` → `3 * fact(2)` → ... → `fact(0) = 1`.
            - Any recursion can become a loop with an explicit stack. Recursion suits trees and choices; loops suit long chains.
            - **Tail recursion** (the call is the last action) can become a loop, but Python and Java never do it; C++ only may.
            - Python stops near 1000 frames by default; Java and C++ overflow around 10⁴-10⁵.
            - **Divide and conquer** splits into smaller copies; **memoisation** caches repeated calls (Fibonacci: O(2ⁿ) → O(n)).
            - **Trap:** a base case the input can jump over (`n == 0` while `n -= 2` from an odd number) recurses forever.
        """),
        deep=md("""
            ### Two parts, every time
            Write the base case first, then the recursive case that shrinks the problem. To check it, ask two questions: does every input eventually reach a base case, and is the answer right if the smaller call is right?

            That second question is the **leap of faith**. Don't trace the whole tree in your head. Assume `solve(smaller)` already works and ask only how to build the answer for this size from it. This is exactly induction from maths: base case plus inductive step.

            ### What the machine does
            A call pushes a frame on the call stack; a return pops it. For `fact(3)`:

            ```text
            fact(3)  waits for fact(2)
              fact(2)  waits for fact(1)
                fact(1)  waits for fact(0)
                  fact(0) returns 1          <- base case, deepest frame
                fact(1) returns 1 * 1 = 1
              fact(2) returns 2 * 1 = 2
            fact(3) returns 3 * 2 = 6
            ```

            Code before the recursive call runs going down; code after it runs coming back up. That is why printing before the call gives 3 2 1 and printing after gives 1 2 3.

            ### A worked example in three languages
            Check whether a string is a palindrome by comparing the ends and recursing on the middle. Pass indices instead of slicing, so nothing is copied:

            ```python
            def is_pal(s, lo, hi):
                if lo >= hi:                 # 0 or 1 chars left
                    return True
                if s[lo] != s[hi]:
                    return False
                return is_pal(s, lo + 1, hi - 1)

            print(is_pal("malayalam", 0, 8))   # True
            ```

            ```cpp
            bool isPal(const std::string& s, int lo, int hi) {
                if (lo >= hi) return true;
                if (s[lo] != s[hi]) return false;
                return isPal(s, lo + 1, hi - 1);
            }
            ```

            ```java
            static boolean isPal(String s, int lo, int hi) {
                if (lo >= hi) return true;
                if (s.charAt(lo) != s.charAt(hi)) return false;
                return isPal(s, lo + 1, hi - 1);
            }
            ```

            O(n) time, O(n) stack depth. Passing `s[1:-1]` instead would copy the string at every level and make it O(n²).

            ### Recursion vs iteration
            | | recursion | loop |
            |---|---|---|
            | fits | trees, graphs, choices, divide and conquer | linear scans, long chains |
            | extra space | O(depth) stack | O(1), or an explicit stack |
            | risk | stack overflow on deep inputs | more bookkeeping code |

            To convert, keep what each frame would have held on your own stack. Tree DFS becomes `stack = [root]; while stack: node = stack.pop(); ...`. Interviewers like to ask "now do it without recursion".

            ### Tail recursion and limits
            A call is in **tail position** when nothing happens after it returns. `return is_pal(s, lo + 1, hi - 1)` is a tail call; `return n * fact(n - 1)` is not, because the multiply waits. Languages like Scheme guarantee tail calls reuse the frame. CPython deliberately does not (it keeps full tracebacks), the JVM does not, and C++ compilers may turn it into a loop with optimisation on but the standard promises nothing. So in all three interview languages, treat recursion depth as real stack use.

            Python raises `RecursionError` past `sys.getrecursionlimit()` (1000 by default). Raising the limit helps a little, but very deep recursion can still crash the interpreter; an explicit stack is the safe fix. Java throws `StackOverflowError` (an `Error`, not an `Exception`), and C++ simply crashes.

            ### Two shapes you'll meet next
            **Divide and conquer** makes several calls on parts of the input and combines them: merge sort splits in half, sorts each half and merges. **Memoisation** helps when the same call repeats. Naive Fibonacci recomputes `fib(3)` many times; caching each answer makes it O(n):

            ```python
            from functools import cache

            @cache
            def fib(n):
                return n if n < 2 else fib(n - 1) + fib(n - 2)
            print(fib(90))   # 2880067194370816120, instant
            ```

            Memoisation is the top-down half of dynamic programming, covered in its own stage.

            Use it when: the problem is defined in terms of smaller copies of itself (trees, nested structures, choices), and the depth stays in the hundreds or low thousands.
        """),
        interview=[
            card("What makes a recursive function correct?",
                 "A base case that answers without recursing, a recursive case that always moves toward a base case, and a correct way to build this answer from the smaller answers. Proving it is induction: base case plus step.",
                 twists=["Write `count_down(n)` that steps by 2. Which inputs never terminate, and how do you fix the base case?"]),
            card("Does Python optimise tail recursion?",
                 "No. CPython never eliminates tail calls, by design, so every call uses a frame and deep recursion hits the 1000-frame default limit. Java's JVM doesn't either; C++ compilers may at higher optimisation levels but it isn't guaranteed.",
                 twists=["Is `return n * fact(n - 1)` a tail call?", "Your Java recursion works for 10³ but throws on 10⁶. What is thrown, and is it an Exception?"], trap=True),
            card("Convert a recursive tree traversal to an iterative one.",
                 "Use an explicit stack: push the root, then loop: pop a node, process it, push its children (right first if you want left processed first). The stack holds what the call frames would have held.",
                 twists=["Which traversal order is hardest to do iteratively, and why?"]),
            card("What is the space complexity of a recursive function?",
                 "At least O(maximum depth) for the call stack, plus whatever each frame allocates. A recursive linked-list walk is O(n) space even though it allocates nothing.",
                 twists=["Recursive binary search vs iterative binary search: same time, different space. What are they?"]),
            card("What does memoisation change about naive Fibonacci?",
                 "Each `fib(k)` is computed once and then read from the cache, so the call tree collapses from about 1.6ⁿ nodes to n distinct calls: O(n) time and O(n) space.",
                 twists=["Can you get O(1) space? What do you give up?"]),
        ],
        checks=[
            predict("""
                def show(n):
                    if n == 0:
                        return
                    print(n, end=" ")
                    show(n - 1)
                    print(n, end=" ")
                show(3)
                """, ["3 2 1 1 2 3", "3 2 1 3 2 1", "1 2 3 3 2 1", "3 2 1"], 0,
                    "The first print runs going down the stack, the second runs on the way back up, in reverse order."),
            predict("""
                def total(n):
                    if n == 0:
                        return 0
                    total(n - 1) + n
                print(total(3))
                """, ["Error: TypeError", "6", "None", "0"], 0,
                    "The recursive case never returns its value, so total(1) returns None and total(2) then tries None + 2. A missing `return` in the recursive case is a classic bug."),
            predict("""
                def down(n):
                    if n == 0:
                        return "done"
                    return down(n - 2)
                print(down(6))
                print(down(5))
                """, ["done\nError: RecursionError", "done\ndone", "Error: RecursionError", "done\nNone"], 0,
                    "From 5 the values go 3, 1, -1, ... and skip 0 forever. Use `n <= 0` as the base case."),
            concept("Which of these is a tail call?",
                    ["`return search(arr, lo, mid - 1, x)`", "`return n * fact(n - 1)`", "`return 1 + depth(node.left)`", "`return fib(n - 1) + fib(n - 2)`"], 0,
                    "Nothing happens after `search` returns; the others still multiply or add after the call."),
            review("An AI wrote this to sum a list recursively. What's the real problem for a list of 10⁵ numbers?", """
                def rsum(a):
                    if not a:
                        return 0
                    return a[0] + rsum(a[1:])
                """, ["It copies the list every call (O(n²)) and needs 10⁵ frames, past Python's limit", "Line 2: the base case is wrong for an empty list",
                      "Line 4: `a[0]` fails on the last call", "Nothing is wrong"], 0,
                     "Slicing copies n-1, n-2, ... elements, and the depth is n. Use a loop (or `sum`) here; recursion fits trees, not long chains."),
            review("An AI wrote this to count how many times a digit d appears in n. What's wrong?", """
                def count_digit(n, d):
                    if n < 10:
                        return 1 if n == d else 0
                    last = n % 10
                    return count_digit(n // 10, d) + (last == d)
                """, ["Nothing is wrong: `(last == d)` adds 1 or 0", "Line 2: the base case misses n = 0", "Line 5: `(last == d)` can't be added to an int",
                      "Line 4: should be `n // 10`"], 0,
                     "In Python `True` and `False` add as 1 and 0, and `n < 10` covers 0 too. Sometimes the AI code is fine."),
            predict("""
                #include <iostream>
                int depth = 0;
                int digits(int n) {
                    depth++;
                    if (n < 10) return 1;
                    return 1 + digits(n / 10);
                }
                int main() {
                    std::cout << digits(907150) << " " << depth << "\\n";
                }
                """, ["6 6", "6 5", "5 6", "7 6"], 0,
                    "Six digits need six calls: 907150, 90715, 9071, 907, 90, 9.", lang="cpp"),
            predict("""
                public class Main {
                    static int calls = 0;
                    static long power(long b, int e) {
                        calls++;
                        if (e == 0) return 1;
                        return b * power(b, e - 1);
                    }
                    public static void main(String[] args) {
                        System.out.println(power(2, 10) + " " + calls);
                    }
                }
                """, ["1024 11", "1024 10", "2048 11", "512 10"], 0,
                    "Exponents 10 down to 0 make 11 calls. This linear recursion is O(e); halving the exponent makes it O(log e).", lang="java"),
            fill("Fill in the base case so this prints `15` for the sum 1 + 2 + 3 + 4 + 5.", """
                def tri(n):
                    if ____:
                        return 0
                    return n + tri(n - 1)
                print(tri(5))
                """, ["n == 0", "n == 1", "n == 2", "n == 5"], 0,
                 "Returning 0 at `n == 1` loses the 1 (prints 14), at `n == 2` loses 2 and 1 (12), and at `n == 5` stops at once (0).", expect="15"),
            scenario("A product team's comment thread can nest replies 50,000 levels deep (bots). Your recursive renderer crashes in production. What's the right fix?",
                     ["Rewrite the walk with an explicit stack so depth doesn't use the call stack", "Call sys.setrecursionlimit(10**9)",
                      "Add memoisation", "Catch RecursionError and return an empty page"], 0,
                     "Raising the limit can crash the interpreter itself. An explicit stack makes the depth just heap memory."),
            order("Put the lines in order: an iterative version of recursive tree size that prints `4`.", [
                "tree = {1: [2, 3], 2: [4], 3: [], 4: []}",
                "stack, count = [1], 0",
                "while stack:",
                "    node = stack.pop()",
                "    count += 1",
                "    stack.extend(tree[node])",
                "print(count)",
            ], "The list `stack` replaces the call stack: pop a node, count it, push its children.", expect="4"),
            concept("Naive recursive `fib(n)` takes about 1.6ⁿ calls. With memoisation, how many distinct calls run for `fib(n)`?",
                    ["n + 1", "2ⁿ", "n²", "log n"], 0,
                    "Each of fib(0)..fib(n) is computed once; every other call is a cache hit."),
        ],
        hook=hook(
            "Recursion is a queue at a railway ticket counter where each person asks the one ahead, 'what number are you?' Nobody knows until the front person says '1'. Then the answers flow back down the line, each adding one.",
            "Base case first, shrink every call, trust the smaller call, and watch the depth.",
        ),
    ),
    # ------------------------------------------------------------------ backtracking
    topic(
        "algo-rec-backtracking", "Backtracking: subsets, permutations, combinations", "interview", 3, 5, 28,
        covers=[
            "The choose-explore-unchoose template",
            "Subsets and the power set (include/exclude and loop-from-start forms)",
            "Permutations with and without duplicates",
            "Combination sum: reuse allowed vs each element once",
            "Pruning the search",
            "Complexity of backtracking: branches^depth times work per leaf",
            "Recording a copy of the path, not the path itself",
        ],
        brief=md("""
            - **Backtracking** builds an answer one choice at a time and undoes each choice after exploring it: **choose, explore, unchoose**.
            - **Subsets:** each element is in or out, so 2ⁿ subsets and O(n·2ⁿ) to output them all.
            - **Permutations:** fill the next slot with any unused element (a `used` array); n! orderings, O(n·n!) to output.
            - **Duplicates in the input:** sort, then skip an equal value at the same depth: `i > start and a[i] == a[i-1]`.
            - **Combination sum:** recurse with the same index `i` when reuse is allowed, `i + 1` when each item is used once.
            - **Pruning:** cut a branch the moment it can't succeed, for example when sorted candidates already exceed the remaining target.
            - Save a **copy** of the path: `path[:]`, `res.push_back(path)` in C++ (copies), `new ArrayList<>(path)` in Java.
            - **Trap:** `res.append(path)` stores the same list every time; after all the pops, every saved result is empty.
        """),
        deep=md("""
            ### The template
            Backtracking is a depth-first walk over a tree of choices. Each node is a partial answer; each edge is one choice. The code is nearly always the same shape:

            ```python
            def subsets(nums):
                res, path = [], []
                def dfs(start):
                    res.append(path[:])              # record a copy
                    for i in range(start, len(nums)):
                        path.append(nums[i])         # choose
                        dfs(i + 1)                   # explore
                        path.pop()                   # unchoose
                dfs(0)
                return res

            print(subsets([1, 2, 3]))
            # [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
            ```

            ```cpp
            void dfs(const std::vector<int>& nums, int start, std::vector<int>& path,
                     std::vector<std::vector<int>>& res) {
                res.push_back(path);                 // push_back copies the vector
                for (int i = start; i < (int)nums.size(); i++) {
                    path.push_back(nums[i]);
                    dfs(nums, i + 1, path, res);
                    path.pop_back();
                }
            }
            ```

            ```java
            static void dfs(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
                res.add(new ArrayList<>(path));      // copy, or every entry is the same list
                for (int i = start; i < nums.length; i++) {
                    path.add(nums[i]);
                    dfs(nums, i + 1, path, res);
                    path.remove(path.size() - 1);    // remove(int index), not remove(Object)
                }
            }
            ```

            One shared `path` that grows and shrinks is cheaper than building a new list per call; the price is remembering to undo and to copy.

            ### Subsets: two equivalent trees
            The loop-from-start form above records at every node. The **include/exclude** form makes a binary decision per index and records only at the leaves (`i == n`). Both give 2ⁿ subsets. For n ≤ 20 you can also loop a bitmask from 0 to 2ⁿ − 1, where bit i means "take item i".

            ### Permutations
            Order matters, so every slot may use any element not yet used:

            ```python
            def perms(a):
                a.sort()
                res, path, used = [], [], [False] * len(a)
                def dfs():
                    if len(path) == len(a):
                        res.append(path[:]); return
                    for i in range(len(a)):
                        if used[i] or (i > 0 and a[i] == a[i - 1] and not used[i - 1]):
                            continue                 # skip duplicates
                        used[i] = True; path.append(a[i])
                        dfs()
                        path.pop(); used[i] = False
                dfs()
                return res

            print(perms([1, 1, 2]))   # [[1, 1, 2], [1, 2, 1], [2, 1, 1]]
            ```

            The duplicate rule says: among equal values, always use them left to right. Then two equal 1s can't swap places to make a "new" permutation. Sorting first is what puts equal values side by side. For subsets and combinations with duplicates, the rule is simpler: skip `a[i]` when `i > start and a[i] == a[i-1]`. Using `i > 0` there is a common bug; it also blocks taking the second copy deeper down, so `[2, 2]` disappears.

            ### Combination sum
            Say a kirana shop wants every way to make ₹8 change from coins of 2, 3 and 5, any number of each. Sort the coins, and let each level choose a coin at or after the last one chosen, so `[2, 3, 3]` is found once, not as `[3, 2, 3]` too:

            ```python
            def combos(coins, target):
                coins.sort()
                res, path = [], []
                def dfs(start, rem):
                    if rem == 0:
                        res.append(path[:]); return
                    for i in range(start, len(coins)):
                        if coins[i] > rem:
                            break                    # prune: the rest are bigger
                        path.append(coins[i])
                        dfs(i, rem - coins[i])       # i: reuse allowed
                        path.pop()
                dfs(0, target)
                return res

            print(combos([2, 3, 5], 8))   # [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
            ```

            Pass `i + 1` when each coin may be used once. If the question only asks *how many* ways, not the lists, that is a DP problem (coin change), far faster than listing them.

            ### Pruning
            Pruning is what separates backtracking from blind brute force. Typical cuts: the remaining target is negative; the path is already longer than the best answer found; the remaining items can't fill the slots left (`len(path) + (n - i) < k`); a constraint is already broken (next topic). Sorting often makes a cut a `break` instead of a `continue`.

            ### Complexity
            | problem | answers | time to list all |
            |---|---|---|
            | subsets | 2ⁿ | O(n·2ⁿ) |
            | k-combinations | C(n, k) | O(k·C(n, k)) |
            | permutations | n! | O(n·n!) |

            The general bound is (branching factor)^(depth) nodes times the work per node, plus the copy at each recorded leaf. Space is O(depth) for the stack and path, not counting the output. Pruning improves the real running time, but the worst case is usually still exponential, which is fine: the output itself is exponential.

            Use it when: the question says "all", "every", "list each" or "generate", and n is small (about 20 for subsets, 10 for permutations).
        """),
        interview=[
            card("How do you generate all subsets, and what does it cost?",
                 "Backtrack with choose-explore-unchoose, or iterate a bitmask over 0..2ⁿ−1. There are 2ⁿ subsets and copying each costs up to n, so O(n·2ⁿ) time and O(n) extra space besides the output.",
                 twists=["n is 40 and you want the subset whose sum is closest to a target. What now?"]),
            card("How do you avoid duplicate permutations when the input has repeated values?",
                 "Sort, then at each slot skip `a[i]` if it equals `a[i-1]` and `a[i-1]` is not currently used. That forces equal values to be used in left-to-right order, so each distinct permutation is built exactly once, with no set needed.",
                 twists=["Why is putting results in a set a weaker answer?", "What breaks if you forget to sort?"], trap=True),
            card("In combination sum, what changes between 'reuse allowed' and 'each number once'?",
                 "Only the index passed down: `dfs(i)` lets the same candidate be picked again; `dfs(i + 1)` moves past it. With duplicates in the input and single use, also skip equal neighbours at the same depth.",
                 twists=["Passing `0` instead of `i` gives more answers. Which extra ones, and why are they wrong?"]),
            card("Why must you copy the path when recording a result?",
                 "The path is one shared list that keeps changing. Appending the list itself stores a reference, so later pushes and pops change every stored result; after backtracking finishes they are all empty.",
                 twists=["Does C++ `res.push_back(path)` have this bug? Does Java `res.add(path)`?"], trap=True),
            card("Isn't backtracking just brute force?",
                 "It explores the same space, but it builds answers incrementally and abandons a branch as soon as it can't lead to a valid answer. Good pruning can cut most of the tree, though the worst case often stays exponential.",
                 twists=["Give two pruning rules for 'choose k numbers from 1..n that sum to s'."]),
        ],
        checks=[
            predict("""
                def subsets(nums):
                    res, path = [], []
                    def dfs(start):
                        res.append(path[:])
                        for i in range(start, len(nums)):
                            path.append(nums[i])
                            dfs(i + 1)
                            path.pop()
                    dfs(0)
                    return res
                print(subsets([1, 2, 3]))
                """, ["[[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]",
                      "[[], [1], [2], [3], [1, 2], [1, 3], [2, 3], [1, 2, 3]]",
                      "[[1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]",
                      "[[1, 2, 3], [1, 2], [1, 3], [1], [2, 3], [2], [3], []]"], 0,
                    "Depth-first order: it records each node on the way down, so [1, 2, 3] comes before [1, 3]. Level order would need BFS."),
            predict("""
                res, path = [], []
                def dfs(start, nums):
                    res.append(path)
                    for i in range(start, len(nums)):
                        path.append(nums[i])
                        dfs(i + 1, nums)
                        path.pop()
                dfs(0, [1, 2])
                print(res)
                """, ["[[], [], [], []]", "[[], [1], [1, 2], [2]]", "[[1, 2], [1, 2], [1, 2], [1, 2]]", "[]"], 0,
                    "Every entry is the same list object, which is empty once all the pops have run. Append `path[:]`."),
            predict("""
                def perms(a):
                    a.sort()
                    res, path, used = [], [], [False] * len(a)
                    def dfs():
                        if len(path) == len(a):
                            res.append(tuple(path)); return
                        for i in range(len(a)):
                            if used[i] or (i > 0 and a[i] == a[i - 1] and not used[i - 1]):
                                continue
                            used[i] = True; path.append(a[i])
                            dfs()
                            path.pop(); used[i] = False
                    dfs()
                    return res
                print(len(perms([1, 1, 2])), len(perms([2, 1, 2, 1])))
                """, ["3 6", "6 24", "3 12", "6 6"], 0,
                    "Distinct arrangements: 3!/2! = 3 and 4!/(2!·2!) = 6. The skip rule builds each once."),
            fill("Fill in the recursive index so each coin can be reused and every combination appears once (prints `3`).", """
                def combos(coins, target):
                    coins.sort()
                    res, path = [], []
                    def dfs(start, rem):
                        if rem == 0:
                            res.append(path[:]); return
                        for i in range(start, len(coins)):
                            if coins[i] > rem:
                                break
                            path.append(coins[i])
                            dfs(____, rem - coins[i])
                            path.pop()
                    dfs(0, target)
                    return res
                print(len(combos([2, 3, 5], 8)))
                """, ["i", "i + 1", "0"], 0,
                 "`i` allows reuse without going back to smaller coins: [2,2,2,2], [2,3,3], [3,5]. `i + 1` forbids reuse (only [3,5]); `0` counts orders too (6).",
                 expect="3"),
            predict("""
                def combos(coins, target):
                    coins.sort()
                    res, path = [], []
                    def dfs(start, rem):
                        if rem == 0:
                            res.append(path[:]); return
                        for i in range(start, len(coins)):
                            if coins[i] > rem:
                                break
                            path.append(coins[i])
                            dfs(i, rem - coins[i])
                            path.pop()
                    dfs(0, target)
                    return res
                print(combos([5, 2, 3], 8))
                """, ["[[2, 2, 2, 2], [2, 3, 3], [3, 5]]", "[[3, 5]]", "[[5, 3], [2, 2, 2, 2], [2, 3, 3]]", "[[2, 2, 2, 2], [2, 3, 3], [3, 5], [5, 3]]"], 0,
                    "Sorting first lets `break` prune, and choosing only at or after the last index means [3, 5] is found but never [5, 3]."),
            review("An AI wrote subsets for input with duplicates, like [1, 2, 2]. Which subsets go missing?", """
                def subsets_dup(nums):
                    nums.sort()
                    res, path = [], []
                    def dfs(start):
                        res.append(path[:])
                        for i in range(start, len(nums)):
                            if i > 0 and nums[i] == nums[i - 1]:
                                continue
                            path.append(nums[i])
                            dfs(i + 1)
                            path.pop()
                    dfs(0)
                    return res
                """, ["Line 7: `i > 0` should be `i > start`; [2, 2] and [1, 2, 2] are lost", "Line 2: sorting changes the answers",
                      "Line 5: it should only record at leaves", "Nothing; it returns all 6 distinct subsets"], 0,
                     "The skip must apply only among siblings at the same depth. With `i > 0` the second 2 can never follow the first one deeper down."),
            review("An AI wrote this Java backtracking step. What goes wrong on input {3, 5, 7}?", """
                static void dfs(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
                    res.add(new ArrayList<>(path));
                    for (int i = start; i < nums.length; i++) {
                        path.add(nums[i]);
                        dfs(nums, i + 1, path, res);
                        path.remove(nums[i]);
                    }
                }
                """, ["Line 6: `remove(int)` removes by index, so it throws IndexOutOfBoundsException", "Line 2: the copy is unnecessary",
                      "Line 5: should pass `i`, not `i + 1`", "Nothing is wrong"], 0,
                     "`nums[i]` is an `int`, so Java picks `remove(int index)`. Use `path.remove(path.size() - 1)`, or `remove(Integer.valueOf(x))` to remove by value.",
                     lang="java"),
            concept("What is the time to list all permutations of n distinct items?", ["O(n·n!)", "O(n!)", "O(2ⁿ)", "O(n²)"], 0,
                    "There are n! permutations and writing each one out costs n."),
            scenario("A fintech asks you to pick a subset of 40 transactions whose total is as close as possible to ₹10,00,000 for a reconciliation test. Your backtracking over 2⁴⁰ subsets is too slow. What do you try?",
                     ["Meet in the middle: list sums of each half (2²⁰ each), sort one, binary-search pairs", "Add memoisation on the path list",
                      "Use permutations instead of subsets", "Raise the recursion limit"], 0,
                     "2⁴⁰ ≈ 10¹² is hopeless, but two halves of 2²⁰ ≈ 10⁶ sums each, plus sorting and binary search, fit easily. Quant and FAANG rounds love this twist."),
            order("Put the lines in order: count all subsets of n items recursively (prints `16`).", [
                "def count_subsets(n, start=0):",
                "    total = 1",
                "    for i in range(start, n):",
                "        total += count_subsets(n, i + 1)",
                "    return total",
                "print(count_subsets(4))",
            ], "Each call counts its own node (the subset built so far) plus all subsets that extend it: 2⁴ = 16.", expect="16"),
            predict("""
                std::vector<int> a{2, 1, 1};
                std::sort(a.begin(), a.end());
                int count = 0;
                do {
                    for (int x : a) std::cout << x;
                    std::cout << " ";
                    count++;
                } while (std::next_permutation(a.begin(), a.end()));
                std::cout << count << "\\n";
                """, ["112 121 211 3", "112 121 211 112 121 211 6", "211 121 112 3", "112 121 3"], 0,
                    "`std::next_permutation` steps through distinct orderings in sorted order, so duplicates appear once. It must start from the sorted order.", lang="cpp"),
            predict("""
                int[] items = {1, 2, 3, 4};
                int n = items.length, ways = 0;
                for (int mask = 0; mask < (1 << n); mask++) {
                    int sum = 0;
                    for (int i = 0; i < n; i++)
                        if ((mask >> i & 1) == 1) sum += items[i];
                    if (sum == 5) ways++;
                }
                System.out.println(ways);
                """, ["2", "1", "3", "16"], 0,
                    "Bitmask enumeration of all 16 subsets: {1, 4} and {2, 3} sum to 5.", lang="java"),
        ],
        hook=hook(
            "Backtracking is trying outfits before a wedding. Put on a kurta, try each jacket with it, take the jacket off, try the next. When the kurta itself clearly won't work, you skip all its jackets. That skip is pruning.",
            "Choose, explore, unchoose; copy the path when you save it; prune early.",
        ),
    ),
    # ------------------------------------------------------------------ constraint search
    topic(
        "algo-rec-constraint", "Constraint search: N-queens, sudoku, word search", "interview", 2, 5, 30,
        covers=[
            "N-queens with column and diagonal sets (r - c and r + c)",
            "Sudoku solver: row, column and box constraints",
            "Word search in a grid: mark visited, then restore",
            "Palindrome partitioning",
            "Generating valid parentheses with open/close counts",
            "Bitmask state for speed",
            "Check constraints when placing, not at the end",
        ],
        brief=md("""
            - Constraint search is backtracking under rules. **Check the rules as you place**, not after a full answer; that is the pruning.
            - **N-queens:** one queen per row; keep used columns, `r - c` and `r + c` (the two diagonals) in sets for O(1) checks. 8×8 has 92 solutions.
            - **Sudoku:** take an empty cell, try digits not in its row, column or box `(r // 3) * 3 + c // 3`, recurse, reset on failure.
            - **Word search:** DFS from each matching cell; mark it visited, try 4 neighbours, then **restore** it.
            - **Palindrome partitioning:** cut off each palindromic prefix and recurse on the rest.
            - **Valid parentheses:** add `(` while `open < n`, add `)` while `close < open`.
            - **Bitmasks** replace sets with integers, turning checks and updates into single CPU instructions.
            - **Trap:** forgetting to undo a mark (visited cell, used column), so later branches see a board that isn't real.
        """),
        deep=md("""
            ### The shape
            Pick the next decision point (next row, next empty cell, next letter), try every legal value, recurse, undo. The cleverness is all in making "is this legal?" cheap and in cutting illegal branches early.

            ### N-queens
            Place one queen per row, so rows never clash. Two queens share a diagonal going down-right when `r - c` is equal, and the other diagonal when `r + c` is equal. Three sets make each check O(1):

            ```python
            def n_queens(n):
                cols, diag, anti = set(), set(), set()
                count = 0
                def place(r):
                    nonlocal count
                    if r == n:
                        count += 1; return
                    for c in range(n):
                        if c in cols or r - c in diag or r + c in anti:
                            continue
                        cols.add(c); diag.add(r - c); anti.add(r + c)
                        place(r + 1)
                        cols.remove(c); diag.remove(r - c); anti.remove(r + c)
                place(0)
                return count

            print([n_queens(n) for n in range(1, 9)])   # [1, 0, 0, 2, 10, 4, 40, 92]
            ```

            The 8-queens puzzle dates from 1848, when Gauss and others worked on it by hand (all 92 solutions were published in 1850); Dijkstra later used it to teach structured backtracking. Without the sets you'd scan earlier rows: O(n) per check instead of O(1).

            ### Bitmask N-queens
            Store the three sets as integers. Bit c of `cols` means column c is taken. Shifting the diagonal masks by one per row moves the attacks down the board:

            ```cpp
            int solve(int n, int cols, int d1, int d2) {
                if (cols == (1 << n) - 1) return 1;          // every column used
                int count = 0;
                int free = ~(cols | d1 | d2) & ((1 << n) - 1);
                while (free) {
                    int bit = free & -free;                  // lowest free column
                    free -= bit;
                    count += solve(n, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1);
                }
                return count;
            }
            ```

            Same algorithm, many times faster: no hashing, and `free & -free` picks the next column in one step. Quant and HFT interviewers like this rewrite because it shows you think about the machine.

            ### Sudoku
            Keep three tables of used digits: `rows[r]`, `cols[c]`, `boxes[b]` with `b = (r // 3) * 3 + c // 3`. For each empty cell try the digits none of them contain. A big speed-up is choosing the empty cell with the **fewest candidates** first (the minimum-remaining-values heuristic): a cell with one option is forced, and a cell with zero options means backtrack now.

            ### Word search
            ```python
            def exists(board, word):
                R, C = len(board), len(board[0])
                def dfs(r, c, i):
                    if i == len(word):
                        return True
                    if not (0 <= r < R and 0 <= c < C) or board[r][c] != word[i]:
                        return False
                    keep, board[r][c] = board[r][c], "#"           # mark visited
                    found = any(dfs(r + dr, c + dc, i + 1)
                                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    board[r][c] = keep                             # restore
                    return found
                return any(dfs(r, c, 0) for r in range(R) for c in range(C))
            ```

            Time is O(R·C·3^L) for a word of length L: after the first step each cell has at most 3 unvisited neighbours. Overwriting the cell avoids a separate visited set. For many words at once, build a trie and walk it alongside the DFS.

            ### Palindrome partitioning
            For "aab": cut "a" and partition "ab", or cut "aa" and partition "b". Answers: `[['a', 'a', 'b'], ['aa', 'b']]`. Checking each piece costs O(n); precomputing a table `pal[i][j]` with DP in O(n²) makes each check O(1).

            ### Valid parentheses
            Build left to right. You may add `(` while fewer than n are open, and `)` only while it closes something (`close < open`). Every string built this way is valid, so nothing is generated and then thrown away. The count is the Catalan number: 1, 2, 5, 14, 42 for n = 1..5, which grows like 4ⁿ/n^1.5.

            Use it when: the problem says "place", "fill", "arrange" or "find a path" under rules, and the board or input is small.
        """),
        interview=[
            card("How do you check diagonal attacks in N-queens in O(1)?",
                 "Cells on the same down-right diagonal share `r - c`; cells on the same down-left diagonal share `r + c`. Keep both in sets (or bitmasks) along with used columns, and one queen per row handles rows.",
                 twists=["Why can `r - c` be negative, and what do you do about it with an array instead of a set?"]),
            card("What's the time complexity of word search?",
                 "O(R·C·3^L): up to R·C starting cells, then at most 3 new directions per step (the 4th is where you came from), for L letters. Space is O(L) for the recursion.",
                 twists=["You must find 10⁴ words in the same board. What changes?"]),
            card("How would you speed up a sudoku solver?",
                 "Keep row/column/box digit sets (or 9-bit masks) for O(1) checks, and always branch on the empty cell with the fewest candidates; forced cells fill instantly and dead ends are found early.",
                 twists=["What is the box index for cell (r, c) on a 9×9 board?"]),
            card("Generate all balanced strings of n pairs of parentheses. What's the rule?",
                 "Add `(` if open < n; add `)` if close < open. That never builds an invalid prefix, so every leaf is a valid answer. There are Catalan(n) of them.",
                 twists=["How would you only count them, for n = 100?"], trap=True),
            card("Why use bitmasks for N-queens?",
                 "Columns and diagonals become three integers; `~(cols | d1 | d2)` gives free columns and `x & -x` takes the lowest one. No hashing or allocation, so it runs many times faster with the same search.",
                 twists=["Why does the diagonal mask shift by one each row?"]),
        ],
        checks=[
            predict("""
                def n_queens(n):
                    cols, diag, anti = set(), set(), set()
                    count = 0
                    def place(r):
                        nonlocal count
                        if r == n:
                            count += 1; return
                        for c in range(n):
                            if c in cols or r - c in diag or r + c in anti:
                                continue
                            cols.add(c); diag.add(r - c); anti.add(r + c)
                            place(r + 1)
                            cols.remove(c); diag.remove(r - c); anti.remove(r + c)
                    place(0)
                    return count
                print(n_queens(4), n_queens(6))
                """, ["2 4", "2 6", "1 4", "4 4"], 0,
                    "4×4 has 2 solutions and 6×6 has 4. (5×5 has 10, so the counts don't grow smoothly.)"),
            review("An AI wrote this N-queens check. Why does it report too many solutions?", """
                cols, diag = set(), set()
                def place(r, n):
                    if r == n:
                        return 1
                    total = 0
                    for c in range(n):
                        if c in cols or r + c in diag:
                            continue
                        cols.add(c); diag.add(r + c)
                        total += place(r + 1, n)
                        cols.remove(c); diag.remove(r + c)
                    return total
                """, ["It only tracks one diagonal (r + c); the r - c diagonal is never checked", "Line 3: the base case should be r == n - 1",
                      "Line 11: removing makes later rows wrong", "Nothing is wrong"], 0,
                     "Queens on the same down-right diagonal share r - c. Without that set, pairs attacking along it slip through (it counts 7 for n = 4)."),
            predict("""
                def gen(n):
                    res = []
                    def dfs(s, open_, close):
                        if len(s) == 2 * n:
                            res.append(s); return
                        if open_ < n:
                            dfs(s + "(", open_ + 1, close)
                        if close < open_:
                            dfs(s + ")", open_, close + 1)
                    dfs("", 0, 0)
                    return res
                print(gen(3))
                """, ["['((()))', '(()())', '(())()', '()(())', '()()()']",
                      "['()()()', '()(())', '(())()', '(()())', '((()))']",
                      "['((()))', '(()())', '()()()']",
                      "['((()))', '(()())', '(())()', '()(())', '()()()', '())(()']"], 0,
                    "Trying `(` before `)` gives this order; every string is valid and there are Catalan(3) = 5."),
            fill("Fill in the condition for adding `)` so only valid strings are counted (prints `5` for n = 3).", """
                def count(n, open_=0, close=0):
                    if open_ + close == 2 * n:
                        return 1
                    total = 0
                    if open_ < n:
                        total += count(n, open_ + 1, close)
                    if ____:
                        total += count(n, open_, close + 1)
                    return total
                print(count(3))
                """, ["close < open_", "close < n", "close <= open_"], 0,
                 "A `)` is only legal when it closes an open `(`. The other two let a prefix like `)` or `())` through.", expect="5"),
            predict("""
                def partitions(s):
                    res, path = [], []
                    def dfs(i):
                        if i == len(s):
                            res.append(path[:]); return
                        for j in range(i + 1, len(s) + 1):
                            piece = s[i:j]
                            if piece == piece[::-1]:
                                path.append(piece)
                                dfs(j)
                                path.pop()
                    dfs(0)
                    return res
                print(partitions("noon"))
                """, ["[['n', 'o', 'o', 'n'], ['n', 'oo', 'n'], ['noon']]", "[['noon']]",
                      "[['n', 'o', 'o', 'n'], ['noon']]", "[['n', 'o', 'o', 'n'], ['n', 'oo', 'n'], ['no', 'on'], ['noon']]"], 0,
                    "Each step cuts off a palindromic prefix: 'n' then 'o'/'oo'..., or 'noon' whole. 'no' isn't a palindrome."),
            review("An AI wrote word search. On the board below, it says 'RCR' exists. Why?", """
                board = [list("IRC"), list("TCT"), list("ABC")]
                def dfs(r, c, i, word):
                    if i == len(word):
                        return True
                    if not (0 <= r < 3 and 0 <= c < 3) or board[r][c] != word[i]:
                        return False
                    return any(dfs(r + dr, c + dc, i + 1, word)
                               for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                """, ["It never marks cells visited, so the single R is used twice", "Line 5: the bounds check is off by one",
                      "Line 3: it should check i == len(word) - 1", "It's right: 'RCR' is on the board"], 0,
                     "R(0,1) → C(1,1) → back to the same R. Mark the cell (for example with '#') before exploring and restore it after."),
            predict("""
                #include <iostream>
                int solve(int n, int cols, int d1, int d2) {
                    if (cols == (1 << n) - 1) return 1;
                    int count = 0;
                    int free = ~(cols | d1 | d2) & ((1 << n) - 1);
                    while (free) {
                        int bit = free & -free;
                        free -= bit;
                        count += solve(n, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1);
                    }
                    return count;
                }
                int main() {
                    std::cout << solve(8, 0, 0, 0) << "\\n";
                }
                """, ["92", "12", "64", "40"], 0,
                    "Bitmask N-queens counts all 92 solutions of the 8×8 board (12 up to rotation and reflection).", lang="cpp"),
            predict("""
                public class Main {
                    static int count(int n, int open, int close) {
                        if (open + close == 2 * n) return 1;
                        int total = 0;
                        if (open < n) total += count(n, open + 1, close);
                        if (close < open) total += count(n, open, close + 1);
                        return total;
                    }
                    public static void main(String[] args) {
                        System.out.println(count(4, 0, 0) + " " + count(5, 0, 0));
                    }
                }
                """, ["14 42", "16 32", "8 10", "14 28"], 0,
                    "Catalan numbers: 1, 2, 5, 14, 42. They grow roughly like 4ⁿ.", lang="java"),
            concept("On a 9×9 sudoku, which expression gives a unique box number 0-8 for cell (r, c)?",
                    ["(r // 3) * 3 + c // 3", "r // 3 + c // 3", "(r * c) // 9", "r % 3 + c % 3"], 0,
                    "`r // 3 + c // 3` gives box (0,1) and box (1,0) the same number; multiplying the row-band by 3 keeps them apart."),
            predict("""
                g = [[1, 0, 0, 0], [0, 0, 3, 0], [0, 4, 0, 0], [0, 0, 0, 2]]
                def ok(r, c, v):
                    if v in g[r] or any(g[i][c] == v for i in range(4)):
                        return False
                    br, bc = r // 2 * 2, c // 2 * 2
                    return all(g[br + i][bc + j] != v for i in range(2) for j in range(2))
                def solve():
                    for r in range(4):
                        for c in range(4):
                            if g[r][c] == 0:
                                for v in range(1, 5):
                                    if ok(r, c, v):
                                        g[r][c] = v
                                        if solve():
                                            return True
                                        g[r][c] = 0
                                return False
                    return True
                solve()
                print(g[0], g[3])
                """, ["[1, 3, 2, 4] [3, 1, 4, 2]", "[1, 2, 3, 4] [4, 3, 2, 1]", "[1, 3, 2, 4] [2, 1, 4, 3]", "[1, 0, 0, 0] [0, 0, 0, 2]"], 0,
                    "A 4×4 sudoku with 2×2 boxes. The solver fills cells in order and resets a cell to 0 when no digit leads to a solution."),
            scenario("Your sudoku solver takes minutes on 'hard' puzzles from a newspaper app. Which change helps most?",
                     ["Branch on the empty cell with the fewest legal digits, using bitmasks per row/column/box", "Try digits 9 down to 1 instead",
                      "Copy the whole board at every call", "Use BFS instead of DFS"], 0,
                     "Fewest-candidates-first finds forced cells and dead ends early; bitmasks make each check O(1)."),
            order("Put the lines in order: count N-queens solutions for n = 5 (prints `10`).", [
                "def queens(n, r, cols, d1, d2):",
                "    if r == n:",
                "        return 1",
                "    return sum(queens(n, r + 1, cols | {c}, d1 | {r - c}, d2 | {r + c}) for c in range(n) if c not in cols and r - c not in d1 and r + c not in d2)",
                "print(queens(5, 0, set(), set(), set()))",
            ], "Base case first, then sum over legal columns. Building new sets (`cols | {c}`) means nothing has to be undone.", expect="10"),
        ],
        hook=hook(
            "Constraint search is seating guests at an Indian wedding. You seat one family per table, and the moment two feuding uncles would share a row, a column or a diagonal glance, you move the last person instead of finishing the whole hall first.",
            "Check every rule the moment you place; undo every mark when you step back.",
        ),
    ),
    # ------------------------------------------------------------------ divide and conquer
    topic(
        "algo-rec-divide", "Divide and conquer", "interview", 3, 5, 30,
        covers=[
            "Split, solve, combine",
            "Merge sort as divide and conquer (and counting inversions)",
            "Fast power and its recursion (binary exponentiation, modular)",
            "Majority element by divide and conquer",
            "Maximum subarray by divide and conquer (crossing sum)",
            "The master theorem on these examples",
            "When subproblems overlap, use DP instead",
        ],
        brief=md("""
            - **Divide and conquer:** split into independent parts, solve each recursively, **combine**. The combine step is where the thinking goes.
            - **Merge sort:** split, sort halves, merge in O(n): T(n) = 2T(n/2) + O(n) = **O(n log n)**. The merge can also count inversions.
            - **Fast power:** xⁿ = (x^(n/2))², times x if n is odd: O(log n) multiplications, with `% m` for modular answers.
            - **Majority element:** a majority of the whole is a majority of one half; count both candidates. O(n log n).
            - **Maximum subarray:** best of left, right, and the sum **crossing the middle**. O(n log n); Kadane's O(n) is better.
            - **Master theorem** for T(n) = a·T(n/b) + O(nᵈ): compare a with bᵈ.
            - If the parts overlap and repeat, it's DP, not divide and conquer.
            - **Trap:** `pow(x, n // 2) * pow(x, n // 2)` makes two calls per level and is O(n), not O(log n). Compute the half once.
        """),
        deep=md("""
            ### Split, solve, combine
            Three questions design every divide-and-conquer algorithm: how to split (usually in half), what the base case is (size 0 or 1), and how to combine two solved halves. If combining is cheap, the algorithm is fast.

            ### Merge sort
            John von Neumann described merge sort in 1945, and it is still the textbook example:

            ```python
            def merge_sort(a):
                if len(a) <= 1:
                    return a
                mid = len(a) // 2
                left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
                out, i, j = [], 0, 0
                while i < len(left) and j < len(right):
                    if left[i] <= right[j]:          # <= keeps equal items in order (stable)
                        out.append(left[i]); i += 1
                    else:
                        out.append(right[j]); j += 1
                return out + left[i:] + right[j:]
            ```

            ```cpp
            void mergeSort(std::vector<int>& a, std::vector<int>& tmp, int lo, int hi) {   // [lo, hi)
                if (hi - lo <= 1) return;
                int mid = lo + (hi - lo) / 2;
                mergeSort(a, tmp, lo, mid);
                mergeSort(a, tmp, mid, hi);
                int i = lo, j = mid, k = lo;
                while (i < mid && j < hi) tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
                while (i < mid) tmp[k++] = a[i++];
                while (j < hi) tmp[k++] = a[j++];
                for (int t = lo; t < hi; t++) a[t] = tmp[t];
            }
            ```

            ```java
            static void mergeSort(int[] a, int[] tmp, int lo, int hi) {          // [lo, hi)
                if (hi - lo <= 1) return;
                int mid = lo + (hi - lo) / 2;      // (lo + hi) / 2 can overflow int
                mergeSort(a, tmp, lo, mid);
                mergeSort(a, tmp, mid, hi);
                int i = lo, j = mid, k = lo;
                while (i < mid && j < hi) tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
                while (i < mid) tmp[k++] = a[i++];
                while (j < hi) tmp[k++] = a[j++];
                System.arraycopy(tmp, lo, a, lo, hi - lo);
            }
            ```

            The `lo + (hi - lo) / 2` line is history too: in 2006 Joshua Bloch reported that Java's own binary search had used `(low + high) / 2`, which overflows past about 2³⁰ elements. One reusable `tmp` buffer keeps extra space at O(n).

            **Counting inversions** (pairs i < j with a[i] > a[j]) rides on the merge: when `right[j]` is taken before `left[i]`, it is smaller than every remaining left element, so add `len(left) - i`. That measures how unsorted a list is, for example how far a predicted exam merit list is from the real one, in O(n log n) instead of O(n²).

            ### Fast power
            ```python
            def power(x, n, m):
                if n == 0:
                    return 1 % m
                half = power(x, n // 2, m)          # one call, reused
                result = half * half % m
                return result * x % m if n % 2 else result

            print(power(3, 200, 10**9 + 7))         # 136318165
            ```

            Each level halves n, so O(log n) multiplications. Python's built-in `pow(x, n, m)` does the same. Negative exponents (for floating-point x) use x⁻ⁿ = 1 / xⁿ. The same idea powers matrices (Fibonacci in O(log n)) and modular inverses via Fermat's little theorem.

            ### Majority element
            If some value fills more than half of a range, it fills more than half of at least one half. So recurse on both halves; if they agree, done; otherwise count both candidates across the range and keep the winner. Combine costs O(n), giving O(n log n). Boyer-Moore voting does it in O(n) time and O(1) space; interviewers often ask for both.

            ### Maximum subarray
            The best subarray lies entirely in the left half, entirely in the right half, or **crosses the middle**. The crossing one is the best suffix of the left plus the best prefix of the right, found by walking outward from `mid` in O(n):

            ```python
            def best(a, lo, hi):
                if lo == hi:
                    return a[lo]
                mid = (lo + hi) // 2
                left_best, s = float("-inf"), 0
                for i in range(mid, lo - 1, -1):
                    s += a[i]; left_best = max(left_best, s)
                right_best, s = float("-inf"), 0
                for i in range(mid + 1, hi + 1):
                    s += a[i]; right_best = max(right_best, s)
                return max(best(a, lo, mid), best(a, mid + 1, hi), left_best + right_best)

            print(best([3, -7, 4, -1, 5, -9, 2, 6], 0, 7))   # 8
            ```

            ### The master theorem on these examples
            For T(n) = a·T(n/b) + O(nᵈ): if a < bᵈ, O(nᵈ); if a = bᵈ, O(nᵈ log n); if a > bᵈ, O(n^(log_b a)).

            | algorithm | a, b, d | result |
            |---|---|---|
            | binary search, fast power | 1, 2, 0 | O(log n) |
            | merge sort, majority, max subarray | 2, 2, 1 | O(n log n) |
            | tree size (2T(n/2) + O(1)) | 2, 2, 0 | O(n) |
            | Karatsuba multiplication (1960) | 3, 2, 1 | O(n^1.585) |

            Karatsuba showed that multiplying big numbers can beat the school O(n²) method, and the same splitting trick drives Strassen's matrix multiplication.

            ### When not to use it
            If the subproblems overlap, as in Fibonacci where `fib(n-1)` and `fib(n-2)` share almost everything, plain divide and conquer repeats work exponentially. Cache it, and it becomes dynamic programming.

            Use it when: the input splits into independent halves and two half-answers can be combined faster than solving the whole thing from scratch.
        """),
        interview=[
            card("Why is merge sort O(n log n) in every case?",
                 "It always splits in half, giving log n levels, and each level merges n elements in total, whatever the input order. Extra space is O(n) for the buffer.",
                 twists=["Quick sort is also divide and conquer. Why can it degrade to O(n²) when merge sort can't?", "How do you count inversions while merge sorting?"]),
            card("Implement xⁿ in O(log n).",
                 "Recursively compute h = x^(n/2) once, return h·h, times x if n is odd; base case n = 0 returns 1. For large results reduce mod m after every multiply.",
                 twists=["What's wrong with returning `pow(x, n//2) * pow(x, n//2)`?", "How do you handle a negative n, and the most negative 32-bit int in Java?"], trap=True),
            card("Find the maximum subarray sum by divide and conquer.",
                 "Recurse on both halves and also compute the best sum crossing the middle (best suffix of the left plus best prefix of the right). Answer is the max of the three. T(n) = 2T(n/2) + O(n) = O(n log n).",
                 twists=["Kadane's algorithm is O(n). Why might an interviewer still ask for this version?"]),
            card("Apply the master theorem to T(n) = 3T(n/2) + O(n).",
                 "a = 3, b = 2, d = 1. Since 3 > 2¹, the answer is O(n^(log₂ 3)) ≈ O(n^1.585). That is Karatsuba multiplication.",
                 twists=["What about T(n) = 2T(n/2) + O(1)?"]),
            card("How does the divide-and-conquer majority algorithm work, and what beats it?",
                 "A majority of the whole is a majority of one half, so take both halves' candidates and count them over the range: O(n log n). Boyer-Moore voting finds it in O(n) time and O(1) space.",
                 twists=["What if no majority is guaranteed to exist?"]),
        ],
        checks=[
            predict("""
                def sort_count(a):
                    if len(a) <= 1:
                        return a, 0
                    mid = len(a) // 2
                    left, x = sort_count(a[:mid])
                    right, y = sort_count(a[mid:])
                    out, i, j, inv = [], 0, 0, x + y
                    while i < len(left) and j < len(right):
                        if left[i] <= right[j]:
                            out.append(left[i]); i += 1
                        else:
                            out.append(right[j]); j += 1
                            inv += len(left) - i
                    return out + left[i:] + right[j:], inv
                print(sort_count([5, 1, 4, 2, 3]))
                """, ["([1, 2, 3, 4, 5], 6)", "([1, 2, 3, 4, 5], 4)", "([1, 2, 3, 4, 5], 10)", "([5, 4, 3, 2, 1], 6)"], 0,
                    "Inversions: (5,1) (5,4) (5,2) (5,3) (4,2) (4,3) = 6. Taking a right element counts every left element still waiting."),
            review("An AI wrote fast power. What is its real time complexity?", """
                def power(x, n):
                    if n == 0:
                        return 1
                    if n % 2 == 0:
                        return power(x, n // 2) * power(x, n // 2)
                    return x * power(x, n // 2) * power(x, n // 2)
                """, ["O(n): two calls per level double the work, cancelling the halving", "O(log n): n halves each call",
                      "O(n log n)", "O(2ⁿ)"], 0,
                     "T(n) = 2T(n/2) + O(1) is O(n). Store `half = power(x, n // 2)` once and square it."),
            predict("""
                calls = 0
                def power(x, n):
                    global calls
                    calls += 1
                    if n == 0:
                        return 1
                    half = power(x, n // 2)
                    return half * half * (x if n % 2 else 1)
                print(power(2, 10), calls)
                """, ["1024 5", "1024 11", "1024 4", "2048 5"], 0,
                    "n goes 10, 5, 2, 1, 0: five calls. About log₂ n + 2 calls, versus n + 1 for the naive version."),
            predict("""
                #include <iostream>
                long long modpow(long long b, long long e, long long m) {
                    long long r = 1 % m;
                    b %= m;
                    while (e > 0) {
                        if (e & 1) r = r * b % m;
                        b = b * b % m;
                        e >>= 1;
                    }
                    return r;
                }
                int main() {
                    std::cout << modpow(2, 30, 1000000007) << " " << modpow(3, 200, 1000000007) << "\\n";
                }
                """, ["73741817 136318165", "1073741824 136318165", "73741817 0", "Error: CompileError"], 0,
                    "The iterative form reads the exponent's bits. 2³⁰ = 1073741824 is reduced mod 10⁹ + 7. Using long long keeps b·b below 2⁶³.", lang="cpp"),
            fill("Fill in the merge comparison so merge sort is stable: items with equal keys keep their order (prints `bdac`).", """
                def msort(a):
                    if len(a) <= 1:
                        return a
                    m = len(a) // 2
                    l, r = msort(a[:m]), msort(a[m:])
                    out, i, j = [], 0, 0
                    while i < len(l) and j < len(r):
                        if l[i][0] ____ r[j][0]:
                            out.append(l[i]); i += 1
                        else:
                            out.append(r[j]); j += 1
                    return out + l[i:] + r[j:]
                print("".join(name for _, name in msort([(2, "a"), (1, "b"), (2, "c"), (1, "d")])))
                """, ["<=", "<", ">="], 0,
                 "On a tie, taking from the left keeps the earlier item first. `<` takes the right one first and swaps equal keys (dbca); `>=` sorts descending.",
                 expect="bdac"),
            predict("""
                def best(a, lo, hi):
                    if lo == hi:
                        return a[lo]
                    mid = (lo + hi) // 2
                    lb, s = float("-inf"), 0
                    for i in range(mid, lo - 1, -1):
                        s += a[i]; lb = max(lb, s)
                    rb, s = float("-inf"), 0
                    for i in range(mid + 1, hi + 1):
                        s += a[i]; rb = max(rb, s)
                    return max(best(a, lo, mid), best(a, mid + 1, hi), lb + rb)
                changes = [3, -7, 4, -1, 5, -9, 2, 6]
                print(best(changes, 0, 7), best([-4, -2, -7], 0, 2))
                """, ["8 -2", "8 0", "9 -2", "3 -2"], 0,
                    "4 - 1 + 5 = 8 (and 2 + 6 = 8). With all negatives the answer is the largest single element, -2, not 0."),
            review("An AI wrote Java merge sort for arrays of up to 2·10⁹ log records. What fails on huge inputs?", """
                static void sort(long[] a, long[] tmp, int lo, int hi) {
                    if (hi - lo <= 1) return;
                    int mid = (lo + hi) / 2;
                    sort(a, tmp, lo, mid);
                    sort(a, tmp, mid, hi);
                    merge(a, tmp, lo, mid, hi);
                }
                """, ["Line 3: lo + hi can overflow int; use lo + (hi - lo) / 2", "Line 2: the base case should be hi == lo",
                      "Line 5: should be mid + 1", "Nothing is wrong"], 0,
                     "Once lo + hi passes 2³¹ − 1 it wraps negative. This exact bug sat in Java's binary search until 2006.", lang="java"),
            predict("""
                def majority(a, lo, hi):
                    if lo == hi:
                        return a[lo]
                    mid = (lo + hi) // 2
                    left, right = majority(a, lo, mid), majority(a, mid + 1, hi)
                    if left == right:
                        return left
                    cl = sum(1 for i in range(lo, hi + 1) if a[i] == left)
                    cr = sum(1 for i in range(lo, hi + 1) if a[i] == right)
                    return left if cl > cr else right
                votes = [2, 7, 2, 2, 5, 2, 2]
                print(majority(votes, 0, len(votes) - 1))
                """, ["2", "7", "5", "None"], 0,
                    "2 appears 5 times out of 7. When the halves disagree, counting both candidates over the range settles it."),
            concept("Using the master theorem, what is T(n) = 3T(n/2) + O(n)?", ["O(n^1.585)", "O(n log n)", "O(n²)", "O(n)"], 0,
                    "a = 3 > bᵈ = 2, so O(n^(log₂ 3)) ≈ n^1.585: Karatsuba's big-number multiplication."),
            concept("Which problem is a poor fit for plain divide and conquer?", ["Counting ways to climb n stairs (subproblems overlap)",
                    "Sorting a list", "Finding the max of a list", "Counting inversions"], 0,
                    "Stairs(n) needs stairs(n-1) and stairs(n-2), which share almost all their work. That's DP territory."),
            scenario("You must sort 200 GB of payment logs on a server with 16 GB of RAM. How do you apply divide and conquer?",
                     ["Sort 16 GB chunks in memory, write them out, then k-way merge the sorted chunks with a min-heap", "Load it all and call sort()",
                      "Use quick sort on disk in place", "Hash the logs into a dict"], 0,
                     "External merge sort: the split is by memory size and the combine is a streaming k-way merge, O(N log k) for k chunks."),
            order("Put the lines in order: recursive fast power that prints `59049` (3¹⁰).", [
                "def power(x, n):",
                "    if n == 0:",
                "        return 1",
                "    half = power(x, n // 2)",
                "    return half * half * (x if n % 2 else 1)",
                "print(power(3, 10))",
            ], "Base case, one recursive call on half the exponent, then square it and fix up odd n.", expect="59049"),
        ],
        hook=hook(
            "Divide and conquer is how a school sorts 2,000 board-exam answer sheets: split them among teachers by roll number, each sorts a small pile, then the piles are merged two at a time. Nobody ever handles the whole heap at once.",
            "Split, solve each part, combine cheaply; compute a repeated half only once.",
        ),
    ),
]

MEDIA = {
    "algo-rec-basics": [
        diagram(
            "The call stack for fact(3)",
            "Each call waits for the one below it. The base case answers first, then the results flow back up: 1, 1, 2, 6.",
            [
                box("f3", "fact(3)", 0, 0, "waits: 3 * fact(2)", "name"),
                box("f2", "fact(2)", 1, 1, "waits: 2 * fact(1)", "name"),
                box("f1", "fact(1)", 2, 2, "waits: 1 * fact(0)", "name"),
                box("f0", "fact(0)", 3, 3, "base case: 1", "accent"),
                box("res", "result 6", 1, 0, "returned to caller", "object"),
            ],
            [
                arrow("f3", "f2", "call"), arrow("f2", "f1", "call"), arrow("f1", "f0", "call"),
                arrow("f0", "f1", "returns 1", True), arrow("f1", "f2", "returns 1", True),
                arrow("f2", "f3", "returns 2", True), arrow("f3", "res", "returns 6", True),
            ],
        ),
    ],
    "algo-rec-backtracking": [
        diagram(
            "The choice tree for subsets of [1, 2, 3]",
            "Every node is recorded. Depth-first order visits [], [1], [1,2], [1,2,3], [1,3], [2], [2,3], [3]; going back up a level is the unchoose step.",
            [
                box("r", "[]", 2, 0, "start", "accent"),
                box("a", "[1]", 0, 1, None, "name"),
                box("b", "[2]", 2, 1, None, "name"),
                box("c", "[3]", 4, 1, None, "name"),
                box("ab", "[1, 2]", 0, 2, None, "plain"),
                box("ac", "[1, 3]", 1, 2, None, "plain"),
                box("bc", "[2, 3]", 2, 2, None, "plain"),
                box("abc", "[1, 2, 3]", 0, 3, None, "object"),
            ],
            [
                arrow("r", "a", "+1"), arrow("r", "b", "+2"), arrow("r", "c", "+3"),
                arrow("a", "ab", "+2"), arrow("a", "ac", "+3"), arrow("b", "bc", "+3"),
                arrow("ab", "abc", "+3"),
            ],
        ),
    ],
    "algo-rec-constraint": [
        diagram(
            "A 4-queens solution and its diagonal keys",
            "Queens sit at the grid cells (column = c, row = r). All columns differ, all r - c differ (-1, -2, 2, 1) and all r + c differ (1, 4, 2, 5), so no two attack.",
            [
                box("q0", "Q row 0", 1, 0, "c=1 r-c=-1 r+c=1", "accent"),
                box("q1", "Q row 1", 3, 1, "c=3 r-c=-2 r+c=4", "accent"),
                box("q2", "Q row 2", 0, 2, "c=0 r-c=2 r+c=2", "accent"),
                box("q3", "Q row 3", 2, 3, "c=2 r-c=1 r+c=5", "accent"),
                box("sets", "three sets", 4, 3, "cols, r - c, r + c", "muted"),
            ],
            [arrow("q0", "q1", "next row"), arrow("q1", "q2", "next row"), arrow("q2", "q3", "next row")],
        ),
    ],
    "algo-rec-divide": [
        diagram(
            "Merge sort on [5, 1, 4, 2]",
            "Split until each piece has one element, then merge sorted pieces back up. log n levels, O(n) merging per level.",
            [
                box("top", "[5, 1, 4, 2]", 2, 0, "split", "name"),
                box("l", "[5, 1]", 1, 1, None, "plain"),
                box("r", "[4, 2]", 3, 1, None, "plain"),
                box("l1", "[5]", 0, 2, "base case", "muted"),
                box("l2", "[1]", 1, 2, "base case", "muted"),
                box("r1", "[4]", 3, 2, "base case", "muted"),
                box("r2", "[2]", 4, 2, "base case", "muted"),
                box("lm", "[1, 5]", 1, 3, "merged", "object"),
                box("rm", "[2, 4]", 3, 3, "merged", "object"),
                box("out", "[1, 2, 4, 5]", 2, 4, "merged", "accent"),
            ],
            [
                arrow("top", "l"), arrow("top", "r"), arrow("l", "l1"), arrow("l", "l2"),
                arrow("r", "r1"), arrow("r", "r2"), arrow("l1", "lm"), arrow("l2", "lm"),
                arrow("r1", "rm"), arrow("r2", "rm"), arrow("lm", "out"), arrow("rm", "out"),
            ],
        ),
    ],
}
