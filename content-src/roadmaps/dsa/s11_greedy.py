from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 11,
    "id": "algo-greedy",
    "title": "Greedy and intervals",
    "goal": "Know when a greedy choice is safe and solve interval problems quickly.",
}

TOPICS = [
    topic(
        "algo-greedy-basics", "Greedy choices and how to prove them", "interview", 3, 5, 25,
        covers=[
            "The exchange argument (and 'greedy stays ahead')",
            "Activity selection: sort by end time",
            "Jump game greedy: track the farthest reach",
            "Gas station: total check plus restart after a negative tank",
            "Greedy vs DP: when greedy fails (coin change)",
            "Sorting as the first step of greedy",
        ],
        brief=md("""
            - A **greedy** algorithm takes the locally best choice at each step and never undoes it. It's correct only if that choice is provably safe.
            - **Exchange argument:** take any optimal answer, swap its first choice for the greedy one, show it gets no worse, repeat.
            - **Activity selection:** sort meetings by **end time**; take each one that starts at or after the last taken one ends.
            - **Jump game:** keep `reach`, the farthest index you can get to. If `i > reach`, you're stuck.
            - **Gas station:** a start exists only if total gas ≥ total cost. If the tank goes negative at `i`, restart at `i + 1`.
            - **Greedy vs DP:** coins `{1, 3, 4}`, amount 6: greedy gives 4+1+1, best is 3+3. No proof, no greedy.
            - Most greedy solutions start with a sort. The sort key is the real decision.
            - **Trap:** sorting meetings by start time or by length instead of by end time.
        """),
        deep=md("""
            ### What makes a choice "greedy"
            A greedy algorithm builds the answer one piece at a time, always picks what looks best right now, and never looks back. That makes it fast (usually a sort plus one pass, O(n log n)) and short. The danger is that a plausible greedy is often wrong. It is right when two things hold: some optimal answer begins with the greedy choice (the **greedy-choice property**), and what remains after that choice is a smaller copy of the same problem (**optimal substructure**).

            ### The exchange argument
            Activity selection: given meetings `[start, end)`, choose the most that don't overlap. Greedy: always take the meeting that **ends first** among those still possible.

            Proof by exchange. Let OPT be any best schedule, sorted by end. Greedy's first meeting g ends no later than OPT's first meeting o (g ends earliest of all). Swap o for g: g finishes no later, so it can't clash with OPT's second meeting. The schedule is still valid and just as large, and now it agrees with greedy on the first choice. Apply the same step to the rest. That is the whole technique: **swap in the greedy choice and show nothing gets worse.** A sister technique, **greedy stays ahead**, shows that after every step greedy's partial answer is at least as good as any other's (here: greedy's k-th meeting ends no later than anyone's k-th).

            ```python
            def max_meetings(meetings):            # [(start, end)], end exclusive
                count, last_end = 0, float("-inf")
                for s, e in sorted(meetings, key=lambda m: m[1]):
                    if s >= last_end:              # starts after the last chosen one ends
                        count += 1
                        last_end = e
                return count

            print(max_meetings([(1, 4), (3, 5), (0, 6), (5, 7), (8, 9), (5, 9)]))  # 3
            ```

            ```cpp
            int maxMeetings(vector<pair<int, int>> m) {          // {start, end}
                sort(m.begin(), m.end(), [](auto& a, auto& b) { return a.second < b.second; });
                int count = 0;
                long long lastEnd = LLONG_MIN;
                for (auto [s, e] : m)
                    if (s >= lastEnd) { count++; lastEnd = e; }
                return count;
            }
            ```

            ```java
            int maxMeetings(int[][] m) {                         // {start, end}
                Arrays.sort(m, (a, b) -> Integer.compare(a[1], b[1]));
                int count = 0;
                long lastEnd = Long.MIN_VALUE;
                for (int[] x : m)
                    if (x[0] >= lastEnd) { count++; lastEnd = x[1]; }
                return count;
            }
            ```

            Why not other keys? **Earliest start** fails on `(0,10), (1,2), (3,4)`: it takes the long one and gets 1 instead of 2. **Shortest first** fails on `(1,5), (4,7), (6,10)`: the short middle one blocks both others. In Java, compare with `Integer.compare`, not `a[1] - b[1]`, which overflows for large values.

            ### Jump game
            `a[i]` is the longest jump allowed from index i. Can you reach the last index? Everything reachable forms a prefix, so one number describes it: `reach`, the farthest index reachable so far.

            ```python
            def can_reach(a):
                reach = 0
                for i, x in enumerate(a):
                    if i > reach:
                        return False
                    reach = max(reach, i + x)
                return True
            ```

            O(n) time, O(1) space. For the **fewest jumps**, think BFS in levels: track the end of the current level and the farthest point the next level reaches; each time `i` hits the level end, add a jump.

            ### Gas station
            A circular road; station i gives `gas[i]` and the drive to i+1 costs `cost[i]`. Two facts solve it. If `sum(gas) < sum(cost)`, no start works. Otherwise drive from `start` with a running tank; if the tank goes negative at i, no station from `start` to i can be the start either, because each of them would arrive at i with even less (they skip a prefix whose balance was non-negative). So jump to `start = i + 1` and reset the tank. One pass, O(n).

            ### When greedy fails
            Coin change, "fewest coins": with `{1, 3, 4}` and amount 6, largest-first gives 4+1+1 but 3+3 is better. Greedy happens to be right for **canonical** systems such as the 1-2-5 series of rupee notes and coins, but for an arbitrary set you need DP in O(amount × coins). The same story: **fractional** knapsack is greedy (best value per kg first), **0/1** knapsack is not.

            ### The sort is the decision
            Typical shape: sort by a key, then scan once. End time for activity selection, deadline for "minimise the worst lateness", value per weight for fractional knapsack. If you can't prove a key, test it: compare the greedy against a brute force on a few hundred random tiny inputs. A wrong greedy usually breaks within seconds.

            Use it when: you want a max or min count or cost, a sort makes the choices look independent, and you can say the exchange argument in one sentence. Otherwise reach for DP.
        """),
        interview=[
            card("How do you prove a greedy algorithm is correct?",
                 "Exchange argument: take any optimal solution, replace its first choice with the greedy choice, show it stays valid and no worse, then repeat on the rest. Or 'greedy stays ahead': after every step greedy's partial answer is at least as good as any other's.",
                 twists=["Your greedy passes every example. The interviewer asks 'are you sure?'. What do you do in two minutes?",
                         "What two properties must a problem have for greedy to work?"]),
            card("In activity selection, why sort by end time and not by start time or length?",
                 "The meeting that ends first leaves the most room for everything after it, and the exchange argument proves it. Earliest start fails on (0,10),(1,2),(3,4); shortest first fails on (1,5),(4,7),(6,10).",
                 twists=["Give a counterexample to 'pick the meeting with the fewest clashes' or explain why it's hard to prove."], trap=True),
            card("Does greedy coin change (largest coin first) always give the fewest coins?",
                 "No. It works for canonical systems like 1, 2, 5, 10, but fails for {1, 3, 4} with amount 6 (4+1+1 vs 3+3). For an arbitrary set use DP: O(amount × number of coins).",
                 twists=["Your country's coins are canonical. Why might an interviewer still want the DP?"], trap=True),
            card("Gas station: why can you skip every station between the old start and the station where the tank went negative?",
                 "Any station k in between starts with an empty tank, while the old start reached k with a non-negative tank. So k arrives at the failing station with no more fuel and fails too. The next candidate is i + 1.",
                 twists=["Total gas equals total cost exactly. Is there always a valid start?"]),
            card("Jump game: can you reach the last index? Do it in O(n).",
                 "Scan once keeping the farthest reachable index. If the current index is beyond it, return false; otherwise extend it with i + a[i].",
                 twists=["Now return the minimum number of jumps. What changes?"]),
        ],
        checks=[
            predict("""
                def count(meetings, touching_ok):
                    n, last = 0, float("-inf")
                    for s, e in sorted(meetings, key=lambda m: m[1]):
                        if (s >= last) if touching_ok else (s > last):
                            n += 1
                            last = e
                    return n

                m = [(1, 2), (2, 3), (3, 4), (1, 3)]
                print(count(m, True), count(m, False))
                """, ["3 2", "3 3", "2 2", "4 2"], 0,
                    "With `>=` a meeting may start the moment the last one ends: (1,2),(2,3),(3,4). With `>` touching meetings clash, so only (1,2),(3,4) fit."),
            predict("""
                def can_reach(a):
                    reach = 0
                    for i, x in enumerate(a):
                        if i > reach:
                            return False
                        reach = max(reach, i + x)
                    return True

                print(can_reach([2, 3, 1, 1, 0]), can_reach([3, 2, 1, 0, 4]))
                """, ["True False", "True True", "False False", "False True"], 0,
                    "In the second list every route lands on the 0 at index 3, so reach stays 3 and index 4 is never reached."),
            predict("""
                def greedy(coins, amt):
                    n = 0
                    for c in sorted(coins, reverse=True):
                        n += amt // c
                        amt %= c
                    return n

                def dp(coins, amt):
                    best = [0] + [float("inf")] * amt
                    for a in range(1, amt + 1):
                        best[a] = min(best[a - c] + 1 for c in coins if c <= a)
                    return best[amt]

                print(greedy([1, 3, 4], 6), dp([1, 3, 4], 6))
                """, ["3 2", "2 2", "3 3", "2 3"], 0,
                    "Greedy takes 4, then 1 and 1. DP finds 3 + 3."),
            concept("You must pick the most non-overlapping meetings. Which sort key gives a provably correct greedy?",
                    ["End time, ascending", "Start time, ascending", "Duration, ascending", "Number of clashes, ascending"], 0,
                    "Earliest end leaves the most room; the exchange argument proves it. The others all have small counterexamples."),
            review("An AI wrote this to book the most talks in one hall. Which input shows the bug?", """
                def most_talks(talks):                  # (start, end)
                    talks.sort()                        # sort the talks
                    n, last = 0, float("-inf")
                    for s, e in talks:
                        if s >= last:
                            n += 1
                            last = e
                    return n
                """, ["[(0, 10), (1, 2), (3, 4)]: it sorts by start, takes (0, 10) and returns 1 instead of 2",
                      "[]: it crashes on an empty list", "[(1, 2)]: it returns 0", "Nothing is wrong"], 0,
                     "Tuples sort by start time first. Sort by end time: `talks.sort(key=lambda t: t[1])`."),
            review("An AI wrote this for the circular fuel route. What's wrong?", """
                def start_station(gas, cost):
                    start = tank = 0
                    for i in range(len(gas)):
                        tank += gas[i] - cost[i]
                        if tank < 0:
                            start, tank = i + 1, 0
                    return start
                """, ["It never checks sum(gas) >= sum(cost), so for an impossible trip it returns a start anyway (even len(gas))",
                      "Line 6: it should restart at i, not i + 1", "It is O(n²)", "Nothing is wrong"], 0,
                     "The single pass only finds the right start when a start exists. With gas [1, 1] and cost [2, 2] it returns 2, an index that doesn't exist. Return -1 when the total is negative."),
            scenario("You're building cashback for a payments app. Vouchers come in ₹1, ₹7 and ₹10 and the product manager wants the fewest vouchers for any amount. A teammate proposes 'largest voucher first'. What do you say?",
                     ["It fails: ₹14 becomes 10+1+1+1+1 (5 vouchers) instead of 7+7 (2); use DP over amounts",
                      "It's fine; largest first is always optimal", "Sort vouchers ascending and take the smallest first",
                      "Use a heap of vouchers"], 0,
                     "{1, 7, 10} is not a canonical system. A DP over amounts (O(amount × 3)) is exact."),
            fill("Fill in the stuck test so the jump game prints `True False`.", """
                def can_reach(a):
                    reach = 0
                    for i, x in enumerate(a):
                        if ____:
                            return False
                        reach = max(reach, i + x)
                    return True

                print(can_reach([2, 3, 1, 1, 4]), can_reach([3, 2, 1, 0, 4]))
                """, ["i > reach", "i >= reach", "i > reach + 1", "reach > i"], 0,
                 "You are stuck only when the index itself is beyond the farthest reachable point.", expect="True False"),
            predict("""
                vector<pair<int, int>> m{{9, 12}, {1, 3}, {2, 5}, {4, 8}, {3, 4}, {8, 10}};
                sort(m.begin(), m.end(), [](auto& a, auto& b) { return a.second < b.second; });
                int count = 0, lastEnd = INT_MIN;
                for (auto [s, e] : m)
                    if (s >= lastEnd) { count++; lastEnd = e; }
                cout << count << "\\n";
                """, ["4", "3", "5", "2"], 0,
                    "By end time: take (1,3), (3,4), (4,8), (8,10); skip (2,5) and (9,12).", lang="cpp"),
            predict("""
                int[] gas = {4, 1, 6, 2, 5}, cost = {3, 5, 2, 4, 3};
                int total = 0, tank = 0, start = 0;
                for (int i = 0; i < gas.length; i++) {
                    total += gas[i] - cost[i];
                    tank += gas[i] - cost[i];
                    if (tank < 0) { start = i + 1; tank = 0; }
                }
                System.out.println(total < 0 ? -1 : start);
                """, ["2", "0", "1", "-1"], 0,
                    "Balances are 1, -4, 4, -2, 2. The tank dips below zero at station 1, so the start moves to 2, and the total (+1) says a start exists.", lang="java"),
            concept("Which problem does a simple greedy solve exactly?",
                    ["Fractional knapsack: take items by best value per kg, splitting the last one",
                     "0/1 knapsack: take items by best value per kg", "Fewest coins for any coin set", "Longest simple path in a graph"], 0,
                    "When items can be split, the best ratio first is provably optimal. Without splitting, a high-ratio item can waste capacity, so 0/1 needs DP."),
            order("Put the lines in order: the O(n) jump game that prints `True False`.", [
                "def can_reach(a):",
                "    reach = 0",
                "    for i, x in enumerate(a):",
                "        if i > reach:",
                "            return False",
                "        reach = max(reach, i + x)",
                "    return True",
                "print(can_reach([2, 0, 1, 0]), can_reach([1, 0, 2]))",
            ], "Test for being stuck before extending the reach, and only return True after the loop.", expect="True False"),
        ],
        hook=hook(
            "A greedy algorithm is a hungry guest at a wedding buffet who fills the plate at the first counter. Sometimes that's the best meal; sometimes the biryani was two counters away. The exchange argument is checking that swapping your first dish for the biryani could never make the plate better.",
            "Greedy is a claim. Prove it by exchange, or break it with a tiny counterexample.",
        ),
    ),
    topic(
        "algo-greedy-intervals", "Interval problems", "interview", 3, 5, 28,
        covers=[
            "Merging overlapping intervals",
            "Inserting an interval into a sorted list",
            "Meeting rooms: minimum rooms = peak overlap",
            "Non-overlapping intervals: fewest removals",
            "Sweep line with +1/-1 events and tie order",
            "Intersections of two sorted interval lists",
            "Closed vs half-open intervals: does [1,2] touch [2,3]?",
        ],
        brief=md("""
            - **Merge:** sort by start. If the next interval starts at or before the current end, set `end = max(end, next_end)`; otherwise start a new block. O(n log n).
            - **Insert** into a sorted, disjoint list in O(n): copy those ending earlier, absorb the overlapping ones, copy the rest.
            - **Minimum rooms** is the peak number of meetings running at once: a min-heap of end times, or sorted starts and ends with two pointers.
            - **Fewest removals** to leave no overlap = n − (most non-overlapping you can keep), found by sorting on end time.
            - **Sweep line:** +1 at each start, −1 at each end, sort, keep a running sum. For half-open intervals, ends go before starts at equal times.
            - **Two sorted lists' intersections:** two pointers; overlap is `[max(starts), min(ends)]`; advance the one that ends first.
            - **Trap:** not asking whether touching intervals overlap. It flips every `<` and `<=`.
        """),
        deep=md("""
            ### Merge intervals
            Sort by start, then each interval either extends the last block or opens a new one.

            ```python
            def merge(intervals):
                out = []
                for s, e in sorted(intervals):
                    if out and s <= out[-1][1]:            # overlaps or touches the last block
                        out[-1][1] = max(out[-1][1], e)    # max: it may sit inside the block
                    else:
                        out.append([s, e])
                return out

            print(merge([[9, 12], [1, 4], [3, 5], [20, 22], [5, 7], [11, 15]]))
            # [[1, 7], [9, 15], [20, 22]]
            ```

            ```cpp
            vector<array<int, 2>> merge(vector<array<int, 2>> v) {
                sort(v.begin(), v.end());
                vector<array<int, 2>> out;
                for (auto& [s, e] : v) {
                    if (!out.empty() && s <= out.back()[1]) out.back()[1] = max(out.back()[1], e);
                    else out.push_back({s, e});
                }
                return out;
            }
            ```

            ```java
            int[][] merge(int[][] v) {
                Arrays.sort(v, (a, b) -> Integer.compare(a[0], b[0]));
                List<int[]> out = new ArrayList<>();
                for (int[] x : v) {
                    int[] last = out.isEmpty() ? null : out.get(out.size() - 1);
                    if (last != null && x[0] <= last[1]) last[1] = Math.max(last[1], x[1]);
                    else out.add(new int[]{x[0], x[1]});
                }
                return out.toArray(new int[0][]);
            }
            ```

            Forgetting `max` is the classic bug: `[1, 10]` followed by `[2, 3]` would shrink the block to end at 3.

            ### Insert into a sorted list
            The list is already sorted and disjoint, so no sort is needed: three phases in O(n).

            ```python
            def insert(intervals, new):
                s, e = new
                out, i, n = [], 0, len(intervals)
                while i < n and intervals[i][1] < s:       # entirely before the new one
                    out.append(intervals[i]); i += 1
                while i < n and intervals[i][0] <= e:      # overlapping: absorb
                    s, e = min(s, intervals[i][0]), max(e, intervals[i][1]); i += 1
                out.append([s, e])
                return out + intervals[i:]
            ```

            Binary search can find the two boundaries in O(log n), but building a new list is still O(n). If inserts keep coming (a calendar app), store intervals in a balanced tree (`TreeMap`, `std::map`, `sortedcontainers`) keyed by start.

            ### Meeting rooms: the peak overlap
            Sort by start. Keep a min-heap of end times for rooms in use. If the earliest-ending room is free by this start, reuse it; otherwise open a new room. The heap never shrinks, so its final size is the answer.

            ```python
            import heapq
            def min_rooms(meetings):
                ends = []
                for s, e in sorted(meetings):
                    if ends and ends[0] <= s:
                        heapq.heapreplace(ends, e)        # reuse the room that frees first
                    else:
                        heapq.heappush(ends, e)
                return len(ends)
            ```

            The same number falls out of two sorted arrays: walk starts in order, and each time the next end is ≤ the current start, one room frees up.

            ### Fewest removals
            "Remove the fewest intervals so the rest don't overlap" is activity selection in disguise: keep the most by sorting on end time, then answer n − kept. An equivalent version sorts by start and, on each clash, drops whichever interval ends later.

            ### Sweep line with events
            Turn every interval into two events, `(start, +1)` and `(end, −1)`, sort, and keep a running count. The maximum count is the peak overlap. With tuples, `(t, -1)` sorts before `(t, +1)`, so ends are handled first, which is right for half-open meetings. The same sweep gives total covered length (add the gap whenever the count is positive), peak concurrent users from login/logout logs, or whether a cab pool ever exceeds its seats. When coordinates are small integers, a **difference array** (`d[s] += 1; d[e] -= 1`, then prefix sums) does it without sorting.

            ### Intersections of two sorted lists
            Two people's free slots, both sorted and disjoint: compare the current pair, record `[max(starts), min(ends)]` if it is non-empty, then advance whichever ends first. That interval can't meet anything later in the other list, so dropping it is safe. O(m + n).

            ### Closed or half-open?
            Meetings are usually half-open, `[9, 10)` and `[10, 11)` don't clash. Ranges of seat numbers or pages are usually closed, `[1, 2]` and `[2, 3]` share 2. This one decision changes `<=` vs `<` in merge and the tie order in a sweep, so ask before coding.

            Use it when: the input is ranges of time, positions or IDs. Sort by start to merge, insert or count rooms; sort by end to keep the most.
        """),
        interview=[
            card("How do you merge overlapping intervals, and what's the complexity?",
                 "Sort by start, then scan: if the next start is at most the current end, extend the end with max(end, next end), else start a new block. O(n log n) for the sort, O(n) extra for the output.",
                 twists=["Why `max(end, e)` and not just `e`?", "Intervals arrive one at a time from a stream. What data structure keeps them merged?"]),
            card("What's the minimum number of meeting rooms for a list of meetings?",
                 "The peak number of meetings in progress at once. Sort by start and keep a min-heap of end times, reusing the room that frees first; or sort starts and ends separately and sweep. O(n log n).",
                 twists=["Why must an end be processed before a start at the same time?", "Also return which room each meeting gets."]),
            card("Fewest intervals to remove so the rest don't overlap?",
                 "n minus the maximum number of non-overlapping intervals, which greedy finds by sorting on end time and keeping each interval that starts after the last kept one ends.",
                 twists=["Sort by start instead. On a clash, which of the two do you drop, and why?"]),
            card("Intersect two sorted lists of disjoint intervals.",
                 "Two pointers. The overlap of the current pair is [max of starts, min of ends] if non-empty. Then advance the interval with the smaller end, since it can't overlap anything further in the other list. O(m + n).",
                 twists=["Why is it safe to advance the one that ends first and not the one that starts first?"]),
            card("Do [1, 2] and [2, 3] overlap?",
                 "It depends on the convention. Closed intervals share the point 2, half-open ones (most meeting problems) don't. Ask, then use <= or < and the matching event tie order consistently.",
                 twists=["Your merge returns [[1, 3]] for [[1, 2], [2, 3]] but the product wants two separate slots. What one character changes?"], trap=True),
        ],
        checks=[
            predict("""
                def merge(intervals):
                    out = []
                    for s, e in sorted(intervals):
                        if out and s <= out[-1][1]:
                            out[-1][1] = max(out[-1][1], e)
                        else:
                            out.append([s, e])
                    return out

                print(merge([[3, 4], [1, 10], [2, 3], [11, 12]]))
                """, ["[[1, 10], [11, 12]]", "[[1, 4], [11, 12]]", "[[1, 12]]", "[[1, 10], [2, 4], [11, 12]]"], 0,
                    "[2, 3] and [3, 4] sit inside [1, 10], and `max` keeps the end at 10. 11 > 10, so [11, 12] stays separate."),
            predict("""
                import heapq
                def min_rooms(meetings):
                    ends = []
                    for s, e in sorted(meetings):
                        if ends and ends[0] <= s:
                            heapq.heapreplace(ends, e)
                        else:
                            heapq.heappush(ends, e)
                    return len(ends)

                print(min_rooms([(1, 5), (2, 3), (3, 6), (5, 8), (7, 9)]))
                """, ["2", "3", "5", "1"], 0,
                    "At most two meetings run at any moment; every later meeting reuses the room that freed first."),
            predict("""
                ev = []
                for s, e in [(1, 3), (3, 5), (5, 7)]:
                    ev += [(s, 1), (e, -1)]

                def peak(events):
                    cur = best = 0
                    for _, d in events:
                        cur += d
                        best = max(best, cur)
                    return best

                print(peak(sorted(ev)), peak(sorted(ev, key=lambda x: (x[0], -x[1]))))
                """, ["1 2", "1 1", "2 2", "2 1"], 0,
                    "Plain tuple order puts (3, -1) before (3, 1): the end is counted first, so back-to-back meetings never overlap. Starts-first counts them as overlapping."),
            predict("""
                def intersect(A, B):
                    i = j = 0
                    out = []
                    while i < len(A) and j < len(B):
                        lo, hi = max(A[i][0], B[j][0]), min(A[i][1], B[j][1])
                        if lo <= hi:
                            out.append([lo, hi])
                        if A[i][1] < B[j][1]:
                            i += 1
                        else:
                            j += 1
                    return out

                print(intersect([[0, 3], [5, 9], [12, 14]], [[2, 6], [8, 13]]))
                """, ["[[2, 3], [5, 6], [8, 9], [12, 13]]", "[[2, 3], [5, 6], [8, 9]]", "[[2, 6], [8, 13]]", "[[0, 14]]"], 0,
                    "Each pair contributes its overlap; the interval that ends first is dropped each time."),
            concept("To remove the fewest intervals so no two overlap, which greedy is correct?",
                    ["Sort by end; keep each interval that starts after the last kept one ends; answer n − kept",
                     "Sort by length; remove the longest first", "Sort by start; remove every interval that overlaps its neighbour",
                     "Remove the interval with the most overlaps, repeat"], 0,
                    "It's activity selection: keeping the most is the same as removing the fewest."),
            review("An AI wrote this merge. Which input gives a wrong answer?", """
                def merge(iv):
                    iv.sort()
                    out = [iv[0]]
                    for s, e in iv[1:]:
                        if s <= out[-1][1]:
                            out[-1][1] = e
                        else:
                            out.append([s, e])
                    return out
                """, ["[[1, 10], [2, 3]]: line 6 shrinks the block to [1, 3]; also an empty list crashes on line 3",
                      "[[1, 2], [3, 4]]: it merges them", "[[2, 3], [1, 4]]: the sort is wrong", "Nothing is wrong"], 0,
                     "Use `max(out[-1][1], e)` and handle the empty input. (It also mutates the caller's lists, which may surprise them.)"),
            review("An AI wrote this to count meeting rooms. What's wrong?", """
                def rooms(m):
                    m.sort()
                    r = 1
                    for i in range(1, len(m)):
                        if m[i][0] < m[i - 1][1]:
                            r += 1
                    return r
                """, ["It never frees rooms: [(1,3),(2,4),(3,5),(4,6)] needs 2 but it returns 4 (and returns 1 for no meetings)",
                      "Line 5 should use <=", "It should sort by end time", "Nothing is wrong"], 0,
                     "Clashing with the previous meeting isn't the same as needing a new room. Track when each room frees up with a min-heap of end times."),
            scenario("You're building interview scheduling. The interviewer's and candidate's free slots for the day are each sorted and non-overlapping. How do you list every slot when both are free?",
                     ["Two pointers: take [max start, min end] of the current pair if non-empty, advance the one that ends first",
                      "Merge both lists together and return the merged blocks", "Nested loops over every pair, then sort",
                      "A min-heap of all end times"], 0,
                     "Intersection, not union. Two pointers give O(m + n) and output is already sorted."),
            fill("Fill in the first loop's test so inserting [5, 10] prints `[[1, 2], [4, 10], [11, 13]]`.", """
                def insert(intervals, new):
                    s, e = new
                    out, i, n = [], 0, len(intervals)
                    while i < n and ____:
                        out.append(intervals[i]); i += 1
                    while i < n and intervals[i][0] <= e:
                        s, e = min(s, intervals[i][0]), max(e, intervals[i][1]); i += 1
                    out.append([s, e])
                    return out + intervals[i:]

                print(insert([[1, 2], [4, 6], [8, 9], [11, 13]], [5, 10]))
                """, ["intervals[i][1] < s", "intervals[i][0] < s", "intervals[i][1] <= e", "intervals[i][0] > e"], 0,
                 "Copy an interval unchanged only if it ends before the new one starts.", expect="[[1, 2], [4, 10], [11, 13]]"),
            predict("""
                vector<array<int, 2>> v{{5, 8}, {1, 2}, {7, 9}, {2, 4}, {10, 11}};
                sort(v.begin(), v.end());
                vector<array<int, 2>> out;
                for (auto& [s, e] : v) {
                    if (!out.empty() && s <= out.back()[1]) out.back()[1] = max(out.back()[1], e);
                    else out.push_back({s, e});
                }
                for (auto& [s, e] : out) cout << s << "-" << e << " ";
                """, ["1-4 5-9 10-11", "1-2 2-4 5-9 10-11", "1-4 5-11", "1-9 10-11"], 0,
                    "[1,2] and [2,4] touch and merge, [5,8] and [7,9] overlap, and 10 > 9 keeps [10,11] apart.", lang="cpp"),
            predict("""
                int[][] m = {{9, 11}, {10, 12}, {11, 13}, {9, 10}, {12, 14}};
                Arrays.sort(m, (a, b) -> Integer.compare(a[0], b[0]));
                PriorityQueue<Integer> ends = new PriorityQueue<>();
                for (int[] x : m) {
                    if (!ends.isEmpty() && ends.peek() <= x[0]) ends.poll();
                    ends.add(x[1]);
                }
                System.out.println(ends.size());
                """, ["2", "3", "1", "5"], 0,
                    "At any moment at most two meetings run; each later one takes the room whose meeting just ended.", lang="java"),
            order("Put the lines in order: merge intervals, printing `[[1, 6]]`.", [
                "def merge(iv):",
                "    out = []",
                "    for s, e in sorted(iv):",
                "        if out and s <= out[-1][1]:",
                "            out[-1][1] = max(out[-1][1], e)",
                "        else:",
                "            out.append([s, e])",
                "    return out",
                "print(merge([[4, 6], [1, 3], [2, 4]]))",
            ], "Sort, then extend or open a block; return after the loop.", expect="[[1, 6]]"),
        ],
        hook=hook(
            "Think of an auto-rickshaw driver's day log. Overlapping trips merge into one busy block. The number of autos a stand needs is how many are out at the busiest moment, and two drivers' common free time is where both logs are empty.",
            "Sort by start to merge and count rooms; sort by end to keep the most.",
        ),
    ),
    topic(
        "algo-greedy-heaps", "Greedy with heaps: scheduling and rearranging", "interview", 3, 5, 30,
        covers=[
            "Task scheduler with a cooldown",
            "Reorganise a string so no two neighbours match",
            "IPO: maximise capital with k projects",
            "Minimum cost to connect ropes (Huffman merging)",
            "Course schedule III: most courses before their deadlines",
            "Why the heap keeps the greedy choice correct (and fast)",
        ],
        brief=md("""
            - When the best choice changes as you go, keep the candidates in a **heap**: each greedy pick costs O(log n) instead of a rescan.
            - **Connect ropes:** always join the two shortest; joining costs their sum. This is Huffman merging.
            - **Task scheduler** (cooldown n): with top frequency f shared by m tasks, the length is `max(len(tasks), (f − 1)(n + 1) + m)`.
            - **Reorganise string:** possible only if the top count ≤ `(len + 1) // 2`. Place the most frequent char that isn't the one just placed.
            - **IPO:** sort projects by required capital; push every affordable profit into a max-heap; take the biggest, k times.
            - **Course schedule III:** sort by deadline, take each course, and when the total time passes the deadline, drop the longest course taken.
            - **Trap:** Python's `heapq` is a min-heap. Push negated values for a max-heap.
        """),
        deep=md("""
            ### Why a heap
            A sort fixes the order once. Some greedy choices depend on what has just become available (IPO) or what is left after earlier choices (ropes, scheduling). A heap keeps that changing set and hands you its best element in O(log n). The heap doesn't prove anything; each problem still needs its own exchange argument. It just turns an O(n²) "rescan for the best" into O(n log n).

            ### Minimum cost to connect ropes
            Joining ropes of length a and b costs a + b, and the new rope can be joined again. Every rope's length is paid once for each join it takes part in, so short ropes should be joined first and long ropes last. Exchange argument: in any optimal sequence of joins, the two shortest ropes can be swapped into the very first join without raising the cost. That is exactly Huffman coding.

            ```python
            import heapq
            def connect_cost(ropes):
                heapq.heapify(ropes)
                total = 0
                while len(ropes) > 1:
                    a, b = heapq.heappop(ropes), heapq.heappop(ropes)
                    total += a + b
                    heapq.heappush(ropes, a + b)
                return total

            print(connect_cost([8, 4, 6, 12]))   # 10 + 18 + 30 = 58
            ```

            ```cpp
            long long connectCost(const vector<int>& ropes) {
                priority_queue<long long, vector<long long>, greater<long long>> pq(ropes.begin(), ropes.end());
                long long total = 0;
                while (pq.size() > 1) {
                    long long a = pq.top(); pq.pop();
                    long long b = pq.top(); pq.pop();
                    total += a + b;
                    pq.push(a + b);
                }
                return total;
            }
            ```

            ```java
            long connectCost(int[] ropes) {
                PriorityQueue<Long> pq = new PriorityQueue<>();
                for (int r : ropes) pq.add((long) r);
                long total = 0;
                while (pq.size() > 1) {
                    long a = pq.poll(), b = pq.poll();
                    total += a + b;
                    pq.add(a + b);
                }
                return total;
            }
            ```

            Use 64-bit totals: 10⁵ ropes of length 10⁴ easily pass 2³¹. Sorting once and joining left to right is **not** the same: after the first join, the new rope may no longer be the shortest.

            ### Task scheduler
            Each task takes one slot and the same task needs n other slots between runs. Let f be the highest frequency and m how many tasks have it. Build f − 1 frames of n + 1 slots, each starting with the most frequent tasks, then a last frame holding the m top tasks: `(f − 1)(n + 1) + m`. Other tasks fill idle gaps. If there are so many distinct tasks that no gap is left, the answer is just `len(tasks)`, hence the `max`. For `AAABBC` with n = 2: `(3 − 1)·3 + 1 = 7`, e.g. `A B C A B _ A`. To output an actual order, simulate with a max-heap of counts plus a queue of tasks cooling down.

            ### Reorganise a string
            If one character fills more than half the slots (top count > `(len + 1) // 2`), two copies must touch, so it's impossible. Otherwise take the most frequent character each turn, but keep the one just used out of the heap for a single turn:

            ```python
            from collections import Counter
            def reorganise(s):
                heap = [(-c, ch) for ch, c in Counter(s).items()]
                heapq.heapify(heap)
                out, held = [], None                 # held: the char used last turn
                while heap:
                    c, ch = heapq.heappop(heap)
                    out.append(ch)
                    if held:
                        heapq.heappush(heap, held)
                    held = (c + 1, ch) if c + 1 < 0 else None
                return "".join(out) if len(out) == len(s) else ""
            ```

            Using the most frequent first stops it from piling up at the end. An O(n) alternative skips the heap: write the most frequent character at indices 0, 2, 4, …, then fill the rest of the even slots and then the odd slots with the others.

            ### IPO: grow your capital
            You have capital w and may do at most k projects; each needs `capital[i]` to start and adds `profit[i]`. Sort projects by capital. Each round, push the profits of all newly affordable projects into a max-heap and take the largest. If the heap is empty, stop early. Why it's safe: among the projects you can afford, the largest profit leaves you with the most money, and more money can only unlock more projects. O(n log n + k log n).

            ### Course schedule III
            Each course has a duration and a last day; you take one at a time from day 0. Sort by last day. Add each course, and if the running total passes its last day, remove the **longest** course taken so far (possibly this one).

            ```python
            def max_courses(courses):              # (duration, last_day)
                taken, total = [], 0               # max-heap via negatives
                for dur, last in sorted(courses, key=lambda c: c[1]):
                    heapq.heappush(taken, -dur)
                    total += dur
                    if total > last:
                        total += heapq.heappop(taken)   # adds a negative: drops the longest
                return len(taken)
            ```

            Dropping any one course gives the same count; dropping the longest frees the most time for later courses. Sorting by deadline means the courses kept so far can always run back to back in that order.

            ### The pattern
            Each heap holds the candidates whose best member is the greedy choice: the two shortest ropes, the best affordable profit, the longest course to sacrifice, the task with the most work left. Name what the heap holds, say why its top is safe to take, and the code follows.

            Use it when: a greedy choice must be made repeatedly from a set that grows or shrinks between choices.
        """),
        interview=[
            card("Minimum cost to connect ropes: why always join the two shortest?",
                 "Each rope's length is paid once per join it is part of, so short ropes should be joined most often and long ones least. An exchange argument shows the two shortest can always be the first join of an optimal plan. It's Huffman coding, O(n log n) with a min-heap.",
                 twists=["Write the total cost in terms of each rope's depth in the merge tree.", "Why does sorting once and joining left to right fail?"]),
            card("Task scheduler with cooldown n: what's the shortest schedule length?",
                 "With top frequency f shared by m tasks, max(len(tasks), (f − 1)(n + 1) + m). The frames of the most frequent task set the minimum; extra distinct tasks only fill idle slots until none are left.",
                 twists=["Tasks AAAABBBCC with n = 0: what's the answer and why?", "When is the formula's first term (the length) the answer?"]),
            card("When is it impossible to rearrange a string so no two neighbours are equal?",
                 "When the most frequent character appears more than (len + 1) // 2 times. Otherwise place the most frequent remaining character that differs from the last one placed, using a max-heap.",
                 twists=["Generalise: equal characters must be at least k apart. What changes in the heap approach?"]),
            card("IPO: why sort by capital and use a max-heap of profits?",
                 "Sorting by capital lets a pointer add projects as they become affordable; the max-heap picks the largest affordable profit. Taking the biggest profit gives the most capital, which can only unlock more projects. O(n log n).",
                 twists=["If profits could be negative, when would you stop?"]),
            card("Course schedule III: why drop the longest course when you run out of time?",
                 "Any single removal brings the count back to the same number, but removing the longest frees the most time, so later courses fit more easily. Sorting by deadline first keeps the kept set feasible in that order.",
                 twists=["Why sort by deadline and not by duration?"], trap=True),
        ],
        checks=[
            predict("""
                import heapq
                def connect_cost(ropes):
                    heapq.heapify(ropes)
                    total = 0
                    while len(ropes) > 1:
                        a, b = heapq.heappop(ropes), heapq.heappop(ropes)
                        total += a + b
                        heapq.heappush(ropes, a + b)
                    return total

                print(connect_cost([5, 2, 9, 3]))
                """, ["34", "19", "38", "29"], 0,
                    "2+3 = 5, then 5+5 = 10, then 9+10 = 19: 5 + 10 + 19 = 34."),
            predict("""
                from collections import Counter
                def least_slots(tasks, n):
                    counts = Counter(tasks).values()
                    f = max(counts)
                    m = sum(1 for c in counts if c == f)
                    return max(len(tasks), (f - 1) * (n + 1) + m)

                print(least_slots("AAABBC", 2), least_slots("ABCABC", 1))
                """, ["7 6", "7 5", "6 6", "9 6"], 0,
                    "AAABBC: 2 frames of 3 plus 1 = 7. ABCABC: the formula gives 5, but six tasks need six slots and no idling."),
            predict("""
                import heapq
                from collections import Counter
                def reorganise(s):
                    heap = [(-c, ch) for ch, c in Counter(s).items()]
                    heapq.heapify(heap)
                    out, held = [], None
                    while heap:
                        c, ch = heapq.heappop(heap)
                        out.append(ch)
                        if held:
                            heapq.heappush(heap, held)
                        held = (c + 1, ch) if c + 1 < 0 else None
                    return "".join(out) if len(out) == len(s) else ""

                print(reorganise("aab"), repr(reorganise("aaab")))
                """, ["aba ''", "aba 'aba'", "aab ''", "aba 'abaa'"], 0,
                    "Three a's in four slots can't be separated, so the loop runs out with an 'a' still held and the length check returns ''."),
            predict("""
                import heapq
                def max_capital(k, w, profits, capital):
                    projects = sorted(zip(capital, profits))
                    best, i = [], 0
                    for _ in range(k):
                        while i < len(projects) and projects[i][0] <= w:
                            heapq.heappush(best, -projects[i][1])
                            i += 1
                        if not best:
                            break
                        w -= heapq.heappop(best)
                    return w

                print(max_capital(3, 1, [2, 1, 4, 10, 3], [0, 1, 2, 5, 4]))
                """, ["17", "10", "20", "13"], 0,
                    "With 1 you can afford profits 2 and 1: take 2 (w = 3). Now 4 is affordable: w = 7. Now 3 and 10: take 10, w = 17."),
            concept("In Python, how do you get a max-heap of numbers with `heapq`?",
                    ["Push negated values and negate again when you pop", "Call heapq.heapify(xs, reverse=True)",
                     "Use heapq.nlargest after every push", "Sort the list in reverse once; it stays a max-heap"], 0,
                    "`heapq` only provides a min-heap. Negating flips the order; for tuples, negate the key field."),
            review("An AI wrote this for the rope-joining cost. Which input proves it wrong?", """
                def connect(ropes):
                    ropes.sort()
                    total, cur = 0, ropes[0]
                    for r in ropes[1:]:
                        cur += r            # join the growing rope with the next one
                        total += cur
                    return total
                """, ["[1, 1, 1, 1]: it returns 9, but joining pairs costs 2 + 2 + 4 = 8",
                      "[4, 6, 8, 12]: it returns the wrong total", "[5]: it crashes", "Nothing is wrong"], 0,
                     "After the first join the growing rope is often longer than the remaining ones, so it stops being one of the two shortest. Only a heap keeps picking the true two shortest. (On [4, 6, 8, 12] it happens to give 58.)"),
            review("An AI wrote this to rearrange a string so no neighbours match. What's wrong?", """
                from collections import Counter
                def reorganise(s):
                    cnt = Counter(s)
                    out = []
                    while cnt:
                        ch = max(cnt, key=cnt.get)
                        out.append(ch)
                        cnt[ch] -= 1
                        if cnt[ch] == 0:
                            del cnt[ch]
                    return "".join(out)
                """, ["It takes the most frequent char even if it was just placed: 'aab' returns 'aab'; it also never reports impossible inputs",
                      "Line 6: max over a Counter raises an error", "It runs forever on 'aab'", "Nothing is wrong"], 0,
                     "The greedy needs the 'not the one just used' rule and the (len + 1) // 2 feasibility check. Rescanning with max is also O(n·k) instead of O(n log k)."),
            scenario("A learning app lets a student pick courses, each with a length in days and a last day to finish for a certificate. Courses run one at a time from today. The student wants as many certificates as possible. What's the plan?",
                     ["Sort by last day; add each course; if the total passes its last day, drop the longest course taken so far",
                      "Sort by length and take the shortest courses first until time runs out",
                      "Take courses in the order the student added them", "Try every subset"], 0,
                     "Shortest first ignores deadlines: a short course with a late deadline can push out an urgent one. The deadline sort plus 'drop the longest' max-heap is the provable greedy."),
            fill("Fill in the test so the function prints `3`.", """
                import heapq
                def max_courses(courses):
                    taken, total = [], 0
                    for dur, last in sorted(courses, key=lambda c: c[1]):
                        heapq.heappush(taken, -dur)
                        total += dur
                        if ____:
                            total += heapq.heappop(taken)
                    return len(taken)

                print(max_courses([(3, 3), (2, 5), (4, 6), (1, 6)]))
                """, ["total > last", "total >= last", "dur > last", "len(taken) > last"], 0,
                 "Finishing exactly on the last day is fine, so only a total strictly beyond it forces a drop.", expect="3"),
            predict("""
                vector<int> ropes{3, 7, 1, 4};
                priority_queue<long long, vector<long long>, greater<long long>> pq(ropes.begin(), ropes.end());
                long long total = 0;
                while (pq.size() > 1) {
                    long long a = pq.top(); pq.pop();
                    long long b = pq.top(); pq.pop();
                    total += a + b;
                    pq.push(a + b);
                }
                cout << total << "\\n";
                """, ["27", "15", "30", "22"], 0,
                    "1+3 = 4, 4+4 = 8, 7+8 = 15: 4 + 8 + 15 = 27. `greater` makes the priority_queue a min-heap.", lang="cpp"),
            predict("""
                String tasks = "AAABBBCCD";
                int n = 3;
                int[] cnt = new int[26];
                for (char c : tasks.toCharArray()) cnt[c - 'A']++;
                int f = Arrays.stream(cnt).max().getAsInt();
                int m = (int) Arrays.stream(cnt).filter(c -> c == f).count();
                System.out.println(Math.max(tasks.length(), (f - 1) * (n + 1) + m));
                """, ["10", "9", "12", "11"], 0,
                    "A and B both appear 3 times: (3 − 1)·4 + 2 = 10, which beats the 9 tasks.", lang="java"),
            order("Put the lines in order: the rope-joining cost, printing `58`.", [
                "import heapq",
                "def connect_cost(ropes, total=0):",
                "    heapq.heapify(ropes)",
                "    while len(ropes) > 1:",
                "        a, b = heapq.heappop(ropes), heapq.heappop(ropes)",
                "        total += a + b",
                "        heapq.heappush(ropes, a + b)",
                "    return total",
                "print(connect_cost([8, 4, 6, 12]))",
            ], "Heapify once, then repeatedly pop the two shortest and push their sum back.", expect="58"),
        ],
        hook=hook(
            "A heap is the token screen at a hospital OPD: whoever is most urgent right now is called next, even as new patients walk in. A greedy with a heap is that screen plus a rule you've proved is fair.",
            "A sort fixes the order once; a heap re-picks the best as the options change.",
        ),
    ),
    topic(
        "algo-greedy-strings", "Greedy on strings with monotonic stacks", "interview", 2, 5, 28,
        covers=[
            "Remove k digits for the smallest number",
            "Smallest subsequence with each distinct character once",
            "Partition labels by last occurrence",
            "Valid parenthesis string with * using a [lo, hi] range",
            "Largest number by one swap (and why k swaps needs search)",
            "Proving these greedy steps: the leftmost difference decides",
        ],
        brief=md("""
            - A **monotonic stack** builds the smallest (or largest) result left to right: pop a bigger earlier character when a smaller one arrives and you may still drop it.
            - **Remove k digits:** pop while `top > d` and `k > 0`; then cut leftover k from the end and strip leading zeros (`"0"` if empty).
            - **Smallest subsequence of distinct chars:** same stack; skip chars already in it, and pop a char only if it appears later.
            - **Partition labels:** a part must reach the last index of every letter in it; cut when `i` equals that end.
            - **`*` parentheses:** track the range `[lo, hi]` of open counts; fail if `hi < 0`; clamp `lo` at 0; accept if `lo == 0`.
            - **Max number with one swap:** at the first digit with a larger digit later, swap with the largest later digit's **last** occurrence.
            - **Trap:** forgetting the leftover k: `"12345"`, k = 2 must give `"123"`.
        """),
        deep=md("""
            ### Why the stack is a safe greedy
            Two strings of the same length are compared at their first difference. So a smaller digit at an earlier position beats anything you could do afterwards. If the incoming digit d is smaller than the stack top t, and you may still delete t, delete it: putting d in t's place makes the result smaller whatever follows. That one sentence is the exchange argument for this whole family.

            ### Remove k digits
            ```python
            def remove_k(num, k):
                st = []
                for d in num:
                    while k and st and st[-1] > d:
                        st.pop(); k -= 1
                    st.append(d)
                st = st[:len(st) - k]                  # stack is increasing: cut the tail
                return "".join(st).lstrip("0") or "0"

            print(remove_k("4329721", 3))   # 2721
            ```

            ```cpp
            string removeK(const string& num, int k) {
                string st;                                   // a string works as the stack
                for (char d : num) {
                    while (k && !st.empty() && st.back() > d) { st.pop_back(); k--; }
                    st.push_back(d);
                }
                st.resize(st.size() - k);
                size_t nz = st.find_first_not_of('0');
                return nz == string::npos ? "0" : st.substr(nz);
            }
            ```

            ```java
            String removeK(String num, int k) {
                StringBuilder st = new StringBuilder();
                for (char d : num.toCharArray()) {
                    while (k > 0 && st.length() > 0 && st.charAt(st.length() - 1) > d) {
                        st.deleteCharAt(st.length() - 1); k--;
                    }
                    st.append(d);
                }
                st.setLength(st.length() - k);
                int i = 0;
                while (i < st.length() && st.charAt(i) == '0') i++;
                return i == st.length() ? "0" : st.substring(i);
            }
            ```

            Each digit is pushed and popped at most once: O(n). Three edge cases: leftover k (already increasing input), leading zeros (`"10200"`, k = 1 → `"200"`), and removing everything (`"10"`, k = 2 → `"0"`). For the **largest** number, flip the comparison.

            ### Smallest subsequence of distinct characters
            Keep every distinct character exactly once and make the result as small as possible. Two extra rules: skip a character already on the stack, and pop the top only if it **appears again later**, otherwise you'd lose it for good.

            ```python
            def smallest_distinct(s):
                last = {c: i for i, c in enumerate(s)}
                st, used = [], set()
                for i, c in enumerate(s):
                    if c in used:
                        continue
                    while st and st[-1] > c and last[st[-1]] > i:
                        used.remove(st.pop())
                    st.append(c); used.add(c)
                return "".join(st)

            print(smallest_distinct("dcbacdcb"))   # acdb
            ```

            The `last[...] > i` test is the feasibility condition: the greedy may improve an early position only while the rest can still be completed.

            ### Partition labels
            Split a string into as many pieces as possible so each letter lives in one piece. A piece containing letter c must stretch to c's last index, so track `end = max(end, last[c])` and cut when `i == end`. Cutting earlier is impossible; cutting later wastes a piece. It's interval merging in disguise: every letter is the interval [first, last].

            ### Parentheses with wildcards
            `*` may be `(`, `)` or nothing. Instead of trying 3ⁿ choices, track the range of possible open counts. `(` adds 1 to both ends; `)` subtracts 1; `*` widens it: `lo − 1`, `hi + 1`. If `hi < 0`, even turning every star into `(` can't cover the closers. Clamp `lo` at 0, since a negative count is never needed (that star can be empty instead). Every value between lo and hi is reachable, so the string is valid exactly when `lo == 0` at the end. O(n), O(1).

            ### Largest number with one swap
            Scan from the left. At the first position where some later digit is bigger, swap with the largest later digit, using its **last** occurrence so the small digit moves as far right as possible: 2736 → 7236, 1993 → 9913 (the first 9 would give 9193). Store each digit's last index and the scan is O(10·n). With **k** swaps the simple greedy breaks on repeated digits, because which copy you bring forward changes later swaps; that version needs a search with pruning.

            ### Proving any of these
            Name two things: what you improve (the earliest position, the earliest cut) and the feasibility condition that keeps the rest possible (k left, the letter appears again, `hi ≥ 0`). If improving the earliest position never breaks feasibility, the greedy is correct.

            Use it when: you want the lexicographically smallest or largest result after deletions or rearranging, or last occurrences decide where you can cut.
        """),
        interview=[
            card("Remove k digits to make the smallest number. Approach and complexity?",
                 "Keep an increasing stack: for each digit, pop larger digits from the top while k > 0, then push. Cut any leftover k from the end, strip leading zeros, and return '0' if empty. Every digit is pushed and popped once, so O(n).",
                 twists=["What do you return for '10200' with k = 1, and for '10' with k = 2?", "Why is popping a larger earlier digit always safe?"]),
            card("Smallest subsequence containing every distinct character once: how is it different from remove-k-digits?",
                 "Same increasing stack, plus two rules: skip a character already in the stack, and pop the top only if it appears again later (its last index is beyond i). The second rule keeps every character available.",
                 twists=["Which input breaks the code if you drop the 'appears later' check?"]),
            card("Partition a string into the most pieces so each letter appears in one piece.",
                 "Record each letter's last index. Scan, extending the current piece's end to the max last index seen, and cut when i reaches it. O(n) time, O(alphabet) space.",
                 twists=["Explain it as an interval-merging problem."]),
            card("Check a parenthesis string where * can be '(', ')' or empty, in O(n).",
                 "Track the range [lo, hi] of possible open counts: '(' raises both, ')' lowers both, '*' lowers lo and raises hi. Fail if hi drops below 0, clamp lo at 0, and accept if lo is 0 at the end.",
                 twists=["Why is it safe to clamp lo at 0?", "Give the O(n) two-pass alternative that scans left-to-right and right-to-left."]),
            card("Largest number using at most one swap of two digits: which copy of the largest digit do you swap with?",
                 "Its last occurrence. That moves the smaller digit as far right as possible: 1993 becomes 9913, not 9193.",
                 twists=["Does the same greedy work for k swaps?"], trap=True),
        ],
        checks=[
            predict("""
                def remove_k(num, k):
                    st = []
                    for d in num:
                        while k and st and st[-1] > d:
                            st.pop(); k -= 1
                        st.append(d)
                    st = st[:len(st) - k]
                    return "".join(st).lstrip("0") or "0"

                print(remove_k("10200", 1), remove_k("12345", 2))
                """, ["200 123", "0200 123", "200 12345", "1020 345"], 0,
                    "The 1 is popped by the 0 and the leading zero is stripped. 12345 never pops, so the leftover k cuts the last two digits."),
            predict("""
                def smallest_distinct(s):
                    last = {c: i for i, c in enumerate(s)}
                    st, used = [], set()
                    for i, c in enumerate(s):
                        if c in used:
                            continue
                        while st and st[-1] > c and last[st[-1]] > i:
                            used.remove(st.pop())
                        st.append(c); used.add(c)
                    return "".join(st)

                print(smallest_distinct("cdadabcc"))
                """, ["adbc", "abcd", "acdb", "dabc"], 0,
                    "When b arrives, d can't be popped because index 3 was its last appearance, so d stays before b."),
            predict("""
                def partition_sizes(s):
                    last = {c: i for i, c in enumerate(s)}
                    sizes, start, end = [], 0, 0
                    for i, c in enumerate(s):
                        end = max(end, last[c])
                        if i == end:
                            sizes.append(end - start + 1)
                            start = i + 1
                    return sizes

                print(partition_sizes("abacdcdeffe"))
                """, ["[3, 4, 4]", "[3, 4, 2, 2]", "[11]", "[2, 1, 4, 4]"], 0,
                    "aba, then cdcd, then effe: e's last index pulls f into the same piece."),
            predict("""
                def check(s):
                    lo = hi = 0
                    for ch in s:
                        lo += 1 if ch == "(" else -1
                        hi += -1 if ch == ")" else 1
                        if hi < 0:
                            return False
                        lo = max(lo, 0)
                    return lo == 0

                print(check("(*))"), check("((*"), check(")*"))
                """, ["True False False", "True True False", "False False False", "True False True"], 0,
                    "'(*))' works with * as '('. '((*' leaves at least one '(' open. ')*' fails at once: hi goes to −1."),
            concept("Why is it always safe, in remove-k-digits, to delete a stack digit that is larger than the incoming one?",
                    ["Numbers of equal length compare at the first differing digit, so a smaller earlier digit beats any later change",
                     "Because the stack must stay sorted for binary search", "Because larger digits are always worth less",
                     "It isn't always safe; it's a heuristic"], 0,
                    "Placing the smaller digit earlier wins regardless of what follows, as long as you still had a deletion to spend."),
            review("An AI wrote remove-k-digits. Which input exposes the bug?", """
                def remove_k(num, k):
                    st = []
                    for d in num:
                        while k and st and st[-1] > d:
                            st.pop(); k -= 1
                        st.append(d)
                    return "".join(st)
                """, ["'12345' with k = 2 returns '12345' (unused k), and '10200' with k = 1 returns '0200'",
                      "'54321' with k = 2 returns the wrong digits", "It's O(n²) because of the while loop", "Nothing is wrong"], 0,
                     "After the loop, cut the leftover k from the tail and strip leading zeros, returning '0' if nothing is left."),
            review("An AI wrote 'largest number with one swap'. What's wrong?", """
                def max_swap(n):
                    d = list(str(n))
                    for i in range(len(d)):
                        j = max(range(i, len(d)), key=lambda x: d[x])
                        if d[j] > d[i]:
                            d[i], d[j] = d[j], d[i]
                            break
                    return int("".join(d))
                """, ["max() returns the first largest digit: 1993 becomes 9193 instead of 9913",
                      "It never swaps when the first digit is already the largest", "It crashes on single-digit numbers", "Nothing is wrong"], 0,
                     "Swap with the last occurrence of the largest later digit, so the smaller digit lands as far right as possible."),
            scenario("A warehouse logs a day's parcel scans as a string of customer letters. Ops wants to split the log into as many consecutive batches as possible so each customer's parcels are all in one batch. What do you build?",
                     ["Record each letter's last index; extend the batch end to the max last index seen and cut when i reaches it",
                      "Sort the letters and group equal ones", "Cut whenever the letter changes", "A heap of letter counts"], 0,
                     "That's partition labels: O(n), one pass after computing last indices. Sorting would break the 'consecutive' requirement."),
            fill("Fill in the clamp so the checker prints `True False True`.", """
                def check(s):
                    lo = hi = 0
                    for ch in s:
                        lo += 1 if ch == "(" else -1
                        hi += -1 if ch == ")" else 1
                        if hi < 0:
                            return False
                        ____
                    return lo == 0

                print(check("(*))"), check("*("), check("(()*"))
                """, ["lo = max(lo, 0)", "hi = max(hi, 0)", "lo = 0", "lo = min(lo, hi)"], 0,
                 "Open counts can't go below zero, so only the lower bound is clamped. Resetting lo to 0 every step forgets real open brackets.", expect="True False True"),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;

                string removeK(const string& num, int k) {
                    string st;
                    for (char d : num) {
                        while (k && !st.empty() && st.back() > d) { st.pop_back(); k--; }
                        st.push_back(d);
                    }
                    st.resize(st.size() - k);
                    size_t nz = st.find_first_not_of('0');
                    return nz == string::npos ? "0" : st.substr(nz);
                }

                int main() { cout << removeK("765028321", 5) << "\\n"; }
                """, ["221", "0221", "2221", "21"], 0,
                    "7, 6 and 5 are popped by the 0, the 8 and the 3 by later smaller digits: 0221, and the leading zero goes.", lang="cpp"),
            predict("""
                String s = "zzyxyqqr";
                int[] last = new int[26];
                for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
                List<Integer> sizes = new ArrayList<>();
                int start = 0, end = 0;
                for (int i = 0; i < s.length(); i++) {
                    end = Math.max(end, last[s.charAt(i) - 'a']);
                    if (i == end) { sizes.add(end - start + 1); start = i + 1; }
                }
                System.out.println(sizes);
                """, ["[2, 3, 2, 1]", "[2, 3, 3]", "[8]", "[2, 1, 1, 1, 2, 1]"], 0,
                    "zz, then yxy (y's last index is 4), then qq, then r.", lang="java"),
            order("Put the lines in order: remove-k-digits, printing `9`.", [
                "def remove_k(num, k):",
                "    st = []",
                "    for d in num:",
                "        while k and st and st[-1] > d:",
                "            st.pop(); k -= 1",
                "        st.append(d)",
                "    st = st[:len(st) - k]",
                "    return \"\".join(st).lstrip(\"0\") or \"0\"",
                "print(remove_k(\"3509\", 2))",
            ], "The 0 pops 5 and 3, leaving 09; stripping the zero leaves 9.", expect="9"),
        ],
        hook=hook(
            "You may rub out k digits from a cheque amount to make it as small as possible. Rub out a big digit the moment a smaller one shows up right behind it, because the leftmost digit outweighs everything after it put together.",
            "The leftmost difference decides: improve the earliest spot while the rest stays possible.",
        ),
    ),
    topic(
        "algo-greedy-arrays", "Greedy on arrays: candy, platforms, two-city scheduling", "interview", 2, 5, 26,
        covers=[
            "Candy distribution with two passes",
            "Minimum platforms with sorted arrivals and departures",
            "Two-city scheduling by cost difference",
            "Boats to save people with two pointers",
            "Assign cookies: smallest cookie that satisfies",
            "When two passes beat one",
        ],
        brief=md("""
            - **Candy:** everyone gets at least 1; a higher rating than a neighbour means more candy. Pass left-to-right for left neighbours, right-to-left with `max` for right neighbours.
            - **Minimum platforms:** sort arrivals and departures separately, walk both with two pointers, and track the peak number of trains present.
            - **Two-city scheduling** (n people each to A and B): sort by `costA − costB`; the first n go to A.
            - **Boats** (weight limit, two per boat): sort; the heaviest leaves every time, taking the lightest along if they fit.
            - **Assign cookies:** sort both; give each cookie, smallest first, to the least greedy child it satisfies.
            - Use **two passes** when each answer depends on both neighbours.
            - **Trap:** a one-pass candy fails on falling ratings like `[3, 2, 1]`.
        """),
        deep=md("""
            ### Candy in two passes
            Each child gets at least one candy, and a child rated higher than a neighbour must get more than that neighbour. Minimise the total. The left-neighbour rule alone is easy in one left-to-right pass; the right-neighbour rule alone is easy right-to-left. Each pass gives a **lower bound** that some rule forces, and the larger of the two satisfies both rules while staying a lower bound, so it is the minimum.

            ```python
            def min_candy(r):
                n = len(r)
                c = [1] * n
                for i in range(1, n):                  # left-neighbour rule
                    if r[i] > r[i - 1]:
                        c[i] = c[i - 1] + 1
                for i in range(n - 2, -1, -1):         # right-neighbour rule, keep the left one
                    if r[i] > r[i + 1]:
                        c[i] = max(c[i], c[i + 1] + 1)
                return sum(c)

            print(min_candy([1, 3, 4, 3, 2, 1]))       # 1+2+4+3+2+1 = 13
            ```

            ```cpp
            int minCandy(const vector<int>& r) {
                int n = r.size();
                vector<int> c(n, 1);
                for (int i = 1; i < n; i++)
                    if (r[i] > r[i - 1]) c[i] = c[i - 1] + 1;
                for (int i = n - 2; i >= 0; i--)
                    if (r[i] > r[i + 1]) c[i] = max(c[i], c[i + 1] + 1);
                return accumulate(c.begin(), c.end(), 0);
            }
            ```

            ```java
            int minCandy(int[] r) {
                int n = r.length;
                int[] c = new int[n];
                Arrays.fill(c, 1);
                for (int i = 1; i < n; i++)
                    if (r[i] > r[i - 1]) c[i] = c[i - 1] + 1;
                for (int i = n - 2; i >= 0; i--)
                    if (r[i] > r[i + 1]) c[i] = Math.max(c[i], c[i + 1] + 1);
                return Arrays.stream(c).sum();
            }
            ```

            Equal neighbours need nothing: `[2, 2]` costs 2. The peak child (rating 4) gets 4 because the falling run after it needs 3, 2, 1. An O(1)-space version counts the lengths of rising and falling slopes, but the two-pass version is what interviewers expect first.

            ### Minimum platforms
            A station has today's arrival and departure times; how many platforms so no train waits? It's meeting rooms. Since we only need the count, not which train uses which platform, sort the two lists **separately**:

            ```python
            def min_platforms(arr, dep):
                arr, dep = sorted(arr), sorted(dep)
                i = j = cur = best = 0
                while i < len(arr):
                    if arr[i] <= dep[j]:       # arrives before (or as) the next train leaves
                        cur += 1; i += 1
                        best = max(best, cur)
                    else:
                        cur -= 1; j += 1
                return best
            ```

            The `<=` says a train arriving at the minute another departs needs its own platform, which is how stations usually count it. Change to `<` if the problem says the platform frees instantly. Times as `HHMM` integers (`930`) compare correctly within a day; overnight trains need +2400 on the departure.

            ### Two-city scheduling
            2n people, each with a cost to fly to city A or city B, exactly n per city. Imagine everyone goes to B first; moving person i to A changes the total by `a − b`. Move the n people with the smallest differences. Exchange: if someone with a larger difference is in A while someone with a smaller one is in B, swapping them lowers the cost. Sorting each person to their own cheaper city breaks the n/n rule.

            ### Boats, two per boat
            Each boat carries at most two people within a weight limit. Sort. The heaviest person must go in some boat; if the lightest fits with them, put them together, because if anyone fits with the heaviest, the lightest does, and swapping partners never hurts.

            ```python
            def boats(w, limit):
                w.sort()
                i, j, n = 0, len(w) - 1, 0
                while i <= j:
                    if w[i] + w[j] <= limit:
                        i += 1                 # the lightest rides along
                    j -= 1                     # the heaviest always leaves
                    n += 1
                return n
            ```

            Remove "two per boat" and it becomes bin packing, which is NP-hard. Constraints matter.

            ### Assign cookies
            Each child has a greed g, each cookie a size; a child is happy with one cookie of size ≥ g. Sort both, and give each cookie (smallest first) to the least greedy unhappy child if it's big enough. Spending a big cookie on a small greed never helps, because the small cookie could have done that job.

            ### When two passes beat one
            A single scan only knows the past. When an element's answer depends on both sides (candy, rain water with prefix and suffix maxima, product of all others), compute one side per pass and combine. The sign: a one-pass attempt keeps needing to "go back and fix" earlier values, as a long falling run does in candy.

            Use it when: sorting lets two pointers pair the extremes (boats, cookies), a cost difference decides who goes where (two cities), you need the count at the busiest moment (platforms), or neighbour rules point both ways (candy).
        """),
        interview=[
            card("Candy distribution: why two passes, and why `max` in the second?",
                 "The left pass gives the fewest candies that satisfy every left-neighbour rule, the right pass the fewest for right-neighbour rules. Each is a lower bound; their max satisfies both and is still forced, so the sum is minimal. O(n) time.",
                 twists=["Why does a single left-to-right pass fail on [3, 2, 1]?", "Can you do it in O(1) extra space?"]),
            card("Find the minimum number of platforms for a day's trains.",
                 "Sort arrivals and departures separately. Walk them with two pointers: an arrival before the next departure adds a train, otherwise a train leaves. The peak count is the answer. O(n log n).",
                 twists=["A train arrives at 10:00 exactly as another departs. Does it need a new platform, and which character in your code decides?"]),
            card("Two-city scheduling: why not send each person to their cheaper city?",
                 "That can put more than n people in one city. Instead sort by costA − costB and send the first n to A, the rest to B; an exchange argument shows any other split costs at least as much.",
                 twists=["Prove it with an exchange of two people."], trap=True),
            card("Boats with a weight limit and at most two people: what's the greedy?",
                 "Sort and use two pointers. The heaviest person leaves on every boat, taking the lightest along if their total fits. O(n log n).",
                 twists=["What if a boat can carry any number of people within the limit?"]),
            card("Assign cookies to maximise happy children.",
                 "Sort greed and sizes. For each cookie from smallest, if it satisfies the least greedy remaining child, give it and move to the next child. O(n log n + m log m).",
                 twists=["Would iterating from the largest cookie and greediest child also work? What must stay consistent?"]),
        ],
        checks=[
            predict("""
                def min_candy(r):
                    n = len(r)
                    c = [1] * n
                    for i in range(1, n):
                        if r[i] > r[i - 1]:
                            c[i] = c[i - 1] + 1
                    for i in range(n - 2, -1, -1):
                        if r[i] > r[i + 1]:
                            c[i] = max(c[i], c[i + 1] + 1)
                    return sum(c)

                print(min_candy([2, 1, 1, 3, 2]))
                """, ["7", "8", "5", "9"], 0,
                    "Candies are [2, 1, 1, 2, 1]. The two 1-rated children are equal, so neither needs more than the other."),
            predict("""
                def min_platforms(arr, dep):
                    arr, dep = sorted(arr), sorted(dep)
                    i = j = cur = best = 0
                    while i < len(arr):
                        if arr[i] <= dep[j]:
                            cur += 1; i += 1
                            best = max(best, cur)
                        else:
                            cur -= 1; j += 1
                    return best

                print(min_platforms([1000, 1005, 1008, 1030, 1100], [1010, 1040, 1020, 1105, 1110]))
                """, ["3", "2", "4", "5"], 0,
                    "Three trains arrive (10:00, 10:05, 10:08) before the first leaves at 10:10."),
            predict("""
                def two_city(costs):
                    costs = sorted(costs, key=lambda c: c[0] - c[1])
                    n = len(costs) // 2
                    return sum(a for a, _ in costs[:n]) + sum(b for _, b in costs[n:])

                print(two_city([(10, 40), (30, 20), (50, 55), (25, 5)]))
                """, ["85", "60", "90", "80"], 0,
                    "Differences −30, 10, −5, 20. The two smallest (−30, −5) go to A: 10 + 50; the others to B: 20 + 5."),
            predict("""
                def boats(w, limit):
                    w.sort()
                    i, j, n = 0, len(w) - 1, 0
                    while i <= j:
                        if w[i] + w[j] <= limit:
                            i += 1
                        j -= 1
                        n += 1
                    return n

                print(boats([3, 5, 3, 4, 2, 1], 5))
                """, ["4", "3", "5", "6"], 0,
                    "5 alone, 4+1, 3+2, then 3 alone: four boats."),
            concept("Why is taking the max of the two passes in candy distribution minimal, not just valid?",
                    ["Each pass's value is forced by one set of neighbour rules, so the max is forced by both and also satisfies both",
                     "Because the max is always the average of the passes", "It isn't minimal; it's an approximation",
                     "Because ratings are sorted after the first pass"], 0,
                    "Both passes compute lower bounds that any valid answer must meet. The max meets both bounds exactly, so nothing smaller can work."),
            review("An AI wrote one-pass candy. Which input breaks it?", """
                def candy(r):
                    c = [1] * len(r)
                    for i in range(1, len(r)):
                        if r[i] > r[i - 1]:
                            c[i] = c[i - 1] + 1
                        elif r[i] < r[i - 1] and c[i - 1] == c[i]:
                            c[i - 1] += 1
                    return sum(c)
                """, ["[3, 2, 1]: it returns 5; raising c[i-1] can break the rule with c[i-2], which it never rechecks",
                      "[1, 2, 3]: it returns 3", "[2, 2]: it returns 3", "Nothing is wrong"], 0,
                     "It ends with [2, 2, 1], so the child rated 3 gets no more than the one rated 2. A falling run needs a right-to-left pass."),
            review("An AI wrote two-city scheduling. What's wrong?", """
                def two_city(costs):        # len(costs) == 2n, n must go to each city
                    return sum(min(a, b) for a, b in costs)
                """, ["It ignores the n-per-city rule: if everyone is cheaper in A, all of them go to A",
                      "min should be max", "It's O(n²)", "Nothing is wrong"], 0,
                     "For [(10, 20), (30, 200), (40, 50), (30, 60)] it returns 110 with all four in A. The valid answer, sorting by a − b, is 130."),
            scenario("A station manager on a busy railway route has today's arrival and departure times for 400 trains and asks how many platforms are needed so no train waits outside. What do you do?",
                     ["Sort arrivals and departures separately and sweep with two pointers, tracking the peak count",
                      "Count trains that arrive in the same hour", "Sort trains by arrival and count overlaps with the previous train only",
                      "Take the longest halt time"], 0,
                     "It's the meeting-rooms peak. Also confirm whether a departure and an arrival at the same minute can share a platform."),
            fill("Fill in the test so the boats function prints `2`.", """
                def boats(w, limit):
                    w.sort()
                    i, j, n = 0, len(w) - 1, 0
                    while i <= j:
                        if ____:
                            i += 1
                        j -= 1
                        n += 1
                    return n

                print(boats([1, 2, 2, 3], 4))
                """, ["w[i] + w[j] <= limit", "w[i] + w[j] < limit", "w[i] < w[j]", "w[i] + w[j] <= limit // 2"], 0,
                 "A pair fits when the total is at most the limit, so 1+3 and 2+2 each share a boat.", expect="2"),
            predict("""
                vector<int> g{5, 2, 7, 3}, s{4, 1, 6, 3, 2};
                sort(g.begin(), g.end());
                sort(s.begin(), s.end());
                size_t i = 0;
                for (int size : s)
                    if (i < g.size() && size >= g[i]) i++;
                cout << i << "\\n";
                """, ["3", "4", "2", "5"], 0,
                    "Cookies 2, 3 and 6 satisfy greed 2, 3 and 5; nothing is left for greed 7.", lang="cpp"),
            predict("""
                int[] r = {1, 2, 2, 5, 4, 3, 2};
                int n = r.length;
                int[] c = new int[n];
                Arrays.fill(c, 1);
                for (int i = 1; i < n; i++) if (r[i] > r[i - 1]) c[i] = c[i - 1] + 1;
                for (int i = n - 2; i >= 0; i--) if (r[i] > r[i + 1]) c[i] = Math.max(c[i], c[i + 1] + 1);
                System.out.println(Arrays.stream(c).sum());
                """, ["14", "12", "16", "11"], 0,
                    "Candies are [1, 2, 1, 4, 3, 2, 1]: the 5 needs 4 because of the falling run 4, 3, 2 after it.", lang="java"),
            order("Put the lines in order: assign cookies, printing `2`.", [
                "def content(g, s):",
                "    g.sort(); s.sort()",
                "    i = 0",
                "    for size in s:",
                "        if i < len(g) and size >= g[i]:",
                "            i += 1",
                "    return i",
                "print(content([1, 4, 2], [3, 1]))",
            ], "Sort both, then each cookie tries the least greedy child still waiting.", expect="2"),
        ],
        hook=hook(
            "At a school prize day, a teacher hands out sweets walking down the line and then walks back up it. Going down, each child who beat the one before gets more; coming back, each child who beat the one after gets enough too. One walk can't see both neighbours.",
            "Sort and pair the extremes, or walk twice when both sides matter.",
        ),
    ),
]


MEDIA = {
    "algo-greedy-basics": [
        diagram(
            "Activity selection, sorted by end time",
            "Meetings are checked in order of end time. Top row: taken, each starting at or after the last taken one ends. Bottom row: skipped because they start too early.",
            [
                box("a1", "[1, 4)", 0, 0, "ends first: take", "accent"),
                box("a2", "[5, 7)", 2, 0, "5 >= 4: take", "accent"),
                box("a3", "[8, 9)", 4, 0, "8 >= 7: take", "accent"),
                box("s1", "[3, 5)", 1, 1, "3 < 4: skip", "muted"),
                box("s2", "[0, 6)", 2, 1, "0 < 4: skip", "muted"),
                box("s3", "[5, 9)", 4, 1, "5 < 9: skip", "muted"),
            ],
            [arrow("a1", "a2", "last end 4"), arrow("a2", "a3", "last end 7")],
        ),
    ],
    "algo-greedy-intervals": [
        diagram(
            "Merging after a sort by start",
            "Sorted by start, each interval either extends the current block (it starts at or before the block's end) or opens a new block.",
            [
                box("i1", "[1, 4]", 0, 0, None, "plain"),
                box("i2", "[3, 5]", 1, 0, "3 <= 4: extend", "plain"),
                box("i3", "[5, 7]", 2, 0, "5 <= 5: extend", "plain"),
                box("i4", "[9, 12]", 3, 0, "9 > 7: new block", "plain"),
                box("i5", "[11, 15]", 4, 0, "11 <= 12: extend", "plain"),
                box("m1", "[1, 7]", 1, 2, "block 1", "accent"),
                box("m2", "[9, 15]", 3, 2, "block 2", "accent"),
            ],
            [arrow("i1", "m1"), arrow("i2", "m1"), arrow("i3", "m1"), arrow("i4", "m2"), arrow("i5", "m2")],
        ),
    ],
    "algo-greedy-heaps": [
        diagram(
            "Joining ropes 4, 6, 8, 12",
            "Always join the two shortest. Each join costs the new length: 10 + 18 + 30 = 58. Short ropes sit deepest, so their length is paid most often.",
            [
                box("r4", "4", 0, 3, None, "object"),
                box("r6", "6", 1, 3, None, "object"),
                box("r8", "8", 2, 3, None, "object"),
                box("r12", "12", 3, 3, None, "object"),
                box("j10", "10", 1, 2, "cost 10", "name"),
                box("j18", "18", 2, 1, "cost 18", "name"),
                box("j30", "30", 3, 0, "cost 30, total 58", "accent"),
            ],
            [
                arrow("r4", "j10"), arrow("r6", "j10"), arrow("j10", "j18"), arrow("r8", "j18"),
                arrow("j18", "j30"), arrow("r12", "j30"),
            ],
        ),
    ],
    "algo-greedy-strings": [
        diagram(
            "Remove 3 digits from 4329721",
            "The stack keeps digits increasing while deletions remain. Each smaller digit pops a bigger one before it; once k reaches 0, digits are only pushed.",
            [
                box("d4", "4", 0, 0, "popped by 3 (k=2)", "muted"),
                box("d3", "3", 1, 0, "popped by 2 (k=1)", "muted"),
                box("d9", "9", 2, 0, "popped by 7 (k=0)", "muted"),
                box("st", "stack: 2 7 2 1", 1, 2, "nothing left to pop", "name"),
                box("res", "2721", 3, 2, "smallest 4-digit result", "accent"),
            ],
            [arrow("d4", "st", dashed=True), arrow("d3", "st", dashed=True), arrow("d9", "st", dashed=True), arrow("st", "res")],
        ),
    ],
    "algo-greedy-arrays": [
        diagram(
            "Candy for ratings 1, 3, 4, 2, 1",
            "Left pass: more than a lower-rated left neighbour. Right pass: more than a lower-rated right neighbour. Each child gets the max of the two: 1 + 2 + 3 + 2 + 1 = 9.",
            [
                box("c0", "rating 1", 0, 1, "left 1, right 1: 1", "plain"),
                box("c1", "rating 3", 1, 1, "left 2, right 1: 2", "plain"),
                box("c2", "rating 4", 2, 1, "left 3, right 3: 3", "accent"),
                box("c3", "rating 2", 3, 1, "left 1, right 2: 2", "plain"),
                box("c4", "rating 1", 4, 1, "left 1, right 1: 1", "plain"),
                box("lp", "left pass", 0, 0, "left to right", "muted"),
                box("rp", "right pass", 4, 2, "right to left", "muted"),
            ],
            [arrow("lp", "c0"), arrow("c0", "c1"), arrow("c1", "c2"), arrow("rp", "c4"), arrow("c4", "c3"), arrow("c3", "c2")],
        ),
    ],
}
