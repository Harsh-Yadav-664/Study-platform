from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-math-vectors": {
        "hook": hook(
            picture="Two friends rate the same five films from -2 (hated it) to +2 (loved it). Multiply their ratings film by film and add: the total is big when they love and hate the same films, and negative when their tastes clash. That total is the dot product. Cosine only asks whether they lean the same way, so a mild rater and a loud one with the same taste still match.",
            remember="Dot product is a weighted sum and an agreement score. Cosine keeps the direction and ignores the length.",
        ),
        "checks": [
            scenario(
                "A loan-approval model scores applicants as `w · x + b`. The weight on `monthly_income_rupees` is 0.00002 and the weight on `late_payments_last_year` is -0.8. A product manager concludes late payments matter 40,000 times more than income. What do you tell them?",
                ["They're right: a bigger absolute weight always means a more important feature",
                 "Weights are in each feature's units; income moves in thousands, late payments in ones. Compare after standardising the features",
                 "Negative weights don't count, so income is the only feature that matters",
                 "The model is broken, because a dot product needs all weights on the same scale"], 1,
                "Each weight multiplies its own feature, so its size depends on that feature's units. A rise of 50,000 rupees in income moves the score by 1.0, more than one late payment. Standardise the features first if you want weights you can compare.",
            ),
            fill(
                "You store document embeddings as rows of `E` and want plain dot products to equal cosine similarity. Fill the blank so every row becomes unit length.",
                """
                import numpy as np
                E = np.array([[3.0, 4.0], [0.0, 2.0]])
                U = E / ____
                print((U @ U.T).round(2).tolist())
                """,
                ["np.linalg.norm(E, axis=1)",
                 "np.linalg.norm(E, axis=1, keepdims=True)",
                 "np.linalg.norm(E)",
                 "np.linalg.norm(E, axis=0, keepdims=True)"], 1,
                "You need one length per row, shaped `(2, 1)` so it divides across each row. Without `keepdims` the `(2,)` lengths line up with the columns instead, and `axis=0` gives column lengths.",
                expect="[[1.0, 0.8], [0.8, 1.0]]",
            ),
            predict(
                """
                import numpy as np

                def cos(a, b):
                    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

                a = np.array([1.0, 2.0, 3.0])
                print(round(cos(a, 10 * a), 2), round(cos(a, a + 10), 2))
                """,
                ["1.0 1.0", "1.0 0.95", "10.0 0.95", "0.1 0.95"], 1,
                "Multiplying by 10 only stretches the arrow, so the direction and the cosine stay the same. Adding 10 to every entry moves the arrow to a new direction, so cosine drops. Pearson correlation is cosine after centring, which is why it ignores shifts and plain cosine doesn't.",
            ),
        ],
    },
    "ai-math-matrices": {
        "hook": hook(
            picture="A college mark sheet has one row per student: theory, lab and viva marks. The weightage table has one column per formula, say 'final grade' and 'scholarship score', with three weights each. Multiply and every student gets one number per formula: their row times that column, added up. Three marks need exactly three weights, or the sum makes no sense.",
            remember="(n, d) @ (d, k) gives (n, k). The inner sizes cancel; each entry is a row dotted with a column.",
        ),
        "checks": [
            scenario(
                "You copy a trained PyTorch `nn.Linear(10, 4)` layer into your NumPy inference code. Its weight `W` has shape `(4, 10)`. Your batch `X` is `(32, 10)`, and `X @ W + b` raises `ValueError: matmul: Input operand 1 has a mismatch`. What's the right fix?",
                ["`W.reshape(10, 4)`, so the shapes line up",
                 "`W @ X`, because PyTorch multiplies the other way round",
                 "`X @ W.T + b`: PyTorch stores the weight as (out, in)",
                 "`X.T @ W`, so the inner sizes are both 32"], 2,
                "`nn.Linear` stores `(out_features, in_features)` and computes `x @ W.T + b`. Reshaping to `(10, 4)` gives the right shape but scrambles which weight belongs to which input, so the answers come out silently wrong.",
            ),
            order(
                "Arrange the lines for a tiny two-layer forward pass: 2 samples with 3 features, a hidden layer of 4 units with a ReLU-style clip, then one output per sample.",
                ["import numpy as np",
                 "X = np.arange(6).reshape(2, 3)",
                 "H = X @ np.ones((3, 4))",
                 "H = np.maximum(H - 4, 0)",
                 "out = H @ np.ones((4, 1))",
                 "print(out.ravel().tolist())"],
                "`(2, 3) @ (3, 4)` gives each sample 4 hidden values (3 and 12). The clip makes them 0 and 8, and `(2, 4) @ (4, 1)` adds them up to 0 and 32. Each line needs the one before it.",
                expect="[0.0, 32.0]",
            ),
            review(
                "An AI wrote this to score every product for one user. `U` and `V` are user and product embeddings, each `(100_000, 64)`; `w` is a `(64,)` taste vector. The script dies with a memory error. Why?",
                """
                import numpy as np

                def product_scores(U, V, w):
                    S = U @ V.T          # user-product affinity
                    return S @ (V @ w)   # weight by taste
                """,
                ["Line 4: builds a 100,000 x 100,000 matrix (80 GB of float64); regroup the chain so no n x n matrix is made",
                 "Line 4: matrix multiplication isn't associative, so the chain can't be regrouped",
                 "Line 5: `V @ w` has the wrong shape and should be `w @ V`",
                 "Nothing is wrong; 64 dimensions is too small to cause memory issues"], 0,
                "Because `@` is associative, you can pick the grouping that never creates the huge `(n, n)` product, such as computing the small vectors first. `V @ w` is valid: `(100000, 64) @ (64,)` gives `(100000,)`.",
            ),
        ],
    },
    "ai-math-derivatives": {
        "hook": hook(
            picture="You're walking down a hill in thick fog. You can't see the valley, but your feet feel which way the ground tilts. Step downhill, feel again, repeat. The tilt under your feet is the gradient, your stride is the learning rate, and a stride that's too long jumps you over the valley onto the other slope.",
            remember="The gradient points uphill. Step against it, a little at a time: w = w - lr * grad.",
        ),
        "checks": [
            scenario(
                "You train a 20-layer network with sigmoid activations. After an hour the last layers have learned, but the first layers' weights have barely moved from their starting values. What's the most likely cause?",
                ["The learning rate is too high for the first layers",
                 "Vanishing gradients: backprop multiplies many sigmoid slopes (each at most 0.25), so the signal shrinks to almost nothing; ReLU, better init or residual connections help",
                 "The first layers have fewer weights, so they need more epochs",
                 "The loss function only depends on the last layer"], 1,
                "The chain rule multiplies one local slope per layer. Twenty factors of 0.25 or less make the early gradients tiny. A high learning rate would cause wild jumps, not frozen layers.",
            ),
            fill(
                "One training example: the loss is `(w * x - y) ** 2`. Fill in dL/dw using the chain rule.",
                """
                x, y = 2.0, 10.0
                w = 3.0
                pred = w * x
                grad = ____
                print(grad)
                """,
                ["2 * (pred - y)", "(pred - y) ** 2", "2 * (pred - y) * x", "2 * (pred - y) * w"], 2,
                "Outer slope: `2 * (pred - y)`. Inner slope of `w * x` with respect to `w`: `x`. Multiply them: 2 * -4 * 2 = -16. Forgetting the inner slope gives the gradient with respect to `pred`, not `w`.",
                expect="-16.0",
            ),
            predict(
                """
                def descend(lr, steps=3, x=1.0):
                    for _ in range(steps):
                        x = x - lr * 2 * x      # gradient of x**2 is 2x
                    return round(x, 3)

                print(descend(0.5), descend(1.0), descend(1.1))
                """,
                ["0.0 -1.0 -1.728", "0.125 0.0 -1.728", "0.0 1.0 1.728", "0.125 -1.0 0.0"], 0,
                "Each step multiplies x by `1 - 2 * lr`. With 0.5 that's 0, so it lands on the minimum at once. With 1.0 it's -1, so x bounces between 1 and -1 forever. With 1.1 it's -1.2, so each bounce grows: divergence.",
            ),
        ],
    },
    "ai-math-probability": {
        "hook": hook(
            picture="Conditional probability is zooming in on a crowd. P(umbrella | raining) means: look only at the people out in the rain, then count who carries an umbrella. Flip it to P(raining | umbrella) and you're counting a different crowd: everyone with an umbrella, including people carrying one on a sunny day.",
            remember="P(A | B) is not P(B | A). To flip one into the other, use the prior: Bayes' rule.",
        ),
        "checks": [
            scenario(
                "Your Naive Bayes spam filter gives an obvious scam email a spam probability of exactly 0. The email contains the word 'airdrop', which appeared in many normal emails in training but never in a spam one. What's going on?",
                ["Naive Bayes can't handle words it has seen before",
                 "The prior P(spam) is too low; raise it to 0.5",
                 "P('airdrop' | spam) was estimated as 0, and multiplying by 0 wipes out all other evidence; add Laplace (add-one) smoothing",
                 "The email is too long, so the probabilities underflow to 0"], 2,
                "Naive Bayes multiplies one likelihood per word. A single zero count makes the whole product 0, however spammy the rest is. Smoothing adds a small count to every word so nothing is impossible. Underflow is real for long emails, but it hits both classes and is fixed by adding logs.",
            ),
            order(
                "Arrange the lines to estimate P(pass | came to class) from an attendance log by counting.",
                ["log = [(\"pass\", \"came\"), (\"fail\", \"skipped\"), (\"pass\", \"skipped\"), (\"pass\", \"came\"), (\"fail\", \"came\")]",
                 "came = [r for r in log if r[1] == \"came\"]",
                 "both = [r for r in came if r[0] == \"pass\"]",
                 "p = len(both) / len(came)",
                 "print(round(p, 2))"],
                "Conditioning shrinks the world first: keep only the students who came (3), then count who passed among them (2). Dividing by everyone in the log would give P(pass and came), not P(pass | came).",
                expect="0.67",
            ),
            predict(
                """
                from fractions import Fraction

                def P(event):
                    return Fraction(sum(1 for d in range(1, 7) if event(d)), 6)

                even = lambda d: d % 2 == 0
                low = lambda d: d <= 2
                one_or_three = lambda d: d in (1, 3)
                print(P(lambda d: even(d) and low(d)) == P(even) * P(low),
                      P(lambda d: even(d) and one_or_three(d)) == P(even) * P(one_or_three))
                """,
                ["False False", "True True", "True False", "False True"], 2,
                "'Even' and 'at most 2' overlap only in {2}: 1/6, which equals 1/2 * 1/3, so they're independent. 'Even' and '1 or 3' can't happen together, so P(both) is 0 but the product is 1/6. Mutually exclusive events with non-zero chances are never independent.",
            ),
        ],
    },
    "ai-math-statistics": {
        "hook": hook(
            picture="Ten friends at a chai stall each earn about 40,000 rupees a month. A billionaire sits down at the table. The average income at the table shoots into crores, but the person in the middle still earns 40,000. Standard deviation, the typical distance from the average, explodes too. Mean and std listen to the loudest person; the median doesn't.",
            remember="Outliers drag the mean and std; the median and IQR barely move. Take scaling stats from training data only.",
        ),
        "checks": [
            scenario(
                "An API's response times have mean 180 ms and std 400 ms. The promise to customers is '95% of requests under 600 ms'. A teammate says: 'mean + 2 std is 980 ms, so by the 95% rule we're failing.' What's wrong with that reasoning?",
                ["Nothing; the 68-95-99.7 rule works for any data",
                 "They should use mean + 3 std for a 95% promise",
                 "Latency is right-skewed with a long tail, so the normal-curve rule doesn't apply; measure the 95th percentile directly with `np.percentile(times, 95)`",
                 "Std can't be bigger than the mean, so the numbers must be wrong"], 2,
                "A std larger than the mean is a sign of a skewed, long-tailed distribution, which is normal for latency. The 95% rule only holds for bell-shaped data. The actual 95th percentile answers the promise exactly. Std larger than mean is perfectly possible.",
            ),
            fill(
                "Flag outliers in delivery times with the 1.5 x IQR rule. Fill the mask.",
                """
                import numpy as np
                times = np.array([12, 14, 15, 15, 16, 18, 19, 95])
                q1, q3 = np.percentile(times, [25, 75])
                iqr = q3 - q1
                print(times[____].tolist())
                """,
                ["(times < q1 - 1.5 * iqr) | (times > q3 + 1.5 * iqr)",
                 "(times < q1 - 1.5 * iqr) or (times > q3 + 1.5 * iqr)",
                 "(times < q1) | (times > q3)",
                 "times > q3"], 0,
                "The fences sit 1.5 IQRs beyond the quartiles (9.5 and 23.5 here), so only 95 is flagged. Python's `or` can't combine whole arrays and raises `ValueError`, and plain `q1`/`q3` cut-offs flag a quarter of normal data on each side.",
                expect="[95]",
            ),
            scenario(
                "Two sections took different papers. Riya scored 72 in Section A (mean 60, std 6). Arjun scored 85 in Section B (mean 80, std 10). The college gives one award for the best performance relative to your own section. Who gets it?",
                ["Arjun, because 85 is the higher raw mark",
                 "Arjun, because Section B's larger std makes high marks harder",
                 "It's a tie, since both scored above their section mean",
                 "Riya: her z-score is (72 - 60) / 6 = 2.0, Arjun's is (85 - 80) / 10 = 0.5"], 3,
                "Z-scores put both on the same scale: how many stds above their own section. Riya is 2 stds above, Arjun half of one. A larger std means marks are more spread out, which makes a given gap above the mean less unusual, not more.",
            ),
        ],
    },
    "ai-math-correlation": {
        "hook": hook(
            picture="Pearson r draws the best straight line through a scatter of dots and asks two things: does the line slope up or down, and how tightly do the dots hug it? Dots in a perfect U shape score close to 0, though they clearly follow a rule. And two columns hugging the same line can both be pulled by a third thing nobody measured.",
            remember="r measures straight-line togetherness, from -1 to 1. r near 0 isn't 'unrelated', and high r isn't 'causes'.",
        ),
        "checks": [
            scenario(
                "You're building a churn model for a mobile plan. The feature `days_since_cancel_request` has a correlation of 0.97 with `churned`, and the model hits 99% accuracy on the test set. What should you do first?",
                ["Ship it; a strong correlation means a strong feature",
                 "Drop every other feature, since this one explains almost everything",
                 "Switch to Spearman correlation to confirm the result",
                 "Suspect leakage: this value only exists after the customer has decided to leave, so it won't be known at prediction time. Remove it and retrain"], 3,
                "A near-perfect correlation with the target is a warning sign. Check whether the feature is filled in after the outcome. Spearman would give the same verdict and doesn't address the timing problem.",
            ),
            order(
                "Arrange the lines to compute Pearson's r by hand (covariance divided by both stds) for study hours vs marks.",
                ["import numpy as np",
                 "hours = np.array([1.0, 2.0, 3.0, 4.0, 5.0])",
                 "marks = 48 + 5 * hours + np.array([0.0, -2.0, 1.0, 3.0, -2.0])",
                 "d = np.stack([hours - hours.mean(), marks - marks.mean()])",
                 "cov = (d[0] * d[1]).mean()",
                 "r = cov / (d[0].std() * d[1].std())",
                 "print(round(float(r), 3), round(float(np.corrcoef(hours, marks)[0, 1]), 3))"],
                "Centre both variables, average the products of the deviations to get the covariance, then divide by both stds to remove the units. The hand result matches `np.corrcoef`.",
                expect="0.967 0.967",
            ),
            predict(
                """
                import numpy as np
                x = np.array([1, 2, 3, 4, 5, 50])
                y = np.array([5, 3, 4, 2, 4, 60])
                print(round(float(np.corrcoef(x[:-1], y[:-1])[0, 1]), 2),
                      round(float(np.corrcoef(x, y)[0, 1]), 2))
                """,
                ["-0.42 -0.42", "0.99 0.99", "-0.42 0.99", "-0.42 0.5"], 2,
                "The first five points trend slightly downward. One far-away point at (50, 60) dominates every deviation and drags r to almost 1. Always plot before trusting r; Spearman on ranks would be far less swayed.",
            ),
        ],
    },
}
