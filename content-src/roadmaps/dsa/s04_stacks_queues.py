from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 4,
    "id": "algo-sq",
    "title": "Stacks, queues and deques",
    "goal": "Recognise when last-in-first-out or a monotonic structure solves the problem.",
}

TOPICS = [
    topic(
        "algo-sq-basics", "Stacks and queues", "core", 3, 4, 20,
        covers=[
            "Stack operations and uses: undo, parsing, DFS",
            "Queue operations and uses: BFS, scheduling",
            "Which type to use: Python list/deque, C++ stack/queue/deque, Java ArrayDeque",
            "Implementing a queue with two stacks (amortised O(1))",
            "Balanced brackets",
            "Evaluating expressions: postfix and a basic calculator",
            "Min stack in O(1) per operation",
        ],
        brief=md("""
            - A **stack** is last-in-first-out (LIFO): `push`, `pop`, `peek` at one end, all O(1). Uses: undo, matching brackets, parsing, DFS, the call stack itself.
            - A **queue** is first-in-first-out (FIFO): add at the back, remove at the front, O(1). Uses: BFS, task scheduling, buffering requests.
            - Python: `list` as a stack, `collections.deque` as a queue. C++: `std::stack`, `std::queue`, `std::deque`. Java: `ArrayDeque` for both.
            - **Two stacks make a queue:** push into `in`; pop from `out`, refilling `out` from `in` only when it's empty. Amortised O(1).
            - **Balanced brackets:** push openers, pop and match on closers, and the stack must be empty at the end.
            - **Postfix** `3 4 + 2 *`: push numbers, pop two on an operator. Pop order matters for `-` and `/`.
            - **Min stack:** store the minimum-so-far next to each value.
            - **Trap:** `list.pop(0)` in Python and `ArrayList.remove(0)` in Java are O(n). A "queue" built on them makes BFS O(n²).
        """),
        deep=md("""
            ### Two shapes of waiting
            A stack is a pile of plates: you take the one you put down last. A queue is the IRCTC ticket counter: whoever came first is served first. Pick by asking "should the newest item or the oldest item come out next?"

            - **Newest first (stack):** undo in an editor, the browser's back button, matching nested brackets, DFS, and the call stack that runs your recursion. The JVM and CPython both execute bytecode on an operand stack, so stacks run most of the code you write.
            - **Oldest first (queue):** BFS (nodes come out in order of distance), printer and job queues, rate-limited API requests, messages waiting for a consumer.

            ### What to use in each language
            | need | Python | C++ | Java |
            |---|---|---|---|
            | stack | `list` (`append`, `pop`, `[-1]`) | `std::stack` or `vector` | `ArrayDeque` (`push`, `pop`, `peek`) |
            | queue | `collections.deque` (`append`, `popleft`) | `std::queue` | `ArrayDeque` (`offer`, `poll`, `peek`) |
            | both ends | `deque` | `std::deque` | `ArrayDeque` |

            Language details interviewers like: C++ `pop()` returns `void` (read `top()` or `front()` first), and calling `top()` on an empty stack is undefined behaviour. Java's old `Stack` class extends `Vector`, locks on every call and prints bottom-to-top; prefer `ArrayDeque`, which rejects `null`.

            ### Balanced brackets
            ```python
            def balanced(s):
                pairs = {')': '(', ']': '[', '}': '{'}
                st = []
                for ch in s:
                    if ch in '([{':
                        st.append(ch)
                    elif ch in pairs:
                        if not st or st.pop() != pairs[ch]:
                            return False
                return not st          # leftovers like "((" are unbalanced
            ```

            ```cpp
            bool balanced(const std::string& s) {
                std::stack<char> st;
                for (char ch : s) {
                    if (ch == '(' || ch == '[' || ch == '{') st.push(ch);
                    else if (ch == ')' || ch == ']' || ch == '}') {
                        char want = ch == ')' ? '(' : ch == ']' ? '[' : '{';
                        if (st.empty() || st.top() != want) return false;
                        st.pop();
                    }
                }
                return st.empty();
            }
            ```

            ```java
            boolean balanced(String s) {
                Deque<Character> st = new ArrayDeque<>();
                for (char ch : s.toCharArray()) {
                    if ("([{".indexOf(ch) >= 0) st.push(ch);
                    else if (")]}".indexOf(ch) >= 0) {
                        char want = "([{".charAt(")]}".indexOf(ch));
                        if (st.isEmpty() || st.pop() != want) return false;
                    }
                }
                return st.isEmpty();
            }
            ```

            Three ways to fail: a closer with an empty stack (`)(`), a wrong pair (`(]`), leftovers (`((`). If there is only one bracket type, a counter is enough; the stack is needed once types mix.

            ### A queue from two stacks
            ```python
            class TwoStackQueue:
                def __init__(self):
                    self.inbox, self.outbox = [], []
                def push(self, x):
                    self.inbox.append(x)
                def pop(self):
                    if not self.outbox:                  # refill only when empty
                        while self.inbox:
                            self.outbox.append(self.inbox.pop())
                    return self.outbox.pop()
            ```

            Each element is pushed into `inbox` once, moved once, and popped from `outbox` once, so n operations cost O(n) total: **amortised O(1)**, even though one `pop` can move n items. Refilling while `outbox` still holds items would put newer elements on top of older ones and break FIFO order.

            ### Evaluating expressions
            **Postfix** (Reverse Polish notation, after Łukasiewicz's 1920s Polish notation; HP calculators used it) needs no brackets: `5 1 2 + 4 * + 3 -` means 5 + (1 + 2) × 4 − 3 = 14. Push numbers; on an operator pop `b` first, then `a`, and push `a op b`. Getting the pop order wrong flips every `-` and `/`. For integer division that truncates toward zero, use `int(a / b)` in Python for small values (or sign-aware `//` for big ones); plain `//` floors, so `-7 // 2` is `-4`.

            Dijkstra's **shunting-yard** algorithm (1961) turns ordinary infix into postfix with an operator stack. In interviews the common form is a **basic calculator** with `+`, `-` and brackets:

            ```python
            def calc(s):
                result, num, sign, st = 0, 0, 1, []
                for ch in s:
                    if ch.isdigit():
                        num = num * 10 + int(ch)
                    elif ch in '+-':
                        result += sign * num
                        num, sign = 0, (1 if ch == '+' else -1)
                    elif ch == '(':
                        st.append(result); st.append(sign)   # save the outer state
                        result, sign = 0, 1
                    elif ch == ')':
                        result += sign * num
                        num = 0
                        result = st.pop() * result + st.pop()
                return result + sign * num

            print(calc("10 - (4 - 2) + 1"))   # 9
            ```

            With `*` and `/` added (no brackets), keep a stack of terms: push `+num` or `-num`, and for `*` or `/` replace the top with `top op num`; the answer is the sum of the stack.

            ### Min stack
            Push pairs `(value, min so far)`. The minimum of the whole stack is always the top pair's second field, and popping restores the previous minimum for free. O(1) per operation, O(n) extra space. A space-saving variant keeps a second stack of minimums and pushes `x` only when `x <= current min` (the `<=` keeps duplicates correct).

            Use it when: the problem has nesting, "most recent unmatched", undo, or "process in arrival order". If you need both ends, use a deque.
        """),
        interview=[
            card("How do you implement a queue using two stacks, and what does it cost?",
                 "Push into an in-stack. To pop, if the out-stack is empty, move everything from the in-stack to it (reversing the order), then pop the out-stack. Each element moves at most once, so operations are amortised O(1), worst case O(n) for a single pop.",
                 twists=["What breaks if you move elements to the out-stack on every pop, even when it isn't empty?",
                         "Can you build a stack from two queues? What does push or pop cost then?"]),
            card("Design a stack that returns its minimum in O(1).",
                 "Store each value with the minimum of the stack at the time it was pushed, or keep a second stack of minimums pushed when x <= current minimum. getMin reads the top; pop restores the earlier minimum automatically.",
                 twists=["Why `<=` and not `<` in the two-stack version? Try pushing 2, 2 and popping once.",
                         "Can you do it with O(1) extra space? What overflow risk does the encoding trick have in Java?"], trap=True),
            card("Why is `java.util.Stack` discouraged?",
                 "It extends Vector, so every call is synchronised and it exposes index-based methods that break the stack idea. `ArrayDeque` is faster and is the documented replacement; its push and pop work at the head.",
                 twists=["Push 1, 2, 3 into a Stack and an ArrayDeque and print both. Why do they differ?"], trap=True),
            card("How do you check if a string of brackets is balanced?",
                 "Push every opener; on a closer, the stack must be non-empty and its top must be the matching opener, which you pop. At the end the stack must be empty. O(n) time, O(n) space.",
                 twists=["With only `(` and `)`, can you avoid the stack?", "Which input does a version that never checks the stack at the end get wrong?"]),
            card("How do you evaluate a postfix expression?",
                 "Scan tokens; push numbers; on an operator pop the right operand first, then the left, and push the result. The single value left is the answer. O(n).",
                 twists=["Why does `8 3 -` give -5 in a buggy version?", "How would you convert `2 * (3 + 4)` to postfix?"]),
            card("Why does BFS use a queue and DFS a stack?",
                 "BFS must finish all nodes at distance d before distance d+1, which is first-in-first-out. DFS goes as deep as possible and backtracks to the most recent branch point, which is last-in-first-out (often the call stack).",
                 twists=["What happens to BFS's shortest-path guarantee if you swap the queue for a stack?"]),
        ],
        checks=[
            predict("""
                st = []
                for x in [4, 7, 1]:
                    st.append(x)
                st.pop()
                st.append(9)
                print(st[-1], len(st))
                """, ["9 3", "1 3", "9 4", "4 3"], 0, "1 was pushed last and popped first; then 9 goes on top of [4, 7]."),
            predict("""
                from collections import deque
                q = deque()
                for job in ["upi", "irctc", "mail"]:
                    q.append(job)
                first = q.popleft()
                q.append("sms")
                print(first, q[0], len(q))
                """, ["upi irctc 3", "mail upi 3", "upi sms 3", "sms irctc 3"], 0,
                    "A queue serves the oldest item: 'upi' leaves first and 'irctc' becomes the front."),
            predict("""
                std::stack<int> st;
                for (int x : {5, 8, 2}) st.push(x);
                int a = st.top(); st.pop();
                int b = st.top();
                std::cout << a << " " << b << " " << st.size() << "\\n";
                """, ["2 8 2", "5 8 2", "2 8 3", "Error: CompileError"], 0,
                    "`pop()` returns void, so read `top()` first. After removing 2, the top is 8 and two items remain.", lang="cpp"),
            predict("""
                Deque<Integer> d = new ArrayDeque<>();
                Stack<Integer> s = new Stack<>();
                for (int x = 1; x <= 3; x++) { d.push(x); s.push(x); }
                System.out.println(d + " " + s);
                """, ["[3, 2, 1] [1, 2, 3]", "[1, 2, 3] [1, 2, 3]", "[3, 2, 1] [3, 2, 1]", "[1, 2, 3] [3, 2, 1]"], 0,
                    "ArrayDeque pushes at the head and prints top first; the legacy Stack is a Vector and prints bottom first.", lang="java"),
            review("An AI wrote this bracket checker. Which input does it get wrong?", """
                def balanced(s):
                    pairs = {')': '(', ']': '[', '}': '{'}
                    st = []
                    for ch in s:
                        if ch in '([{':
                            st.append(ch)
                        elif ch in pairs:
                            if not st or st.pop() != pairs[ch]:
                                return False
                    return True
                """, ["'((' returns True: line 10 never checks for leftover openers", "')(' crashes on an empty pop",
                      "'([])' returns False", "Nothing is wrong"], 0,
                     "Unclosed openers stay on the stack. The last line must be `return not st`."),
            review("An AI wrote a queue from two stacks. What's wrong?", """
                class Q:
                    def __init__(self):
                        self.a, self.b = [], []
                    def push(self, x):
                        self.a.append(x)
                    def pop(self):
                        while self.a:
                            self.b.append(self.a.pop())
                        return self.b.pop()
                """, ["Line 7: it refills b even when b isn't empty, so newer items can come out before older ones",
                      "Line 9: pop from b should be pop(0)", "Line 5: push should go to b", "Nothing is wrong"], 0,
                     "push 1, push 2, pop → 1; push 3, pop → 3 (should be 2). Refill only when b is empty."),
            fill("Fill in the pop order so this postfix evaluator prints `10` for `8 3 - 2 *`.", """
                def rpn(tokens):
                    st = []
                    for t in tokens.split():
                        if t in "+-*":
                            ____
                            st.append(a + b if t == "+" else a - b if t == "-" else a * b)
                        else:
                            st.append(int(t))
                    return st.pop()

                print(rpn("8 3 - 2 *"))
                """, ["b, a = st.pop(), st.pop()", "a, b = st.pop(), st.pop()", "a = b = st.pop()"], 0,
                 "The right operand is on top, so it comes off first. Swapping gives 3 - 8 and prints -10.", expect="10"),
            predict("""
                st = []
                def push(x):
                    st.append((x, min(x, st[-1][1]) if st else x))
                for x in [5, 3, 7, 3]:
                    push(x)
                out = [st[-1][1]]
                st.pop(); out.append(st[-1][1])
                st.pop(); st.pop(); out.append(st[-1][1])
                print(out)
                """, ["[3, 3, 5]", "[3, 7, 5]", "[3, 3, 3]", "[5, 3, 5]"], 0,
                    "Each pair remembers the minimum at its push time, so popping restores the old minimum: 3, still 3, then 5."),
            predict("""
                def calc(s):
                    result, num, sign, st = 0, 0, 1, []
                    for ch in s:
                        if ch.isdigit():
                            num = num * 10 + int(ch)
                        elif ch in "+-":
                            result += sign * num
                            num, sign = 0, (1 if ch == "+" else -1)
                        elif ch == "(":
                            st.append(result); st.append(sign)
                            result, sign = 0, 1
                        elif ch == ")":
                            result += sign * num
                            num = 0
                            result = st.pop() * result + st.pop()
                    return result + sign * num

                print(calc("20 - (6 - (1 + 2))"))
                """, ["17", "11", "23", "13"], 0, "Inside out: 1 + 2 = 3, 6 - 3 = 3, 20 - 3 = 17. The stack saves the outer result and sign at each '('."),
            scenario("Your Python BFS over a 2·10⁵-node metro map uses `queue.pop(0)` on a list and times out. Fix?",
                     ["Use collections.deque and popleft(): O(1) instead of O(n)", "Switch to recursion", "Sort the adjacency lists",
                      "Use a set instead of a queue"], 0,
                     "list.pop(0) shifts every remaining element, making BFS O(n²). A deque removes from the front in O(1)."),
            concept("A two-stack queue does n pushes and n pops in some order. Total work?",
                    ["O(n): each element is moved between stacks at most once", "O(n²): each pop may move everything", "O(n log n)", "O(1)"], 0,
                    "One pop can cost O(n), but every element is transferred once, so the whole sequence is linear: amortised O(1)."),
            order("Put the lines in order: a bracket checker that prints `True False`.", [
                "def ok(s):",
                "    st = []",
                "    for ch in s:",
                "        if ch == '(': st.append(ch)",
                "        elif not st: return False",
                "        else: st.pop()",
                "    return not st",
                "print(ok('(())'), ok('())('))",
            ], "Push on '(', fail on a ')' with nothing to match, and require an empty stack at the end.", expect="True False"),
        ],
        hook=hook(
            "A stack is the pile of plates at a wedding buffet: you take the one on top, the last one washed. A queue is the IRCTC counter: whoever came first gets the ticket first.",
            "Newest out first: stack. Oldest out first: queue. Both ends: deque.",
        ),
    ),
    topic(
        "algo-sq-monotonic", "Monotonic stacks and queues", "interview", 3, 5, 28,
        covers=[
            "Next greater element, and its cousins: previous smaller, circular arrays",
            "Daily-temperatures style problems: distance to the next bigger value",
            "Why it's O(n): every index is pushed and popped at most once",
            "Largest rectangle in a histogram",
            "Trapping rain water: the stack view and the two-pointer view",
            "Sliding window maximum with a deque",
            "Sum of subarray minimums: the contribution trick and ties",
        ],
        brief=md("""
            - A **monotonic stack** keeps its values sorted. Before pushing x, pop everything x "beats".
            - When an index is popped, the newcomer is its **next greater** (or smaller) element; what's left below is its **previous** one.
            - Each index is pushed once and popped once: **O(n)** total despite the nested loop.
            - **Daily temperatures:** store indices, so the answer is `i - popped`.
            - **Largest rectangle:** increasing stack; a popped bar spans from the new top + 1 to i − 1. A 0 sentinel flushes the stack.
            - **Rain water:** a stack fills it layer by layer; two pointers use O(1) space.
            - **Sliding window max:** a deque of indices, values decreasing; drop the front once it leaves the window.
            - **Sum of subarray minimums:** add `a[i] × (choices of left end) × (choices of right end)`.
            - **Trap:** using `<` on both sides with duplicates counts some subarrays twice; make one side strict and the other non-strict.
        """),
        deep=md("""
            ### The one idea
            "For every element, find the nearest element to its right that is bigger." The brute force scans right from each index: O(n²). Notice that once a bigger value arrives, every smaller value waiting before it has found its answer and will never matter again. Keep the waiting indices on a stack; their values are **decreasing** from bottom to top, because anything smaller than a newcomer gets resolved and popped.

            ```python
            def next_greater(a):
                ans, st = [-1] * len(a), []         # st holds indices still waiting
                for i, x in enumerate(a):
                    while st and a[st[-1]] < x:     # x is the answer for these
                        ans[st.pop()] = x
                    st.append(i)
                return ans

            print(next_greater([4, 2, 6, 6, 1, 5]))   # [6, 6, -1, -1, 5, -1]
            ```

            ```cpp
            std::vector<int> nextGreater(const std::vector<int>& a) {
                std::vector<int> ans(a.size(), -1), st;      // st holds indices
                for (int i = 0; i < (int)a.size(); i++) {
                    while (!st.empty() && a[st.back()] < a[i]) {
                        ans[st.back()] = a[i];
                        st.pop_back();
                    }
                    st.push_back(i);
                }
                return ans;
            }
            ```

            ```java
            int[] nextGreater(int[] a) {
                int[] ans = new int[a.length];
                Arrays.fill(ans, -1);
                Deque<Integer> st = new ArrayDeque<>();      // indices
                for (int i = 0; i < a.length; i++) {
                    while (!st.isEmpty() && a[st.peek()] < a[i]) ans[st.pop()] = a[i];
                    st.push(i);
                }
                return ans;
            }
            ```

            **Why O(n):** the inner `while` looks quadratic, but each index enters the stack once and leaves at most once, so the total number of pops over the whole run is at most n.

            **Variations you should be able to derive on the spot:**
            - Next *smaller*: flip the comparison (keep an increasing stack).
            - *Previous* greater: after popping, the top of the stack (if any) is the previous greater element of `i`.
            - **Distance** instead of value (days until a warmer day in Delhi's forecast): store `i - j` for each popped `j`.
            - **Circular** array: loop `i` from 0 to 2n − 1 and use `a[i % n]`, pushing only in the first pass.
            - **Stock span** (how many consecutive days up to today had a price ≤ today's): pop while the top is ≤ today; the span is `i - (top if any else -1)`.
            - Strict `<` vs `<=` decides what happens to **equal** values: with `<`, equal values wait for something strictly bigger.

            ### Largest rectangle in a histogram
            Keep an increasing stack of bar indices. When bar `i` is lower than the top, the top bar can't extend right any further. Its rectangle spans from just after the new top (its previous smaller bar) to `i - 1`:

            ```python
            def largest_rectangle(h):
                st, best = [], 0
                for i, x in enumerate(h + [0]):       # sentinel flushes the stack
                    while st and h[st[-1]] >= x:
                        height = h[st.pop()]
                        left = st[-1] if st else -1
                        best = max(best, height * (i - left - 1))
                    st.append(i)
                return best

            print(largest_rectangle([2, 4, 4, 1, 3]))   # 8
            ```

            The same routine, run on each row of a 0/1 matrix with heights of consecutive 1s, gives the largest all-ones rectangle in O(rows × cols).

            ### Trapping rain water
            Water above bar `i` is `min(max left, max right) - h[i]`. Three solutions, all worth naming: prefix and suffix maximum arrays (O(n) space); a decreasing stack that fills water in horizontal layers whenever a taller bar closes a dip; and **two pointers**, which is the one to code: move the side with the lower wall, because that wall already bounds the water there.

            ```python
            def trap(h):
                l, r, lmax, rmax, water = 0, len(h) - 1, 0, 0, 0
                while l < r:
                    if h[l] < h[r]:
                        lmax = max(lmax, h[l]); water += lmax - h[l]; l += 1
                    else:
                        rmax = max(rmax, h[r]); water += rmax - h[r]; r -= 1
                return water

            print(trap([3, 0, 2, 0, 4]))   # 7
            ```

            ### Sliding window maximum: the monotonic queue
            For the maximum of every window of size k, keep a **deque of indices** whose values decrease from front to back. A new element evicts smaller ones from the back (they can never be a maximum while it is in the window); the front is evicted when its index falls out of the window. The front is always the window maximum. O(n) total, O(k) space. Storing indices, not values, is what lets you tell when the front has expired. The same deque speeds up DP of the form `dp[i] = a[i] + max(dp[i-k..i-1])` (see the DP optimisation topic), and it is how streaming dashboards keep "highest UPI transactions per second over the last minute" without re-scanning.

            ### Sum of subarray minimums: count contributions
            Instead of enumerating O(n²) subarrays, ask how many subarrays have `a[i]` as their minimum. If `L` is the distance to the previous strictly smaller element and `R` the distance to the next smaller-or-equal one, there are `L × R` such subarrays, and the answer is the sum of `a[i] × L × R`. Two monotonic passes give every `L` and `R` in O(n). Making one side strict and the other non-strict assigns each subarray with tied minimums to exactly one index; strict on both sides counts it twice. Problems usually ask for the answer modulo 10⁹ + 7, and in C++ or Java the products need 64-bit arithmetic. The same trick gives "sum of subarray maximums" and "sum of (max − min) over all subarrays".

            Use it when: the problem asks for the nearest bigger or smaller element, spans, widths bounded by smaller bars, or a max or min over every window.
        """),
        interview=[
            card("Find the next greater element for every element of an array. Complexity?",
                 "Scan left to right with a stack of indices whose values decrease. While the current value is bigger than the top's value, pop the top and record the current value as its answer; then push the current index. O(n) time because each index is pushed and popped once, O(n) space.",
                 twists=["The array is circular. What changes?", "Now return the previous smaller element instead. Which comparison and which moment do you read the answer?"]),
            card("Your monotonic stack solution has a while loop inside a for loop. Defend O(n).",
                 "Count operations per element rather than per loop: each index is pushed exactly once and popped at most once, so the while loop runs at most n times in total across the whole scan.",
                 twists=["What change would make it really O(n²)?"], trap=True),
            card("How do you find the largest rectangle in a histogram in O(n)?",
                 "Keep an increasing stack of indices. When a bar lower than the top arrives, pop the top: its height is fixed, its right edge is i − 1 and its left edge is the new top + 1. Track the maximum area, and add a height-0 sentinel at the end to empty the stack.",
                 twists=["How does this solve the largest rectangle of 1s in a binary matrix?", "Why do equal heights not break the answer whether you pop on >= or >?"]),
            card("Give the O(1)-space solution for trapping rain water and why it is correct.",
                 "Two pointers from both ends with running left and right maxima. Move the side whose current bar is lower: the water there is bounded by its own side's maximum, because the other side already has a wall at least that tall.",
                 twists=["Which other two O(n) solutions exist, and what do they cost in space?"]),
            card("Sliding window maximum in O(n)?",
                 "A deque of indices with decreasing values. For each i: pop from the back while the back's value is <= a[i]; push i; pop the front if it is <= i − k; once i >= k − 1, the front is the window maximum.",
                 twists=["Why store indices and not values?", "A heap also works. What does it cost, and how do you handle stale entries?"]),
            card("Compute the sum of minimums of all subarrays in O(n).",
                 "For each index, find how far it can extend left before a strictly smaller value and right before a smaller-or-equal value. It is the minimum of left × right subarrays, so add a[i] × left × right. Two monotonic stack passes give the distances.",
                 twists=["What goes wrong with [2, 2] if both sides use strictly smaller?", "How would you get the sum of (max − min) over all subarrays?"], trap=True),
        ],
        checks=[
            predict("""
                def next_greater(a):
                    ans, st = [-1] * len(a), []
                    for i, x in enumerate(a):
                        while st and a[st[-1]] < x:
                            ans[st.pop()] = x
                        st.append(i)
                    return ans

                print(next_greater([3, 8, 2, 5, 5, 9]))
                """, ["[8, 9, 5, 9, 9, -1]", "[8, 9, 5, 5, 9, -1]", "[8, -1, 5, 9, 9, -1]", "[8, 9, 5, 9, 9, 9]"], 0,
                    "Each 5 waits for something strictly bigger, so both get 9. Nothing beats 9, so it stays -1."),
            predict("""
                temps = [31, 29, 33, 30, 30, 35]
                wait, st = [0] * len(temps), []
                for i, t in enumerate(temps):
                    while st and temps[st[-1]] < t:
                        j = st.pop()
                        wait[j] = i - j
                    st.append(i)
                print(wait)
                """, ["[2, 1, 3, 2, 1, 0]", "[2, 1, 3, 1, 1, 0]", "[1, 1, 3, 2, 1, 0]", "[2, 1, 3, 2, 1, 1]"], 0,
                    "Storing indices gives distances. Day 3 (30) waits for 35 at day 5: 2 days; the equal 30 doesn't count as warmer."),
            predict("""
                std::vector<int> h{2, 4, 4, 1, 3};
                h.push_back(0);
                std::vector<int> st;
                long long best = 0;
                for (int i = 0; i < (int)h.size(); i++) {
                    while (!st.empty() && h[st.back()] >= h[i]) {
                        long long height = h[st.back()]; st.pop_back();
                        int left = st.empty() ? -1 : st.back();
                        best = std::max(best, height * (i - left - 1));
                    }
                    st.push_back(i);
                }
                std::cout << best << "\\n";
                """, ["8", "6", "4", "5"], 0,
                    "The two 4s make a 4 × 2 = 8 rectangle; 2 × 3 = 6 and 1 × 5 = 5 are smaller.", lang="cpp"),
            predict("""
                int[] a = {1, 3, -1, -3, 5, 3, 6, 7};
                int k = 3;
                Deque<Integer> dq = new ArrayDeque<>();
                StringBuilder out = new StringBuilder();
                for (int i = 0; i < a.length; i++) {
                    while (!dq.isEmpty() && a[dq.peekLast()] <= a[i]) dq.pollLast();
                    dq.offerLast(i);
                    if (dq.peekFirst() <= i - k) dq.pollFirst();
                    if (i >= k - 1) out.append(a[dq.peekFirst()]).append(' ');
                }
                System.out.println(out.toString().trim());
                """, ["3 3 5 5 6 7", "3 3 -1 5 6 7", "1 3 5 5 6 7", "3 5 5 6 7 7"], 0,
                    "The deque front is always the largest value still inside the window.", lang="java"),
            review("An AI wrote sliding window maximum. What's the bug?", """
                from collections import deque
                def window_max(a, k):
                    dq, out = deque(), []
                    for i, x in enumerate(a):
                        while dq and a[dq[-1]] <= x:
                            dq.pop()
                        dq.append(i)
                        if dq[0] < i - k:
                            dq.popleft()
                        if i >= k - 1:
                            out.append(a[dq[0]])
                    return out
                """, ["Line 8: should be `<= i - k`; as written the window is k + 1 wide", "Line 5: should be `<`, not `<=`",
                      "Line 10: should be `i >= k`", "Nothing is wrong"], 0,
                     "Index i − k is already outside a window of size k ending at i. With `<` it lingers one step too long, e.g. [9, 1, 1] with k = 2 gives [9, 9]."),
            review("An AI wrote sum of subarray minimums. On which input is it wrong?", """
                def sum_mins(a):
                    n = len(a)
                    left, right, st = [0] * n, [0] * n, []
                    for i in range(n):
                        while st and a[st[-1]] > a[i]: st.pop()
                        left[i] = i - (st[-1] if st else -1)
                        st.append(i)
                    st = []
                    for i in range(n - 1, -1, -1):
                        while st and a[st[-1]] > a[i]: st.pop()
                        right[i] = (st[-1] if st else n) - i
                        st.append(i)
                    return sum(a[i] * left[i] * right[i] for i in range(n))
                """, ["[3, 1, 2]: the first loop should pop on `<`", "[2, 2]: both passes stop at equal values, so it returns 4 instead of 6",
                      "[1, 2, 3]: the second loop runs the wrong way", "Nothing is wrong"], 1,
                     "Both loops stop at an equal value, so [2, 2] gets only 2 × 1 × 1 per index. Make one side pop on `>=` so ties are counted exactly once."),
            fill("Fill in the comparison so this prints each element's next strictly greater value: `[3, 3, -1]`.", """
                a = [2, 2, 3]
                ans, st = [-1] * len(a), []
                for i, x in enumerate(a):
                    while st and ____:
                        ans[st.pop()] = x
                    st.append(i)
                print(ans)
                """, ["a[st[-1]] < x", "a[st[-1]] <= x", "a[st[-1]] > x"], 0,
                 "With `<=`, the second 2 would pop the first and wrongly become its 'greater' element.", expect="[3, 3, -1]"),
            predict("""
                def trap(h):
                    l, r, lmax, rmax, water = 0, len(h) - 1, 0, 0, 0
                    while l < r:
                        if h[l] < h[r]:
                            lmax = max(lmax, h[l]); water += lmax - h[l]; l += 1
                        else:
                            rmax = max(rmax, h[r]); water += rmax - h[r]; r -= 1
                    return water

                print(trap([3, 0, 2, 0, 4]), trap([5, 4, 3]))
                """, ["7 0", "9 0", "7 2", "6 0"], 0,
                    "Water is bounded by the lower of the two tallest walls: 3 + 1 + 3 = 7. A falling slope holds nothing."),
            concept("Why is a monotonic stack algorithm O(n) even though it has a loop inside a loop?",
                    ["Each index is pushed once and popped at most once", "The inner loop runs at most log n times", "Stacks have O(1) operations, so loops don't matter",
                     "It isn't; it's O(n²) in the worst case"], 0,
                    "Count work per element, not per loop: at most n pushes and n pops in the whole run."),
            scenario("A trading app shows, for each day, how many consecutive days up to and including today the Sensex closed at or below today's close. Best approach?",
                     ["A stack of indices with decreasing closes: pop while the top's close is <= today's, span = i - top", "Sort the closes",
                      "A min-heap of closes", "Binary search on each day"], 0,
                     "This is the previous-greater-element pattern (stock span): O(n) for the whole history."),
            concept("In largest rectangle in a histogram, why append a bar of height 0 at the end?",
                    ["It forces every remaining bar off the stack so its area is counted", "It avoids an empty input crash only", "It makes the stack decreasing",
                     "It doubles the speed"], 0,
                    "Bars still on the stack at the end never met a lower bar. A 0 is lower than all of them and flushes them through the same code."),
            order("Put the lines in order: the next-greater loop that prints `[4, 5, -1, -1]`.", [
                "a = [1, 4, 5, 2]",
                "ans, st = [-1] * len(a), []",
                "for i, x in enumerate(a):",
                "    while st and a[st[-1]] < x:",
                "        ans[st.pop()] = x",
                "    st.append(i)",
                "print(ans)",
            ], "Resolve everything x beats, then push x's index. 1 is beaten by 4, 4 by 5, and nothing beats 5 or 2.", expect="[4, 5, -1, -1]"),
        ],
        hook=hook(
            "Picture a queue of short people at a Diwali mela looking right for someone taller. The moment a tall person walks in, every shorter person in front of them has found their answer and leaves the line. Nobody waits twice.",
            "Pop everything the newcomer beats; each element is pushed once and popped once.",
        ),
    ),
    topic(
        "algo-sq-parsing", "Stack-based parsing and design: decode string, simplify path, circular queue", "interview", 2, 5, 24,
        covers=[
            "Decode string with nested counts, e.g. 2[ab3[c]]",
            "Simplifying a Unix file path (., .., repeated slashes)",
            "Collision simulations: opposite-moving values on a line",
            "Designing a circular queue (ring buffer) and telling empty from full",
            "Browser history with two stacks (and the array-plus-pointer alternative)",
            "Removing adjacent duplicates, including the k-in-a-row variant",
        ],
        brief=md("""
            - Nesting means a stack: at `[` **save the current state**; at `]` pop it and combine.
            - **Decode string** `2[ab3[c]]`: push `(text so far, count)` at `[`; at `]` do `prev + cur * count`. Counts can have several digits.
            - **Simplify path:** split on `/`; skip empty parts and `.`; `..` pops if the stack isn't empty; join with `/`.
            - **Collisions:** only a right-mover on the stack meeting a left-mover collides; resolve in a `while` loop.
            - **Circular queue:** fixed array, `head` and `size`; the next free slot is `(head + size) % cap`.
            - **Browser history:** back stack, current page, forward stack; visiting a new page clears forward.
            - **Adjacent duplicates:** push characters, pop when the top matches; for k-in-a-row store `[char, count]`.
            - **Trap:** in a ring buffer, `head == tail` means both empty and full unless you keep a count or leave one slot unused.
        """),
        deep=md("""
            ### The pattern: save the outer context
            Every problem here processes input left to right and, at some point, has to **pause** what it's doing, handle something nested or newer, then **resume**. The stack holds the paused work.

            ### Decode string
            `2[ab3[c]]` expands to `abcccabccc`. At `[`, push the text built so far and the pending count, then start fresh. At `]`, pop them and glue: `prev + cur * count`.

            ```python
            def decode(s):
                st, cur, k = [], "", 0
                for ch in s:
                    if ch.isdigit():
                        k = k * 10 + int(ch)        # counts like 12 have two digits
                    elif ch == "[":
                        st.append((cur, k))
                        cur, k = "", 0
                    elif ch == "]":
                        prev, times = st.pop()
                        cur = prev + cur * times
                    else:
                        cur += ch
                return cur

            print(decode("2[ab3[c]]"))   # abcccabccc
            ```

            Cost is O(length of the output), which can be exponential in the input length (`9[9[9[a]]]` is 729 characters). Say so when asked for complexity. In Java build with `StringBuilder`; a recursive descent parser (a function that returns at `]`) is an equally good answer.

            ### Simplify a Unix path
            ```python
            def simplify(path):
                st = []
                for part in path.split("/"):
                    if part == "..":
                        if st:
                            st.pop()                  # '..' at the root stays at the root
                    elif part and part != ".":
                        st.append(part)               # '...' is a real name
                return "/" + "/".join(st)

            print(simplify("/srv//app/./logs/../conf/"))   # /srv/app/conf
            ```

            This is what `os.path.normpath` does lexically. A real filesystem can disagree when a directory is a symbolic link, which is why `realpath` exists. Path normalisation also matters for security: a web server that serves files must normalise `../` before checking the path stays inside its folder, or `/static/../../etc/passwd` escapes it (path traversal).

            ### Collision simulation
            An original version: trucks on a one-lane ghat road, positive numbers driving east, negative west, the magnitude is the weight. When an east-bound truck meets a west-bound one, the lighter leaves the road; equal weights both stop. Only "positive on the stack, negative arriving" can meet, so:

            ```python
            def survivors(trucks):
                st = []
                for x in trucks:
                    alive = True
                    while alive and x < 0 and st and st[-1] > 0:
                        if st[-1] < -x:
                            st.pop()              # the stack truck loses; keep checking
                        else:
                            if st[-1] == -x:
                                st.pop()          # equal weights: both leave
                            alive = False         # x loses
                    if alive:
                        st.append(x)
                return st

            print(survivors([4, 7, -6, -9, 3]))   # [-9, 3]
            ```

            O(n): each value is pushed and popped at most once.

            ### Design a circular queue (ring buffer)
            A fixed array reused in a circle: no shifting, no allocation after construction.

            ```python
            class RingQueue:
                def __init__(self, cap):
                    self.buf, self.head, self.size = [None] * cap, 0, 0
                def enqueue(self, x):
                    if self.size == len(self.buf):
                        return False
                    self.buf[(self.head + self.size) % len(self.buf)] = x
                    self.size += 1
                    return True
                def dequeue(self):
                    if self.size == 0:
                        return None
                    x = self.buf[self.head]
                    self.head = (self.head + 1) % len(self.buf)
                    self.size -= 1
                    return x
            ```

            ```cpp
            class RingQueue {
                std::vector<int> buf; int head = 0, size = 0;
            public:
                explicit RingQueue(int cap) : buf(cap) {}
                bool enqueue(int x) {
                    if (size == (int)buf.size()) return false;
                    buf[(head + size) % buf.size()] = x; size++;
                    return true;
                }
                std::optional<int> dequeue() {
                    if (size == 0) return std::nullopt;
                    int x = buf[head]; head = (head + 1) % buf.size(); size--;
                    return x;
                }
            };
            ```

            ```java
            class RingQueue {
                private final int[] buf; private int head = 0, size = 0;
                RingQueue(int cap) { buf = new int[cap]; }
                boolean enqueue(int x) {
                    if (size == buf.length) return false;
                    buf[(head + size) % buf.length] = x; size++;
                    return true;
                }
                Integer dequeue() {
                    if (size == 0) return null;
                    int x = buf[head]; head = (head + 1) % buf.length; size--;
                    return x;
                }
            }
            ```

            With only `head` and `tail` indices, `head == tail` is ambiguous: empty or full? Fix it with a count (above) or by leaving one slot unused (full when `(tail + 1) % cap == head`). When the capacity is a power of two, `i & (cap - 1)` replaces `%`, which is why low-latency systems size rings that way. Ring buffers are everywhere: network card receive queues, Linux `io_uring`, audio buffers, logging, and the LMAX Disruptor used in exchange-style trading systems. A quant interviewer may ask for a single-producer single-consumer version where each side owns one index.

            ### Browser history
            Keep a back stack, the current page and a forward stack. Back moves the current page to forward and pops from back; forward does the reverse; **visiting** a new page pushes the current one to back and **clears forward**. The same model is undo and redo in an editor. An alternative stores pages in one array with a current index and a logical end, so "go back 5 steps" is O(1) instead of O(5).

            ### Removing adjacent duplicates
            Push each character; if it equals the top, pop instead. Removals can expose new pairs (`xyyx` → `xx` → empty), and the stack handles that chain for free. For "remove k equal characters in a row", store `[char, count]` and pop when the count reaches k: O(n) for any k.

            Use it when: input has nesting or "undo the most recent", or a design asks for bounded FIFO storage without allocation.
        """),
        interview=[
            card("Decode a string like 3[x2[yz]]. How, and what is the complexity?",
                 "Scan once with a stack of (text before the bracket, repeat count). Digits build the count; '[' pushes and resets; ']' pops and sets cur = prev + cur × count. Time and space are proportional to the output length, which can be exponential in the input.",
                 twists=["Which input breaks a version that reads the count with int(ch)?", "Write it recursively instead. What does each call return?"]),
            card("Simplify a Unix-style absolute path.",
                 "Split on '/', skip empty parts and '.', pop on '..' if the stack isn't empty, push anything else (including '...'), and return '/' + '/'.join(stack). O(n).",
                 twists=["Why is lexical simplification not always the same as the real directory when symlinks exist?", "What security bug appears if a file server skips this step?"]),
            card("Design a circular queue with fixed capacity.",
                 "Use an array, a head index and a size. Enqueue writes at (head + size) % cap if size < cap; dequeue reads buf[head], then advances head modulo cap. All operations O(1), no allocation after construction.",
                 twists=["With only head and tail and no size, how do you tell empty from full?", "Why do low-latency systems choose a power-of-two capacity?"], trap=True),
            card("Design browser history with back, forward and visit.",
                 "Two stacks around a current page. Back pushes current onto forward and pops from back; forward is symmetric; visit pushes current onto back and clears the forward stack.",
                 twists=["Why must visit clear the forward stack?", "Make back(steps) O(1) for any number of steps."]),
            card("Simulate collisions between values moving left and right on a line.",
                 "Keep a stack of survivors. A negative value collides only with positive values on top of the stack: pop smaller ones, stop if it is smaller, remove both if equal. Each value is pushed and popped at most once: O(n).",
                 twists=["Why do a negative followed by a positive never collide?"]),
            card("Remove adjacent duplicates repeatedly from a string.",
                 "Push each character; when it equals the top, pop instead of pushing. The stack handles chains automatically. For k in a row, store (char, count) pairs and pop at count k. O(n) time.",
                 twists=["Why is calling replace in a loop until nothing changes slower?"]),
        ],
        checks=[
            predict("""
                def decode(s):
                    st, cur, k = [], "", 0
                    for ch in s:
                        if ch.isdigit():
                            k = k * 10 + int(ch)
                        elif ch == "[":
                            st.append((cur, k)); cur, k = "", 0
                        elif ch == "]":
                            prev, times = st.pop()
                            cur = prev + cur * times
                        else:
                            cur += ch
                    return cur

                print(decode("2[ab3[c]]"), len(decode("12[xy]")))
                """, ["abcccabccc 24", "abcabcccc 24", "abcccabccc 4", "abccabcc 24"], 0,
                    "The inner 3[c] expands first inside each copy of 'ab…'. Multi-digit counts work because k accumulates."),
            predict("""
                def simplify(path):
                    st = []
                    for part in path.split("/"):
                        if part == "..":
                            if st:
                                st.pop()
                        elif part and part != ".":
                            st.append(part)
                    return "/" + "/".join(st)

                print(simplify("/srv//app/./logs/../conf/"), simplify("/../.../"))
                """, ["/srv/app/conf /...", "/srv/app/logs/conf /", "/srv/app/conf /", "/srv//app/conf /..."], 0,
                    "'..' at the root does nothing; '...' is an ordinary directory name, not a special one."),
            predict("""
                def survivors(xs):
                    st = []
                    for x in xs:
                        alive = True
                        while alive and x < 0 and st and st[-1] > 0:
                            if st[-1] < -x:
                                st.pop()
                            else:
                                if st[-1] == -x:
                                    st.pop()
                                alive = False
                        if alive:
                            st.append(x)
                    return st

                print(survivors([4, 7, -6, -9, 3]), survivors([6, -6, 2]), survivors([-2, 5]))
                """, ["[-9, 3] [2] [-2, 5]", "[7, 3] [2] [-2, 5]", "[-9, 3] [6, 2] [5]", "[-9, 3] [] [-2, 5]"], 0,
                    "7 beats -6, then -9 beats 7 and 4. Equal 6 and -6 both vanish. A left-mover before a right-mover never meets it."),
            predict("""
                #include <bits/stdc++.h>
                class RingQueue {
                    std::vector<int> buf; int head = 0, size = 0;
                public:
                    explicit RingQueue(int cap) : buf(cap) {}
                    bool enqueue(int x) {
                        if (size == (int)buf.size()) return false;
                        buf[(head + size) % buf.size()] = x; size++;
                        return true;
                    }
                    int dequeue() { int x = buf[head]; head = (head + 1) % buf.size(); size--; return x; }
                };
                int main() {
                    RingQueue q(3);
                    for (int x : {1, 2, 3}) q.enqueue(x);
                    bool ok = q.enqueue(4);
                    int a = q.dequeue();
                    q.enqueue(4);
                    int b = q.dequeue(), c = q.dequeue(), d = q.dequeue();
                    std::cout << ok << " " << a << " " << b << c << d << "\\n";
                }
                """, ["0 1 234", "1 1 234", "0 1 423", "0 4 123"], 0,
                    "The full queue rejects 4. After 1 leaves, 4 wraps into slot 0 but still comes out last: FIFO order survives the wrap.", lang="cpp"),
            predict("""
                Deque<String> back = new ArrayDeque<>(), fwd = new ArrayDeque<>();
                String cur = "home";
                for (String url : new String[]{"irctc", "pnr", "seat"}) { back.push(cur); cur = url; fwd.clear(); }
                for (int i = 0; i < 2; i++) { fwd.push(cur); cur = back.pop(); }
                back.push(cur); cur = "upi"; fwd.clear();
                System.out.println(cur + " " + back.peek() + " " + fwd.size());
                """, ["upi irctc 0", "upi pnr 0", "upi irctc 2", "seat irctc 0"], 0,
                    "Two steps back lands on 'irctc'. Visiting 'upi' pushes 'irctc' onto back and wipes the forward pages.", lang="java"),
            review("An AI wrote decode string. Which input breaks it?", """
                def decode(s):
                    st, cur = [], ""
                    for ch in s:
                        if ch.isdigit():
                            st.append((cur, int(ch)))
                            cur = ""
                        elif ch == "[":
                            continue
                        elif ch == "]":
                            prev, k = st.pop()
                            cur = prev + cur * k
                        else:
                            cur += ch
                    return cur
                """, ["'10[a]': each digit is treated as its own count", "'2[a]': it returns 'a'", "'a2[b]': prefix text is lost",
                      "Nothing is wrong"], 0,
                     "'1' and '0' each push a frame, so '10[a]' gives an empty string instead of ten a's. Accumulate k = k * 10 + digit and push at '['."),
            review("An AI wrote a ring buffer. What's wrong?", """
                class Ring:
                    def __init__(self, cap):
                        self.buf = [None] * cap
                        self.head = self.tail = 0
                    def is_empty(self):
                        return self.head == self.tail
                    def is_full(self):
                        return self.head == self.tail
                    def push(self, x):
                        if self.is_full():
                            return False
                        self.buf[self.tail] = x
                        self.tail = (self.tail + 1) % len(self.buf)
                        return True
                """, ["Lines 6 and 8: empty and full use the same test, so a new ring is 'full' and push always fails",
                      "Line 13: should be `% (len(self.buf) - 1)`", "Line 3: the buffer should grow", "Nothing is wrong"], 0,
                     "head == tail can't mean both. Keep a size counter, or treat (tail + 1) % cap == head as full and waste one slot."),
            review("An AI wrote path simplification. Which input crashes it?", """
                def simplify(path):
                    st = []
                    for part in path.split("/"):
                        if part == "..":
                            st.pop()
                        elif part and part != ".":
                            st.append(part)
                    return "/" + "/".join(st)
                """, ["'/../x': popping an empty list raises IndexError", "'/a//b': empty parts are pushed", "'/a/./b': '.' is pushed",
                      "Nothing is wrong"], 0,
                     "'..' at the root must do nothing. Guard with `if st: st.pop()`."),
            fill("Fill in so repeated adjacent pairs vanish and this prints `z`.", """
                def clean(s):
                    st = []
                    for ch in s:
                        if st and st[-1] == ch:
                            ____
                        else:
                            st.append(ch)
                    return "".join(st)

                print(clean("xyyxz"))
                """, ["st.pop()", "continue", "st.append(ch)"], 0,
                 "Removing 'yy' exposes 'xx', which the next match removes. `continue` would keep the first of each pair.", expect="z"),
            scenario("You're adding undo and redo to a notes app. A user types A, B, C, presses undo twice, then types D. What should redo do now?",
                     ["Nothing: typing D clears the redo stack", "Restore B", "Restore B and C", "Restore C after D"], 0,
                     "Like browser history, a new action starts a new branch, so the forward (redo) stack is cleared."),
            concept("Why do low-latency ring buffers often use a power-of-two capacity?",
                    ["`i & (cap - 1)` replaces the slower `%` for wrapping", "It makes the buffer grow automatically", "It avoids needing a head index",
                     "Powers of two use less memory"], 0,
                    "For cap = 2ᵏ, i mod cap equals i AND (cap − 1), a single cheap instruction."),
            order("Put the lines in order: remove k = 3 equal characters in a row, printing `cc`.", [
                "st = []",
                "for ch in 'abbbaacc':",
                "    if st and st[-1][0] == ch:",
                "        st[-1][1] += 1",
                "    else:",
                "        st.append([ch, 1])",
                "    if st[-1][1] == 3: st.pop()",
                "print(''.join(c * n for c, n in st))",
            ], "Count runs on the stack; popping 'bbb' merges the a's into a run of 3, which pops too.", expect="cc"),
        ],
        hook=hook(
            "Reading nested brackets is like answering a phone call while cooking: you note where you stopped, take the call, and when it ends you pick up exactly where you left off. A second call during the first works the same way.",
            "At an opener, save your state on the stack; at a closer, pop it and combine.",
        ),
    ),
]

