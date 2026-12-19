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


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids ("<topic>#c<n>") never move.
from lib import concept  # noqa: E402

_MORE_CHECKS = {
    "ai-math-vectors": [
        scenario("In a shopping app, the user's taste vector dotted with one product's embedding gives -3.2, while most products score between 0 and 5. What does the negative sign tell you?",
                 ["The product is out of stock",
                  "The two vectors point in roughly opposite directions, so this user probably won't like it",
                  "The embedding is broken, since dot products can't be negative",
                  "The product is very popular"], 1,
                 "A dot product's sign shows direction: positive means they lean the same way, negative means opposite, near 0 means unrelated. Negative dot products are normal, not a bug."),
        scenario("You match candidates to jobs using skill-count vectors over [python, sql, design]. A senior has [10, 8, 0] and a junior has [5, 4, 0]. Which measure says they have the same kind of profile?",
                 ["Euclidean distance, since it's about 6.4",
                  "Cosine similarity, since it's 1.0: same direction, different length",
                  "The raw dot product, since it's 82",
                  "None; their vectors differ"], 1,
                 "The senior is the junior's vector doubled, so they point the same way and cosine is exactly 1. Euclidean distance mostly sees the size gap, and a raw dot product grows with length, so neither isolates 'same kind'."),
        predict(
            """
            import numpy as np
            a = np.array([2.0, 0.0])
            b = np.array([0.0, 5.0])
            c = np.array([-1.0, 0.0])
            print(float(a @ b), float(a @ c / (np.linalg.norm(a) * np.linalg.norm(c))))
            """,
            ["0.0 -1.0", "10.0 -1.0", "0.0 1.0", "0.0 -2.0"], 0,
            "`a` and `b` are at right angles, so their dot product is 0. `c` points exactly the other way from `a`, so their cosine is -1, the lowest it can go. The raw dot of `a` and `c` is -2, but dividing by both lengths keeps cosine between -1 and 1."),
        order("Arrange the lines to compute the Euclidean distance between two customers' [orders, returns] vectors. It should print `5.0`.",
              ["import numpy as np",
               "a, b = np.array([1.0, 2.0]), np.array([4.0, 6.0])",
               "diff = a - b",
               "dist = np.sqrt((diff ** 2).sum())",
               "print(float(dist))"],
              "Subtract, square each gap, add, take the square root: sqrt(9 + 16) = 5. That equals `np.linalg.norm(a - b)`. Unlike cosine, distance cares about how far apart the points are, not only their direction.",
              expect="5.0"),
    ],
    "ai-math-matrices": [
        predict(
            """
            import numpy as np
            A = np.array([[1, 2], [0, 1]])
            B = np.array([[1, 0], [3, 1]])
            print((A @ B).tolist(), (B @ A).tolist())
            """,
            ["[[7, 2], [3, 1]] [[1, 2], [3, 7]]",
             "[[7, 2], [3, 1]] [[7, 2], [3, 1]]",
             "[[1, 0], [0, 1]] [[1, 0], [0, 1]]",
             "[[1, 2], [3, 7]] [[7, 2], [3, 1]]"], 0,
            "Each entry is a row of the left matrix dotted with a column of the right one, so swapping the order changes the answer. Matrix multiplication is not commutative, which is why `X @ W` and `W @ X` are different things."),
        scenario("You're writing a 3-class scorer (stay, upgrade, leave) in NumPy for a telecom. A batch has 64 customers with 12 features each, so `X` is `(64, 12)`, and you compute `X @ W + b`. What shapes must `W` and `b` have?",
                 ["`W` (64, 3) and `b` (12,)",
                  "`W` (12, 3) and `b` (3,)",
                  "`W` (3, 12) and `b` (64,)",
                  "`W` (12, 64) and `b` (3,)"], 1,
                 "`(64, 12) @ (12, 3)` gives `(64, 3)`: one score per class for each customer. The bias adds one value per class, so it's `(3,)` and broadcasts down all 64 rows. The weights never depend on the batch size."),
        scenario("Predictions `P = X @ W` come out as `(n, k)`, but the reporting code wants `(k, n)`. A teammate writes `X.T @ W.T` and gets a shape error. What's the correct one-liner?",
                 ["`X.T @ W.T`, after reshaping X",
                  "`W.T @ X.T`, because (XW)^T = W^T X^T",
                  "`W @ X`",
                  "`X @ W.T`"], 1,
                 "Transposing a product reverses the order: (XW)^T = W^T X^T, which is the same as `(X @ W).T`. `X.T @ W.T` keeps the old order, so the inner sizes don't even match."),
        fill("Fill the blank with the identity matrix, so `A @ I` gives back `A` unchanged.",
             r"""
             import numpy as np
             A = np.array([[2, 5], [1, 3]])
             I = ____
             print((A @ I).tolist() == A.tolist(), (A * I).tolist())
             """,
             ["np.eye(2, dtype=int)", "np.ones((2, 2), dtype=int)", "np.zeros((2, 2), dtype=int)"], 0,
             "The identity has 1s on the diagonal and 0s elsewhere, so matrix-multiplying by it changes nothing. Element-wise `*` with it is different: it keeps only the diagonal. A matrix of ones is the identity for `*`, not for `@`.",
             expect="True [[2, 0], [0, 3]]"),
    ],
    "ai-math-derivatives": [
        predict(
            """
            import math
            s = lambda z: 1 / (1 + math.exp(-z))
            ds = lambda z: s(z) * (1 - s(z))
            relu_grad = lambda z: 1 if z > 0 else 0
            print(ds(0), round(ds(6), 4), relu_grad(-2), relu_grad(3))
            """,
            ["0.25 0.0025 0 1", "0.5 0.0025 0 1", "0.25 0.9975 0 1", "0.25 0.0025 1 1"], 0,
            "Sigmoid's slope is `s(1 - s)`: 0.25 at its steepest (z = 0) and almost nothing at z = 6. ReLU's slope is 0 for negative inputs and 1 for positive ones. Tiny sigmoid slopes are why deep sigmoid networks learn slowly."),
        scenario("In your ReLU network, 40% of hidden units output 0 for every training example, and their weights never change no matter how long you train. What's going on?",
                 ["They've reached the best possible weights",
                  "Their inputs are always negative, so ReLU's gradient is 0 and nothing flows back to update them. Try a lower learning rate or leaky ReLU",
                  "The loss function is wrong",
                  "ReLU only works with sigmoid at the output"], 1,
                 "Zero gradient means zero update. A big learning-rate step can push a unit's inputs negative for every example, and then it never recovers ('dead ReLU'). Leaky ReLU keeps a small slope so it can come back."),
        scenario("A rent model predicts rent (in thousand rupees) from `area_sqm` and `distance_km`. At one flat, the gradient is [0.5, -2.0]. What does it tell you?",
                 ["One more square metre adds about 0.5 thousand, holding distance fixed; one more km away cuts about 2 thousand, holding area fixed",
                  "Area matters four times less than distance for every flat",
                  "Rent will fall by 1.5 thousand overall",
                  "The model has reached a minimum"], 0,
                 "Each partial derivative changes one input while the other stays put, and only near this flat. Comparing 0.5 to 2.0 across different units says little about importance, and a nonzero gradient is not a minimum."),
        fill("Estimate the partial derivative of `f` with respect to `x` at (2, 1), holding `y` fixed. The exact answer is `2xy = 4`. Fill the blank.",
             r"""
             def f(x, y):
                 return x ** 2 * y + 3 * y

             h = 1e-5
             x, y = 2.0, 1.0
             dfdx = (f(x + h, y) - f(____, y)) / (2 * h)
             print(round(dfdx, 3))
             """,
             ["x - h", "x", "x + h", "y - h"], 0,
             "A central difference nudges only `x` up and down by `h` and divides by the total gap, 2h. Using `x` alone with a 2h gap gives half the slope, and touching `y` would mix in a different direction.",
             expect="4.0"),
    ],
    "ai-math-probability": [
        scenario("90% of confirmed UPI fraud happens between 11 PM and 5 AM. A manager says: 'So any payment made at night is 90% likely to be fraud.' What's wrong?",
                 ["Nothing, that's what the number means",
                  "It confuses P(night | fraud) with P(fraud | night); since fraud is rare, most night payments are still genuine",
                  "The real number is 10%",
                  "Fraud and time of day are independent"], 1,
                 "90% describes fraud cases. The question is about night payments, which also include lakhs of genuine ones. Bayes' rule needs the base rate of fraud to flip the condition, and with a tiny base rate the answer stays small."),
        scenario("Your spam model was trained on a dataset that was 50% spam. In your company's inbox only 5% of mail is spam. What happens to its spam probabilities in use?",
                 ["Nothing; probabilities don't depend on the data",
                  "They're too low, so more spam gets through",
                  "They're too high, because the model's prior assumes spam is ten times more common than it is; recalibrate or adjust the prior",
                  "They become exactly 5%"], 2,
                 "A classifier's probabilities carry the class balance it was trained on, its prior. With a lower real base rate, true P(spam | email) is lower than the model says, so you get too many false alarms until you adjust."),
        predict(
            """
            p_chai, p_samosa, p_both = 0.4, 0.3, 0.1   # at a canteen counter
            print(round(p_chai + p_samosa - p_both, 2), round(p_both / p_samosa, 3), round(1 - p_chai, 2))
            """,
            ["0.6 0.333 0.6", "0.7 0.333 0.6", "0.6 0.25 0.6", "0.6 0.333 0.4"], 0,
            "P(chai or samosa) adds both and subtracts the overlap once: 0.6. P(chai | samosa) = 0.1 / 0.3 = 0.333. Not buying chai is the complement, 0.6. Forgetting to subtract the overlap gives 0.7."),
        fill("Out of 200 orders, 80 used a coupon, 50 arrived late and 20 did both. Fill the blank to test whether coupon use and lateness are independent.",
             r"""
             n, coupon, late, both = 200, 80, 50, 20
             independent = ____
             print(independent)
             """,
             ["both / n == (coupon / n) * (late / n)",
              "both / n == coupon / n + late / n",
              "both == coupon * late",
              "both / coupon == late / coupon"], 0,
             "Independent means P(A and B) = P(A) x P(B): 0.1 = 0.4 x 0.25, so yes. Adding the probabilities is the OR rule's start, not a test of independence, and raw counts can't be multiplied without dividing by n.",
             expect="True"),
    ],
    "ai-math-statistics": [
        scenario("A startup's 20 employees have a mean salary of ₹28 lakh and a median of ₹9 lakh. A job candidate asks what a typical employee earns. What do you tell them?",
                 ["₹28 lakh, the mean is the true average",
                  "About ₹9 lakh: the median. A few very high salaries pull the mean up",
                  "₹18.5 lakh, the midpoint of the two",
                  "It can't be known without the standard deviation"], 1,
                 "When a few values are huge, the mean chases them and stops describing a typical person. The median is the middle salary, so half earn less and half more."),
        scenario("For the same column, `np.std(x)` gives 4.90 and pandas `df['x'].std()` gives 5.16. A teammate thinks one library has a bug. What's the real reason?",
                 ["pandas skips the first row",
                  "NumPy defaults to the population formula (ddof=0) and pandas to the sample formula (ddof=1)",
                  "NumPy rounds floats differently",
                  "pandas includes missing values as 0"], 1,
                 "Dividing by n - 1 instead of n gives a slightly bigger std, and the two libraries pick different defaults. Pass `ddof` explicitly when numbers must match."),
        predict(
            """
            import numpy as np
            x = np.array([10, 20, 30, 40, 50, 60, 70, 80, 90])
            q1, med, q3 = np.percentile(x, [25, 50, 75])
            print(float(q1), float(med), float(q3 - q1))
            """,
            ["30.0 50.0 40.0", "25.0 50.0 50.0", "30.0 50.0 70.0", "20.0 50.0 60.0"], 0,
            "Q1 is the value a quarter of the way through the sorted data (30), the median is the middle (50), and the IQR is Q3 minus Q1: 70 - 30 = 40. The IQR covers the middle half and ignores the extremes."),
        order("Arrange the lines to turn a test mark into a z-score using the training mean and std only. It should print `2.449`.",
              ["import numpy as np",
               "train = np.array([50.0, 60.0, 70.0])",
               "mu, sd = train.mean(), train.std()",
               "test_z = (np.array([80.0]) - mu) / sd",
               "print(round(float(test_z[0]), 3))"],
              "The mean (60) and std (about 8.165) come from the training marks, then the test mark is shifted and scaled with them: (80 - 60) / 8.165 = 2.449. Computing the mean and std after adding the test mark would leak it into the scaling.",
              expect="2.449"),
    ],
    "ai-math-hypothesis-testing": [
        predict(
            """
            import math
            sd = 12.0
            print([sd / math.sqrt(n) for n in [36, 144, 576]])
            """,
            ["[2.0, 1.0, 0.5]", "[2.0, 0.5, 0.125]", "[0.333, 0.083, 0.021]", "[12.0, 12.0, 12.0]"], 0,
            "Standard error is std / sqrt(n). Each step has four times the data, so the error only halves. To halve your uncertainty you need four times the users, which is why A/B tests get expensive."),
        scenario("An A/B test on 50 lakh users shows the new checkout button lifts conversion from 3.000% to 3.004%, with p = 0.001. Keeping it costs two developers for a month. What do you report?",
                 ["Ship it: p = 0.001 proves it matters",
                  "It's statistically significant but the effect is tiny; report the lift with its confidence interval and weigh it against the cost",
                  "Discard it, since a big sample always gives small p-values",
                  "Rerun until p is even smaller"], 1,
                 "With huge samples even trivial differences become 'significant'. The p-value says the effect is probably not zero; the interval says how big it is, and that size is what decides whether it's worth paying for."),
        scenario("A test of a new onboarding flow with 400 users per group gives p = 0.4. The product manager writes 'the new flow has no effect'. What's the problem?",
                 ["Nothing; p > 0.05 proves no effect",
                  "A high p-value only means the test didn't find an effect; with 400 users it may lack the power to see a realistic one. Plan sample size up front",
                  "The p-value should be doubled",
                  "They should switch to a chi-square test until p < 0.05"], 1,
                 "Absence of evidence isn't evidence of absence. A small test has low power, so a real effect can easily hide (a type II error). Changing tests until one gives p < 0.05 is p-hacking."),
        concept("The 95% confidence interval for mean delivery time is 31.2 to 33.0 minutes. Which statement is correct?",
                ["95% of deliveries take between 31.2 and 33.0 minutes",
                 "If we repeated the sampling many times, about 95% of intervals built this way would contain the true mean",
                 "There's a 95% chance the sample mean is in this range",
                 "The true mean is 32.1 for sure"], 1,
                "The interval is about the average, not individual deliveries, which spread much wider. The '95%' describes how often the method catches the true mean, which is fixed; the interval is what wobbles."),
        scenario("To test a new app version, the team gives it to users who signed up for the beta programme and compares them with everyone else. The beta group spends 30% more. What's wrong with the test?",
                 ["Nothing; 30% is a big lift",
                  "Users chose themselves; beta volunteers are more engaged anyway. Randomly assign users to versions",
                  "The sample is too large",
                  "They should have used a t-test instead"], 1,
                 "Without random assignment, the groups differ before the test even starts, so the lift can't be credited to the new version. Randomising makes the groups alike in everything except the change."),
    ],
    "ai-math-correlation": [
        predict(
            """
            import numpy as np
            h_m = np.array([1.5, 1.6, 1.7, 1.8])      # height in metres
            w = np.array([50, 56, 62, 70])            # weight in kg
            h_cm = h_m * 100
            ratio = np.cov(h_cm, w)[0, 1] / np.cov(h_m, w)[0, 1]
            same_r = round(float(np.corrcoef(h_cm, w)[0, 1]), 6) == round(float(np.corrcoef(h_m, w)[0, 1]), 6)
            print(round(float(ratio), 1), same_r)
            """,
            ["100.0 True", "1.0 True", "100.0 False", "0.01 True"], 0,
            "Changing metres to centimetres multiplies the covariance by 100, because covariance carries the units. Pearson r divides by both stds, so the units cancel and r stays the same. That's why r, not covariance, is used to compare strengths."),
        scenario("On a food app, a user's rating rises steeply with their first few orders, then flattens, and a handful of power users have 5,000+ orders. Which correlation do you report for orders vs rating?",
                 ["Pearson, because it's the default",
                  "Spearman: it measures any steadily rising relationship and isn't thrown off by the extreme users",
                  "Covariance, because it keeps the units",
                  "No correlation can be computed for curved data"], 1,
                 "Spearman works on ranks, so a curve that always rises still scores near 1 and huge values count only as 'the biggest rank'. Pearson looks for a straight line and gets dragged around by the power users."),
        scenario("In hospital records, patients who received a strong antibiotic had a higher death rate (r = 0.3). A junior analyst concludes the antibiotic is harmful. What's the most likely explanation?",
                 ["The antibiotic kills patients",
                  "A confounder: sicker patients were more likely to get the strong drug, and sickness also raises death risk",
                  "r = 0.3 is too small to mean anything",
                  "Deaths cause antibiotic use"], 1,
                 "Illness severity drives both who gets the drug and who dies. Correlation can't separate the two; you'd need to compare similar patients or run a trial."),
        scenario("A house-price linear regression includes both `area_sqft` and `area_sqm` (r = 1.0 between them). Each retrain gives wildly different coefficients for the two, sometimes with opposite signs. What do you do?",
                 ["Keep both; more features is better",
                  "Drop one: perfectly correlated features carry the same information and make individual coefficients unstable",
                  "Multiply both by 10",
                  "Switch to a bigger dataset with the same columns"], 1,
                 "When two features move together exactly, the model can shift weight between them freely, so their separate coefficients mean nothing. A correlation matrix catches this before training."),
        fill("Spearman correlation is Pearson correlation on ranks. Fill the blank to compute it by hand for study hours vs marks.",
             r"""
             import pandas as pd
             hours = pd.Series([1, 2, 3, 4, 10])
             marks = pd.Series([20, 45, 60, 70, 72])
             r_s = hours.rank().corr(____)
             print(round(float(r_s), 3))
             """,
             ["marks.rank()", "marks", "hours", "marks.rank(ascending=False)"], 0,
             "Both sides must be ranks. Marks rise every time hours rise, so the ranks line up perfectly and Spearman is 1.0, even though the relationship is curved. Ranking only one side mixes ranks with raw values and gives less than 1.",
             expect="1.0"),
    ],
}

for _tid, _checks in _MORE_CHECKS.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)
