"""Two worked examples that set the house style for every problem file."""
from __future__ import annotations

import random

from plib import code, md, problem


def _pair_big():
    rnd = random.Random(7)
    n = 30_000
    nums = rnd.sample(range(-10**9, 10**9), n)
    i, j = rnd.sample(range(n), 2)
    # Make the pair unique: both are bigger than any other price, so no other pair reaches the target.
    nums[i], nums[j] = 2 * 10**9 + 1, 2 * 10**9 + 3
    target = nums[i] + nums[j]
    return [f"{n} {target}\n{' '.join(map(str, nums))}"]


PROBLEMS = [
    problem(
        id="pair-with-target",
        title="Pair with a target sum",
        difficulty="easy",
        track="dsa",
        patterns=["hashing", "arrays"],
        related=["algo-hash-basics"],
        statement="""
            A shop's billing system has the prices of `n` items in a row. A customer has a gift card worth exactly
            `target` rupees and wants to buy **two different items** that use it up completely.

            Exactly one such pair exists. Print the positions `i` and `j` (0-based, `i < j`) of the two items.
        """,
        input_format="""
            The first line has `n` and `target`. The second line has `n` integers: the prices.
        """,
        output_format="Print `i` and `j` separated by a space.",
        constraints=["2 ≤ n ≤ 3·10^4", "-3·10^9 ≤ price ≤ 3·10^9 (prices can be negative after refunds)", "exactly one pair adds up to target"],
        hints=[
            "Trying every pair is O(n²). For a price `x`, what other price would finish the job?",
            "While you walk the list, remember every price you've already seen, and where.",
            "A hash map from price to index answers \"have I seen target - x?\" in O(1).",
        ],
        approach="""
            Walk the prices once and keep a hash map from each price seen so far to its index. At position `j` with
            price `x`, the partner we need is `target - x`. If the map already has it at index `i`, then `i < j` and
            we're done. Otherwise store `x → j` and move on.

            This works because the earlier item of the pair is always in the map by the time we reach the later one.
            Each step is one map lookup and one insert, so the whole walk is **O(n) time and O(n) extra space**,
            against O(n²) for checking every pair. Watch for sums that overflow 32-bit integers in C++ and Java: use
            64-bit numbers.
        """,
        complexity="O(n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(prices: list[int], target: int) -> tuple[int, int]:
                    # Return (i, j) with i < j and prices[i] + prices[j] == target.
                    return (-1, -1)


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, target = int(data[0]), int(data[1])
                    prices = [int(x) for x in data[2 : 2 + n]]
                    i, j = solve(prices, target)
                    print(i, j)


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return {i, j} with i < j and prices[i] + prices[j] == target.
                pair<int, int> solve(const vector<long long>& prices, long long target) {
                    return {-1, -1};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long target;
                    cin >> n >> target;
                    vector<long long> prices(n);
                    for (auto& p : prices) cin >> p;
                    auto [i, j] = solve(prices, target);
                    cout << i << ' ' << j << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return {i, j} with i < j and prices[i] + prices[j] == target.
                    static int[] solve(long[] prices, long target) {
                        return new int[] {-1, -1};
                    }

                    public static void main(String[] args) throws IOException {
                        StreamTokenizer in = new StreamTokenizer(new BufferedReader(new InputStreamReader(System.in)));
                        in.resetSyntax();
                        in.wordChars('-', '-');
                        in.wordChars('0', '9');
                        in.whitespaceChars(0, ' ');
                        in.nextToken();
                        int n = Integer.parseInt(in.sval);
                        in.nextToken();
                        long target = Long.parseLong(in.sval);
                        long[] prices = new long[n];
                        for (int k = 0; k < n; k++) {
                            in.nextToken();
                            prices[k] = Long.parseLong(in.sval);
                        }
                        int[] ans = solve(prices, target);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(prices: list[int], target: int) -> tuple[int, int]:
                    seen: dict[int, int] = {}
                    for j, x in enumerate(prices):
                        if target - x in seen:
                            return (seen[target - x], j)
                        seen[x] = j
                    return (-1, -1)


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, target = int(data[0]), int(data[1])
                    prices = [int(x) for x in data[2 : 2 + n]]
                    i, j = solve(prices, target)
                    print(i, j)


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                pair<int, int> solve(const vector<long long>& prices, long long target) {
                    unordered_map<long long, int> seen;
                    seen.reserve(prices.size() * 2);
                    for (int j = 0; j < (int)prices.size(); j++) {
                        auto it = seen.find(target - prices[j]);
                        if (it != seen.end()) return {it->second, j};
                        seen.emplace(prices[j], j);
                    }
                    return {-1, -1};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long target;
                    cin >> n >> target;
                    vector<long long> prices(n);
                    for (auto& p : prices) cin >> p;
                    auto [i, j] = solve(prices, target);
                    cout << i << ' ' << j << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int[] solve(long[] prices, long target) {
                        HashMap<Long, Integer> seen = new HashMap<>();
                        for (int j = 0; j < prices.length; j++) {
                            Integer i = seen.get(target - prices[j]);
                            if (i != null) return new int[] {i, j};
                            seen.putIfAbsent(prices[j], j);
                        }
                        return new int[] {-1, -1};
                    }

                    public static void main(String[] args) throws IOException {
                        StreamTokenizer in = new StreamTokenizer(new BufferedReader(new InputStreamReader(System.in)));
                        in.resetSyntax();
                        in.wordChars('-', '-');
                        in.wordChars('0', '9');
                        in.whitespaceChars(0, ' ');
                        in.nextToken();
                        int n = Integer.parseInt(in.sval);
                        in.nextToken();
                        long target = Long.parseLong(in.sval);
                        long[] prices = new long[n];
                        for (int k = 0; k < n; k++) {
                            in.nextToken();
                            prices[k] = Long.parseLong(in.sval);
                        }
                        int[] ans = solve(prices, target);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        tests=[
            "5 90\n40 15 50 75 30",
            "4 0\n-3 8 3 1",
            "2 7\n3 4",
            "6 10\n5 1 2 9 4 3",
            "3 -5\n-2 -3 10",
            "5 2000000000\n1000000000 1 2 3 1000000000",
        ],
        big=_pair_big,
    ),
]