MEDIA = {
    "algo-sq-basics": [
        diagram(
            "A queue from two stacks",
            "Push into the inbox. Pop from the outbox; only when it is empty, pour the whole inbox into it, which reverses the order once.",
            [
                box("push", "push(x)", 0, 0, "always O(1)", "name"),
                box("in", "inbox stack", 1, 0, "newest on top", "plain"),
                box("move", "pour all", 2, 0, "only if outbox empty", "accent"),
                box("out", "outbox stack", 3, 0, "oldest on top", "plain"),
                box("pop", "pop()", 4, 0, "amortised O(1)", "name"),
            ],
            [arrow("push", "in"), arrow("in", "move"), arrow("move", "out"), arrow("out", "pop")],
        ),
    ],
    "algo-sq-monotonic": [
        diagram(
            "Next greater element: 6 arrives",
            "The stack holds indices still waiting (values 4, 2). 6 beats both, so each gets 6 as its answer and leaves; then 6 waits.",
            [
                box("st", "stack: [4, 2]", 0, 0, "decreasing, waiting", "object"),
                box("x", "x = 6 arrives", 1, 0, "compare with top", "name"),
                box("p2", "pop 2", 2, 0, "next greater of 2 is 6", "accent"),
                box("p4", "pop 4", 3, 0, "next greater of 4 is 6", "accent"),
                box("push", "push 6", 4, 0, "stack: [6]", "plain"),
            ],
            [arrow("st", "x"), arrow("x", "p2"), arrow("p2", "p4"), arrow("p4", "push")],
        ),
    ],
    "algo-sq-parsing": [
        diagram(
            "Ring buffer of capacity 4",
            "head points at the oldest item; the next write goes to (head + size) % cap, wrapping from the last slot back to slot 0.",
            [
                box("s0", "slot 0", 0, 0, "next write (wrapped)", "accent"),
                box("s1", "slot 1", 1, 0, "head: oldest", "name"),
                box("s2", "slot 2", 2, 0, "item", "plain"),
                box("s3", "slot 3", 3, 0, "newest", "plain"),
                box("info", "size = 3", 2, 1, "full when size == cap", "muted"),
            ],
            [arrow("s1", "s2"), arrow("s2", "s3"), arrow("s3", "s0", "wraps", True)],
        ),
    ],
}
