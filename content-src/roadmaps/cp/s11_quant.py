from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 11,
    "id": "cp-quant",
    "title": "Quant-firm puzzles, probability and trading coding",
    "goal": "Handle the puzzles, probability questions and coding tasks quant and HFT firms set.",
}

TOPICS = [
    topic(
        "cp-quant-probability", "Probability brainteasers", "interview", 3, 5, 30,
        covers=[
            "Conditional probability and Bayes",
            "Coins, dice and cards",
            "Symmetry arguments",
            "The birthday problem",
            "Geometric probability",
            "Checking answers by simulation",
        ],
        brief=md("""
            - **Conditional probability:** P(A | B) = P(A and B) / P(B). Keep only the outcomes where B happened, then count.
            - **Bayes:** P(A | B) = P(B | A)·P(A) / P(B). A test that catches 99% of a 1-in-100 disease, with 5% false positives, gives only **1/6** after a positive.
            - Dice and cards: count equally likely outcomes. Two dice sum to 7 in 6 of 36 ways.
            - **Complement:** P(at least one six in 4 rolls) = 1 − (5/6)⁴ ≈ 0.518.
            - **Symmetry:** if nothing tells two outcomes apart, they're equally likely.
            - **Birthday problem:** 23 people give a 50.7% chance of a shared birthday.
            - **Geometric probability:** turn the question into an area. Breaking a stick at two random points makes a triangle with probability 1/4.
            - Check any answer with a 10-line simulation.
            - **Trap:** adding probabilities of events that can happen together. Four rolls don't give 4/6.
        """),
        deep=md("""
            ### Conditional probability: shrink the world
            Two children, and you're told at least one is a boy. The equally likely families are BB, BG, GB, GG. "At least one boy" removes GG, so P(both boys) = **1/3**. If instead you're told the *older* child is a boy, only BB and BG remain: **1/2**. The interviewer is testing whether you notice which outcomes the information removes.

            A twisted version: "one of them is a boy born on a Tuesday". Count 14 × 14 = 196 child pairs; 27 contain a Tuesday boy, 13 of them have two boys, so the answer is **13/27**, close to 1/2. Extra detail makes the condition closer to "this particular child is a boy".

            ### Bayes in one table
            A test for a disease that 1% of people have. It catches 99% of cases and wrongly flags 5% of healthy people. Out of 10,000 people:

            | | test positive | test negative |
            |---|---|---|
            | sick (100) | 99 | 1 |
            | healthy (9,900) | 495 | 9,405 |

            P(sick | positive) = 99 / (99 + 495) = **1/6**. The base rate dominates. The same logic tells a trader that a "95%-accurate" signal for a rare event is mostly false alarms.

            A bag has one fair coin and one with two heads. You draw one and flip heads. P(two-headed) = (½·1) / (½·1 + ½·½) = **2/3**. Probability the next flip of the same coin is heads: 2/3·1 + 1/3·½ = **5/6**.

            ### Coins, dice and cards
            Count equally likely outcomes or use the complement.

            - P(at least one six in 4 rolls) = 1 − (5/6)⁴ = 671/1296 ≈ 0.518.
            - P(at least one double six in 24 rolls of two dice) = 1 − (35/36)²⁴ ≈ 0.491. In 1654 the gambler Chevalier de Méré lost money assuming these two bets were equal. His question started the Pascal–Fermat letters that founded probability theory.
            - Two cards from a deck: after the first, 12 of the remaining 51 match its suit, so 12/51 = 4/17.
            - Monty Hall: switching wins **2/3**. If the host opens a door at random and happens to show a goat, switching wins only **1/2**. What the host knows changes the answer.

            ### Symmetry
            A deck is shuffled. Is the card under the top card more likely to be the ace of spades than the bottom one? No. Every position is the same by symmetry: 1/52.

            A sharper one: you flip 4 fair coins, your friend flips 3. P(you get more heads)? You have one more coin, so exactly one of two things happens: you get more heads than your friend, or you get more tails. Swapping H and T on every coin turns one case into the other, so each has probability exactly **1/2**. No sums needed.

            ### The birthday problem
            P(no shared birthday among n people) = 365·364·…·(365 − n + 1) / 365ⁿ. It drops below 1/2 at **n = 23** (P(shared) ≈ 0.507). With 30 students it's about 0.706, and with 50 it's 0.970. The intuition: 23 people form 253 pairs. In hashing, the same maths says you'll see a collision after about √N random keys.

            ### Geometric probability
            Two friends agree to meet at a Rajiv Chowk metro exit between 6 and 7 pm. Each arrives at a uniform random time and waits 15 minutes. On the unit square of arrival times, they miss each other in two corner triangles, each of area (3/4)²/2. P(meet) = 1 − (3/4)² = **7/16**.

            Breaking a stick at two uniform points gives three pieces. They form a triangle when no piece is longer than 1/2. That region is 1/4 of the square. Bertrand's 1889 "random chord" paradox is the warning: "random" needs a definition. Different ways of choosing a chord give 1/2, 1/3 or 1/4.

            ### Check by simulation
            ```cpp
            mt19937 rng(42);
            uniform_real_distribution<double> U(0, 1);
            int hit = 0, N = 1000000;
            for (int i = 0; i < N; i++) {
                double a = U(rng), b = U(rng);
                if (a > b) swap(a, b);
                if (max({a, b - a, 1 - b}) < 0.5) hit++;
            }
            cout << (double)hit / N << "\\n";   // about 0.25
            ```

            A million trials gives about 3 correct decimals. That's enough to catch a wrong 1/3.

            Use it when: every quant interview. Say the counting idea out loud, give the exact fraction, then sanity-check the size.
        """),
        interview=[
            card("A family has two children and at least one is a girl. What is the probability both are girls?",
                 "1/3. The equally likely families are GG, GB, BG and BB; the condition removes BB, and one of the remaining three is GG.",
                 twists=["Now you're told the elder child is a girl. Does the answer change, and why?",
                         "One child is a girl born on a Tuesday. What now? (13/27)"], trap=True),
            card("A test is 99% sensitive with a 5% false-positive rate; 1% of people have the condition. You test positive. What's the chance you have it?",
                 "1/6. Out of 10,000 people, 99 sick people test positive and 495 healthy people do too, so 99/594.",
                 twists=["How would a second, independent positive test change it?"]),
            card("What is P(at least one six in four rolls)?",
                 "1 − (5/6)⁴ = 671/1296 ≈ 0.518. Use the complement; the events overlap, so adding 1/6 four times is wrong.",
                 twists=["Is that more or less likely than at least one double six in 24 rolls of two dice?"]),
            card("How many people do you need for a better-than-even chance of a shared birthday?",
                 "23 (probability ≈ 0.507). The number of pairs, 253, grows like n², which is why it's so small.",
                 twists=["How many people do you need before someone shares *your* birthday with even odds?"]),
            card("You break a stick at two uniformly random points. What is the probability the pieces form a triangle?",
                 "1/4. Every piece must be shorter than half the stick. On the unit square of cut points that region has area 1/4.",
                 twists=["What if you break it once, then break the longer piece at a random point?"]),
            card("In Monty Hall, should you switch? Does it matter whether the host knows where the car is?",
                 "Switch: it wins 2/3. If the host opens a door at random and it happens to show a goat, both closed doors are equally likely and switching wins 1/2.",
                 twists=["With 100 doors and the host opening 98 goats, what does switching win?"], trap=True),
        ],
        checks=[
            predict("""
                int good = 0, total = 0;
                for (int a = 1; a <= 6; a++)
                    for (int b = 1; b <= 6; b++) {
                        total++;
                        if (a + b == 7) good++;
                    }
                int g = gcd(good, total);
                cout << good / g << "/" << total / g << "\\n";
                """, ["1/6", "6/36", "7/36", "1/7"], 0, "Six of the 36 equally likely pairs sum to 7; dividing by the gcd gives 1/6."),
            concept("1% of people have a condition. A test catches 99% of cases and flags 5% of healthy people. After a positive test, the chance of having it is closest to:",
                    ["17%", "99%", "95%", "50%"], 0, "99 true positives against 495 false ones: 99/594 = 1/6. The low base rate dominates."),
            predict("""
                // families: bit 1 = elder is a boy, bit 0 = younger is a boy
                int withBoy = 0, bothBoys = 0;
                for (int f = 0; f < 4; f++) {
                    if (f == 0) continue;          // no boy at all
                    withBoy++;
                    if (f == 3) bothBoys++;
                }
                cout << bothBoys << "/" << withBoy << "\\n";
                """, ["1/3", "1/2", "1/4", "2/3"], 0, "Conditioning on 'at least one boy' leaves three equally likely families, one of them BB."),
            review("An AI wrote this to answer 'chance of at least one six in four rolls'. What's wrong?", """
                double p_six = 1.0 / 6;
                double p = 4 * p_six;     // four chances
                cout << p << "\\n";       // 0.666667
                """, ["Line 2: the events overlap, so use 1 − (5/6)⁴ ≈ 0.518", "Line 1: integer division makes p_six zero",
                      "Line 3: should print with more decimals", "Nothing is wrong"], 0,
                   "Adding works only for events that can't happen together. Six rolls would give 'probability 1' this way, which is clearly false."),
            predict("""
                double noShare = 1.0;
                for (int i = 0; i < 23; i++) noShare *= (365.0 - i) / 365.0;
                cout << fixed << setprecision(3) << 1 - noShare << "\\n";
                """, ["0.507", "0.063", "0.493", "0.230"], 0, "With 23 people the chance of a shared birthday just passes one half."),
            fill("Fill in the probability of at least one six in four rolls (prints 0.5177).", """
                double p = ____;
                cout << fixed << setprecision(4) << p << "\\n";
                """, ["1 - pow(5.0 / 6, 4)", "4.0 / 6", "pow(1.0 / 6, 4)", "1 - pow(1.0 / 6, 4)"], 0,
                 "Complement: one minus the chance of no six in all four rolls.", expect="0.5177"),
            concept("Two people each arrive at a uniform random time in the same hour and wait 15 minutes. P(they meet)?",
                    ["7/16", "1/4", "1/2", "9/16"], 0, "They miss in two corner triangles of total area (3/4)² = 9/16, so they meet with 7/16."),
            concept("You flip 4 fair coins and a friend flips 3. What is P(you get strictly more heads)?",
                    ["Exactly 1/2", "More than 1/2", "Less than 1/2", "It can't be found without a table"], 0,
                    "By symmetry: either you have more heads or more tails than your friend, never both, and those two cases are mirror images."),
            scenario("An interviewer says: 'The host opens one of the other two doors at random. It happens to show a goat.' Should you switch?",
                     ["It doesn't matter: both closed doors now have probability 1/2", "Yes, switching wins 2/3", "No, staying wins 2/3", "Yes, switching wins 3/4"], 0,
                     "The classic 2/3 needs a host who always shows a goat on purpose. A random reveal that happens to show a goat gives no edge."),
            predict("""
                // de Méré's two bets
                double a = 1 - pow(5.0 / 6, 4);      // a six in 4 rolls
                double b = 1 - pow(35.0 / 36, 24);   // a double six in 24 rolls of two dice
                cout << (a > 0.5) << " " << (b > 0.5) << "\\n";
                """, ["1 0", "1 1", "0 1", "0 0"], 0, "The first bet is about 0.518, the second about 0.491. They are not the same bet."),
            order("Put the lines in order to compute P(sick | positive) and print 0.167.", [
                "double prior = 0.01, sens = 0.99, fpr = 0.05;",
                "double truePos = prior * sens;",
                "double falsePos = (1 - prior) * fpr, allPos = truePos + falsePos;",
                "double post = truePos / allPos;",
                "cout << fixed << setprecision(3) << post << \"\\n\";",
            ], "Bayes: the true positives over all positives. Each line uses the line before it.", expect="0.167"),
        ],
        hook=hook(
            "A rumour about a rare stock event is like a smoke alarm in a kitchen: it's 99% sure to ring when there's a fire, but it also rings for every burnt roti. Most rings are rotis.",
            "Condition first: cut the world down to what you were told, then count.",
        ),
    ),
    topic(
        "cp-quant-expectation", "Expected value puzzles and Markov chains", "interview", 3, 5, 35,
        covers=[
            "Linearity of expectation tricks",
            "Expected waiting times (patterns in coin flips)",
            "States and Markov chains",
            "Gambler's ruin",
            "Optimal stopping",
            "Variance and why it matters to traders",
        ],
        brief=md("""
            - **Linearity:** E[X + Y] = E[X] + E[Y], even for dependent X and Y. Write the count as a sum of 0/1 indicators.
            - A random permutation has **1** fixed point on average, for any n. Collecting all 6 faces of a die takes 6·(1 + ½ + … + ⅙) = **14.7** rolls.
            - **Waiting for a pattern:** HH takes 6 flips on average, HT takes 4. Overlap with itself makes a pattern slower.
            - **Markov chains:** one state per amount of progress, one equation per state, then solve.
            - **Gambler's ruin (fair):** from i, reaching N before 0 has probability i/N and takes i(N − i) steps on average.
            - **Optimal stopping:** work backwards; stop when what you hold beats the value of going on. A die with one reroll is worth 4.25.
            - **Variance** is risk: equal means, very different swings.
            - **Trap:** E[max(X, Y)] is not max(E[X], E[Y]), and E[1/X] is not 1/E[X].
        """),
        deep=md("""
            ### Linearity of expectation
            Linearity needs no independence, which is why it cracks problems that look hopeless.

            - **Fixed points:** shuffle n exam papers and hand them back at random. Let Iₖ = 1 if student k gets their own paper. E[Iₖ] = 1/n, so E[total] = n · 1/n = **1**, for every n.
            - **Distinct faces in 6 rolls:** face f is missing with probability (5/6)⁶, so E[distinct] = 6·(1 − (5/6)⁶) ≈ **3.99**.
            - **Coupon collector:** a cereal brand hides one of 6 cricket cards in each box. When you hold k distinct cards, a new one arrives with probability (6 − k)/6, so it takes 6/(6 − k) boxes on average. Total = 6·(1/6 + 1/5 + … + 1) = **14.7**. In general n·Hₙ ≈ n ln n.

            ### Waiting for a pattern
            Flip a fair coin until HH appears. Track the states "no progress" (S₀) and "last flip was H" (S₁):

            ```text
            E0 = 1 + ½·E1 + ½·E0
            E1 = 1 + ½·0  + ½·E0
            ```

            Solving gives E₀ = **6**. For HT the answer is **4**. After an H, a miss (another H) keeps your progress, so you never fall back. A quick rule: add 2ᵏ for every k where the first k letters equal the last k. HH → 2 + 4 = 6, HTH → 2 + 8 = 10, HHH → 2 + 4 + 8 = 14.

            The twist interviewers love is **Penney's game**. THH and HHT both take 8 flips on average, yet THH appears *first* with probability **3/4**. Once any T has appeared, HHT can't arrive first: the first HH after it is preceded by a T, which completes THH. "How long until" and "which comes first" are different questions.

            ### Markov chains in general
            1. Define states that carry everything the future needs.
            2. For each state write Eₛ = cost of one step + Σ P(s → t)·Eₜ, with Eₜ = 0 at the goal.
            3. Solve the linear system by hand, or iterate it in code until it stops changing.

            The same method gives probabilities: replace "1 + …" with just "Σ P(s → t)·Pₜ", with P = 1 at the win state and 0 at the loss state.

            ### Gambler's ruin
            You hold ₹30 and bet ₹10 on fair coin flips until you reach ₹100 or go broke. In units of ₹10, i = 3 and N = 10. P(reach 100) = i/N = **3/10**, and the expected number of bets is i(N − i) = **21**.

            With a win probability p ≠ ½ and r = q/p, P(win) = (1 − rⁱ)/(1 − rᴺ). At a casino-like p = 0.48, starting at 10 with target 20, it falls from 0.50 to about **0.31**. A small edge compounds over many bets, and the same thing is true for a trading strategy's tiny edge.

            ### Optimal stopping
            Roll a die and take its face in rupees, or reroll and take the new face. Work backwards. The last roll is worth 3.5, so keep 4, 5 or 6 on the first roll: E = (4 + 5 + 6)/6 + (3/6)·3.5 = **4.25**. With two rerolls, keep only 5 or 6 first: (5 + 6)/6 + (4/6)·4.25 = **14/3 ≈ 4.67**.

            ```cpp
            double v = 3.5;                      // value with one roll left
            for (int rolls = 2; rolls <= 3; rolls++) {
                double nv = 0;
                for (int f = 1; f <= 6; f++) nv += max<double>(f, v) / 6;
                v = nv;
            }
            cout << v << "\\n";                  // 4.66667
            ```

            The **secretary problem** (1950s-60s) is the famous cousin: interview n candidates in random order, accept or reject on the spot. Reject the first n/e (about 37%), then take the first who beats them all. You pick the best with probability about 1/e ≈ 0.37.

            ### Variance matters to traders
            E[X] says what you make on average. Var(X) = E[X²] − E[X]² says how much you swing. For independent bets, variances add, so the standard deviation of n bets grows like √n while the mean grows like n. That's why a small edge repeated many times becomes reliable. Firms judge strategies by mean relative to risk (the **Sharpe ratio**), not mean alone.

            The **St. Petersburg paradox** (Daniel Bernoulli, 1738) shows why. A game pays 2ᵏ if the first head comes on flip k. Its expected value is infinite, yet nobody pays ₹1,000 to play: the payoff is almost always tiny.

            Use it when: any "expected number of…" question. Try indicators first, then states, then work backwards for decisions.
        """),
        interview=[
            card("What is the expected number of fixed points of a random permutation of n elements?",
                 "1, for every n. Each element is fixed with probability 1/n, and linearity adds n of these indicators without needing independence.",
                 twists=["What is the variance of the number of fixed points? (also 1 for n ≥ 2)"]),
            card("How many flips do you expect before seeing two heads in a row? And heads then tails?",
                 "HH: 6, HT: 4. Set up states for the progress made; for HH a tail sends you back to the start, while for HT an extra head keeps your progress.",
                 twists=["Which comes first more often, THH or HHT, and with what probability?"], trap=True),
            card("How many rolls of a die do you need on average to see every face?",
                 "6·(1 + 1/2 + … + 1/6) = 14.7. Waiting for the k-th new face is geometric with mean 6/(6 − k + 1).",
                 twists=["What is the expected number of distinct faces after 6 rolls?"]),
            card("You start with ₹30 and bet ₹10 on fair flips until you have ₹100 or nothing. Chance of reaching ₹100? How many bets on average?",
                 "3/10, because a fair game is a martingale: 30 = 100·p. The expected length is i(N − i) = 3·7 = 21 bets.",
                 twists=["How does the answer change if each flip is only 48% in your favour?"]),
            card("You roll a die and may reroll once, keeping the second result. What's the game worth, and what's your rule?",
                 "4.25. Keep 4, 5 or 6 on the first roll, because they beat the 3.5 a reroll is worth.",
                 twists=["With two rerolls allowed?", "What if each reroll costs ₹1?"]),
            card("Two strategies make the same expected profit. Why might a firm prefer one?",
                 "Lower variance means smaller drawdowns, less capital needed and less risk of ruin. Firms rank strategies by return per unit of risk, like the Sharpe ratio.",
                 twists=["Why does the risk of a small-edge strategy fall when you make more independent trades?"]),
        ],
        checks=[
            predict("""
                double e = 0;
                for (int have = 0; have < 6; have++) e += 6.0 / (6 - have);
                cout << fixed << setprecision(1) << e << "\\n";
                """, ["14.7", "6.0", "21.0", "36.0"], 0, "The wait for each new face is 6/(faces left). The sum is 6·H₆ = 14.7."),
            concept("On average, which takes longer to appear in fair coin flips: HH or HT?",
                    ["HH (6 flips vs 4)", "HT (6 flips vs 4)", "Both take 4", "Both take 6"], 0,
                    "A miss while waiting for HH sends you back to the start; a miss while waiting for HT keeps your H."),
            predict("""
                // value iteration on the HH chain: e0 = no progress, e1 = last flip was H
                double e0 = 0, e1 = 0;
                for (int it = 0; it < 200; it++) {
                    double n0 = 1 + 0.5 * e1 + 0.5 * e0;
                    double n1 = 1 + 0.5 * 0 + 0.5 * e0;
                    e0 = n0; e1 = n1;
                }
                cout << fixed << setprecision(2) << e0 << " " << e1 << "\\n";
                """, ["6.00 4.00", "4.00 2.00", "6.00 3.00", "3.00 2.00"], 0,
                    "The fixed point of the state equations is E0 = 6 and E1 = 4."),
            review("An AI wrote this to compute the expected maximum of two dice. What's wrong?", """
                double ev = 3.5;                 // expected value of one die
                double evMax = max(ev, ev);      // expected max of two dice
                cout << evMax << "\\n";          // prints 3.5
                """, ["Line 2: E[max] isn't max of the E's; enumerating 36 pairs gives 161/36 ≈ 4.47", "Line 1: one die's mean is 3", "Line 3: needs setprecision", "Nothing is wrong"], 0,
                   "Expectation passes through sums, not through max. The max of two dice is usually above 3.5."),
            predict("""
                double v = 3.5;
                for (int rolls = 2; rolls <= 3; rolls++) {
                    double nv = 0;
                    for (int f = 1; f <= 6; f++) nv += max<double>(f, v) / 6;
                    v = nv;
                }
                cout << fixed << setprecision(3) << v << "\\n";
                """, ["4.667", "4.250", "3.500", "5.000"], 0, "Two rolls are worth 4.25 and three are worth 14/3. Keep a face only if it beats what's left."),
            concept("Fair ₹10 bets, starting at ₹30, stopping at ₹100 or ₹0. P(reach ₹100)?",
                    ["3/10", "1/2", "3/7", "1/10"], 0, "A fair game keeps expected wealth constant: 30 = 100·p, so p = 0.3."),
            scenario("A junior trader's strategy makes a small positive expected profit per trade but uses the whole account on each trade. What's the problem?",
                     ["Risk of ruin: the variance is high enough to wipe out the account before the edge shows", "None: positive expected value means it must make money",
                      "The expected value is actually negative", "It should trade less often"], 0,
                     "A positive edge only shows over many trades, and you need to survive to make them. Size bets so one loss can't end the game."),
            fill("Fill in the expected number of distinct faces after 6 rolls of a die (prints 3.991).", """
                double e = ____;
                cout << fixed << setprecision(3) << e << "\\n";
                """, ["6 * (1 - pow(5.0 / 6, 6))", "6 * pow(5.0 / 6, 6)", "6.0", "1 - pow(5.0 / 6, 6)"], 0,
                 "Each face appears with probability 1 − (5/6)⁶; linearity sums that over 6 faces.", expect="3.991"),
            predict("""
                vector<int> p{0, 1, 2, 3};
                int perms = 0, fixedPts = 0;
                do {
                    perms++;
                    for (int i = 0; i < 4; i++) fixedPts += (p[i] == i);
                } while (next_permutation(p.begin(), p.end()));
                cout << fixedPts << "/" << perms << "\\n";
                """, ["24/24", "9/24", "4/24", "1/24"], 0, "All 24 permutations together have 24 fixed points: an average of exactly 1."),
            concept("A game pays 2ᵏ rupees if the first head comes on flip k. What is its expected payout?",
                    ["Infinite", "₹2", "₹4", "₹1"], 0,
                    "Each k adds (1/2ᵏ)·2ᵏ = 1, forever: the St. Petersburg paradox. People still pay little, because the payoff is almost always small."),
            order("Put the lines in order: the value of one die roll with one reroll allowed (prints 4.25).", [
                "double last = 3.5, first = 0;",
                "for (int f = 1; f <= 6; f++) first += max<double>(f, last) / 6;",
                "cout << first << \"\\n\";",
            ], "Know the value of the last roll first, then decide on the earlier one: backward induction.", expect="4.25"),
            concept("For THH versus HHT in fair coin flips, which statement is true?",
                    ["Both take 8 flips on average, but THH comes first 3/4 of the time", "THH takes fewer flips on average",
                     "They come first equally often because they take equally long", "HHT comes first 2/3 of the time"], 0,
                    "Once any T has shown up, the first HH that follows is preceded by a T, which completes THH."),
        ],
        hook=hook(
            "Waiting for HH is like waiting for two green signals in a row on the Ring Road: one red sends you back to the start. Waiting for HT is easier, because another green doesn't hurt you.",
            "Indicators for counts, states for waiting, work backwards for decisions.",
        ),
    ),
    topic(
        "cp-quant-mental", "Mental maths and estimation", "core", 3, 4, 25,
        covers=[
            "Fast multiplication and fractions",
            "Percentages and compounding",
            "Fermi estimates",
            "Order-of-magnitude checks",
            "Sequences and number puzzles",
            "Practising under time",
        ],
        brief=md("""
            - **Difference of squares:** 47 × 53 = 50² − 3² = 2491. **Near 100:** 98 × 97 = 10000 − 500 + 6 = 9506.
            - **Ending in 5:** 65² → 6 × 7 = 42, then 25 → 4225. **×25** is ×100 ÷ 4.
            - Know these decimals cold: 1/7 ≈ 0.143, 1/8 = 0.125, 1/9 ≈ 0.111, 1/12 ≈ 0.083, 1/16 = 0.0625.
            - **Percentages:** x% of y = y% of x (8% of 50 = 50% of 8 = 4). Up 20% then down 20% is −4%.
            - **Rule of 72:** money at r% a year doubles in about 72/r years.
            - **Fermi estimate:** split into factors you can guess, round to powers of 10, multiply, sanity-check.
            - Orders of magnitude: 2¹⁰ ≈ 10³, a day ≈ 10⁵ s, a year ≈ 3·10⁷ s.
            - **Sequences:** try differences, then ratios, then squares/cubes/primes, then two interleaved series.
            - **Trap:** adding percentage returns. +10% then −10% loses 1%.
        """),
        deep=md("""
            ### Fast multiplication
            Most tricks rewrite a product around a round number.

            - **Difference of squares:** (a − b)(a + b) = a² − b². 47 × 53 = 2500 − 9 = **2491**. 34 × 36 = 35² − 1 = **1224**.
            - **Near a base:** (100 − a)(100 − b) = 100(100 − a − b) + ab. 98 × 97 = 100·95 + 6 = **9506**. It works for 1000 or 50 too.
            - **Squares ending in 5:** for n5², multiply n by n + 1 and append 25. 85² = 72|25 = **7225**.
            - **Split one factor:** 17 × 24 = 17 × 25 − 17 = 425 − 17 = **408**.
            - **×11:** 63 × 11 → 6, 6 + 3, 3 → **693** (carry when the middle passes 9).
            - **×5, ×25, ×125:** multiply by 10, 100 or 1000 and divide by 2, 4 or 8.

            ### Fractions
            Probability answers come out as fractions, and tests want decimals or comparisons. Learn this table:

            | fraction | decimal | fraction | decimal |
            |---|---|---|---|
            | 1/6 | 0.1667 | 5/6 | 0.8333 |
            | 1/7 | 0.1429 | 2/7 | 0.2857 |
            | 1/8 | 0.125 | 3/8 | 0.375 |
            | 1/9 | 0.1111 | 1/11 | 0.0909 |
            | 1/12 | 0.0833 | 1/16 | 0.0625 |

            To compare 7/12 and 5/9, cross-multiply: 63 vs 60, so 7/12 is bigger.

            ### Percentages and compounding
            - x% of y = y% of x: 4% of 75 = 75% of 4 = **3**.
            - A rise of a% then a fall of a% gives (1 + a)(1 − a) = 1 − a². +20%/−20% is −4%. A 50% fall needs a **100%** rise to recover.
            - Returns compound: multiply (1 + r), don't add r. 1% a day for 250 trading days is 1.01²⁵⁰ ≈ **12×**, not 3.5×.
            - **Rule of 72:** a fixed deposit at 8% doubles in about 72/8 = **9** years (exactly 9.006). At 12%, about 6. It works because ln 2 ≈ 0.69 and ln(1 + r) ≈ r for small r. 72 is used because it divides nicely.

            ### Fermi estimates
            Enrico Fermi famously asked his students questions like "how many piano tuners are there in Chicago?". Quant interviewers ask the Indian version: how many cups of chai do roadside stalls sell in Delhi on a weekday?

            1. People: about 2·10⁷.
            2. Share who buy stall chai on a given day: say 1 in 4 → 5·10⁶.
            3. Cups each: about 1.5 → about 7.5·10⁶, so **roughly 10⁷ cups**.
            4. Sanity check: if a stall sells 300 cups a day, that's about 25,000 stalls. That's one for every 800 people, which feels plausible.

            State each assumption, round so the arithmetic is trivial, and give the range you'd trust ("between 3 and 30 million"). The interviewer is judging the structure, not the digits.

            ### Order-of-magnitude checks
            - 2¹⁰ = 1024 ≈ 10³, so 2³⁰ ≈ 10⁹ and 2⁶⁴ ≈ 1.8·10¹⁹.
            - A day is 86,400 s ≈ 10⁵; a year is about π·10⁷ s.
            - Light covers about 30 cm per nanosecond. That's why HFT firms pay for shorter fibre and microwave links.
            - A modern core does about 10⁸-10⁹ simple operations per second.

            If an answer says a strategy earns ₹10¹² a year from one desk, recheck it.

            ### Sequences and number puzzles
            Try these in order: differences (and differences of differences), ratios, known families (squares, cubes, primes, triangular numbers, factorials, Fibonacci), then two series interleaved.

            ```text
            3, 8, 15, 24, 35, ?    → n² − 1           → 48
            2, 5, 11, 23, 47, ?    → ×2 + 1           → 95
            2, 3, 5, 9, 17, ?      → differences 1,2,4,8 → 33
            1, 2, 6, 24, 120, ?    → factorials       → 720
            ```

            ### Practising under time
            Speed comes from short daily drills (5-10 minutes of mixed arithmetic) more than from long sessions. Do accuracy first and add speed second. Keep a log of the mistakes you make, such as dropped carries or misplaced decimals. Practise without paper, because many interviews are verbal. The online-tests topic in this stage covers test strategy itself.

            Use it when: every quant interview and online test. Fast, reliable arithmetic frees your head for the actual problem.
        """),
        interview=[
            card("What is 48 × 52, in your head?",
                 "2496: it's 50² − 2² = 2500 − 4.",
                 twists=["And 103 × 97?", "What is 75²?"]),
            card("A stock rises 25% and then falls 20%. Where does it end?",
                 "Back where it started: 1.25 × 0.8 = 1.",
                 twists=["Which rise exactly undoes a 40% fall?"], trap=True),
            card("Roughly how long does money take to double at 9% a year?",
                 "About 8 years by the rule of 72 (72/9). The exact value is ln 2 / ln 1.09 ≈ 8.04.",
                 twists=["Why does the rule work, and when does it break down?"]),
            card("Estimate the number of UPI payments made at kirana stores in India in a day.",
                 "Lay out factors: number of stores, customers per store per day, share paying by UPI. For example 10⁷ stores × 50 customers × 0.4 ≈ 2·10⁸. Then sanity-check against something known and give a range.",
                 twists=["Which single assumption would you check first, and how?"]),
            card("What comes next: 1, 4, 10, 22, 46, ...?",
                 "94. The differences are 3, 6, 12, 24, doubling each time, so the next difference is 48.",
                 twists=["What if the third term were 9 instead of 10?"]),
        ],
        checks=[
            predict("""
                cout << 47 * 53 << " " << 50 * 50 - 3 * 3 << "\\n";
                """, ["2491 2491", "2491 2509", "2500 2491", "2491 2500"], 0, "(50 − 3)(50 + 3) = 50² − 3²."),
            concept("What is 98 × 97?", ["9506", "9406", "9516", "9606"], 0, "100·(100 − 2 − 3) + 2·3 = 9500 + 6."),
            predict("""
                cout << 72 / 8 << " " << fixed << setprecision(2) << log(2) / log(1.08) << "\\n";
                """, ["9 9.01", "9 8.75", "9.00 9.01", "8 9.01"], 0, "The rule of 72 says 9 years; the exact answer is 9.006."),
            concept("A price rises 20% and then falls 20%. Overall change?", ["−4%", "0%", "+4%", "−2%"], 0, "1.2 × 0.8 = 0.96."),
            review("An AI wrote this to find a portfolio's total return from daily returns. What's wrong?", """
                vector<double> daily{0.10, -0.10};
                double total = 0;
                for (double r : daily) total += r;
                cout << total << "\\n";        // prints 0: 'no gain, no loss'
                """, ["Line 3: returns compound, so multiply (1 + r) and subtract 1, giving −1%", "Line 2: total should start at 1 and be added to",
                      "Line 1: returns must be in percent, not fractions", "Nothing is wrong"], 0,
                   "1.1 × 0.9 = 0.99. Adding returns ignores that the second day's move applies to a different amount."),
            predict("""
                long long a = 2;
                for (int i = 0; i < 6; i++) {
                    cout << a << (i < 5 ? " " : "\\n");
                    a = 2 * a + 1;
                }
                """, ["2 5 11 23 47 95", "2 4 8 16 32 64", "2 5 11 23 47 94", "2 5 10 20 40 80"], 0, "Each term is twice the last plus one."),
            fill("Fill in the rule so the sequence prints 3 8 15 24 35 48.", """
                for (int n = 2; n <= 7; n++) cout << ____ << (n < 7 ? " " : "\\n");
                """, ["n * n - 1", "n * n + 1", "2 * n - 1", "n * (n - 1)"], 0,
                 "Each term is one less than a square: 4 − 1, 9 − 1, 16 − 1, ...", expect="3 8 15 24 35 48"),
            scenario("An interviewer asks how many petrol pumps there are in Bengaluru. You have no idea. What do you do?",
                     ["Break it into guessable factors (cars, fills per week, cars served per pump per day), round, multiply and sanity-check",
                      "Say you can't know without data", "Give one confident number with no reasoning", "Ask to skip to a coding question"], 0,
                     "Fermi questions test structure and sanity checks. A clear chain of rough factors is the answer."),
            concept("2³⁰ is closest to:", ["10⁹", "10⁶", "10¹²", "3·10⁹"], 0, "2¹⁰ ≈ 10³, so 2³⁰ ≈ 10⁹ (exactly 1,073,741,824)."),
            predict("""
                cout << fixed << setprecision(1) << pow(1.01, 250) << "\\n";
                """, ["12.0", "3.5", "2.5", "250.0"], 0, "Compounding: 1% a day for 250 days multiplies by about 12, not 3.5."),
            order("Put the lines in order to square a number ending in 5 the quick way (prints 4225).", [
                "int n = 65;",
                "int t = n / 10;",
                "int ans = t * (t + 1) * 100 + 25;",
                "cout << ans << \"\\n\";",
            ], "Take the leading digits, multiply by the next number, and append 25.", expect="4225"),
            concept("Which is larger: 7/12 or 5/9?", ["7/12", "5/9", "They're equal", "Can't tell without a calculator"], 0,
                    "Cross-multiply: 7 × 9 = 63 and 5 × 12 = 60."),
        ],
        hook=hook(
            "A sabziwala doesn't reach for a calculator: 'two and a half kilo at forty' is a hundred before you've opened your wallet. Quant tests want that same reflex.",
            "Round to a friendly number, fix the difference, then sanity-check the size.",
        ),
    ),
    topic(
        "cp-quant-simulation", "Monte Carlo simulation in code", "interview", 3, 5, 30,
        covers=[
            "Simulating a random process",
            "Seeding and reproducibility",
            "Estimating probabilities and error bars",
            "Vectorising simulations",
            "Checking a puzzle answer by simulation",
            "Biased simulations and how to spot them",
        ],
        brief=md("""
            - **Monte Carlo:** run the random process many times and count how often the event happens. The fraction estimates the probability.
            - In C++ use `mt19937` / `mt19937_64` with a distribution. Never use `rand()`.
            - **Fixed seed** = the same numbers every run on the same library, so results can be reproduced. The engines are fully specified by the standard, but distributions like `uniform_int_distribution` are not, so other compilers may give different draws.
            - **Error bar:** the standard error of an estimated probability is √(p(1 − p)/N). 10⁶ trials give about ±0.001 at 95%. Cutting the error 10× costs 100× the trials.
            - **Vectorise** in Python with NumPy: draw all the random numbers in one array and use masks instead of a loop.
            - Simulate a puzzle before trusting your algebra, and your algebra before trusting the simulation.
            - **Trap:** biased code: `rand() % n`, a "shuffle" that swaps with any position, or reseeding from the clock inside the loop.
        """),
        deep=md("""
            ### Simulating a random process
            Write one function that plays the process once and returns what you measure, then call it N times.

            ```cpp
            mt19937 rng(2024);
            int win = 0, N = 1000000;
            for (int i = 0; i < N; i++) {
                int car = rng() % 3, pick = rng() % 3;   // tiny modulo bias, fine here
                if (car != pick) win++;                  // switching wins exactly when the first pick was wrong
            }
            cout << fixed << setprecision(2) << (double)win / N << "\\n";   // 0.67
            ```

            Think about what one trial needs. For Monty Hall, switching wins exactly when your first pick was wrong. You don't need to model the host at all. A simpler trial gives a faster simulation with fewer bugs.

            ### Seeding and reproducibility
            `mt19937` (the Mersenne Twister, 1997) is fully defined by the C++ standard. The default seed is 5489, and the standard even fixes its 10,000th output: 4123659995. Two runs with the same seed give the same raw numbers on every compiler.

            **Distributions** (`uniform_int_distribution`, `normal_distribution`) are implementation-defined. libstdc++ and MSVC can turn the same raw numbers into different draws. For results that must match across machines, write the mapping yourself, like `rng() / 4294967296.0`, or record the outputs.

            - Use a fixed seed while debugging and for anything you report, so you can reproduce it.
            - Use `random_device` (or several seeds) for fresh runs, and check the answer doesn't depend on the seed.
            - Seed once, outside the loop. `mt19937 g(time(nullptr))` inside a loop gives the same stream for every trial started in the same second.
            - For parallel threads, give each thread its own engine with a different seed (`seed_seq` helps). Never share one engine between threads.

            In Python, `np.random.default_rng(42)` gives a seeded PCG64 generator. Prefer it to the global `np.random.seed`.

            ### Error bars
            An estimate p̂ from N independent trials has standard error √(p̂(1 − p̂)/N). A 95% interval is p̂ ± 1.96·SE.

            | trials N | SE at p = 0.5 | 95% half-width |
            |---|---|---|
            | 10⁴ | 0.005 | ±0.0098 |
            | 10⁶ | 0.0005 | ±0.00098 |
            | 10⁸ | 0.00005 | ±0.000098 |

            The error falls like 1/√N, so each extra correct digit costs 100× the work. If your simulation gives 0.3341 from 10⁴ trials and your algebra says 1/3, that's well within one standard error. They agree. If it gives 0.36, one of them is wrong.

            For an expected value, use the sample standard deviation s instead: SE = s/√N.

            ### Vectorising
            Python loops run at about 10⁷ simple steps a second. NumPy does the same work in C on whole arrays:

            ```python
            import numpy as np
            rng = np.random.default_rng(7)
            xy = rng.random((1_000_000, 2))
            print(4 * np.mean((xy ** 2).sum(axis=1) < 1))   # about 3.14
            ```

            In C++ the loop is already fast. Keep it tight: no allocation inside it, plain arrays instead of `map`, and split the trials across threads with separate engines. Draw in batches when memory allows. A billion trials won't fit in an array, so do 10⁶ at a time.

            ### Checking a puzzle answer
            Simulate when the algebra has a step you're unsure of: conditioning, "at random", geometric regions. The stick-breaking simulation in the probability topic catches someone who answers 1/2 or 1/3 in a second. A simulation is also an honest thing to propose in an interview: "I'd verify with a quick Monte Carlo; here's the loop."

            ### Biased simulations and how to spot them
            - **Modulo bias:** with RAND_MAX = 32767 (as on MSVC), `rand() % 6` makes faces 0 and 1 a little more likely, because 32768 isn't a multiple of 6. With huge ranges like `rng() % 1000000` the bias grows.
            - **Naive shuffle:** swapping each position with *any* position gives nⁿ equally likely paths. That isn't divisible by n!, so some orders are favoured. For n = 3 the 27 paths give the 6 orders 4, 5, 5, 5, 4 and 4 times. **Fisher–Yates** swaps position i only with positions 0..i and is exact. Use `std::shuffle`.
            - **Wrong model:** "a random chord" or "a random point in a triangle" can be simulated in ways that disagree. Make sure your sampling matches the question's meaning.
            - **Stopping when it looks right:** decide N before you look.
            - **Floating-point edges:** `x < 0.5` versus `x <= 0.5` rarely matters for continuous draws, but it matters a lot for integers.

            Spot bias by testing the simulator on a case with a known answer, such as a fair die's frequencies or a problem you've solved exactly, before using it on the real question.

            Use it when: a puzzle answer needs checking, a model is too messy for algebra (path-dependent payoffs, queues, order fills), or a take-home asks you to estimate something.
        """),
        interview=[
            card("How would you estimate π with random numbers?",
                 "Draw N points uniformly in the unit square and count those with x² + y² < 1. That fraction estimates π/4, so multiply by 4. The error shrinks like 1/√N.",
                 twists=["How many points do you need for 4 correct decimals?"]),
            card("Your simulation gives 0.338 from 10,000 trials; your formula says 1/3. Is something wrong?",
                 "No. The standard error is √(p(1 − p)/N) ≈ 0.0047, and 0.338 is about one standard error away. Run more trials if you need to separate close answers.",
                 twists=["At what estimate would you start to doubt the formula?"]),
            card("Why is `rand() % n` a bad way to get a random number in [0, n)?",
                 "rand() is often low quality, and the modulo is biased unless RAND_MAX + 1 is a multiple of n: the smaller remainders come up more. Use mt19937 with uniform_int_distribution, or rejection sampling.",
                 twists=["How big is the bias for rand() % 6 with RAND_MAX = 32767?"], trap=True),
            card("A colleague shuffles by swapping each position with a random position in the whole array. What's wrong?",
                 "It has nⁿ equally likely paths, which isn't divisible by n!, so some permutations are more likely. Fisher–Yates (swap position i with a random position in 0..i) is uniform.",
                 twists=["For n = 3, how often does each permutation appear among the 27 paths?"]),
            card("Two runs with the same seed give different results on Linux and Windows. Is that a bug?",
                 "Not necessarily. The engines like mt19937 are exactly specified, but the distributions are implementation-defined, so libstdc++ and MSVC can map the same raw numbers differently.",
                 twists=["How would you make the results match exactly?"], trap=True),
        ],
        checks=[
            predict("""
                mt19937 g;                 // default seed 5489
                g.discard(9999);
                cout << g() << "\\n";
                """, ["4123659995", "5489", "0", "2357136044"], 0,
                    "The C++ standard fixes mt19937's 10,000th output from the default seed, so every conforming library prints this."),
            predict("""
                // all 27 paths of the naive shuffle for n = 3
                map<vector<int>, int> cnt;
                for (int i = 0; i < 3; i++)
                    for (int j = 0; j < 3; j++)
                        for (int k = 0; k < 3; k++) {
                            vector<int> a{0, 1, 2};
                            swap(a[0], a[i]);
                            swap(a[1], a[j]);
                            swap(a[2], a[k]);
                            cnt[a]++;
                        }
                for (auto& [p, c] : cnt) cout << c << " ";
                """, ["4 5 5 5 4 4", "1 1 1 1 1 1", "3 3 3 3 3 3", "5 4 4 4 5 5"], 0,
                    "27 paths can't spread evenly over 6 permutations. Three of them get 5 paths and three get 4."),
            fill("Fisher–Yates for n = 3 swaps position 2 with one of 0..2, then position 1 with one of 0..1. Fill in the number of choices at step 1 so every permutation appears exactly once.", """
                map<vector<int>, int> cnt;
                int lim1 = ____;
                for (int j2 = 0; j2 <= 2; j2++)
                    for (int j1 = 0; j1 < lim1; j1++) {
                        vector<int> a{0, 1, 2};
                        swap(a[2], a[j2]);
                        swap(a[1], a[j1]);
                        cnt[a]++;
                    }
                for (auto& [p, c] : cnt) cout << c << " ";
                """, ["2", "3", "1"], 0, "At step i, choose among the i + 1 positions 0..i. That gives 3 × 2 = 6 equally likely paths, one per permutation.",
                 expect="1 1 1 1 1 1"),
            predict("""
                mt19937 m(2024);
                int win = 0;
                for (int i = 0; i < 1000000; i++) {
                    int car = m() % 3, pick = m() % 3;
                    if (car != pick) win++;
                }
                cout << fixed << setprecision(2) << win / 1e6 << "\\n";
                """, ["0.67", "0.50", "0.33", "1.00"], 0, "Switching wins whenever the first pick was wrong, which happens 2/3 of the time."),
            review("An AI wrote this Monte Carlo loop. The estimate barely moves however large N is, and repeated runs within a second are identical. Why?", """
                for (int t = 0; t < N; t++) {
                    mt19937 g(time(nullptr));
                    int roll = g() % 6 + 1;
                    if (roll == 6) sixes++;
                }
                """, ["Line 2: it reseeds from the clock every trial, so all trials in the same second get the same roll",
                      "Line 3: % 6 + 1 can give 7", "Line 4: should compare with 5", "Nothing is wrong"], 0,
                   "Seed once, before the loop. With this code, all the trials in one second repeat a single roll."),
            predict("""
                double p = 0.25, N = 1e6;
                cout << fixed << setprecision(5) << sqrt(p * (1 - p) / N) << "\\n";
                """, ["0.00043", "0.00025", "0.00019", "0.00100"], 0, "√(0.1875 / 10⁶) ≈ 0.000433: a million trials give three or so reliable decimals."),
            concept("You need your Monte Carlo error bar to be 10 times smaller. How many more trials do you need?",
                    ["100 times as many", "10 times as many", "√10 times as many", "1000 times as many"], 0, "The error falls like 1/√N."),
            predict("""
                // pretend a generator gives 0..7 uniformly; reduce it mod 3
                int cnt[3] = {0, 0, 0};
                for (int x = 0; x < 8; x++) cnt[x % 3]++;
                cout << cnt[0] << " " << cnt[1] << " " << cnt[2] << "\\n";
                """, ["3 3 2", "3 3 3", "2 3 3", "4 2 2"], 0, "8 isn't a multiple of 3, so the remainders 0 and 1 get one extra value each: modulo bias."),
            scenario("You simulate a puzzle and get 0.36 from 10⁶ trials, but your algebra says 1/3. What should you conclude?",
                     ["One of them is wrong: the gap is about 60 standard errors. Test the simulator on a known case and recheck the algebra",
                      "They agree within noise", "Always trust the simulation", "Always trust the algebra"], 0,
                     "SE ≈ 0.00047, so 0.027 is far beyond noise. Either the model in the code or a step in the maths is off."),
            concept("Why is the NumPy version of a simulation usually much faster than a Python for-loop?",
                    ["The work runs as compiled loops over whole arrays instead of one interpreted step per trial", "NumPy uses fewer random numbers",
                     "NumPy skips trials it can predict", "Python loops are only slow on Windows"], 0,
                    "Vectorising moves the per-trial work out of the interpreter."),
            order("Put the lines in order: estimate π from a million seeded points (prints 3.14).", [
                "mt19937 g(7); long long inside = 0;",
                "for (int i = 0; i < 1000000; i++) {",
                "    double x = g() / 4294967296.0, y = g() / 4294967296.0;",
                "    if (x * x + y * y < 1) inside++;",
                "}",
                "cout << fixed << setprecision(2) << 4.0 * inside / 1000000 << \"\\n\";",
            ], "Seed once, loop, draw a point, count hits inside the quarter circle, then scale by 4.", expect="3.14"),
        ],
        hook=hook(
            "A simulation is like asking a thousand friends to toss coins and report back. You trust the average once enough of them have answered, and you never let them all copy the first friend's toss.",
            "Seed once, count hits, report the error bar, and test the simulator on a known case first.",
        ),
    ),
    topic(
        "cp-quant-orderbook", "Order books and market-data coding tasks", "mastery", 2, 6, 40,
        covers=[
            "Limit order book operations: add, match, rest",
            "Matching engine rules: price-time priority",
            "Best bid and ask with ordered maps",
            "Handling cancels and modifies",
            "Streaming statistics: VWAP, moving averages, medians",
            "Prices as integer ticks, never floating point",
            "Correctness and speed in a take-home",
        ],
        brief=md("""
            - A **limit order book** holds resting buy orders (**bids**) and sell orders (**asks**), grouped by price level.
            - **Price-time priority:** the best price trades first. At the same price, the oldest order trades first (FIFO).
            - An incoming buy at price P trades against asks priced ≤ P, best first, **at the resting order's price**. Whatever is left rests on the book.
            - Store levels in `map<int, deque<Order>, greater<int>>` for bids and `map<int, deque<Order>>` for asks. The best price is `begin()`. Spread = best ask − best bid.
            - **Cancel** in O(1): keep `unordered_map<id, iterator>` into a `std::list` per level.
            - **Modify:** cutting quantity usually keeps priority. Raising it or changing the price loses it (cancel + new).
            - Streaming stats: **VWAP** = Σ price·qty / Σ qty, moving averages with a ring buffer, the running median with two heaps.
            - **Trap:** prices as `double` keys. Use integer ticks (paise).
        """),
        deep=md("""
            ### The book
            Each side is a sorted set of price levels, and each level is a queue of orders in arrival order.

            ```text
            asks  102: [#3 5]
                  101: [#1 3] [#2 4]      ← best ask
            bids  100: [#5 6]             ← best bid
                   99: [#6 2]
            ```

            The **spread** is 101 − 100 = 1 tick. The **mid** is 100.5. Orders that would trade immediately are **marketable**. The rest are **passive** and rest on the book.

            ### Matching with price-time priority
            ```cpp
            struct Order { int id, qty; };
            map<int, deque<Order>, greater<int>> bids;   // highest first
            map<int, deque<Order>> asks;                 // lowest first

            template <class Book>
            int fill(Book& book, int id, int qty, auto crosses) {
                while (qty > 0 && !book.empty() && crosses(book.begin()->first)) {
                    auto it = book.begin();
                    Order& rest = it->second.front();
                    int t = min(qty, rest.qty);
                    cout << id << " hits " << rest.id << ": " << t << " @ " << it->first << "\\n";
                    qty -= t; rest.qty -= t;
                    if (rest.qty == 0) it->second.pop_front();
                    if (it->second.empty()) book.erase(it);
                }
                return qty;
            }
            void buy(int id, int px, int qty) {
                qty = fill(asks, id, qty, [&](int p) { return p <= px; });
                if (qty > 0) bids[px].push_back({id, qty});
            }
            ```

            Rules to state out loud in an interview:
            - A trade happens at the **resting** order's price. A buyer willing to pay 102 who meets an ask at 101 pays 101.
            - One incoming order can **sweep** several levels and fill partially at each one.
            - The leftover quantity rests at the incoming order's limit price. A **market** order has no limit and doesn't rest; an **IOC** (immediate or cancel) order drops its leftover; a **FOK** (fill or kill) order trades fully or not at all.
            - Real exchanges add rules such as self-trade prevention, auctions at the open and close, and tick-size and lot-size checks.

            ### Best bid and ask
            With ordered maps, the best price on each side is `begin()`, an O(1) read. Adding a new level is O(log L) for L levels. Some engines use an array indexed by tick when prices stay in a narrow band. That makes level access O(1) and is much faster, because it's contiguous memory.

            ### Cancels and modifies
            A cancel names an order id. Scanning the book for it is O(N). Instead keep:

            ```cpp
            struct Loc { bool isBid; int px; list<Order>::iterator it; };
            unordered_map<int, Loc> where;      // id -> where it rests
            ```

            Each level is a `std::list<Order>`. List iterators stay valid when other elements are inserted or erased, so a cancel is `level.erase(it)`, plus erasing the level if it's empty: O(1) apart from the map lookup. A `vector` or `deque` would invalidate stored iterators.

            Modify rules on most exchanges:
            - **Reduce quantity:** keeps its place in the queue (edit in place).
            - **Increase quantity or change price:** loses priority. Treat it as cancel + new order at the back of the queue. Otherwise a trader could jump the queue by placing a tiny order and growing it later.

            Edge cases to test: cancel an id that was already filled or never existed, a modify that makes the order marketable (it must match immediately), duplicate ids, and zero or negative quantities.

            ### Prices as integer ticks
            Never key a map by `double`. 0.1 + 0.2 isn't 0.3 in binary floating point, so two orders at "the same" price can land on different levels. Store prices as integers in ticks: a stock with a ₹0.05 tick, priced ₹245.35, becomes 4907 ticks or 24535 paise. Convert only for display. Keep quantities and notional in 64-bit integers.

            ### Streaming statistics
            - **VWAP** (volume-weighted average price): keep Σ p·q and Σ q. For trades 100×2, 102×3 and 101×5, that's 1011/10 = 101.1. For a moving VWAP over the last k trades, subtract what leaves the window.
            - **Simple moving average:** a ring buffer of the last k values and a running sum. O(1) per update.
            - **Exponential moving average:** m ← α·x + (1 − α)·m. O(1) memory and no window to store.
            - **Running median:** a max-heap for the lower half and a min-heap for the upper half, rebalanced so their sizes differ by at most one. O(log n) per value. For a **sliding-window** median, use two multisets (deletion by value) or an order-statistics tree.
            - **Running variance:** Welford's update. Its numerical stability is covered in the coding-rounds topic.

            ### Correctness and speed in a take-home
            Firms that set "build a matching engine" or "replay this market-data file" grade in roughly this order: correct output on hidden tests, clean structure, tests you wrote, then speed. A good submission:

            1. States its assumptions: tick size, what a modify does, what a market order does on an empty book.
            2. Separates parsing, the book and output, so each can be tested.
            3. Has unit tests for partial fills, sweeps across levels, cancels after fills and empty-side cases.
            4. Avoids allocation in the hot path (reserve, reuse nodes, use arrays where prices are bounded) and uses fast I/O.
            5. Gives its complexity per operation in the README.

            Use it when: HFT and market-making interviews, take-homes that replay exchange messages, and any system that needs live best prices.
        """),
        interview=[
            card("Explain price-time priority.",
                 "Orders at a better price trade first. Among orders at the same price, the one that arrived first trades first. So each price level is a FIFO queue, and the levels are sorted by price.",
                 twists=["Does a large order at the best price go ahead of a small earlier order at the same price?"]),
            card("Which data structures would you use for a limit order book, and what are the complexities?",
                 "A sorted map from price to a list of orders for each side (best = begin(), new level O(log L)), plus a hash map from order id to its list iterator for O(1) cancels. If prices stay in a narrow band, an array indexed by tick is faster still.",
                 twists=["Why a std::list and not a vector for each level?", "How would you find the best bid in O(1) if levels are an array?"]),
            card("A buy limit at 105 arrives; the best ask is 103 for 2 lots, then 104 for 10. What happens to a 5-lot order?",
                 "It trades 2 at 103 and 3 at 104, always at the resting prices. Nothing is left, so nothing rests.",
                 twists=["What if it were an IOC buy at 103?"]),
            card("Why does increasing an order's quantity usually lose its time priority?",
                 "Otherwise a trader could hold a place in the queue with a tiny order and grow it later, jumping ahead of others who committed size earlier. So exchanges treat increases and price changes as cancel + new.",
                 twists=["Does reducing quantity lose priority?"], trap=True),
            card("How do you compute a running median over a stream?",
                 "Two heaps: a max-heap for the lower half and a min-heap for the upper half, kept within one element in size. Insert into the right one and rebalance. The median is the top of the bigger heap, or the mean of the two tops. O(log n) per value.",
                 twists=["Over a sliding window of the last k values instead?"]),
            card("Why shouldn't prices be stored as doubles in an order book?",
                 "Binary floating point can't represent most decimal prices exactly, so equal prices can compare unequal and land on different levels. Use integer ticks or paise and convert only for display.",
                 twists=["A price is ₹245.35 with a ₹0.05 tick. What integer do you store?"]),
        ],
        checks=[
            predict("""
                #include <bits/stdc++.h>
                using namespace std;

                struct Order { int id, qty; };
                map<int, deque<Order>, greater<int>> bids;
                map<int, deque<Order>> asks;

                template <class Book>
                int fill(Book& book, int id, int qty, auto crosses) {
                    while (qty > 0 && !book.empty() && crosses(book.begin()->first)) {
                        auto it = book.begin();
                        Order& rest = it->second.front();
                        int t = min(qty, rest.qty);
                        cout << id << " hits " << rest.id << ": " << t << " @ " << it->first << "\\n";
                        qty -= t;
                        rest.qty -= t;
                        if (rest.qty == 0) it->second.pop_front();
                        if (it->second.empty()) book.erase(it);
                    }
                    return qty;
                }

                void buy(int id, int px, int qty) {
                    qty = fill(asks, id, qty, [&](int p) { return p <= px; });
                    if (qty > 0) bids[px].push_back({id, qty});
                }

                void sell(int id, int px, int qty) {
                    qty = fill(bids, id, qty, [&](int p) { return p >= px; });
                    if (qty > 0) asks[px].push_back({id, qty});
                }

                int main() {
                    sell(1, 101, 3);
                    sell(2, 101, 4);
                    sell(3, 102, 5);
                    buy(4, 102, 9);
                    cout << "best ask " << asks.begin()->first << " x " << asks.begin()->second.front().qty << "\\n";
                }
                """, [
                    "4 hits 1: 3 @ 101\n4 hits 2: 4 @ 101\n4 hits 3: 2 @ 102\nbest ask 102 x 3",
                    "4 hits 1: 3 @ 102\n4 hits 2: 4 @ 102\n4 hits 3: 2 @ 102\nbest ask 102 x 3",
                    "4 hits 2: 4 @ 101\n4 hits 1: 3 @ 101\n4 hits 3: 2 @ 102\nbest ask 102 x 3",
                    "4 hits 1: 3 @ 101\n4 hits 2: 4 @ 101\nbest ask 102 x 5",
                ], 0, "Best price first (101), oldest first within it (#1 before #2), each trade at the resting price, then 2 more from 102."),
            concept("Asks rest at 101: #7 (arrived 10:00:01, 50 lots) and #9 (10:00:03, 500 lots). A buy for 60 at 101 arrives. Who fills?",
                    ["#7 fills 50, then #9 fills 10", "#9 fills 60 because it is larger", "Each fills 30", "#9 fills 50, then #7 fills 10"], 0,
                    "Same price, so time decides: the earlier order fills first, whatever its size."),
            predict("""
                map<int, int, greater<int>> bids{{9950, 4}, {9945, 7}};
                map<int, int> asks{{9960, 2}, {9965, 9}};
                cout << bids.begin()->first << " " << asks.begin()->first << " "
                     << asks.begin()->first - bids.begin()->first << "\\n";
                """, ["9950 9960 10", "9945 9965 20", "9950 9965 15", "9945 9960 15"], 0,
                    "greater<int> puts the highest bid first; the default puts the lowest ask first. Spread = 10 ticks."),
            review("An AI wrote this order-book level map. Which line will cause wrong behaviour?", """
                map<double, int> askQty;              // price -> total quantity
                void add(double px, int q) { askQty[px] += q; }
                // later:
                add(0.1 + 0.2, 5);
                add(0.3, 5);
                cout << askQty.size() << "\\n";       // expected 1 level
                """, ["Line 1: double keys; 0.1 + 0.2 and 0.3 are different doubles, so this makes two levels", "Line 2: += on a missing key is undefined",
                      "Line 6: size() counts orders, not levels", "Nothing is wrong"], 0,
                   "Store prices as integer ticks. Floating-point rounding splits one price into two levels."),
            review("An AI keeps, for O(1) cancels, iterators to orders stored in a vector per price level. What breaks?", """
                map<int, vector<Order>> level;
                unordered_map<int, vector<Order>::iterator> where;
                void add(int px, Order o) {
                    level[px].push_back(o);
                    where[o.id] = prev(level[px].end());
                }
                """, ["Line 4: push_back can reallocate the vector, so iterators saved earlier dangle", "Line 2: unordered_map can't hold iterators",
                      "Line 5: prev(end()) is undefined for vectors", "Nothing is wrong"], 0,
                   "A std::list keeps iterators valid when other elements are added or removed. That property is why order books use it here."),
            scenario("A client raises a resting order from 100 lots to 1,000 lots at the same price. On most exchanges, what happens to its place in the queue?",
                     ["It goes to the back of the queue at that price, like a new order", "It keeps its place with 1,000 lots",
                      "It's rejected", "It moves to the front because it's bigger"], 0,
                     "Increases and price changes lose priority. Only reductions keep it."),
            predict("""
                vector<pair<long long, long long>> trades{{100, 2}, {102, 3}, {101, 5}};   // price, qty
                long long pq = 0, q = 0;
                for (auto [p, n] : trades) { pq += p * n; q += n; }
                cout << pq << "/" << q << " = " << (double)pq / q << "\\n";
                """, ["1011/10 = 101.1", "303/3 = 101", "1011/10 = 101", "1011/3 = 337"], 0,
                    "VWAP weights each price by its quantity: 200 + 306 + 505 = 1011 over 10 lots."),
            predict("""
                priority_queue<int> lo;                                 // lower half, max on top
                priority_queue<int, vector<int>, greater<int>> hi;      // upper half, min on top
                for (int x : {5, 15, 1, 3}) {
                    if (lo.empty() || x <= lo.top()) lo.push(x); else hi.push(x);
                    if (lo.size() > hi.size() + 1) { hi.push(lo.top()); lo.pop(); }
                    if (hi.size() > lo.size()) { lo.push(hi.top()); hi.pop(); }
                    double med = lo.size() > hi.size() ? lo.top() : (lo.top() + hi.top()) / 2.0;
                    cout << med << " ";
                }
                """, ["5 10 5 4", "5 15 5 3", "5 10 5 3", "5 10 1 4"], 0,
                    "After 5: 5. After 5, 15: 10. After 1, 5, 15: 5. After 1, 3, 5, 15: (3 + 5)/2 = 4."),
            fill("Fill in the window check so this prints the 3-value moving averages of 1..5: 2 3 4.", """
                queue<int> q;
                int sum = 0;
                for (int x = 1; x <= 5; x++) {
                    q.push(x); sum += x;
                    if (q.size() > ____) { sum -= q.front(); q.pop(); }
                    if (q.size() == 3) cout << sum / 3 << " ";
                }
                """, ["3", "2", "4"], 0, "Drop the oldest value once the window holds more than 3, so the running sum covers exactly the last 3.", expect="2 3 4"),
            concept("For O(1) cancel by order id, what do you store?",
                    ["A hash map from id to an iterator into a std::list at its price level", "Nothing; scan the book", "A sorted vector of ids",
                     "A second map keyed by quantity"], 0,
                    "The hash map finds the order, and the list erases it without disturbing other iterators."),
            order("Put the lines in order: print the spread and mid price (prints 2 101).", [
                "map<int, int, greater<int>> bids{{100, 5}, {99, 3}}; map<int, int> asks{{102, 4}, {103, 1}};",
                "int bestBid = bids.begin()->first, bestAsk = asks.begin()->first;",
                "int spread = bestAsk - bestBid;",
                "cout << spread << \" \" << (bestBid + bestAsk) / 2.0 << \"\\n\";",
            ], "Build the book, read the best prices, then derive the spread and mid.", expect="2 101"),
            concept("A sell limit at 99 arrives when the best bid is 101. At what price does it trade?",
                    ["101, the resting bid's price", "99, the incoming order's limit", "100, the midpoint", "It doesn't trade"], 0,
                    "The resting order sets the trade price. The seller gets a better price than their limit."),
        ],
        hook=hook(
            "An order book is the queue at a busy railway ticket counter, with one queue per price: the best price's queue is served first, and within a queue it's first come, first served. Pushing your way in by 'adding more tickets' sends you to the back.",
            "Best price first, then oldest first; trade at the resting price; prices are integers.",
        ),
    ),
    topic(
        "cp-quant-games", "Strategy and game puzzles in quant interviews", "mastery", 2, 6, 35,
        covers=[
            "Betting games and Kelly criterion basics",
            "Market-making games",
            "Two-player strategy puzzles",
            "Auction and bidding puzzles",
            "Expected profit of a strategy",
            "Explaining reasoning out loud",
        ],
        brief=md("""
            - **Kelly criterion:** a bet paying b to 1 that wins with probability p deserves f* = p − q/b of your wealth: 20% at even money with p = 0.6. Twice Kelly gives about zero long-run growth; many bet half Kelly.
            - **Market making:** quote a bid and ask around fair value; widen when unsure, move after news, and distrust eager counterparties (**adverse selection**).
            - **Two-player games:** find the losing positions and move to one. In Nim, a position is lost when the XOR of the piles is 0.
            - **Auctions:** in a second-price auction, bid your true value. Beware the **winner's curse** when the value is common to everyone.
            - **Strategy EV:** write out the payoff in each case, weight by probability, and compare with the price to play.
            - Talk through assumptions, a quick bound, then the exact answer.
            - **Trap:** maximising expected profit per bet with all your money. One loss ends the game.
        """),
        deep=md("""
            ### Betting games and the Kelly criterion
            You may bet any fraction f of your money on a coin that lands in your favour with p = 0.6 at even odds. How much should you bet? Expected profit per bet is maximised at f = 1, but one loss wipes you out. Over many bets your wealth grows like exp(n·g), where

            ```text
            g(f) = p·ln(1 + b·f) + q·ln(1 − f)
            ```

            Maximising g gives the **Kelly fraction** f* = p − q/b (John Kelly, 1956, at Bell Labs). For even money (b = 1) and p = 0.6, that's f* = 0.2 and g ≈ 0.020 per bet. At f = 0.4 (double Kelly), g ≈ −0.002: you take twice the risk for nothing. A bet that pays 2:1 and wins 40% of the time gives f* = 0.4 − 0.6/2 = 0.1.

            In practice traders use **fractional Kelly** (often half). You never know p exactly, and the curve is flat near the top but falls steeply past it. Over-betting hurts much more than under-betting. If f* ≤ 0, don't bet.

            ### Market-making games
            "Make me a market on the sum of two dice." Your fair value is 7. You might quote **6.5 bid, 7.5 offer**: you buy at 6.5 or sell at 7.5. The interviewer then plays:

            - "I'll buy at 7.5." Ask yourself why. If they know something, the trade's expected value for you is worse than it looks. This is **adverse selection**.
            - "One die is a 6." Your fair value jumps to 6 + 3.5 = 9.5, so move your quotes around it, maybe 9 bid / 10 offer.
            - "You're long 10 contracts." **Skew** your quotes down to sell some back and cut your risk.
            - "How wide?" Width trades off how often you trade against how often you get picked off. Widen when the outcome is more uncertain or the counterparty is better informed.

            A follow-up asks for a market on the product of two dice. E[XY] = E[X]·E[Y] = 12.25 because the dice are independent. For the max of two dice it's 161/36 ≈ 4.47. Your quote should sit around the expected value, and your width should reflect how much the outcome varies.

            ### Two-player strategy puzzles
            Work backwards from the end, labelling each position **winning** (some move goes to a losing position) or **losing** (every move goes to a winning one).

            - 21 coins; take 1-3 per turn; whoever takes the last coin wins. The losing positions are the multiples of 4. Take 1, leave 20, then always restore a multiple of 4.
            - Players add 1-10 to a running total; whoever says 100 wins. The targets are the totals ≡ 1 (mod 11): 1, 12, …, 89, 100. Go first and say 1.
            - **Nim** (piles; take any number from one pile; whoever takes the last object wins): a position is losing when the XOR of the pile sizes is 0. From piles 3, 4, 5 (XOR = 2), take 2 from the first pile to reach 1, 4, 5 (XOR = 0). The Sprague–Grundy theorem extends this to many other games. Game theory appears in the contest stages too.

            ### Auction and bidding puzzles
            - **Second-price (Vickrey, 1961):** the highest bidder wins and pays the second-highest bid. Bidding your true value is a dominant strategy. Overbidding risks winning at a loss, and underbidding risks losing a profitable win.
            - **First-price:** you pay your own bid, so you shade it. With n bidders whose private values are uniform on [0, 1], the equilibrium bid is (n − 1)/n of your value: half your value with two bidders.
            - **Winner's curse:** when the item is worth the same to everyone (an oil field, a stake in a company), winning means you were the most optimistic, so your estimate was probably too high. Lower your bid to allow for it.
            - **The acquisition puzzle** (from a classic 1980s behavioural experiment): a company is worth V, uniform on 0-100, to its owner, and 1.5V to you. The owner sells if your bid b ≥ V. If they accept, V is uniform on [0, b], so its value to you is 1.5·b/2 = 0.75b < b. Every positive bid loses money on average. **Bid 0.**

            ### Expected profit of a strategy
            Roll a die and take the face in rupees, or pay ₹1 to roll again, as often as you like. Let V be the game's value. You keep a face x when x ≥ V − 1. Trying thresholds, keeping 4 or more gives V = (4 + 5 + 6)/6 + (3/6)(V − 1), so **V = 4**. Keeping 3 is just as good: a reroll is worth V − 1 = 3. Compare with a game that pays 3:1 on a six: EV = (1/6)·3 − (5/6)·1 = −₹1/3 per rupee. Don't play.

            ### Explaining reasoning out loud
            Interviewers grade the process as much as the number:

            1. Restate the game and ask about anything unclear ("Is the die fair? Can I stop any time?").
            2. Give a quick bound or simple strategy first ("never rerolling is worth 3.5, so the answer is at least that").
            3. Set up states or equations, then solve.
            4. Sanity-check: units, extremes, and whether the answer changes the right way when a parameter moves.
            5. If you get stuck, say what you'd simulate.

            Use it when: trading and market-making interviews, and any "would you play this game?" question.
        """),
        interview=[
            card("A coin wins 60% at even money. What fraction of your bankroll should you bet each time to grow fastest?",
                 "Kelly: f* = p − q/b = 0.6 − 0.4 = 20%. It maximises the expected log of wealth, giving about 2% growth per bet. Many people bet half that because p is uncertain.",
                 twists=["What happens to long-run growth if you bet 40% each time?", "The bet pays 2:1 and wins 40%. Kelly fraction?"]),
            card("Make me a market on the sum of two dice.",
                 "Fair value 7, so for example 6.5 bid / 7.5 offer. Then adjust: if I learn one die is a 6, my value is 9.5; if you keep buying from me, I suspect you know something and widen or move up.",
                 twists=["Now make a market on the product of the two dice.", "You've sold 10 already and I want to buy more. What do you do?"]),
            card("There are 21 coins. Each turn a player takes 1, 2 or 3; whoever takes the last coin wins. Do you go first or second?",
                 "First: take 1, leaving 20, then always leave a multiple of 4 (if they take k, you take 4 − k).",
                 twists=["What if whoever takes the last coin loses?"]),
            card("In a sealed-bid second-price auction, what should you bid?",
                 "Your true value. Your bid only decides whether you win, not what you pay, so bidding your value is never worse than any other bid.",
                 twists=["Does the same hold in a first-price auction?"], trap=True),
            card("A company is worth V ~ U[0, 100] to its owner and 1.5V to you; the owner accepts any bid ≥ V. What do you bid?",
                 "Zero. If a bid b is accepted, V is uniform on [0, b], worth 0.75b to you on average, so every positive bid loses 0.25b in expectation when it's accepted.",
                 twists=["How much more would the company need to be worth to you for bidding to make sense?"], trap=True),
        ],
        checks=[
            predict("""
                double p = 0.6, q = 0.4, b = 1;
                double f = p - q / b;
                auto growth = [&](double x) { return p * log(1 + b * x) + q * log(1 - x); };
                cout << fixed << setprecision(4) << f << " " << growth(f) << " " << growth(2 * f) << "\\n";
                """, ["0.2000 0.0201 -0.0024", "0.6000 0.0201 0.0000", "0.2000 0.0400 0.0201", "0.2000 0.0201 0.0201"], 0,
                    "Kelly is 20%. Doubling it gives up all the growth (here slightly negative)."),
            concept("A bet pays 2 to 1 and wins 40% of the time. What's the Kelly fraction?", ["10%", "40%", "20%", "Don't bet"], 0,
                    "f* = p − q/b = 0.4 − 0.6/2 = 0.1."),
            review("An AI wrote this Kelly sizing for a bet that pays b to 1. What's wrong?", """
                double kelly(double p, double b) {
                    double q = 1 - p;
                    return p - q;            // stake fraction
                }
                // kelly(0.4, 2.0) returns -0.2, so the bot never bets
                """, ["Line 3: it ignores the odds; Kelly is p − q/b, which is +0.1 here", "Line 2: q should be 1/p", "Line 3: Kelly is p·b", "Nothing is wrong"], 0,
                   "p − q is only right at even money. With 2:1 odds this is a good bet."),
            predict("""
                // positions with n coins, take 1-3, taking the last coin wins
                vector<bool> win(13, false);
                for (int n = 1; n <= 12; n++)
                    for (int k = 1; k <= 3 && k <= n; k++)
                        if (!win[n - k]) win[n] = true;
                for (int n = 0; n <= 12; n++) if (!win[n]) cout << n << " ";
                """, ["0 4 8 12", "0 3 6 9 12", "4 8 12", "1 5 9"], 0, "A position is lost if every move leads to a won one: the multiples of 4."),
            predict("""
                vector<int> piles{3, 4, 5};
                int x = 0;
                for (int p : piles) x ^= p;
                cout << x << " " << (1 ^ 4 ^ 5) << "\\n";
                """, ["2 0", "0 2", "12 10", "2 2"], 0, "XOR 2 is a winning position; taking 2 from the pile of 3 leaves XOR 0, a lost one for the opponent."),
            scenario("You quote 6.5 / 7.5 on the sum of two dice. The interviewer instantly buys 10 at 7.5 and wants more. What's the best reaction?",
                     ["Raise and widen the quotes: they may know something, and you're now short", "Keep selling at 7.5: fair value is 7",
                      "Lower the offer to sell more", "Refuse to quote any more"], 0,
                     "Eager trading on one side is information (adverse selection), and your position adds risk. Move up and widen."),
            concept("In the acquisition puzzle (value V ~ U[0, 100] to the owner, 1.5V to you, owner sells if bid ≥ V), what's the best bid?",
                    ["0", "50", "75", "100"], 0, "If bid b is accepted, E[V] = b/2, worth 0.75b to you: a loss of 0.25b."),
            concept("In a sealed-bid second-price auction with private values, the dominant strategy is to:",
                    ["Bid your true value", "Bid half your value", "Bid slightly above your value", "Bid the expected second-highest value"], 0,
                    "What you pay is set by others; your bid only decides whether you win, and you want to win exactly when the price is below your value."),
            predict("""
                // fair value of the sum after learning that the first die is a 6
                int total = 0;
                for (int d = 1; d <= 6; d++) total += 6 + d;
                cout << total / 6.0 << "\\n";
                """, ["9.5", "7", "12", "9"], 0, "6 + 3.5 = 9.5: move your market around the new fair value."),
            fill("Players add 1-10 to a total; whoever says 100 wins. Fill in so it prints the totals you want to say: 1 12 23 34 45 56 67 78 89 100.", """
                for (int x = 0; x <= 100; x++)
                    if (x % 11 == ____) cout << x << " ";
                """, ["1", "0", "10"], 0, "From a total ≡ 1 (mod 11), any move of 1-10 lets you reach the next one; 100 ≡ 1 (mod 11).",
                 expect="1 12 23 34 45 56 67 78 89 100"),
            order("Put the lines in order: value iteration for 'take the face or pay ₹1 to reroll, unlimited' (prints 4).", [
                "double v = 0;",
                "for (int it = 0; it < 100; it++) {",
                "    double nv = 0;",
                "    for (int f = 1; f <= 6; f++) nv += max(double(f), v - 1) / 6;",
                "    v = nv;",
                "}",
                "cout << v << \"\\n\";",
            ], "Each round, value = average over faces of the better of keeping the face or paying 1 for the game's value.", expect="4"),
            scenario("An interviewer asks whether you'd pay ₹3 to play a new dice game you haven't seen before. You can't solve it right away. What do you say first?",
                     ["Restate the rules, give a quick bound from a simple strategy, then set up the exact calculation", "Say yes, because games are usually fair",
                      "Say no, because the house always wins", "Stay silent until you have the exact answer"], 0,
                     "Interviewers grade the reasoning. A quick bound shows progress and often answers the yes-or-no question already."),
        ],
        hook=hook(
            "Kelly betting is like a cricket captain using a strike bowler: bowl them enough to take wickets, but overbowl them and they break down, and the season is lost. Twice the overs gives you no more wickets in the long run.",
            "Bet the edge over the odds, quote around fair value, and work games backwards.",
        ),
    ),
    topic(
        "cp-quant-combinatorics", "Combinatorics puzzles", "interview", 3, 5, 30,
        covers=[
            "Arrangements with restrictions",
            "Derangements",
            "The ballot problem and Catalan numbers",
            "Handshakes and pigeonhole",
            "Counting paths on grids",
            "Symmetry and complementary counting",
            "Stars and bars",
        ],
        brief=md("""
            - **Repeated letters:** n! divided by the factorial of each repeat count. MISSISSIPPI has 11!/(4!·4!·2!) = 34,650 orders.
            - **"Not adjacent":** total minus "glued together" (×2 for the pair's order): 5! − 2·4! = 72.
            - **Derangements** (nobody in their own place): D(n) = (n − 1)(D(n − 1) + D(n − 2)), giving 1, 2, 9, 44, 265. P(derangement) → 1/e ≈ 0.368.
            - **Ballot problem:** with a > b votes, P(A strictly ahead throughout the count) = (a − b)/(a + b). Catalan numbers 1, 1, 2, 5, 14, 42 count balanced sequences.
            - **Handshakes:** n(n − 1)/2. **Pigeonhole:** n + 1 items in n boxes puts two in one box.
            - **Grid paths** with right/up moves: C(m + n, m). To avoid a cell, subtract the paths through it.
            - **Complement:** "at least one" = total − "none".
            - **Trap:** computing C(n, k) from factorials in 64-bit. 21! already overflows.
        """),
        deep=md("""
            ### Arrangements with restrictions
            - **Repeated items:** the orders of MISSISSIPPI are 11!/(4!·4!·2!) = **34,650**. Divide out the swaps of identical letters.
            - **Must be together:** glue them into one block, arrange, then multiply by the block's internal orders.
            - **Must be apart:** count "together" and subtract. 5 people in a row with A and B not adjacent: 5! − 2·4! = **72**.
            - **Circular seating:** (n − 1)! when only relative order matters, since rotating gives the same seating. Divide by 2 more if mirror images count as the same, as with a necklace.
            - **Stars and bars:** ways to split ₹10 in ₹1 coins among 3 friends, where a friend may get nothing, is C(10 + 2, 2) = **66**: place 2 bars among 12 slots. If everyone gets at least ₹1, give each ₹1 first: C(9, 2) = 36.

            ### Derangements
            n guests leave umbrellas at a wedding and get them back at random. How likely is it that nobody gets their own? This is Montmort's 1708 *problème des rencontres*. Inclusion–exclusion gives

            ```text
            D(n) = n! · (1 − 1/1! + 1/2! − … + (−1)ⁿ/n!)
            ```

            so D(n)/n! → 1/e ≈ 0.368. That's already accurate to 3 decimals at n = 6, and it barely depends on n. The recurrence is easier to code: D(n) = (n − 1)(D(n − 1) + D(n − 2)). Guest 1 takes guest k's umbrella; either k takes guest 1's (leaving D(n − 2)) or not (D(n − 1)).

            ```cpp
            long long d[8] = {1, 0};
            for (int n = 2; n < 8; n++) d[n] = (n - 1) * (d[n - 1] + d[n - 2]);
            // d[1..7] = 0 1 2 9 44 265 1854
            ```

            ### The ballot problem and Catalan numbers
            In a college election A gets 5 votes and B gets 3. The votes are counted in random order. P(A is strictly ahead at every point in the count) = (a − b)/(a + b) = 2/8 = **1/4**. That's Bertrand's ballot theorem (1887).

            The proof uses the **reflection principle**. A bad count either starts with a B vote, or touches a tie later. Reflecting the part of the path before its first tie turns each bad path that starts with A into a path that starts with B, one for one. So bad paths = 2 × (paths starting with B).

            The same idea counts **Catalan numbers** Cₙ = C(2n, n)/(n + 1) = 1, 1, 2, 5, 14, 42, 132. They count balanced bracket strings, ways to triangulate a polygon, binary trees with n nodes, and grid paths that never cross the diagonal (C(2n, n) − C(2n, n + 1)). If an answer comes out 1, 2, 5, 14, think Catalan.

            ### Handshakes and pigeonhole
            - 10 people each shake hands once with everyone else: C(10, 2) = **45**.
            - **Handshake lemma:** the number of people who made an odd number of handshakes is always even, because the total count of hand-ends is 2 × handshakes.
            - **Pigeonhole:** any 13 people include two born in the same month. A drawer of black and white socks needs 3 draws to guarantee a matching pair. With 10 black and 10 white socks, a *black* pair needs 12 draws.
            - Among any 5 points in a 1 × 1 square, two are within √2/2. Split the square into four ½ × ½ squares and two points share one.

            ### Counting paths on grids
            From (0, 0) to (m, n) moving only right or up, every path is a string of m R's and n U's: C(m + n, m). For 4 × 4 that's C(8, 4) = **70**. Through a forced cell: multiply the paths before and after it. Avoiding the cell (2, 2): 70 − C(4, 2)·C(4, 2) = **34**. With many blocked cells, use DP: paths(i, j) = paths(i − 1, j) + paths(i, j − 1).

            Compute binomials without overflow: use Pascal's triangle, or multiply and divide step by step (`r = r * (n − k + i) / i` keeps r exact). Use modular arithmetic when the problem asks for an answer mod p. C(40, 20) ≈ 1.4·10¹¹ fits easily in `long long`, but 40! doesn't.

            ### Symmetry and complementary counting
            - 4-digit numbers with at least one 7: 9000 − 8·9·9·9 = 9000 − 5832 = **3168**. Counting "no 7" is easy; counting "at least one" directly means fighting overlaps.
            - In a random permutation of 1..n, P(1 comes before 2) = 1/2 by symmetry. P(1, 2, 3 appear in that relative order) = 1/3! = 1/6.
            - Choosing a 5-card hand that contains at least one ace: 1 − C(48, 5)/C(52, 5) ≈ **0.341**.

            Use it when: "how many ways…" questions, and whenever a probability is (favourable count)/(total count).
        """),
        interview=[
            card("How many ways can you arrange the letters of BANANA?",
                 "6!/(3!·2!) = 60. Divide by the swaps of the 3 A's and the 2 N's, which don't change the word.",
                 twists=["In how many of them are no two A's adjacent? (12)"]),
            card("n people hand in phones and get them back at random. What's the chance nobody gets their own?",
                 "D(n)/n! = Σ (−1)ᵏ/k!, which tends to 1/e ≈ 0.368 and is accurate to 3 decimals by n = 6.",
                 twists=["What's the expected number of people who get their own phone?", "Write the recurrence for D(n)."]),
            card("A gets 5 votes and B gets 3, counted in random order. What's the chance A leads throughout?",
                 "(a − b)/(a + b) = 2/8 = 1/4, by Bertrand's ballot theorem. The proof reflects paths at their first tie.",
                 twists=["What if 'leads' means 'is never behind' (ties allowed)?"]),
            card("How many shortest paths are there on a 4×4 grid from one corner to the opposite one, and how many avoid the centre point?",
                 "C(8, 4) = 70 in total; C(4, 2)² = 36 go through the centre, so 34 avoid it.",
                 twists=["How would you count with 10 blocked cells?"]),
            card("How many socks must you draw from a drawer of 10 black and 10 white to be sure of a pair? A black pair?",
                 "3 for any pair (two colours, so the third sock matches one). 12 for a black pair (you might draw all 10 white first).",
                 twists=["With 3 colours, how many draws guarantee two pairs?"], trap=True),
        ],
        checks=[
            predict("""
                auto f = [](int n) { long long r = 1; for (int i = 2; i <= n; i++) r *= i; return r; };
                cout << f(11) / (f(4) * f(4) * f(2)) << "\\n";
                """, ["34650", "39916800", "69300", "415800"], 0, "11 letters with S×4, I×4 and P×2 repeated."),
            predict("""
                long long d[8] = {1, 0};
                for (int n = 2; n < 8; n++) d[n] = (n - 1) * (d[n - 1] + d[n - 2]);
                for (int n = 1; n < 8; n++) cout << d[n] << " ";
                """, ["0 1 2 9 44 265 1854", "1 1 2 6 24 120 720", "0 1 2 6 24 120 720", "0 1 3 11 53 309 2119"], 0,
                    "The derangement recurrence D(n) = (n − 1)(D(n − 1) + D(n − 2))."),
            concept("20 people get their phones back at random. P(nobody gets their own) is closest to:", ["0.37", "0.05", "0.50", "0.95"], 0,
                    "The derangement fraction converges to 1/e ≈ 0.368 almost immediately."),
            predict("""
                vector<int> v{-1, -1, -1, 1, 1, 1, 1, 1};     // 3 votes for B (-1), 5 for A (+1)
                int good = 0, total = 0;
                do {
                    total++;
                    int s = 0;
                    bool ahead = true;
                    for (int x : v) { s += x; if (s <= 0) ahead = false; }
                    if (ahead) good++;
                } while (next_permutation(v.begin(), v.end()));
                cout << good << "/" << total << "\\n";
                """, ["14/56", "28/56", "1/4", "20/56"], 0, "56 distinct orders; 14 keep A strictly ahead: exactly (5 − 3)/(5 + 3) = 1/4."),
            predict("""
                long long c[7] = {1};
                for (int n = 1; n < 7; n++) {
                    c[n] = 0;
                    for (int i = 0; i < n; i++) c[n] += c[i] * c[n - 1 - i];
                }
                for (int n = 0; n < 6; n++) cout << c[n] << " ";
                """, ["1 1 2 5 14 42", "1 2 4 8 16 32", "1 1 2 3 5 8", "1 2 5 14 42 132"], 0,
                    "Catalan numbers: split at the first return to zero, giving Cₙ = Σ Cᵢ·Cₙ₋₁₋ᵢ."),
            concept("A WhatsApp group of 10 friends meets and everyone shakes hands with everyone else once. How many handshakes?", ["45", "90", "100", "55"], 0,
                    "C(10, 2) = 45: each handshake is a pair."),
            review("An AI computes binomial coefficients for a grid-path question with n up to 40. What's wrong?", """
                unsigned long long fact(int n) {
                    unsigned long long r = 1;
                    for (int i = 2; i <= n; i++) r *= i;
                    return r;
                }
                unsigned long long C(int n, int k) { return fact(n) / (fact(k) * fact(n - k)); }
                """, ["Line 3: factorials past 20! overflow 64 bits, so C(40, 20) comes out wrong", "Line 6: integer division makes C fractional",
                      "Line 2: r should start at 0", "Nothing is wrong"], 0,
                   "C(40, 20) ≈ 1.4·10¹¹ fits, but 40! doesn't. Multiply and divide step by step, or use Pascal's triangle."),
            fill("Fill in the DP rule so it counts right/up paths on a 4×4 grid (prints 70).", """
                long long dp[5][5] = {};
                for (int i = 0; i <= 4; i++)
                    for (int j = 0; j <= 4; j++)
                        dp[i][j] = (i == 0 || j == 0) ? 1 : ____;
                cout << dp[4][4] << "\\n";
                """, ["dp[i - 1][j] + dp[i][j - 1]", "dp[i - 1][j] * dp[i][j - 1]", "dp[i - 1][j - 1] + 1", "dp[i - 1][j] + 1"], 0,
                 "Every path to (i, j) arrives from the left or from below.", expect="70"),
            scenario("You're asked how many 4-digit PINs-without-leading-zero (1000-9999) contain at least one 7. What's the quickest correct approach?",
                     ["Count those with no 7 (8·9·9·9 = 5832) and subtract from 9000, giving 3168", "Add the numbers with a 7 in each position",
                      "Multiply 4 positions by 1/10", "List them in code during the interview"], 0,
                     "The complement avoids double-counting numbers with several 7s."),
            order("Put the lines in order: count orders of 5 people where persons 0 and 1 are not adjacent (prints 72).", [
                "vector<int> p{0, 1, 2, 3, 4}; int cnt = 0;",
                "do {",
                "    int a = find(p.begin(), p.end(), 0) - p.begin(), b = find(p.begin(), p.end(), 1) - p.begin();",
                "    if (abs(a - b) > 1) cnt++;",
                "} while (next_permutation(p.begin(), p.end()));",
                "cout << cnt << \"\\n\";",
            ], "Brute force over all 120 orders, then compare with the formula 5! − 2·4! = 72.", expect="72"),
            concept("How many ways can 6 people sit around a round table if only who sits next to whom matters, and mirror images are different?",
                    ["120", "720", "60", "36"], 0, "Fix one person to remove rotations: 5! = 120. It would be 60 if mirror images counted as the same."),
            concept("How many ways can ₹10 in ₹1 coins be split among 3 friends if someone may get nothing?", ["66", "36", "30", "1000"], 0,
                    "Stars and bars: C(10 + 2, 2) = 66. If each must get at least ₹1, it's C(9, 2) = 36."),
        ],
        hook=hook(
            "Counting arrangements is like seating guests at a shaadi: first ignore the rules and count every seating, then remove the ones where feuding relatives sit together. Removing the bad cases is often easier than counting the good ones.",
            "Count everything, subtract what's forbidden; look for 1/e, Catalan and C(m + n, m).",
        ),
    ),
    topic(
        "cp-quant-stats", "Statistics questions quant firms ask", "interview", 3, 5, 35,
        covers=[
            "Mean, variance, covariance and correlation",
            "Normal distribution and the central limit theorem",
            "Linear regression intuition",
            "Sampling bias",
            "Hypothesis testing basics",
            "Order statistics of uniforms",
        ],
        brief=md("""
            - Var(X) = E[X²] − E[X]². Var(aX + b) = a²·Var(X). Var(X + Y) = Var X + Var Y + 2·Cov(X, Y).
            - For independent X and Y, **Var(X − Y) = Var X + Var Y**. Differences add variance too.
            - Correlation ρ = Cov/(σₓσᵧ), always in [−1, 1]. Zero correlation doesn't mean independence (Y = X²).
            - **Normal:** 68 / 95 / 99.7% within 1 / 2 / 3 σ. **CLT:** sums of many independent finite-variance values are roughly normal; the SD grows like √n.
            - **Regression slope** = Cov(X, Y)/Var(X) = ρ·σᵧ/σₓ, and R² = ρ² for one predictor.
            - **Sampling bias:** survivorship, selection and look-ahead bias flatter backtests.
            - **p-value** = P(data this extreme | null true), not P(null true).
            - **Uniform order statistics:** of n draws, the k-th smallest has mean k/(n + 1).
            - **Trap:** testing 20 strategies at 5% gives a 64% chance of at least one false "discovery".
        """),
        deep=md("""
            ### Mean, variance, covariance, correlation
            For a fair die, E[X] = 3.5 and E[X²] = 91/6, so Var = 91/6 − 49/4 = **35/12 ≈ 2.92**. A uniform on [0, 1] has variance **1/12**.

            The rules interviewers test:
            - Var(aX + b) = a²·Var(X). Shifting changes nothing, and scaling squares.
            - Var(X ± Y) = Var X + Var Y ± 2·Cov(X, Y). For independent variables, the difference has the *sum* of the variances.
            - Cov(X, Y) = E[XY] − E[X]E[Y]. ρ = Cov/(σₓσᵧ) ∈ [−1, 1].
            - Zero correlation ≠ independence. For X uniform on {−1, 0, 1} and Y = X², Cov = E[X³] − 0 = 0, yet Y is fixed once you know X.
            - **Sample** variance divides by n − 1 (Bessel's correction), because the sample mean is fitted to the same data.

            A portfolio question: two stocks, each with 20% volatility and correlation 0.5, held half and half. Var = ¼·0.04 + ¼·0.04 + 2·¼·0.5·0.04 = 0.03, so σ ≈ **17.3%**. Diversification helps less as ρ rises.

            ### Normal distribution and the CLT
            Around the mean, a normal distribution holds 68% within 1σ, 95% within 1.96σ (call it 2) and 99.7% within 3σ. The sum of independent normals is normal, with means and variances adding.

            **Central limit theorem:** the sum of n independent, identically distributed values with finite variance is close to normal for large n. The mean is n·μ and the SD is √n·σ. Roll 100 dice: the sum has mean 350 and SD √(100·35/12) ≈ **17.1**, so a sum above about 384 happens about 2.5% of the time.

            The CLT's conditions matter. Real daily returns have **fat tails**: crashes much bigger than a normal model allows happen far more often. A "6-sigma day" that the normal model says should come once in millions of years has happened several times in living memory. Firms ask about this to see if you trust models blindly.

            ### Linear regression intuition
            Ordinary least squares fits y ≈ α + βx by minimising the squared vertical errors. The slope is β = Cov(X, Y)/Var(X) = ρ·σᵧ/σₓ, the line passes through (x̄, ȳ), and R² = ρ² with one predictor.

            ```cpp
            vector<double> x{1, 2, 3, 4}, y{2, 4, 5, 9};
            double mx = 2.5, my = 5, sxy = 0, sxx = 0;
            for (int i = 0; i < 4; i++) { sxy += (x[i] - mx) * (y[i] - my); sxx += (x[i] - mx) * (x[i] - mx); }
            cout << sxy / sxx << "\\n";   // slope 2.2
            ```

            Two classic traps:
            - **Regressing the other way isn't inverting.** If X and Y have the same SD and ρ = 0.5, both slopes, Y on X and X on Y, are 0.5, not 0.5 and 2. Their product is ρ².
            - **Regression to the mean** (Galton, 1880s, on heights): an extreme first measurement is usually followed by a less extreme one. The top fund manager of last year, or a batter's record season, tends to look more ordinary next year, without any change in skill.

            ### Sampling bias
            - **Survivorship bias:** backtesting a strategy on today's Nifty 50 stocks over 20 years leaves out the companies that fell out of the index or failed, so results look too good. In WWII, Abraham Wald advised armouring the parts of returning bombers that had *no* bullet holes. Planes hit there didn't come back.
            - **Look-ahead bias:** using data that wasn't available at decision time, such as revised earnings or the day's close to trade at the open.
            - **Selection bias:** surveying only app users about the app.
            - **Data snooping:** trying many ideas on the same history until one works.

            ### Hypothesis testing basics
            State a null H₀ ("the coin is fair"). Compute how surprising the data is if H₀ is true. In 100 flips with 60 heads, z = (60 − 50)/5 = 2, so the two-sided p ≈ 0.05 (the exact binomial gives 0.057): borderline.

            - **p-value:** P(data at least this extreme | H₀). It is *not* the probability that H₀ is true.
            - **Type I error:** rejecting a true H₀ (rate α). **Type II:** missing a real effect. **Power** = 1 − P(type II), and it grows with sample size.
            - **Multiple testing:** 20 useless strategies tested at α = 5% give P(at least one "significant") = 1 − 0.95²⁰ ≈ **0.64**. Divide α by the number of tests (Bonferroni), or keep fresh data aside for a final check.

            ### Order statistics of uniforms
            Draw n independent U(0, 1). P(max ≤ x) = xⁿ, so E[max] = **n/(n + 1)**, E[min] = **1/(n + 1)**, and the k-th smallest has mean **k/(n + 1)**. The n points split [0, 1] into n + 1 gaps with the same expected length. Quick consequences: E[max of two] = 2/3, E[max of three] = 3/4, E|U₁ − U₂| = 1/3.

            Use it when: research and trading interviews, judging a backtest, and any claim backed by "the numbers show".
        """),
        interview=[
            card("X and Y are independent with variance 4 each. What is Var(X − Y)?",
                 "8. Var(X − Y) = Var X + Var Y − 2·Cov = 4 + 4 − 0. Subtracting doesn't cancel randomness.",
                 twists=["What if they're perfectly positively correlated?"], trap=True),
            card("Does zero correlation imply independence?",
                 "No. X uniform on {−1, 0, 1} and Y = X² have zero covariance, but Y is completely determined by X. Correlation only measures linear association. For jointly normal variables, zero correlation does imply independence.",
                 twists=["Give an example with continuous variables."]),
            card("You roll 100 dice. Roughly what range will the sum fall in 95% of the time?",
                 "Mean 350, SD √(100·35/12) ≈ 17.1, so about 350 ± 34, from 316 to 384, by the CLT.",
                 twists=["How does the width change with 400 dice?"]),
            card("Corr(X, Y) = 0.5 and both have SD 1. The slope of Y on X is 0.5. What's the slope of X on Y?",
                 "Also 0.5, not 2. Each slope is ρ times the ratio of SDs, so their product is ρ².",
                 twists=["When would the two slopes be reciprocals?"], trap=True),
            card("A backtest of 'buy the 10 cheapest stocks in today's Nifty 50' over 20 years looks great. What's your first concern?",
                 "Survivorship bias: using today's index members excludes the companies that dropped out or failed during those 20 years. You need the index membership as it was at each date, plus a check for look-ahead bias.",
                 twists=["What's look-ahead bias, and how could it hide in the same test?"]),
            card("What is the expected value of the maximum of n independent U(0, 1) draws?",
                 "n/(n + 1). P(max ≤ x) = xⁿ, so the density is n·xⁿ⁻¹ and the mean is n/(n + 1). The k-th smallest has mean k/(n + 1).",
                 twists=["What's E|U₁ − U₂| for two uniforms?"]),
        ],
        checks=[
            predict("""
                vector<double> v{2, 4, 4, 4, 5, 5, 7, 9};
                double m = accumulate(v.begin(), v.end(), 0.0) / v.size(), ss = 0;
                for (double x : v) ss += (x - m) * (x - m);
                cout << m << " " << ss / v.size() << " " << fixed << setprecision(3) << ss / (v.size() - 1) << "\\n";
                """, ["5 4 4.571", "5 4.571 4", "5 2 2.138", "5 4 4.000"], 0,
                    "The population variance divides by n (4); the sample variance divides by n − 1 (32/7 ≈ 4.571)."),
            predict("""
                vector<int> xs{-1, 0, 1};
                double ex = 0, ey = 0, exy = 0;
                for (int x : xs) { ex += x / 3.0; ey += x * x / 3.0; exy += x * x * x / 3.0; }
                cout << exy - ex * ey << "\\n";
                """, ["0", "0.666667", "1", "-0.333333"], 0, "Cov(X, X²) = E[X³] − E[X]·E[X²] = 0 − 0: uncorrelated, yet Y depends entirely on X."),
            concept("X and Y are independent, each with variance 4. Var(X − Y) is:", ["8", "0", "4", "16"], 0, "Variances add for sums and differences of independent variables."),
            predict("""
                double e = 0, e2 = 0;
                for (int f = 1; f <= 6; f++) { e += f / 6.0; e2 += f * f / 6.0; }
                cout << fixed << setprecision(4) << e2 - e * e << "\\n";
                """, ["2.9167", "3.5000", "1.7078", "15.1667"], 0, "E[X²] − E[X]² = 91/6 − 49/4 = 35/12."),
            concept("The standard deviation of the sum of 100 fair dice is closest to:", ["17", "171", "1.7", "292"], 0,
                    "Variances add: 100 × 35/12 ≈ 292, and √292 ≈ 17.1."),
            review("An AI computes the variance of tick prices that sit around 10⁹ paise. It sometimes prints a negative number. Why?", """
                double sum = 0, sumsq = 0;
                for (double p : prices) { sum += p; sumsq += p * p; }
                double var = sumsq / n - (sum / n) * (sum / n);
                cout << var << "\\n";
                """, ["Line 3: subtracting two huge, nearly equal numbers loses all precision; use Welford's update or a two-pass method",
                      "Line 2: p * p overflows a double", "Line 3: should divide by n − 1, which fixes the sign", "Nothing is wrong"], 0,
                   "E[X²] and E[X]² are about 10¹⁸ and agree in almost every digit. The rounding error is bigger than the true variance."),
            concept("Corr(X, Y) = 0.5 and both have standard deviation 1. If the slope of Y on X is 0.5, what is the slope of X on Y?",
                    ["0.5", "2", "1", "0.25"], 0, "Each slope is ρ·(ratio of SDs). With equal SDs both are 0.5; their product is ρ²."),
            scenario("A strategy backtested on today's Nifty 50 members over 2005-2025 beats the index easily. What's the first flaw to check?",
                     ["Survivorship bias: the stock list uses hindsight about which companies survived and joined", "The period is too long",
                      "Nifty data is always wrong", "Nothing: a 20-year backtest is reliable"], 0,
                     "Use point-in-time index membership. Today's members are partly 'the ones that did well'."),
            predict("""
                cout << fixed << setprecision(2) << 1 - pow(0.95, 20) << "\\n";
                """, ["0.64", "0.05", "1.00", "0.36"], 0, "Twenty independent tests at 5% give a 64% chance of at least one false positive."),
            fill("Fill in the expected maximum of n = 3 independent U(0, 1) draws (prints 0.75).", """
                int n = 3;
                cout << ____ << "\\n";
                """, ["n / (n + 1.0)", "1.0 / (n + 1)", "n / 2.0", "(n - 1.0) / n"], 0, "P(max ≤ x) = xⁿ gives a mean of n/(n + 1).", expect="0.75"),
            order("Put the lines in order: the least-squares slope of y on x (prints 2.2).", [
                "vector<double> x{1, 2, 3, 4}, y{2, 4, 5, 9};",
                "double mx = accumulate(x.begin(), x.end(), 0.0) / 4, my = accumulate(y.begin(), y.end(), 0.0) / 4, sxy = 0, sxx = 0;",
                "for (int i = 0; i < 4; i++) { sxy += (x[i] - mx) * (y[i] - my); sxx += (x[i] - mx) * (x[i] - mx); }",
                "cout << sxy / sxx << \"\\n\";",
            ], "The slope is Cov(x, y)/Var(x). The n's cancel, so the sums of products are enough.", expect="2.2"),
            concept("A test gives p = 0.03. Which statement is correct?",
                    ["If the null were true, data at least this extreme would appear about 3% of the time", "There is a 3% chance the null is true",
                     "There is a 97% chance the effect is real", "The effect is large"], 0,
                    "A p-value is about the data given the null, not about the null given the data."),
        ],
        hook=hook(
            "Judging a strategy by its best backtest is like judging a coaching centre by the toppers on its billboard: you only see the students who made it, and nobody prints the rest.",
            "Variances add, correlation is only linear, and always ask what data is missing.",
        ),
    ),
    topic(
        "cp-quant-coding", "Typical quant coding rounds", "interview", 3, 5, 40,
        covers=[
            "Implementing a data structure fast and correctly",
            "Streaming problems with tight memory",
            "Simulation and parsing tasks",
            "Complexity and constant factors",
            "Testing as you go",
            "Choosing C++ or Python for the round",
        ],
        brief=md("""
            - Common asks: an **LRU cache**, order book, rate limiter, time-series store, ring buffer. Agree on the interface, then state the invariants.
            - LRU = `std::list` + `unordered_map<key, iterator>`. `splice` moves an item to the front in O(1).
            - **Streaming with little memory:** Welford for the running mean and variance, a size-k min-heap for the top k, **reservoir sampling** (keep item i with probability k/i), **Misra–Gries** for frequent items.
            - **Parsing and simulation:** read line by line, prices in integer paise, position/cost/PnL as state, bad lines handled.
            - Constant factors matter: contiguous `vector` beats `list`/`map` for scans; reserve memory and avoid allocating in loops.
            - **Test as you go:** small hand cases, edge cases (empty, one item, duplicates, extremes), and a brute force to compare with.
            - Use the language the role uses: C++ for low latency, Python for research or data work.
            - **Trap:** an "average" or "rate" function that divides by zero on empty input.
        """),
        deep=md("""
            ### What these rounds look like
            Trading firms run 45-90 minute rounds in a shared editor. They're less about clever algorithms and more about clean, correct code for a realistic task: build a small data structure, process a stream of market data, or simulate a rule. The task often grows in stages. Get part 1 fully working before part 2, because extending working code beats half-finishing everything.

            ### Implementing a data structure fast and correctly
            Ask about the interface (types, what `get` returns on a miss, capacity limits), say the invariants, then code.

            ```cpp
            class LRU {
                int cap;
                list<pair<int, string>> items;                      // front = most recently used
                unordered_map<int, list<pair<int, string>>::iterator> pos;
            public:
                explicit LRU(int c) : cap(c) {}
                string get(int k) {
                    auto it = pos.find(k);
                    if (it == pos.end()) return "miss";
                    items.splice(items.begin(), items, it->second); // O(1), iterators stay valid
                    return it->second->second;
                }
                void put(int k, string v) {
                    if (auto it = pos.find(k); it != pos.end()) {
                        it->second->second = v;
                        items.splice(items.begin(), items, it->second);
                        return;
                    }
                    if ((int)items.size() == cap) { pos.erase(items.back().first); items.pop_back(); }
                    items.emplace_front(k, v);
                    pos[k] = items.begin();
                }
            };
            ```

            The invariant: every key in `pos` points at its node in `items`, and the two always have the same size. The classic bug is evicting from the list without erasing from the map.

            Other common tasks:
            - **Rate limiter:** at most k events per window. A deque of timestamps, popping old ones.
            - **Time-series lookup:** `map<time, price>` with `upper_bound(t)` then a step back gives the last price at or before t.
            - **Order book:** see the order-book topic.

            ### Streaming with tight memory
            When the data doesn't fit, keep a small summary.

            - **Running mean and variance (Welford):** `d = x − mean; mean += d/n; m2 += d·(x − mean)`. It's numerically stable, unlike Σx² − n·mean².
            - **Top k:** a min-heap of size k. Push each item and pop when it holds more than k. O(n log k) time, O(k) memory.
            - **Reservoir sampling (size k):** keep the first k items. For item i > k, replace a random slot with probability k/i. By induction every item ends up kept with probability k/n, and you never need n in advance.
            - **Heavy hitters (Misra–Gries):** with k − 1 counters, every item that occurs more than n/k times survives. A second pass over the data confirms the real counts.
            - **Approximate counts:** count-min sketches and HyperLogLog trade exactness for tiny memory.
            - An exact streaming median needs memory for all the values in general. Ask whether an approximation is fine.

            ### Simulation and parsing tasks
            A typical task: "Here are trade lines `time,symbol,side,qty,price`. Report each symbol's final position and PnL."

            ```cpp
            string line = "09:15:01,TCS,B,10,410550";   // price in paise
            stringstream ss(line);
            string tok;
            vector<string> f;
            while (getline(ss, tok, ',')) f.push_back(tok);
            // f[1] = "TCS", stoll(f[3]) = 10, stoll(f[4]) = 410550
            ```

            Keep the state small and explicit: position, total cost, realised PnL. Buys at 100 and 110 (10 lots each), then a sale of 15 at 120, give an average cost of 105, realised PnL 15 × 15 = 225, and 5 lots left worth 75 at 120. Decide and say how you handle bad lines, unknown symbols, out-of-order times and selling more than you hold.

            ### Complexity and constant factors
            Get the big-O right first, then remember constants are real:
            - A `vector` scan is far faster than a `list` or `map` scan of the same length, because contiguous memory uses the cache well.
            - `unordered_map` has O(1) average lookups but a large constant. A sorted vector with binary search often wins for read-heavy data.
            - `reserve()` vectors, reuse buffers, and don't allocate strings in hot loops.
            - Integer arithmetic on ticks is faster and exact. Floating point is neither for money.

            ### Testing as you go
            Interviewers watch for this. After each function, run it on a tiny case you work out by hand, then on edge cases: empty input, one element, duplicates, the largest values, and inputs that hit each branch. If there's a simple brute force, compare it with your solution on random inputs. A one-line `assert` for each invariant catches bugs while you still remember the code.

            ### C++ or Python?
            - **HFT, low-latency or core developer roles:** C++ is expected. Know RAII, the STL's costs, and memory layout.
            - **Quant research or data roles:** Python with NumPy and pandas is common and usually allowed. It's faster to write for parsing and analysis.
            - Otherwise pick the language you're fastest and most correct in, and know its traps: overflow and UB in C++, slow loops and mutable defaults in Python.

            Use it when: preparing for any trading-firm coding round or take-home.
        """),
        interview=[
            card("Design an LRU cache with O(1) get and put.",
                 "A doubly linked list ordered by recency plus a hash map from key to list node. get moves the node to the front; put inserts at the front and evicts the back when full, erasing the key from the map too.",
                 twists=["What breaks if you evict from the list but forget the map?", "How would you make it thread-safe?"]),
            card("How do you sample k items uniformly from a stream of unknown length?",
                 "Reservoir sampling: keep the first k; for the i-th item (i > k), with probability k/i replace a random slot. By induction, every item seen so far is kept with probability k/i.",
                 twists=["Prove item 1 is still in the sample after n items with probability k/n."]),
            card("You have 10⁹ trade ids streaming past and 1 MB of memory. Find every id that makes up more than 10% of the stream.",
                 "Misra–Gries with 9 counters keeps every candidate above n/10; then a second pass counts those candidates exactly. Memory is O(9), not O(distinct ids).",
                 twists=["Why can't a single pass alone confirm the answer?"]),
            card("How do you keep a running variance without storing the data?",
                 "Welford's method: track n, the mean and M2; on each x, d = x − mean, mean += d/n, M2 += d·(x − mean). Variance is M2/n (or n − 1). The naive Σx² − n·mean² loses precision for large values.",
                 twists=["Why can the naive formula give a negative variance?"], trap=True),
            card("When would you choose Python over C++ in a trading-firm coding round?",
                 "When the role is research or data-heavy and the task is parsing or analysis, Python is quicker to write and allowed. For low-latency or core developer roles, or when performance is part of the grade, use C++.",
                 twists=["What C++ pitfalls would an interviewer probe for?"]),
        ],
        checks=[
            predict("""
                #include <bits/stdc++.h>
                using namespace std;

                class LRU {
                    int cap;
                    list<pair<int, string>> items;
                    unordered_map<int, list<pair<int, string>>::iterator> pos;
                public:
                    explicit LRU(int c) : cap(c) {}
                    string get(int k) {
                        auto it = pos.find(k);
                        if (it == pos.end()) return "miss";
                        items.splice(items.begin(), items, it->second);
                        return it->second->second;
                    }
                    void put(int k, string v) {
                        if (auto it = pos.find(k); it != pos.end()) {
                            it->second->second = v;
                            items.splice(items.begin(), items, it->second);
                            return;
                        }
                        if ((int)items.size() == cap) { pos.erase(items.back().first); items.pop_back(); }
                        items.emplace_front(k, v);
                        pos[k] = items.begin();
                    }
                };

                int main() {
                    LRU c(2);
                    c.put(1, "a");
                    c.put(2, "b");
                    cout << c.get(1) << " ";
                    c.put(3, "c");
                    cout << c.get(2) << " " << c.get(3) << " " << c.get(1) << "\\n";
                }
                """, ["a miss c a", "a b c miss", "a b miss a", "miss b c a"], 0,
                    "Reading key 1 makes key 2 the least recently used, so putting key 3 evicts key 2."),
            predict("""
                long long n = 0;
                double mean = 0, m2 = 0;
                for (double x : {2, 4, 4, 4, 5, 5, 7, 9}) {
                    n++;
                    double d = x - mean;
                    mean += d / n;
                    m2 += d * (x - mean);
                }
                cout << mean << " " << m2 / n << "\\n";
                """, ["5 4", "5 2", "4 5", "5 4.57143"], 0, "Welford's update gives the same mean and population variance as the two-pass formula, in one pass."),
            concept("In reservoir sampling with k = 10, with what probability should the 50th item be put into the reservoir?",
                    ["10/50", "1/50", "1/10", "1/2"], 0, "k/i keeps every item seen so far equally likely to be in the sample."),
            predict("""
                priority_queue<int, vector<int>, greater<int>> top;   // min-heap of the best 3
                for (int x : {5, 1, 9, 3, 7, 8}) {
                    top.push(x);
                    if (top.size() > 3) top.pop();
                }
                while (!top.empty()) { cout << top.top() << " "; top.pop(); }
                """, ["7 8 9", "9 8 7", "1 3 5", "5 7 9"], 0, "The min-heap throws away the smallest whenever it holds more than 3, so the 3 largest remain, smallest on top."),
            review("An AI's LRU cache passes small tests but crashes in a longer run. Which line is the bug?", """
                void put(int k, string v) {
                    if ((int)items.size() == cap) {
                        items.pop_back();                 // evict least recently used
                    }
                    items.emplace_front(k, v);
                    pos[k] = items.begin();
                }
                """, ["Line 3: it evicts from the list but leaves the key in pos, so a later get uses a dangling iterator",
                      "Line 5: should be emplace_back", "Line 6: pos[k] copies the list", "Nothing is wrong"], 0,
                   "Erase items.back().first from pos before popping. The list and the map must stay in sync. This put also skips the 'key already present' case."),
            scenario("You must find every product id that makes up more than 10% of 10⁹ UPI transactions, with only a few kilobytes of memory and two passes allowed. What do you use?",
                     ["Misra–Gries with 9 counters, then a second pass to count the candidates exactly", "A hash map of all ids",
                      "Sort the ids first", "Reservoir sampling of 10 ids"], 0,
                     "Misra–Gries keeps every true heavy hitter among its candidates in O(k) memory; the second pass removes false candidates."),
            fill("Fill in the delimiter so the trade line is split into its 5 fields (prints `5 TCS`).", """
                string line = "09:15:01,TCS,B,10,410550";
                stringstream ss(line);
                string tok;
                vector<string> f;
                while (getline(ss, tok, ____)) f.push_back(tok);
                cout << f.size() << " " << (f.size() > 1 ? f[1] : "?") << "\\n";
                """, ["','", "' '", "'\\n'"], 0, "getline's third argument is the separator; this line is comma-separated.", expect="5 TCS"),
            predict("""
                long long pos = 0, cost = 0, realized = 0;
                vector<tuple<char, long long, long long>> trades{{'B', 10, 100}, {'B', 10, 110}, {'S', 15, 120}};
                for (auto [side, q, px] : trades) {
                    if (side == 'B') { pos += q; cost += q * px; }
                    else { long long avg = cost / pos; realized += q * (px - avg); cost -= q * avg; pos -= q; }
                }
                cout << "pos " << pos << " realized " << realized << " unrealized " << pos * 120 - cost << "\\n";
                """, ["pos 5 realized 225 unrealized 75", "pos 5 realized 300 unrealized 0", "pos 5 realized 150 unrealized 50", "pos -5 realized 225 unrealized 75"], 0,
                    "Average cost is 105; selling 15 at 120 realises 225; 5 lots left are worth 5 × 15 = 75 more than they cost."),
            concept("Why does scanning a vector usually beat scanning a std::list of the same length?",
                    ["Contiguous memory uses the CPU cache and prefetcher well; list nodes are scattered", "vector scans are O(log n)",
                     "list iteration is O(n²)", "The compiler can't loop over a list"], 0, "Same big-O, very different constants because of memory layout."),
            order("Put the lines in order: a limiter that allows at most 3 events in any 10-second window (prints 1 1 1 0 1 1 1).", [
                "deque<int> q; for (int t : {1, 2, 3, 5, 11, 12, 13}) {",
                "    while (!q.empty() && q.front() <= t - 10) q.pop_front();",
                "    bool ok = q.size() < 3;",
                "    if (ok) q.push_back(t); cout << ok << \" \";",
                "}",
            ], "Drop the timestamps that left the window first, then decide, then record the accepted event.", expect="1 1 1 0 1 1 1"),
            concept("A take-home allows either language. The task is parsing a large CSV of trades and producing summary tables, with no latency requirement. The role is quant research. A sensible choice?",
                    ["Python with pandas, because it's quick to write and fits the role", "C++ because it's always required", "Bash scripts", "Java because it's the safest"], 0,
                    "Match the language to the role and the task. Research and data tasks favour Python."),
            review("An AI wrote this helper for a trading report. The interviewer asks what happens on a quiet day with no trades. What's the answer?", """
                long long avgSize(const vector<long long>& sizes) {
                    long long total = 0;
                    for (long long s : sizes) total += s;
                    return total / (long long)sizes.size();
                }
                """, ["Line 4: dividing by zero when sizes is empty is undefined behaviour and usually crashes; handle the empty case first",
                      "Line 2: total should be int", "Line 3: the loop skips the last element", "Nothing is wrong"], 0,
                   "Edge cases like 'no data' are exactly what interviewers test. Decide what an empty day should return and code it."),
        ],
        hook=hook(
            "A quant coding round is like a practical exam in a chemistry lab: the examiner cares less about a fancy method than about a clean, labelled setup that gives the right reading every time, checked as you go.",
            "Interface, invariants, code, test the edges, then optimise.",
        ),
    ),
    topic(
        "cp-quant-oa", "Trading-firm online tests: speed maths, sequences and logic", "core", 3, 4, 25,
        covers=[
            "Timed arithmetic tests",
            "Number sequences",
            "Logic and pattern puzzles",
            "Probability under time pressure",
            "Negative marking: when guessing pays",
            "Practising speed without losing accuracy",
            "What these tests measure",
        ],
        brief=md("""
            - **Timed arithmetic:** dozens of short sums, products, fractions and percentages in a few minutes, usually with no calculator. Some formats are as tight as 80 questions in 8 minutes.
            - **Sequences:** check differences, ratios, alternating operations (×3, −1, ×3, …), squares and primes, two interleaved series, and digit tricks like look-and-say.
            - **Logic puzzles:** knights and knaves, ordering clues, grid patterns. Assume a case and look for a contradiction.
            - **Quick probability:** know the standard values cold (1/6 for a 7, 4/17 for same suit, 3.5 and 35/12 for a die).
            - **Negative marking:** guess only when the expected score is positive. With +1/−1 and 4 options, a blind guess is worth −0.5.
            - Eliminate options by last digit and size instead of computing fully.
            - **Trap:** speeding up by checking less. Accuracy first, speed from daily timed drills.
        """),
        deep=md("""
            ### What the tests look like
            Many trading firms screen applicants with online tests before any interview. Common parts:

            - **Speed arithmetic:** for example 50-80 questions in 8-10 minutes. Things like 0.35 × 64, 3/8 + 5/12, 15% of 340, or 7,000 ÷ 0.25. Some formats have multiple-choice answers and penalise wrong ones.
            - **Sequences:** find the next number, or the missing one.
            - **Logic and patterns:** clue puzzles, matrices of shapes, short deduction problems.
            - **Probability and expected value:** short questions with a minute or less each.
            - **Game-style tests:** some firms use short games for memory, estimation or betting decisions.

            ### Speed arithmetic tactics
            Use the tricks from the mental-maths topic, plus a few that are specific to tests:
            - **Eliminate, don't compute.** 347 × 29 must end in 3 (7 × 9 = 63) and be about 350 × 30 = 10,500. One option usually fits both, and here the answer is 10,063.
            - Turn division by a decimal into multiplication: ÷ 0.25 is × 4, and ÷ 0.125 is × 8.
            - Keep fractions as fractions until the end. 3/8 + 5/12 = 9/24 + 10/24 = 19/24.
            - Percentages: 15% of 340 = 10% + 5% = 34 + 17 = 51.

            ### Number sequences
            Work through a fixed checklist so you don't stare:

            1. Differences, then second differences.
            2. Ratios.
            3. Alternating operations or two interleaved series (look at every other term).
            4. Known families: squares, cubes, primes, Fibonacci, factorials, n² ± 1.
            5. Digit tricks: digit sums, reversals, "describe the previous term".

            ```text
            1, 3, 2, 6, 5, 15, 14, ?        → ×3, −1 alternating      → 42
            7, 10, 8, 11, 9, 12, ?          → +3, −2 alternating      → 10
            2, 5, 10, 17, 26, ?             → n² + 1                  → 37
            1, 11, 21, 1211, 111221, ?      → read the digits aloud   → 312211
            ```

            The last one is John Conway's **look-and-say** sequence: 111221 is "three 1s, two 2s, one 1", so the next term is 312211.

            ### Logic and pattern puzzles
            **Knights always tell the truth; knaves always lie** (Raymond Smullyan's classic setting). A says: "We are both knaves." If A were a knight, the statement would be true, making A a knave, which is impossible. So A is a knave, the statement is false, and B must be a knight.

            The general method: assume one case, follow the consequences, and drop it at the first contradiction. For ordering clues ("Asha finished before Ravi but after Meera…"), draw a line and place people as you read. For shape matrices, check each row for one changing feature at a time: count, rotation, shading.

            ### Probability under time pressure
            No time to derive everything, so know these by heart:

            | question | answer |
            |---|---|
            | two dice sum to 7 | 1/6 |
            | at least one six in 4 rolls | ≈ 0.52 |
            | two cards, same suit | 4/17 |
            | mean and variance of a die | 3.5 and 35/12 |
            | 5-card hands | C(52, 5) = 2,598,960 |
            | shared birthday | 23 people for > 1/2 |

            For "at least one" with small p, 1 − (1 − p)ⁿ ≈ np works only when np is small. For 50 tries at 1% the shortcut says 0.5, but the truth is 1 − 0.99⁵⁰ ≈ **0.39**. Use 1 − e^(−np) instead.

            ### Negative marking: when guessing pays
            With k options, +1 for right and −w for wrong, a guess among the m options you can't rule out is worth 1/m − w·(m − 1)/m.

            - +1/−1 with 4 options: a blind guess is worth **−0.5**. After eliminating one option, −1/3. After eliminating two, 0. Don't guess unless you can narrow it to two and lean one way.
            - +1/−0.25 with 5 options: a blind guess is worth exactly 0, and every option you eliminate makes guessing worth it.

            Read the scoring rules before starting. They change the best strategy completely.

            ### Practising speed without losing accuracy
            - Daily 5-10 minute timed sets beat a weekly marathon. Track both your score and your error count.
            - Get accurate at a comfortable pace first, then cut the time by about 10% at a time.
            - Keep an error log by type (fractions, decimals, place value) and drill the worst type.
            - Skip any question that takes more than about twice the average time, and come back if time remains.
            - Practise in conditions like the real test: no paper if paper isn't allowed, on a screen, with the same keypad.

            ### What these tests measure
            They're filters for speed and accuracy under pressure, working memory, and staying calm when you're behind. Those are the same traits a trader needs when quoting prices live. Scores are usually compared against the other candidates, so a few careless mistakes can matter more than a few unanswered questions.

            Use it when: the weeks before a trading-firm application. Prepare for the format, not just the maths.
        """),
        interview=[
            card("You can rule out one of four options. Wrong answers cost 1 mark and right ones earn 1. Should you guess?",
                 "No. Among the remaining 3, a guess is worth 1/3 − 2/3 = −1/3. Guess only once you're down to two and have a lean, or the penalty is smaller.",
                 twists=["What penalty would make a blind guess among 4 options worth exactly zero?"], trap=True),
            card("What comes next: 1, 3, 2, 6, 5, 15, 14, ...?",
                 "42. The operations alternate ×3 and −1.",
                 twists=["What comes next: 7, 10, 8, 11, 9, 12, ...?"]),
            card("What comes after 1, 11, 21, 1211, 111221?",
                 "312211. Each term describes the previous one: 111221 is three 1s, two 2s, one 1.",
                 twists=["Can a digit larger than 3 ever appear in this sequence (starting from 1)?"]),
            card("A says 'We are both knaves.' Who is what?",
                 "A is a knave and B is a knight. A knight couldn't say it, since it would make A a knave; so A lies, and 'both knaves' is false, so B is a knight.",
                 twists=["A says 'At least one of us is a knave.' Now?"]),
            card("Quick: chance of at least one hit in 50 independent tries at 1% each?",
                 "About 0.39: 1 − 0.99⁵⁰ ≈ 1 − e^(−0.5). The shortcut np = 0.5 overestimates once np isn't small.",
                 twists=["When is np a good approximation?"], trap=True),
        ],
        checks=[
            predict("""
                // 4 options, +1 if right, -1 if wrong; eliminate 0, 1 or 2 options first
                for (int elim = 0; elim <= 2; elim++) {
                    double m = 4 - elim;
                    cout << 1 / m - (m - 1) / m << " ";
                }
                """, ["-0.5 -0.333333 0", "0.25 0.333333 0.5", "-0.75 -0.666667 -0.5", "0 0 0"], 0,
                    "Guessing only breaks even after eliminating two of the four options under +1/−1 marking."),
            predict("""
                long long a = 1;
                for (int i = 0; i < 8; i++) {
                    cout << a << " ";
                    a = (i % 2 == 0) ? a * 3 : a - 1;
                }
                """, ["1 3 2 6 5 15 14 42", "1 3 9 27 81 243 729 2187", "1 3 2 6 4 12 10 30", "1 3 2 5 4 12 11 33"], 0,
                    "The operations alternate: ×3, −1, ×3, −1, ..."),
            concept("What comes next: 7, 10, 8, 11, 9, 12, ?", ["10", "13", "15", "11"], 0, "+3, −2 alternating: 12 − 2 = 10. Or read it as two series, 7, 8, 9, 10 and 10, 11, 12."),
            concept("A says: 'We are both knaves.' Knights always tell the truth; knaves always lie. What are A and B?",
                    ["A is a knave, B is a knight", "Both are knaves", "A is a knight, B is a knave", "It can't be determined"], 0,
                    "A knight can't claim to be a knave, so A lies; 'both knaves' being false makes B a knight."),
            predict("""
                string s = "111221", t;
                for (size_t i = 0; i < s.size();) {
                    size_t j = i;
                    while (j < s.size() && s[j] == s[i]) j++;
                    t += to_string(j - i) + s[i];
                    i = j;
                }
                cout << t << "\\n";
                """, ["312211", "13112221", "1112213", "211231"], 0, "Read the runs aloud: three 1s, two 2s, one 1."),
            scenario("In a +1/−1 test with 4 options you can eliminate one option on a hard question, but you have no lean among the other three. Time is short. What should you do?",
                     ["Skip it: a guess is worth −1/3", "Guess: any guess beats a blank", "Pick the longest option", "Always choose the second option"], 0,
                     "Expected score of a guess among three = 1/3 − 2/3. A blank is worth 0."),
            concept("Quickly: P(at least one success in 50 tries at 1% each) is closest to:", ["0.39", "0.50", "0.61", "0.01"], 0,
                    "1 − 0.99⁵⁰ ≈ 1 − e^(−0.5) ≈ 0.39. The shortcut np = 0.5 is too high."),
            review("An AI wrote a generator for division drills. Learners say the answer key is often wrong. Why?", """
                mt19937 rng(1);
                int a = rng() % 100, b = rng() % 9 + 1;
                cout << a << " / " << b << " = ?\\n";
                int key = a / b;            // answer key
                """, ["Line 4: integer division truncates, so 47 / 5 is keyed as 9 instead of 9.4; generate b and the quotient, then set a = b × quotient",
                      "Line 2: b can be zero", "Line 1: the seed must be time-based", "Nothing is wrong"], 0,
                   "b is between 1 and 9, so there's no division by zero. The answer key silently drops the remainder."),
            fill("Fill in the rule so this prints the sequence 2 5 10 17 26.", """
                for (int n = 1; n <= 5; n++) cout << ____ << " ";
                """, ["n * n + 1", "2 * n + 1", "n * n - 1", "3 * n - 1"], 0, "Each term is one more than a square: 1 + 1, 4 + 1, 9 + 1, ...",
                 expect="2 5 10 17 26"),
            order("Put the lines in order: the expected score of a blind guess with 4 options under +1/−1 marking (prints -0.5).", [
                "int k = 4; double right = 1, wrong = -1;",
                "double p = 1.0 / k;",
                "double ev = p * right + (1 - p) * wrong;",
                "cout << ev << \"\\n\";",
            ], "Probability of being right, then the weighted score, then print it.", expect="-0.5"),
            concept("What do timed arithmetic and sequence tests at trading firms mainly measure?",
                    ["Speed and accuracy under pressure, working memory and composure", "Knowledge of finance",
                     "Advanced calculus", "How fast you can type"], 0, "They are quick filters for the traits needed to price and decide live."),
            predict("""
                int x = 347 * 29;
                cout << x << " " << x % 10 << "\\n";
                """, ["10063 3", "10063 7", "10053 3", "10563 3"], 0,
                    "The last digit (7 × 9 ends in 3) plus the size (about 350 × 30) usually picks the right option without the full product."),
        ],
        hook=hook(
            "A speed-maths test is a T20 powerplay: you have a few overs to score fast, but a wicket (a wrong answer under negative marking) costs more than a dot ball (a skipped question).",
            "Read the scoring, eliminate by last digit and size, guess only when the expected score is positive.",
        ),
    ),
]


