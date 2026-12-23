from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 9,
    "id": "cp-games",
    "title": "Game theory",
    "goal": "Decide who wins impartial games and compute Grundy values.",
}

TOPICS = [
    # ------------------------------------------------------------------ winning and losing positions
    topic(
        "cp-game-basics", "Winning and losing positions", "core", 2, 4, 20,
        covers=[
            "Terminal positions: under normal play, the player with no move loses",
            "Backward induction on small states: N-positions and P-positions",
            "Symmetry (mirror) strategies",
            "Parity arguments: when the number of moves is fixed",
            "Simulating small cases to find patterns",
            "Proofs by strategy stealing (Chomp, Hex)",
            "Zermelo: finite, perfect-information games without draws have a winner",
        ],
        brief=md("""
            - Typical contest game: two players, alternate moves, full information, no luck, finite. Under **normal play** the player who cannot move **loses**.
            - A **terminal** position (no moves) is losing for the player to move.
            - **P-position** (previous player wins): every move leads to an N-position. **N-position** (next player wins): some move leads to a P-position.
            - Fill a `win[]` table from small states up: `win[n] = any(!win[n - m])`.
            - Take 1..k stones: the mover loses exactly when `n % (k + 1) == 0`.
            - **Symmetry:** the second player copies the first player's move in a mirror; the first player can create the mirror with one central move.
            - **Parity:** if every play lasts the same number of moves, nobody's choices matter. Count the moves.
            - **Strategy stealing** proves the first player wins (Chomp) without saying how.
            - **Trap:** writing `win[n] |= win[n - m]`. You want a move to a **losing** position: `!win[n - m]`.
        """),
        deep=md("""
            ### The model
            Most contest games are **impartial**: both players have the same moves from a position, there is no luck and no hidden information, and every play ends. Under **normal play** the player who cannot move loses. (In **misère** play that player wins; it changes answers, so read the statement.)

            **Zermelo's theorem:** in a finite two-player game with perfect information and no draws, exactly one player has a winning strategy. So every position is either winning for the player to move or losing, and our job is to find which.

            ### Backward induction
            Label positions from the end backwards:
            - A **terminal** position is losing for the mover (P-position).
            - A position is **N** (mover wins) if at least one move reaches a P-position.
            - A position is **P** if every move reaches an N-position.

            Example: a pile of n coins, a move removes 1, 3 or 4.

            ```cpp
            vector<bool> win(16, false);          // win[0] = false: no move
            for (int n = 1; n <= 15; n++)
                for (int m : {1, 3, 4})
                    if (m <= n && !win[n - m]) win[n] = true;
            for (int n = 0; n <= 15; n++) if (!win[n]) cout << n << " ";
            // 0 2 7 9 14
            ```

            The losing positions repeat with period 7: `n % 7` is 0 or 2. Most subtraction games become periodic, which is why brute force followed by a pattern is the standard approach.

            For "take 1 to k", the losing positions are the multiples of k + 1: from a multiple you can't reach another one, and from anything else you can (take `n % (k + 1)`). The quant version: two people add 1 to 10 to a running total, whoever says 100 wins. Go first, say 1, then always bring the total to the next number ≡ 1 (mod 11): 12, 23, ..., 89, 100.

            ### Symmetry
            Ladoos are arranged in a circle; a move eats one ladoo or two neighbouring ones; whoever eats the last wins. With n ≥ 3 the **second** player wins: after the first move the ladoos form a line, and the second player eats one or two from its middle so two equal lines remain. From then on, copy every move on the other line. The first player can never run out of moves before you do.

            The same trick runs the other way: on a round table where players place coins without overlap, the **first** player puts a coin at the centre and then mirrors through the centre. A symmetric position plus a mirroring player is a classic proof.

            ### Parity
            A 6 × 8 chikki bar is broken along its grooves; a move breaks one piece into two; whoever can't move loses. Each break adds exactly one piece, and play ends at 48 unit pieces, so there are always 47 breaks. 47 is odd, so the first player makes the last break and wins, whatever anyone does. Whenever every play has the same length (or the same length mod 2), the answer is parity, not strategy.

            ### Simulate first, prove second
            For unfamiliar rules, write the brute force for small n (or small grids), print the P-positions, and look for a formula: a period, powers of two, Fibonacci numbers, `n % 3`. Then prove it with the two conditions: from every claimed P-position all moves go to N-positions, and from every N-position some move reaches a P-position. A pattern you didn't prove is a guess; at least stress-test it against the brute force up to the largest n you can afford.

            ### Strategy stealing
            **Chomp:** a rectangular tray of barfi, the bottom-left piece is spoiled. A move picks a piece and eats it with everything above and to its right. Whoever eats the spoiled piece loses. Claim: on any tray bigger than 1 × 1 the first player wins. Proof: suppose the second player had a winning strategy. The first player eats just the top-right piece. The second player's winning reply X removes the top-right corner anyway, so X was also a legal first move, leaving the same position. The first player could have "stolen" the strategy by playing X first. Contradiction. The proof says a winning first move exists but doesn't find it; Hex is proved the same way.

            ### Edge cases
            - n = 0 at the start: the first player already loses.
            - Read who moves first and whether the last mover wins or loses.
            - Huge n (10¹⁸) means a formula or period, never a table.

            Use it when: a statement says "both play optimally, who wins?". Start with terminal states, compute a small table, then look for symmetry, parity or a period.
        """),
        interview=[
            card("What are winning and losing positions in a game?",
                 "A position is losing (P) if every move leads to a winning position, and winning (N) if some move leads to a losing one. Under normal play a position with no moves is losing. You compute them backwards from the terminal positions.",
                 twists=["Can a position be winning if all its moves lead to winning positions?",
                         "What does 'P' stand for, and why is that a good name?"]),
            card("A pile has n stones and a move removes 1 to k of them; the last to take wins. Who wins?",
                 "The first player loses exactly when n is a multiple of k + 1. Otherwise take `n % (k + 1)` stones and keep restoring a multiple of k + 1 after each opponent move.",
                 twists=["Same game but whoever takes the last stone loses. Now when does the first player lose?",
                         "Players add 1 to 10 to a running total and whoever says 100 wins. What do you say first?"]),
            card("Coins of equal size are placed on a round table, no overlaps; whoever can't place loses. Who wins?",
                 "The first player: put a coin exactly at the centre, then answer every coin with its reflection through the centre. A reflected spot is always free, so the first player always has a move.",
                 twists=["Why does the first coin have to be at the centre?",
                         "Would the strategy still work on a table shaped like an equilateral triangle?"], trap=True),
            card("Explain the strategy-stealing argument for Chomp.",
                 "If the second player could win, the first player eats only the top-right piece; the second player's winning reply also removes that corner, so it was available as a first move. The first player would play it and win, a contradiction. So the first player wins, but the proof gives no move.",
                 twists=["Why doesn't the argument work on a 1 × 1 tray?",
                         "Does strategy stealing tell you how to win?"]),
            card("When can you answer a game question without any strategy at all?",
                 "When every play has the same length, or the same length mod 2. Breaking an n × m bar into unit pieces always takes n·m − 1 breaks, so the parity of n·m − 1 decides the winner.",
                 twists=["A 5 × 7 bar: who makes the last break?"]),
        ],
        checks=[
            concept("Under normal play, a position where the player to move has no legal move is:",
                    ["Losing for the player to move", "Winning for the player to move", "A draw", "Depends on who started"], 0,
                    "Normal play means the player who can't move loses, so terminal positions are P-positions."),
            predict("""
                vector<bool> win(16, false);
                for (int n = 1; n <= 15; n++)
                    for (int m : {1, 3, 4})
                        if (m <= n && !win[n - m]) win[n] = true;
                for (int n = 0; n <= 15; n++) if (!win[n]) cout << n << " ";
                cout << "\\n";
                """, ["0 2 7 9 14", "0 4 8 12", "0 2 4 6 8 10 12 14", "0 7 14"], 0,
                    "A position is losing when every move (1, 3 or 4) lands on a winning one; the losing ones repeat with period 7."),
            predict("""
                int k = 3;
                for (int n : {10, 12, 13}) cout << (n % (k + 1) == 0 ? "Second" : "First") << " ";
                cout << "\\n";
                """, ["First Second First", "Second First Second", "First First First", "Second Second First"], 0,
                    "With moves 1..k, multiples of k + 1 are the losing positions: 12 is one, 10 and 13 are not."),
            predict("""
                vector<bool> win(21, false);
                for (int n = 1; n <= 20; n++)
                    for (int s = 1; s * s <= n; s++)
                        if (!win[n - s * s]) win[n] = true;
                for (int n = 0; n <= 20; n++) if (!win[n]) cout << n << " ";
                cout << "\\n";
                """, ["0 2 5 7 10 12 15 17 20", "0 4 9 16", "0 3 6 9 12 15 18", "0 2 4 6 8 10 12 14 16 18 20"], 0,
                    "Removing a perfect square: this brute force is the only reliable way to find the losing positions; there's no simple period here."),
            scenario("Ten ladoos sit in a circle. A move eats one ladoo or two touching ones; whoever eats the last ladoo wins. Your friend offers you the choice of going first or second. What do you pick?",
                     ["Second: after the first move, split the remaining line into two equal lines and mirror",
                      "First: ten is even so the first player wins", "It doesn't matter; it's luck", "First: always eat two"], 0,
                    "The first move turns the circle into a line of 8 or 9; eating 2 or 1 from its middle leaves two equal lines, and mirroring wins."),
            concept("A 6 × 8 chikki bar is broken along grooves; a move breaks one piece into two; whoever can't move loses. Who wins?",
                    ["The first player, whatever happens: there are always 47 breaks", "The second player: 48 is even",
                     "Whoever breaks along the longer side first", "It depends on the strategy"], 0,
                    "Every break adds one piece, so 47 breaks end the game. An odd count means the first player makes the last move."),
            review("An AI wrote this to find who wins a pile game where you may remove 2 or 5. What's wrong?", """
                vector<bool> win(n + 1, false);
                for (int i = 1; i <= n; i++)
                    for (int m : {2, 5})
                        if (m <= i && win[i - m]) win[i] = true;
                cout << (win[n] ? "First" : "Second") << "\\n";
                """, ["Line 4: a position wins if a move reaches a losing position, so it should test !win[i - m]",
                      "Line 1: win[0] should be true", "Line 2: the loop should go down from n", "Nothing is wrong"], 0,
                     "As written, win[] never becomes true (win[0] is false), so it always prints Second. The negation is the whole idea."),
            fill("Fill the blank so the program prints the losing positions for moves {1, 2} up to 10 (prints 0 3 6 9).", """
                vector<bool> win(11, false);
                for (int n = 1; n <= 10; n++)
                    for (int m : {1, 2})
                        if (m <= n && ____) win[n] = true;
                for (int n = 0; n <= 10; n++) if (!win[n]) cout << n << " ";
                cout << "\\n";
                """, ["!win[n - m]", "win[n - m]", "win[n - 1]", "!win[n]"], 0,
                 "You win by moving to a position where the opponent loses.", expect="0 3 6 9"),
            order("Put the lines in order: label positions 0..9 for moves {1, 2, 3} and print the losing ones (prints 0 4 8).", [
                "vector<bool> win(10, false);",
                "for (int n = 1; n <= 9; n++)",
                "    for (int m = 1; m <= 3 && m <= n; m++)",
                "        if (!win[n - m]) win[n] = true;",
                "for (int n = 0; n <= 9; n++) if (!win[n]) cout << n << \" \";",
                "cout << \"\\n\";",
            ], "Start from the terminal state, fill upwards, then read the table.", expect="0 4 8"),
            concept("What does the strategy-stealing argument prove about Chomp on a 4 × 7 tray?",
                    ["The first player has a winning strategy, without telling you the move", "Eating the top-right piece wins",
                     "The second player wins by mirroring", "The game can end in a draw"], 0,
                    "It derives a contradiction from 'the second player wins', so the first player wins; it doesn't construct the move."),
            scenario("A Div 2 problem: n coins, a move removes a power of two (1, 2, 4, 8, ...) of them, who can't move loses, n ≤ 10¹⁸. What's your first step?",
                     ["Brute-force the table for n ≤ 100, find the pattern, then prove it", "Build a win table of size 10¹⁸",
                      "Assume the first player always wins", "Use a random simulation of games"], 0,
                    "Huge n means a formula. A small table shows the mover loses exactly when n % 3 == 0; the proof: powers of two are never multiples of 3, and from n % 3 = 1 or 2 you remove 1 or 2."),
            concept("Which game is NOT covered by Zermelo's theorem (one player must have a winning strategy)?",
                    ["A dice game where each turn starts with a roll", "Chomp", "Nim", "A subtraction game on one pile"], 0,
                    "The theorem needs finite play, perfect information and no chance; dice bring in chance."),
        ],
        hook=hook(
            "Think of a staircase where the top step is a trap. You label steps from the top down: a step is safe for you only if you can push your rival onto a trap step. Every game table is that labelling, done backwards from the end.",
            "Losing: every move helps the rival. Winning: one move hurts the rival.",
        ),
    ),
    # ------------------------------------------------------------------ Nim and Sprague-Grundy
    topic(
        "cp-game-grundy", "Nim and Sprague-Grundy", "interview", 3, 5, 30,
        covers=[
            "Nim: the mover loses exactly when the XOR of the piles is 0",
            "Finding the winning move: reduce a pile a to a ^ X",
            "Grundy numbers (mex of the values you can move to)",
            "Sums of games: the Grundy value of a sum is the XOR of the parts",
            "Misère Nim and how it differs from normal Nim",
            "Games on graphs: tokens on a DAG",
            "Splitting moves: a pile that becomes two piles has value g(a) ^ g(b)",
            "Finding Grundy patterns by brute force",
        ],
        brief=md("""
            - **Nim:** a move takes stones from one pile; last to move wins. The mover loses exactly when `a1 ^ a2 ^ ... ^ ak == 0`.
            - Winning move: with `X` the XOR, shrink a pile with `(a ^ X) < a` to `a ^ X`.
            - **mex** of a set: the smallest non-negative integer not in it. `mex{0, 1, 3} = 2`.
            - **Grundy value** `g(p) = mex{ g(q) : q reachable from p }`; terminal `g = 0`; losing exactly when `g = 0`.
            - **Sprague-Grundy:** a sum of independent games (each move plays in one) has value `g1 ^ g2 ^ ...`.
            - A move that splits one pile into two gives the value `g(a) ^ g(b)`.
            - **Misère Nim:** as Nim, unless every pile is 0 or 1; then the mover wins when the count of 1-piles is even.
            - **Trap:** adding Grundy values instead of XORing them.
        """),
        deep=md("""
            ### Nim
            Piles of sizes `a1..ak`; a move removes at least one stone from a single pile; whoever takes the last stone wins. Let `X = a1 ^ ... ^ ak` (the **nim-sum**).

            - If `X = 0`, every move changes exactly one pile, so it changes X to non-zero.
            - If `X ≠ 0`, let `h` be X's highest set bit. Some pile has bit `h` set; for that pile `a ^ X < a` (bit h turns off, higher bits stay). Shrinking it to `a ^ X` makes the nim-sum 0.

            So positions with `X = 0` are exactly the P-positions, and the winning move is constructive:

            ```cpp
            vector<long long> a{3, 4, 5};
            long long x = 0;
            for (auto v : a) x ^= v;                       // x = 2
            for (int i = 0; i < (int)a.size(); i++)
                if ((a[i] ^ x) < a[i]) { cout << i << " -> " << (a[i] ^ x) << "\\n"; break; }
            // 0 -> 1   (piles 1 4 5, XOR 0)
            ```

            Two equal piles are a mirror game: `7 ^ 7 = 0`, the second player copies.

            ### Grundy numbers
            For any impartial game, define `g(terminal) = 0` and `g(p) = mex` of the values of positions reachable in one move. A position with `g = 0` is losing (every move leads to non-zero), a position with `g > 0` can move to a 0. From value g you can reach every smaller value, exactly like a Nim pile of g stones; that's why g is called the position's nimber.

            Pile game with moves {1, 3, 4}:

            ```cpp
            int g[10];
            for (int n = 0; n < 10; n++) {
                bool seen[4] = {};                     // at most 3 moves, so mex <= 3
                for (int m : {1, 3, 4}) if (m <= n) seen[g[n - m]] = true;
                g[n] = 0;
                while (seen[g[n]]) g[n]++;
                cout << g[n] << " ";
            }
            // 0 1 0 1 2 3 2 0 1 0
            ```

            A position with k moves has `g ≤ k`, which bounds the `seen` array. For "take 1 to k" the values are `n % (k + 1)`.

            ### Sums of games
            Many problems give several independent games and a move is made in exactly one of them: several piles with the same subtraction rule, several tokens on a board, several strings. The **Sprague-Grundy theorem** says the sum behaves like Nim with piles `g1, g2, ...`, so its value is the XOR. Three piles 5, 6, 7 under "take 1 to 3" have values 1, 2, 3 and XOR 0: the first player loses, even though no single pile is losing.

            Splitting fits the same rule. If a move replaces a pile of size n by piles a and b, that new position is a sum, worth `g(a) ^ g(b)`, and
            `g(n) = mex over all splits of g(a) ^ g(b)`.

            ### Games on graphs
            A token sits on a vertex of a directed acyclic graph; a move slides it along an edge; a token with no outgoing edge can't move. Compute `g(v)` in reverse topological order (or with memoised DFS) as the mex of its successors. With several tokens, where a move slides one token, XOR the values of the tokens' vertices. If the graph has cycles, Grundy values may not exist; use the retrograde method in the next topic.

            ### Misère Nim
            In misère play the last mover loses. Nim's rule changes only at the very end:
            - If some pile has 2 or more stones, the mover wins exactly when `X ≠ 0` (same as normal play).
            - If every pile is 0 or 1, the mover wins exactly when the number of 1-piles is **even**.

            Play normal Nim, but on the move that would leave only piles of size 0 and 1, leave an **odd** number of 1-piles. Example: piles 1, 1, 4. Normal play says shrink 4 to 0; in misère that leaves two 1s and you'd take the last stone. Shrink 4 to 1 instead. Misère versions of other games have no general XOR rule; brute-force them.

            ### Finding patterns
            For a new rule, compute g for n up to a few hundred and print it. Subtraction games become periodic (moves {2, 3} give `0 0 1 1 2` repeating). Some never settle into an obvious period: **Grundy's game** (split one pile into two unequal non-empty piles) is still unsolved in general, so a statement with n ≤ 1000 for it expects a table, not a formula. When the period is clear, verify it over several periods before relying on it.

            Use it when: the game is impartial, normal play, and splits into independent parts. Compute a Grundy value per part and XOR.
        """),
        interview=[
            card("Who wins Nim, and what is the winning move?",
                 "The player to move loses exactly when the XOR of all piles is 0. Otherwise let X be the XOR, find a pile a with `a ^ X < a` (one whose bit at X's highest set bit is 1) and reduce it to `a ^ X`.",
                 twists=["Piles 3, 5, 6: should you move first? What's your move if you must?",
                         "Prove that some pile always satisfies a ^ X < a when X is non-zero."]),
            card("What is a Grundy number and how do you compute it?",
                 "It's the mex (minimum excluded value) of the Grundy numbers of all positions reachable in one move, with terminal positions at 0. A position is losing exactly when its Grundy number is 0.",
                 twists=["Why mex and not min or max?", "What's the largest Grundy value a position with 3 moves can have?"]),
            card("State the Sprague-Grundy theorem and how you use it.",
                 "Every impartial normal-play position is equivalent to a single Nim pile of size equal to its Grundy number, so a sum of independent games has Grundy value equal to the XOR of the parts. You compute g per component and XOR.",
                 twists=["Two games each have Grundy value 3. Who wins their sum?",
                         "Why can't you just add the Grundy values?"], trap=True),
            card("How does misère Nim differ from normal Nim?",
                 "The XOR rule holds while any pile has 2 or more stones. When every pile is 0 or 1, the mover wins only if the number of 1-piles is even. In practice, play normal Nim but leave an odd number of single piles at the end.",
                 twists=["Piles 1, 1, 1 in misère: who wins?", "Does the misère rule generalise to sums of other games?"], trap=True),
            card("Coins sit on numbered stairs; a move pushes any number of coins from stair i down to stair i − 1; coins on stair 0 are out. Who wins?",
                 "It's Nim on the odd-numbered stairs. Moves from even stairs can be undone by pushing the same coins on from the odd stair they land on, so only odd stairs matter: XOR their counts.",
                 twists=["Why can coins on even stairs be ignored?"]),
        ],
        checks=[
            predict("""
                vector<int> a{3, 4, 5};
                int x = 0;
                for (int v : a) x ^= v;
                cout << x << " " << (x ? "First" : "Second") << "\\n";
                """, ["2 First", "0 Second", "12 First", "6 First"], 0,
                    "3 ^ 4 = 7 and 7 ^ 5 = 2. A non-zero nim-sum means the mover wins."),
            predict("""
                set<int> s{3, 0, 1};
                int g = 0;
                while (s.count(g)) g++;
                cout << g << "\\n";
                """, ["2", "4", "0", "3"], 0, "mex is the smallest non-negative integer missing from the set: 0 and 1 are present, 2 isn't."),
            predict("""
                int g[11];
                for (int n = 0; n <= 10; n++) {
                    set<int> s;
                    for (int m : {2, 3}) if (m <= n) s.insert(g[n - m]);
                    g[n] = 0;
                    while (s.count(g[n])) g[n]++;
                    cout << g[n] << " ";
                }
                cout << "\\n";
                """, ["0 0 1 1 2 0 0 1 1 2 0", "0 1 2 0 1 2 0 1 2 0 1", "0 0 1 1 0 0 1 1 0 0 1", "0 0 1 2 1 0 0 1 2 1 0"], 0,
                    "n = 0 and 1 are terminal (value 0); g[4] = mex{g[2], g[1]} = mex{1, 0} = 2, and the values repeat with period 5."),
            predict("""
                int g[9] = {0};
                for (int n = 1; n <= 8; n++) {
                    set<int> s;
                    for (int a = 1; 2 * a < n; a++) s.insert(g[a] ^ g[n - a]);
                    while (s.count(g[n])) g[n]++;
                    cout << g[n] << " ";
                }
                cout << "\\n";
                """, ["0 0 1 0 2 1 0 2", "0 1 0 1 0 1 0 1", "0 0 1 1 2 2 3 3", "0 0 1 0 1 0 1 0"], 0,
                    "A split into piles a and b is worth g[a] ^ g[b]; equal splits are banned, so 4 can only become 1 + 3."),
            predict("""
                auto g = [](int n) { return n % 4; };   // take 1 to 3
                for (auto piles : {vector<int>{5, 6}, vector<int>{5, 6, 7}}) {
                    int x = 0;
                    for (int p : piles) x ^= g(p);
                    cout << (x ? "First" : "Second") << " ";
                }
                cout << "\\n";
                """, ["First Second", "Second First", "First First", "Second Second"], 0,
                    "Values 1 ^ 2 = 3 (mover wins), and 1 ^ 2 ^ 3 = 0 (mover loses)."),
            concept("Misère Nim with piles 1, 1, 1 (whoever takes the last stone loses). Who wins with best play?",
                    ["The second player", "The first player, because the XOR is 1", "Whoever takes two stones first", "It's a draw"], 0,
                    "All piles are size 1, so moves are forced: the first player takes the first and the third stone, the last one."),
            concept("Misère Nim with piles 1, 1, 4. What's the winning move?",
                    ["Shrink the 4 to 1, leaving three 1-piles", "Shrink the 4 to 0, leaving two 1-piles",
                     "Take a 1-pile", "There's none; the mover loses"], 0,
                    "Normal-play Nim would shrink 4 to 0, but in misère that leaves an even number of 1-piles for the opponent, who then wins."),
            review("An AI wrote this mex for a Grundy table. It gives wrong values on some inputs. Why?", """
                int mex(const vector<int>& reach) {
                    int g = 0;
                    for (int v : reach)
                        if (v == g) g++;
                    return g;
                }
                """, ["Line 3: it scans once in input order, so {1, 0} gives 1 instead of 2",
                      "Line 2: g should start at 1", "Line 4: should be v > g", "Nothing is wrong"], 0,
                     "A single pass only works on sorted input. Mark the values in a boolean array (or a set) and then find the first gap."),
            fill("Fill in the comparison so the program prints a winning Nim move as 'pile newsize' (prints 0 1).", """
                vector<int> a{3, 4, 5};
                int x = 0;
                for (int v : a) x ^= v;
                bool found = false;
                for (int i = 0; i < (int)a.size() && !found; i++)
                    if ((a[i] ^ x) ____ a[i]) { cout << i << " " << (a[i] ^ x) << "\\n"; found = true; }
                if (!found) cout << "none\\n";
                """, ["<", ">", "==", ">="], 0,
                 "A move must remove stones, so the new size a ^ x has to be smaller than a.", expect="0 1"),
            order("Put the lines in order: Grundy values for moves {1, 3, 4} for n = 0..9 (prints 0 1 0 1 2 3 2 0 1 0).", [
                "int g[10];",
                "for (int n = 0; n < 10; n++) {",
                "    bool seen[4] = {};",
                "    for (int m : {1, 3, 4}) if (m <= n) seen[g[n - m]] = true;",
                "    g[n] = 0; while (seen[g[n]]) g[n]++;",
                "    cout << g[n] << (n == 9 ? \"\\n\" : \" \");",
                "}",
            ], "Mark the reachable values, then take the first value not marked.", expect="0 1 0 1 2 3 2 0 1 0"),
            scenario("A Delhi Metro puzzle: three tokens sit on stations of a one-way map with no cycles. A move slides one token along one line to the next station; a player who can't move any token loses. How do you decide the winner?",
                     ["Compute a Grundy value for every station (mex of its successors) and XOR the three tokens' values",
                      "Add the distances of the tokens to the end", "Simulate every play with all three tokens together",
                      "Count the stations; odd means the first player wins"], 0,
                    "Each token is an independent game on the DAG, so Sprague-Grundy applies: XOR the per-token values."),
            concept("A move takes a pile of n and splits it into two non-empty piles of any sizes. How is g(n) defined?",
                    ["mex over all splits of g(a) ^ g(b)", "g(a) + g(b) for the best split", "max over splits of g(a) ^ g(b)", "mex of g(a) and g(b) separately"], 0,
                    "After the split the position is a sum of two games, worth the XOR; g(n) is the mex of those sums."),
        ],
        hook=hook(
            "XOR is a set of light switches, one row per bit. Each pile flips some switches; a losing position has every light off. Whatever pile your rival touches turns at least one light on, and you can always turn them all off again.",
            "Grundy = mex of the next values. Sum of games = XOR, never plus.",
        ),
    ),
    # ------------------------------------------------------------------ game DP and minimax
    topic(
        "cp-game-dp", "Game DP and minimax on states", "interview", 3, 5, 30,
        covers=[
            "Win/lose DP over states when the game is not a sum of parts",
            "Minimax with scores, written as negamax: best (gain − rival's best)",
            "Interval games: taking from either end of a row",
            "Games on DAGs: memoised DFS or reverse topological order",
            "Retrograde analysis for cyclic games: win, lose and draw",
            "Memoising game states: what goes in the key, bitmask states",
            "Proving the pattern found by brute force (induction on the two P/N rules)",
        ],
        brief=md("""
            - When the game isn't a sum of independent parts, or has scores, or the players have different moves, use **DP over states** instead of Grundy values.
            - Win/lose: `win(s) = any(!win(t))` over moves `s → t`; memoise on the full state.
            - Scores, zero-sum: store **mover's score minus rival's**: `f(s) = max(gain(s→t) − f(t))`. This is **negamax**: one function, no "whose turn" flag.
            - Row of values, take from either end: `dp[l][r] = max(a[l] − dp[l+1][r], a[r] − dp[l][r−1])`, O(n²).
            - The state must hold everything that affects future moves: remaining items, last move, sometimes whose turn.
            - **Cycles:** DFS can loop. Use **retrograde analysis**: start from terminal positions, work backwards with out-degree counters; whatever stays unlabelled is a **draw**.
            - Prove a brute-force pattern by induction before trusting it for huge n.
            - **Trap:** greedy "take the bigger end" loses: on `3 9 1 2` it gets 5 instead of 11.
        """),
        deep=md("""
            ### Win/lose DP on any state
            Sprague-Grundy needs an impartial game that splits into independent parts. When the rules couple everything together (a shared running total, a "last move" restriction, a board), go back to the definition and memoise:

            ```cpp
            // win(mask, last): numbers 1..N, mask = removed ones, last = previous number (0 at start).
            // A move removes a number coprime with last. Who can't move loses.
            function<bool(int, int)> win = [&](int mask, int last) -> bool {
                int& m = memo[mask][last];
                if (m != -1) return m;
                for (int x = 1; x <= N; x++)
                    if (!(mask >> (x - 1) & 1) && (last == 0 || gcd(x, last) == 1))
                        if (!win(mask | 1 << (x - 1), x)) return m = 1;
                return m = 0;
            };
            ```

            States: 2^N masks times N + 1 values of `last`; each tries N moves, so O(2^N · N²): fine for N ≤ 15 or so. The key question is always **what the state must contain**: here the previous number matters, so it's in the key. Leave out anything that doesn't affect the future (for example, the order in which numbers were removed).

            ### Minimax with scores
            A row of mithai boxes with values; players alternately take a box from the left or right end; each wants the largest total. Store the best **difference** (mover minus rival) the mover can force on `a[l..r]`:

            ```cpp
            vector<int> a{3, 9, 1, 2};
            int n = a.size();
            vector<vector<int>> dp(n, vector<int>(n));
            for (int i = 0; i < n; i++) dp[i][i] = a[i];
            for (int len = 2; len <= n; len++)
                for (int l = 0; l + len - 1 < n; l++) {
                    int r = l + len - 1;
                    dp[l][r] = max(a[l] - dp[l + 1][r], a[r] - dp[l][r - 1]);
                }
            // dp[0][3] = 7: first gets (15 + 7) / 2 = 11, second gets 4
            ```

            Why the minus: after you take `a[l]`, your rival is the mover on `a[l+1..r]` and gains `dp[l+1][r]` over you. This **negamax** form works for every zero-sum two-player game: `f(s) = max over moves (gain − f(next))`, and it needs no "whose turn" in the state because the value is always from the mover's view. If the two players have different goals or moves (a partizan game), the turn must go into the state.

            Greedy fails here: taking the larger end gives the first player 3, then the second takes 9, and the first finishes with 5 against 10. A neat fact for interviews: with an **even** number of boxes, the first player never loses, because they can take all even-indexed boxes or all odd-indexed ones (taking from one end always exposes the other class to the rival), so they get at least the larger of those two sums. The DP still finds the true optimum, which can be better.

            ### Games on DAGs
            If moves always make progress (stones decrease, a mask gains bits, a token goes down a DAG), memoised recursion terminates, or you fill states in reverse topological order. For deep recursion (10⁶ states in a chain) prefer the iterative order to avoid stack overflow.

            ### Cycles and draws: retrograde analysis
            If positions can repeat (a token moves on a graph with cycles) and an infinite play is a draw, DFS can recurse forever, and "mex" isn't defined. Work backwards instead:
            1. Terminal positions are **L** (mover loses). Put them in a queue.
            2. Pop u. For each predecessor v (a position with a move v → u) not yet labelled: if u is L, v is **W**. If u is W, decrease v's counter of unresolved moves; if it reaches 0, every move from v reaches a W, so v is **L**.
            3. Positions never labelled are **draws**: the mover can't force a win but can avoid losing by staying in the cycle.

            ```cpp
            // moves: 0→1, 1→2, 2→0, 2→3, 4→4, 4→0;  3 has no move
            // result: W L W L D
            ```

            Position 2 wins by moving to the terminal 3, so 1 (forced to 2) loses and 0 (forced to 1) wins. Position 4 can move to 0 (W for the rival) or stay on itself, which is never labelled, so 4 is a draw. Each edge is processed once: O(V + E). Chess endgame tables are built the same way.

            ### Proving a brute-force pattern
            The table says P-positions are multiples of 5 up to 200. To prove it for all n, check the two rules by induction: (1) from a claimed P-position every move lands outside the set; (2) from every position outside the set some move lands inside. Both are statements about one move, so they're usually short arithmetic. If a proof is out of reach in a contest, at least stress-test the formula against the brute force for every n you can compute.

            Use it when: the game has scores, coupled state, different moves per player or cycles. Decide the state, write the recurrence from the mover's view, and memoise.
        """),
        interview=[
            card("Two players take turns removing a value from either end of an array, each maximising their own total. How do you compute the result?",
                 "Interval DP on the best difference the mover can force: `dp[l][r] = max(a[l] − dp[l+1][r], a[r] − dp[l][r−1])`, with `dp[i][i] = a[i]`. O(n²) time; the first player's total is `(sum + dp[0][n−1]) / 2`.",
                 twists=["Why doesn't 'always take the bigger end' work? Give a counterexample.",
                         "Show that with an even number of values the first player can never lose.",
                         "Can you get it down to O(n) memory?"]),
            card("Your game graph has cycles and an endless play is a draw. How do you classify positions?",
                 "Retrograde analysis: label terminal positions as losing, then go backwards: a predecessor of a losing position is winning; a position whose every move has been shown to reach a winning position is losing (track a counter of unresolved moves). Whatever is never labelled is a draw. O(V + E).",
                 twists=["Why does memoised DFS fail here?", "Which positions does the counter decide, and which does a single edge decide?"]),
            card("What should a memoised game state contain?",
                 "Everything that affects the moves and payoffs from now on: what is left, any restriction from the previous move, and whose turn it is unless the game is symmetric and you store values from the mover's view (negamax). Nothing about the history beyond that.",
                 twists=["In a zero-sum game with identical moves for both players, why can you drop the turn from the state?"]),
            card("When do you need game DP instead of Sprague-Grundy?",
                 "When the game isn't impartial (players have different moves), when there are scores rather than win/lose, when it doesn't decompose into independent parts, in misère versions of general games, or when cycles allow draws.",
                 twists=["Is chess a candidate for Grundy values? Why not?"], trap=True),
            card("Players alternately claim distinct digits 1 to 9; whoever first holds three digits summing to 15 wins. Who wins with best play?",
                 "Nobody: it's a draw, because the game is tic-tac-toe in disguise. Place 1-9 in a 3 × 3 magic square; triples summing to 15 are exactly its rows, columns and diagonals.",
                 twists=["How would you confirm this by computer in a few lines?"], trap=True),
        ],
        checks=[
            predict("""
                vector<int> a{3, 9, 1, 2};
                int n = a.size();
                vector<vector<int>> dp(n, vector<int>(n));
                for (int i = 0; i < n; i++) dp[i][i] = a[i];
                for (int len = 2; len <= n; len++)
                    for (int l = 0; l + len - 1 < n; l++) {
                        int r = l + len - 1;
                        dp[l][r] = max(a[l] - dp[l + 1][r], a[r] - dp[l][r - 1]);
                    }
                int total = accumulate(a.begin(), a.end(), 0);
                cout << (total + dp[0][n - 1]) / 2 << " " << (total - dp[0][n - 1]) / 2 << "\\n";
                """, ["11 4", "5 10", "12 3", "10 5"], 0,
                    "The first player takes 2, leaving 3 9 1; whatever the rival takes, the 9 comes back to the first player."),
            predict("""
                vector<int> a{3, 9, 1, 2};
                int l = 0, r = 3, first = 0, second = 0, turn = 0;
                while (l <= r) {
                    int take = a[l] >= a[r] ? a[l++] : a[r--];
                    (turn ? second : first) += take;
                    turn ^= 1;
                }
                cout << first << " " << second << "\\n";
                """, ["5 10", "11 4", "12 3", "4 11"], 0,
                    "Greedy takes 3 and opens the 9 for the rival. Taking the bigger end is not optimal play."),
            review("An AI wrote this for the 'take from either end' game. It passes the samples but fails. What's wrong?", """
                long long first = 0, second = 0;
                int l = 0, r = n - 1, turn = 0;
                while (l <= r) {
                    long long take = a[l] >= a[r] ? a[l++] : a[r--];
                    (turn ? second : first) += take;
                    turn ^= 1;
                }
                cout << first << "\\n";
                """, ["Line 4: greedy end choice isn't optimal; an interval DP over a[l..r] is needed",
                      "Line 1: the totals should be int", "Line 3: should be l < r", "Nothing is wrong"], 0,
                     "On 3 9 1 2 greedy gives the first player 5, but optimal play gets 11. Optimal moves depend on what they open up."),
            fill("Fill in the second choice of the recurrence (prints 7, the first player's best margin on 3 9 1 2).", """
                vector<int> a{3, 9, 1, 2};
                int n = a.size();
                vector<vector<int>> dp(n, vector<int>(n));
                for (int i = 0; i < n; i++) dp[i][i] = a[i];
                for (int len = 2; len <= n; len++)
                    for (int l = 0; l + len - 1 < n; l++) {
                        int r = l + len - 1;
                        dp[l][r] = max(a[l] - dp[l + 1][r], ____);
                    }
                cout << dp[0][n - 1] << "\\n";
                """, ["a[r] - dp[l][r - 1]", "a[r] + dp[l][r - 1]", "dp[l][r - 1] - a[r]", "a[l] - dp[l][r - 1]"], 0,
                 "Taking the right end gains a[r], then the rival is the mover on a[l..r-1] and gains dp[l][r-1] over you.", expect="7"),
            order("Put the lines in order: classify positions with retrograde analysis (prints WLWLD).", [
                "vector<vector<int>> adj{{1}, {2}, {0, 3}, {}, {4, 0}};",
                "int n = adj.size();",
                "vector<vector<int>> radj(n); vector<int> deg(n);",
                "for (int v = 0; v < n; v++) for (int u : adj[v]) { radj[u].push_back(v); deg[v]++; }",
                "string res(n, 'D'); queue<int> q; for (int v = 0; v < n; v++) if (deg[v] == 0) { res[v] = 'L'; q.push(v); }",
                "while (!q.empty()) { int u = q.front(); q.pop(); for (int v : radj[u]) { if (res[v] != 'D') continue;",
                "    if (res[u] == 'L') { res[v] = 'W'; q.push(v); } else if (--deg[v] == 0) { res[v] = 'L'; q.push(v); } } }",
                "cout << res << \"\\n\";",
            ], "Build reverse edges and counters, seed the terminal positions, then propagate backwards.", expect="WLWLD"),
            concept("In the retrograde example, position 4 can move to itself or to position 0 (a W position). Why is 4 a draw?",
                    ["One of its moves never gets labelled, so its counter never reaches 0, and it has no move to an L position",
                     "Self-loops are always losing", "Every position with two moves is a draw", "Position 0 is a draw too"], 0,
                    "To be L, every move must reach a W; to be W, some move must reach an L. Neither ever happens for 4, so the mover just keeps moving to itself."),
            scenario("Your memoised DFS for a token game on a graph with cycles gives a stack overflow or wrong answers. What's the fix?",
                     ["Use retrograde analysis from the terminal positions, labelling W, L and leaving the rest as draws",
                      "Increase the stack size", "Mark a position as losing while it's being visited", "Use a bigger memo table"], 0,
                    "Cycles break the 'children first' order DFS relies on. Backward propagation from terminals handles them and finds draws."),
            predict("""
                int N;
                vector<vector<int>> memo;
                function<bool(int, int)> win = [&](int mask, int last) -> bool {
                    int& m = memo[mask][last];
                    if (m != -1) return m;
                    for (int x = 1; x <= N; x++)
                        if (!(mask >> (x - 1) & 1) && (last == 0 || gcd(x, last) == 1))
                            if (!win(mask | 1 << (x - 1), x)) return m = 1;
                    return m = 0;
                };
                for (N = 1; N <= 5; N++) {
                    memo.assign(1 << N, vector<int>(N + 1, -1));
                    cout << (win(0, 0) ? "F" : "S");
                }
                cout << "\\n";
                """, ["FSFSF", "FFFFF", "SFSFS", "FSSFF"], 0,
                    "The state is (numbers removed, last number). With N = 1 the first player removes 1 and wins; with N = 2 removing either number leaves one coprime number for the rival."),
            concept("A game on numbers 1..n stores (mask of used numbers, last number used). How many states are there?",
                    ["2^n · (n + 1)", "n!", "2^n", "n²"], 0,
                    "The mask has 2^n values and last has n + 1 (including 'none yet'). The order of earlier moves doesn't matter, which is what saves us from n!."),
            scenario("Brute force says the losing positions of a new game are the multiples of 5 for every n ≤ 300, and the real limit is n ≤ 10¹⁸. What makes the answer safe?",
                     ["Prove both rules: every move from a multiple of 5 leaves a non-multiple, and every non-multiple has a move to a multiple",
                      "300 cases is enough evidence", "Check n = 301 by hand", "Submit and see if it passes"], 0,
                    "Those two one-move facts are an induction proof. Without them, a pattern can break later (some games change period after hundreds of values)."),
            concept("Six mithai boxes in a row, values known. Players alternately take an end box; higher total wins. Can the first player lose with best play?",
                    ["No: they can take all even-position boxes or all odd-position ones, whichever sum is larger", "Yes, if the largest box is in the middle",
                     "Yes, if the second player is greedy", "Only if all values are equal"], 0,
                    "With an even count, the first player can always take an end of the parity class they chose; the rival is forced into the other class. So the first player gets at least half (ties are possible)."),
            concept("In negamax form f(s) = max(gain − f(next)), why is there no 'whose turn' in the state?",
                    ["Values are always from the mover's view, and both players have the same moves and goals",
                     "The turn is stored in the gain", "The game has no turns", "Because the DP is bottom-up"], 0,
                    "In a symmetric zero-sum game the position looks the same to whoever moves. In a partizan game the turn must be part of the state."),
        ],
        hook=hook(
            "Think of a tug of war over a row of mithai boxes: each pull is worth what you grab minus everything your rival can grab after it. Planning only your next grab is how the greedy player loses the 9.",
            "Store the score from the mover's view: your gain minus the rival's best.",
        ),
    ),
]

MEDIA = {
    "cp-game-basics": [
        diagram(
            "Labelling a pile game backwards",
            "Moves remove 1 or 2 coins. 0 is terminal, so it loses; a position wins if an arrow reaches a losing one. Losing positions are the multiples of 3.",
            [
                box("n5", "5 coins", 0, 1, "N: take 2 to reach 3", "plain"),
                box("n4", "4 coins", 1, 0, "N: take 1 to reach 3", "plain"),
                box("n3", "3 coins", 2, 1, "P: both moves lose", "accent"),
                box("n2", "2 coins", 3, 0, "N: take 2 to reach 0", "plain"),
                box("n1", "1 coin", 3, 2, "N: take 1 to reach 0", "plain"),
                box("n0", "0 coins", 4, 1, "P: terminal", "accent"),
            ],
            [
                arrow("n5", "n4", "−1"), arrow("n5", "n3", "−2"), arrow("n4", "n3", "−1"), arrow("n4", "n2", "−2", dashed=True),
                arrow("n3", "n2", "−1", dashed=True), arrow("n3", "n1", "−2", dashed=True),
                arrow("n2", "n1", "−1", dashed=True), arrow("n2", "n0", "−2"), arrow("n1", "n0", "−1"),
            ],
        ),
    ],
    "cp-game-grundy": [
        diagram(
            "One Grundy value: mex of the next values",
            "Moves remove 1, 3 or 4 coins. From 5 you can reach values 2, 0 and 1, so g(5) = mex{2, 0, 1} = 3.",
            [
                box("p5", "n = 5", 0, 1, "g = mex{2, 0, 1} = 3", "accent"),
                box("p4", "n = 4", 2, 0, "g = 2", "object"),
                box("p2", "n = 2", 2, 1, "g = 0", "object"),
                box("p1", "n = 1", 2, 2, "g = 1", "object"),
                box("sum", "with other piles", 4, 1, "XOR all the g values", "muted"),
            ],
            [arrow("p5", "p4", "−1"), arrow("p5", "p2", "−3"), arrow("p5", "p1", "−4"), arrow("p5", "sum", None, dashed=True)],
        ),
    ],
    "cp-game-dp": [
        diagram(
            "Retrograde analysis on a cyclic game",
            "Start from 3 (no move, L). 2 can reach 3, so W. 1 must go to 2, so L; 0 must go to 1, so W. 4 can only loop or move to a W, so it stays a draw.",
            [
                box("s3", "3", 4, 1, "L: no move", "accent"),
                box("s2", "2", 3, 0, "W: move to 3", "object"),
                box("s1", "1", 1, 0, "L: only to 2", "plain"),
                box("s0", "0", 1, 2, "W: only to 1", "object"),
                box("s4", "4", 0, 3, "D: loops or gives W", "muted"),
            ],
            [
                arrow("s2", "s3"), arrow("s1", "s2"), arrow("s2", "s0", None, dashed=True), arrow("s0", "s1"),
                arrow("s4", "s0", None, dashed=True),
            ],
        ),
    ],
}