MEDIA = {
    "cp-quant-probability": [
        diagram(
            "Bayes with 10,000 people",
            "Split by the truth first, then by the test. Only the positive boxes matter after a positive result: 99 of 594.",
            [
                box("all", "10,000 people", 0, 1, "1% have it", "name"),
                box("sick", "sick: 100", 1, 0, "test catches 99%", "plain"),
                box("well", "healthy: 9,900", 1, 2, "5% false alarms", "plain"),
                box("tp", "positive: 99", 2, 0, "true positives", "object"),
                box("fp", "positive: 495", 2, 2, "false positives", "object"),
                box("post", "P(sick | +) = 1/6", 3, 1, "99 / (99 + 495)", "accent"),
            ],
            [arrow("all", "sick"), arrow("all", "well"), arrow("sick", "tp"), arrow("well", "fp"),
             arrow("tp", "post"), arrow("fp", "post")],
        ),
    ],
    "cp-quant-expectation": [
        diagram(
            "Waiting for HH as a Markov chain",
            "From 'start' a T keeps you at the start. Solving E0 = 1 + E1/2 + E0/2 and E1 = 1 + E0/2 gives E0 = 6.",
            [
                box("s0", "start / last was T", 0, 1, "E0 = 6", "name"),
                box("s1", "last flip was H", 2, 1, "E1 = 4", "object"),
                box("done", "HH seen", 4, 1, "E = 0", "accent"),
            ],
            [arrow("s0", "s1", "H, 1/2"), arrow("s1", "done", "H, 1/2"), arrow("s1", "s0", "T, 1/2", dashed=True)],
        ),
    ],
    "cp-quant-orderbook": [
        diagram(
            "Matching an incoming buy",
            "A buy for 9 at 102 takes the best ask level first, oldest order first, then moves up to 102. Trades happen at the resting prices.",
            [
                box("in", "buy 9 @ 102", 0, 1, "incoming order", "name"),
                box("a102", "ask 102", 2, 0, "#3: 5 lots", "plain"),
                box("a101", "ask 101 (best)", 2, 1, "#1: 3 lots, then #2: 4", "accent"),
                box("spr", "spread", 2, 2, "best ask − best bid", "muted"),
                box("b100", "bid 100 (best)", 2, 3, "#5: 6 lots", "accent"),
                box("b99", "bid 99", 2, 4, "#6: 2 lots", "plain"),
                box("res", "result", 4, 1, "3@101, 4@101, 2@102", "object"),
            ],
            [arrow("in", "a101", "fills first"), arrow("a101", "a102", "then"), arrow("a102", "res")],
        ),
    ],
}
