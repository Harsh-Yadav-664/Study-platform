from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-model-basics": {
        "hook": hook(
            picture="Training a model is a student working through past papers with the answer key. The questions are the features, the answers are the labels, and the patterns the student picks up are the parameters. How many hours a day and how many papers to do is a plan you set beforehand: hyperparameters. The real exam has questions nobody has seen.",
            remember="Features in, label out. fit learns the parameters, you choose the hyperparameters, and only unseen data shows if it worked.",
        ),
        "checks": [
            scenario(
                "A food delivery startup gives you 2 lakh past orders: distance, restaurant prep time, hour, rain flag and actual delivery minutes. Ops wants two things: (a) the ETA in minutes shown to customers, (b) restaurants grouped into similar types so each group gets its own manager. Nobody has labelled any restaurant type. How do you frame them?",
                ["(a) classification, (b) regression on prep time",
                 "(a) regression, (b) clustering, which is unsupervised",
                 "(a) clustering, (b) classification",
                 "Both are supervised regression on delivery minutes"], 1,
                "ETA is a number you have labels for, so it's regression. The restaurant types have no labels at all, so grouping them is clustering. Calling (a) classification would throw away the minutes and predict buckets instead.",
            ),
            fill(
                "A tiny pass/fail model learns a cut-off mark from past students. `margin` is a setting you pick before training. Fill the blank so it prints `[False, True, True]`.",
                """
                class Threshold:
                    def __init__(self, margin=0):
                        self.margin = margin
                    def fit(self, marks, passed):
                        self.cut_ = min(m for m, p in zip(marks, passed) if p) - self.margin
                        return self
                    def predict(self, marks):
                        return [m >= self.cut_ for m in marks]

                model = Threshold(margin=2)
                ____
                print(model.predict([30, 34, 36]))
                """,
                ["model.predict([35, 42, 28, 50])",
                 "model.margin = 33",
                 "model.fit([35, 42, 28, 50], [1, 1, 0, 1])",
                 "model.fit([35, 42, 28, 50], [0, 0, 1, 0])"], 2,
                "`cut_` is a parameter: it exists only after `fit` sees real labels (35 is the lowest pass, minus a margin of 2 gives 33). Predicting first raises `AttributeError`, changing `margin` only edits a hyperparameter, and flipped labels learn a cut of 26.",
                expect="[False, True, True]",
            ),
            predict(
                """
                import numpy as np

                heights = np.array([150, 162, 171, 180])
                X1 = heights.reshape(-1, 1)
                X2 = heights.reshape(1, -1)
                print(X1.shape, X2.shape, len(X1), len(X2))
                """,
                ["(4, 1) (1, 4) 4 4", "(1, 4) (4, 1) 1 4", "(4, 1) (1, 4) 4 1", "(4,) (4,) 4 4"], 2,
                "`reshape(-1, 1)` makes 4 rows with 1 feature each: four students, the shape `fit` expects. `reshape(1, -1)` is one student with 4 features, a classic mix-up. `len` counts rows, so it's 4 and 1.",
                prompt="Four students' heights are a single feature. What does this print?",
            ),
        ],
    },
    "ai-model-linear-regression": {
        "hook": hook(
            picture="Linear regression is a taxi meter. The fare is a fixed base amount plus a rate per km plus a rate per minute of waiting. Training looks at thousands of old bills and finds the base fare and the rates that make the total squared mismatch with the real bills as small as possible.",
            remember="Prediction = intercept + sum of (weight x feature). Least squares picks the weights with the smallest total squared error.",
        ),
        "checks": [
            scenario(
                "You model monthly electricity bills (in rupees) from `ac_hours` and `fridge_age`. The coefficient on `ac_hours` is 42, so your manager says each AC hour adds about 42 rupees. Then you add `units_kwh` as a feature and the `ac_hours` coefficient drops to 3. What happened?",
                ["Adding any feature always shrinks the others, so the 42 was right",
                 "The model broke; coefficients shouldn't move when features are added",
                 "`units_kwh` has bigger numbers, so it takes weight whether or not it's related",
                 "Each coefficient now means 'with kWh held fixed'; AC hours raise the bill mostly through kWh, so little is left for `ac_hours`"], 3,
                "A coefficient is the effect of one feature with the others held fixed. Once kWh is in the model, an extra AC hour at the same kWh barely changes the bill. Bigger units alone don't steal weight; a related feature does.",
            ),
            order(
                "Arrange the lines so gradient descent learns `y = 3x + 1` and prints `3.0 1.0`.",
                ["import numpy as np",
                 "x = np.array([1.0, 2.0, 3.0, 4.0])",
                 "y = 3 * x + 1",
                 "w, b = 0.0, float(y.mean())",
                 "for _ in range(2000):",
                 "    err = w * x + b - y",
                 "    w, b = w - 0.05 * np.mean(err * x), b - 0.05 * np.mean(err)",
                 "print(round(float(w), 2), round(float(b), 2))"],
                "The error must be computed from the current `w` and `b` before both are stepped against their gradients. Updating both in one line keeps `b`'s step from seeing the already-updated `w`.",
                expect="3.0 1.0",
            ),
            predict(
                """
                import numpy as np

                x = np.array([1.0, 2.0, 3.0])
                y = np.array([2.0, 4.0, 6.0])
                for lam in [0.0, 14.0]:
                    w = (x @ y) / (x @ x + lam)
                    print(round(float(w), 2))
                """,
                ["2.0\n2.0", "2.0\n1.0", "2.0\n0.0", "1.0\n2.0"], 1,
                "With no intercept, Ridge's weight is `x·y / (x·x + λ)` = 28 / (14 + λ). λ = 14 halves it to 1.0. Ridge shrinks toward zero but never reaches it; setting weights to exactly zero is what Lasso does.",
                prompt="A one-feature Ridge with no intercept has `w = (x·y) / (x·x + λ)`. What does this print?",
            ),
        ],
    },
    "ai-model-logistic-regression": {
        "hook": hook(
            picture="Logistic regression is the win predictor on a cricket broadcast. It adds up the evidence (runs needed, balls left, wickets in hand, each with a weight) into one score, then squeezes that score onto a 0-100% dial. A score of zero means 50-50. Big scores push toward 100% but never quite reach it.",
            remember="A linear score, then the sigmoid turns it into a probability. The threshold is your decision, not the model's.",
        ),
        "checks": [
            scenario(
                "Your loan-repayment model trains on a small dataset where one feature, `missed_emis > 2`, perfectly splits repaid from defaulted. Coefficients come out around 300 and every predicted probability is 0.0000 or 1.0000. What's going on?",
                ["The sigmoid overflowed; switch the loss to mean squared error",
                 "The classes are perfectly separable, so log loss keeps falling as the weights grow; regularise more strongly",
                 "`max_iter` is too low; raise it until the weights settle",
                 "The threshold should be moved from 0.5 to 0.9"], 1,
                "When a line separates the classes perfectly, making the weights bigger always lowers log loss, so they run away. Regularisation puts a price on big weights. More iterations would only push them further.",
            ),
            fill(
                "A review classifier gives three raw scores for positive, neutral and negative. Fill the blank so softmax turns them into probabilities that add up to 1.",
                """
                import numpy as np

                z = np.array([2.0, 1.0, 0.0])
                p = np.exp(z) / ____
                print(p.round(3).tolist(), round(float(p.sum()), 3))
                """,
                ["z.sum()", "np.exp(z).max()", "np.exp(z.sum())", "np.exp(z).sum()"], 3,
                "Softmax divides each exponentiated score by the sum of all of them, so the outputs are positive and total 1. Dividing by the max makes the top class exactly 1.0 and the sum bigger than 1.",
                expect="[0.665, 0.245, 0.09] 1.0",
            ),
            review(
                "An AI wrote this to report validation log loss for a churn model. What's wrong?",
                """
                import numpy as np

                def log_loss(y, p):
                    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))

                p = model.predict(X_val)
                print("val log loss:", log_loss(y_val, p))
                """,
                ["Line 4: the leading minus sign makes the loss negative",
                 "Line 4: log loss must use log base 2",
                 "Line 6: `predict` returns 0/1 labels, so one wrong row gives log(0) and the loss is inf; use `predict_proba(X_val)[:, 1]`",
                 "Nothing is wrong"], 2,
                "Log loss is defined on probabilities. Hard 0/1 labels make any mistake cost infinity, and good confident predictions can't be told apart from lucky ones. The minus sign is correct: logs of probabilities are negative.",
            ),
        ],
    },
    "ai-model-knn": {
        "hook": hook(
            picture="k-NN is moving into a new colony and asking the neighbours which internet provider works. You knock on the 5 nearest doors and go with the majority. Nothing was learned in advance; all the work happens when you knock. And if you measure 'nearest' in the wrong units, you end up asking the wrong houses.",
            remember="No training, only memory: predict by the vote of the k closest rows. Scale features, or the biggest units choose the neighbours.",
        ),
        "checks": [
            scenario(
                "You build movie recommendations with k-NN on user rating vectors: 50,000 users by 8,000 movies, with most ratings missing (stored as 0). The 'nearest' users for anyone turn out to share almost no movies. What's the best first fix?",
                ["Set k = 1 so only the single closest user counts",
                 "Retrain the k-NN model nightly so neighbours stay fresh",
                 "In 8,000 sparse dimensions Euclidean distances all look alike; use cosine similarity or reduce dimensions first",
                 "One-hot encode the ratings so each star value becomes a column"], 2,
                "With thousands of mostly-empty dimensions, distances bunch together and the zeros dominate. Cosine similarity compares rating patterns, and reducing dimensions keeps the signal. k-NN has no training to refresh, and k = 1 just follows noise.",
            ),
            order(
                "Arrange the lines so a hand-written 3-NN labels a new customer (6 visits a month, average order 7 hundred rupees) and prints `premium`. Each row is visits, order size, label (1 = premium).",
                ["import numpy as np",
                 "data = np.array([[1, 1, 0], [2, 1, 0], [8, 9, 1], [9, 8, 1], [2, 2, 0]])",
                 "X, y = data[:, :2], data[:, 2]",
                 "d = np.sqrt(((X - [6, 7]) ** 2).sum(axis=1))",
                 "nearest = np.argsort(d)[:3]",
                 "print([\"budget\", \"premium\"][np.bincount(y[nearest]).argmax()])"],
                "Distances come first, then the 3 smallest, then a vote among their labels. Two of the three nearest rows are premium, so the majority wins even though one budget customer is close too.",
                expect="premium",
            ),
            predict(
                """
                import numpy as np

                q = np.array([0, 0])
                A = np.array([3, 3])
                B = np.array([0, 5])
                euclid = lambda p: np.sqrt(((p - q) ** 2).sum())
                manhattan = lambda p: np.abs(p - q).sum()
                for name, dist in [("euclid", euclid), ("manhattan", manhattan)]:
                    print(name, "A" if dist(A) < dist(B) else "B")
                """,
                ["euclid A\nmanhattan B", "euclid A\nmanhattan A", "euclid B\nmanhattan B", "euclid B\nmanhattan A"], 0,
                "Euclidean: A is 4.24 away, B is 5, so A is nearer. Manhattan: A is 3 + 3 = 6, B is 5, so B is nearer. The distance metric can change who the neighbour is, which is why it's a hyperparameter.",
            ),
        ],
    },
    "ai-model-decision-trees": {
        "hook": hook(
            picture="A decision tree is a loan officer's checklist: salary above 40k? existing loans? under 25? Each question splits the pile of applicants into two smaller piles, and the tree picks the question that leaves each pile most one-sided. Keep asking forever and every pile holds one person: memorised, not learned.",
            remember="Split on the question that makes the children purest. Limit the depth, or the tree memorises.",
        ),
        "checks": [
            scenario(
                "You retrain a loan decision tree after removing 5 of 2,000 rows (duplicates). The root split changes from `income` to `age`, and half the tree looks different. The business team asks which version 'tells the truth'. What do you tell them?",
                ["The first tree; the root split is fixed once it's chosen",
                 "Single trees are unstable: small data changes reshape them. Don't read meaning into one tree; use a random forest or a shallow, cross-validated tree",
                 "The new tree, because it saw cleaner data",
                 "Neither; scale the features so the root split stops moving"], 1,
                "Splits are chosen greedily, so a tiny change near the top cascades down. That's high variance, the thing forests fix by averaging. Scaling doesn't affect trees at all.",
            ),
            fill(
                "Fill the blank so the function computes entropy in bits and prints `1.0 0.811`.",
                """
                import numpy as np

                def entropy(counts):
                    p = np.array(counts) / sum(counts)
                    p = p[p > 0]
                    return round(float(-np.sum(p * ____)), 3)

                print(entropy([4, 4]), entropy([6, 2]))
                """,
                ["np.log(p)", "np.log2(p)", "p", "np.log10(p)"], 1,
                "Entropy is `-Σ p log2 p`, so a 50/50 node is exactly 1 bit. Natural log gives the same shape in different units (0.693 for 50/50). Using `p` alone computes a negative of `Σ p²`, which is Gini's ingredient, not entropy.",
                expect="1.0 0.811",
            ),
            predict(
                """
                def gini(a, b):
                    n = a + b
                    return 1 - (a / n) ** 2 - (b / n) ** 2

                parent = gini(10, 10)
                split_A = (10 * gini(8, 2) + 10 * gini(2, 8)) / 20
                split_B = (2 * gini(2, 0) + 18 * gini(8, 10)) / 20
                print(round(parent - split_A, 3), round(parent - split_B, 3))
                """,
                ["0.32 0.494", "0.18 0.5", "0.056 0.18", "0.18 0.056"], 3,
                "Gain is parent impurity minus the size-weighted child impurity. Split A makes two 80/20 children (0.32 each), gain 0.18. Split B has a perfectly pure leaf, but it holds only 2 of 20 emails, so the gain is just 0.056. The tree picks A.",
                prompt="20 emails, 10 spam. Split A sends 8 spam + 2 ham left and the rest right; split B peels off just 2 spam. What does this print?",
            ),
        ],
    },
    "ai-model-random-forests": {
        "hook": hook(
            picture="A random forest is 'ask the audience' done properly. Each tree is a person who studied a random pile of past questions (a bootstrap sample) and, at each step, may only look at a few clues (random features). Each person is unreliable, but they make different mistakes, so the majority vote is solid.",
            remember="Many deep trees on resampled rows and random features, then vote. Averaging cuts variance only when the trees disagree.",
        ),
        "checks": [
            scenario(
                "Your fraud random forest uses `max_features=None`, so every split may look at all features. One feature, `amount`, is very strong. Going from 200 to 1,000 trees barely moves the validation score. What would help?",
                ["Fewer trees, because 1,000 trees overfit",
                 "Drop `amount` so the other features get a chance",
                 "`max_depth=2` so each tree is simpler",
                 "Use `max_features=\"sqrt\"`; now every tree splits on `amount` first and the trees are near-copies, so averaging adds little"], 3,
                "Averaging only cancels errors that differ between trees. With all features available, every tree builds almost the same top splits. Feature subsampling decorrelates them. Extra trees don't overfit, and dropping the best feature throws signal away.",
            ),
            order(
                "Arrange the lines to draw one bootstrap sample of 10,000 rows and print the share of unique rows in the bag and out of it.",
                ["import numpy as np",
                 "rng = np.random.default_rng(42)",
                 "picked = rng.integers(0, 10_000, size=10_000)",
                 "in_bag = np.unique(picked).size",
                 "oob_share = 1 - in_bag / picked.size",
                 "print(round(in_bag / picked.size, 2), round(oob_share, 2))"],
                "Sampling with replacement repeats some rows and misses others. About 63% of rows land in the bag and about 37% are out-of-bag, which is the free validation set a forest uses for `oob_score`.",
                expect="0.63 0.37",
            ),
            review(
                "An AI wrote this to forecast 2026 sales for a store chain with steadily rising demand. What's the main problem?",
                """
                from sklearn.ensemble import RandomForestRegressor

                rf = RandomForestRegressor(n_estimators=300, random_state=0)
                rf.fit(hist[features], hist["units"])      # 2019-2024, features include "year"
                forecast = rf.predict(future_2026[features])
                """,
                ["Line 3: 300 trees will overfit the history",
                 "Line 5: trees can't predict beyond the range of training targets, so the rising trend flattens at 2024 levels",
                 "Line 4: random forests need scaled features",
                 "Nothing is wrong"], 1,
                "Every tree predicts an average of training targets in a leaf, so 2026 lands in the same leaves as 2024. Model the trend separately or use lag/growth features. Scaling doesn't matter to trees, and more trees don't overfit.",
            ),
        ],
    },
    "ai-model-gradient-boosting": {
        "hook": hook(
            picture="Boosting is tutors taking turns on one student. The first teaches the basics. The next looks only at the questions still wrong and fixes a little of that. Each new tutor works on what's left. Stop at the right time, or the later tutors start drilling the student on quirks of this one paper.",
            remember="Each shallow tree fixes a fraction (the learning rate) of what's still wrong. Too many rounds overfit, so stop early.",
        ),
        "checks": [
            scenario(
                "You have 3 million rows of tabular data, several columns with 40% missing values and a few categorical columns. A teammate's `GradientBoostingClassifier` takes 6 hours per run, after imputing everything. What's your move?",
                ["Switch to `HistGradientBoostingClassifier` or LightGBM: they bin features, handle missing values natively and train far faster",
                 "A random forest with 5,000 trees, since it doesn't overfit",
                 "Keep the classic model but set `learning_rate=1.0` to need fewer rounds",
                 "Drop every row with a missing value to shrink the data"], 0,
                "Histogram-based boosting buckets each feature into at most 255 bins, which makes split search much cheaper, and it routes missing values without imputation. A full learning rate overfits, and dropping rows throws away most of the data.",
            ),
            fill(
                "Each boosting round adds a fraction of the remaining error back to the prediction. Fill the blank so after 3 rounds exactly one-eighth of each starting error is left.",
                """
                import numpy as np

                y = np.array([3.0, 5.0, 10.0])
                pred = np.full(3, y.mean())
                for _ in range(3):
                    pred = pred + ____ * (y - pred)
                print((y - pred).tolist())
                """,
                ["0.125", "0.5", "1.0", "0.875"], 1,
                "Each round keeps (1 - lr) of the error, so three rounds leave (1 - lr)³. For one-eighth, 1 - lr = 0.5. Picking 0.125 confuses what's left with the step size; 1.0 wipes the error out in one round (and on real data, memorises noise).",
                expect="[-0.375, -0.125, 0.5]",
            ),
            review(
                "An AI tuned the number of boosting rounds and sent this F1 to the client. What's wrong?",
                """
                model = GradientBoostingClassifier(n_estimators=2000, learning_rate=0.05, max_depth=3)
                model.fit(X_train, y_train)
                test_f1 = [f1_score(y_test, p) for p in model.staged_predict(X_test)]
                best_rounds = int(np.argmax(test_f1)) + 1
                print(f"Best at {best_rounds} rounds, F1 = {max(test_f1):.3f}")
                """,
                ["Line 1: a learning rate of 0.05 is too small to ever converge",
                 "Line 1: depth-3 trees are too weak for boosting",
                 "Line 3: `staged_predict` only works for regressors",
                 "Lines 3-4: the stopping round is chosen on the test set, so the reported F1 is optimistic; choose it on a validation split"], 3,
                "Picking the best of 2,000 rounds by test score is tuning on the test set. Use early stopping on a validation split (`n_iter_no_change`, `validation_fraction`) and report test once. Shallow trees with a small rate is the normal setup.",
            ),
        ],
    },
    "ai-model-svm-naive-bayes": {
        "hook": hook(
            picture="An SVM is an engineer laying the widest possible road between two villages; only the houses right at the road's edge decide where it runs, and those are the support vectors. Naive Bayes is a spam filter that judges each word alone ('lottery' adds suspicion, 'meeting' removes some) and multiplies the evidence, pretending words don't affect each other.",
            remember="SVM: the widest margin, fixed by the edge points. Naive Bayes: multiply per-feature evidence as if independent.",
        ),
        "checks": [
            scenario(
                "Your RBF SVM for classifying machine sensor readings hits 100% training accuracy and 55% on validation. Plotting it shows small islands of 'faulty' drawn around individual training points. Features are scaled. What do you change?",
                ["Raise `C` so the margin is tighter",
                 "Lower `gamma` (and tune it with `C` by cross-validation): each point's influence is too local",
                 "Raise `gamma` so the boundary gets smoother",
                 "Remove feature scaling; RBF works on raw units"], 1,
                "A large `gamma` makes each training point influence only a tiny area, so the model draws a bubble around each one. Lowering it smooths the boundary. Raising `C` would push even harder toward fitting every point.",
            ),
            order(
                "Arrange the lines so a tiny naive Bayes filter scores the message 'free today' and prints `spam 0.8`.",
                ["counts = {\"spam\": 40, \"ham\": 60}",
                 "score = {k: v / sum(counts.values()) for k, v in counts.items()}",
                 "for word, probs in [(\"free\", {\"spam\": 0.30, \"ham\": 0.05}), (\"today\", {\"spam\": 0.10, \"ham\": 0.10})]:",
                 "    for label in score:",
                 "        score[label] *= probs[label]",
                 "print(max(score, key=score.get), round(score[\"spam\"] / sum(score.values()), 3))"],
                "Start from the priors (0.4 and 0.6), multiply in each word's likelihood, then normalise. 'today' is equally likely in both, so it changes nothing; 'free' is six times likelier in spam: 0.012 vs 0.003, which is 80% spam.",
                expect="spam 0.8",
            ),
            predict(
                """
                import numpy as np

                w, b = np.array([1.0, 1.0]), -3.0
                X = np.array([[1, 1], [2, 2], [3, 3], [0, 1], [4, 0]])
                f = X @ w + b
                print(round(float(2 / np.linalg.norm(w)), 3), np.flatnonzero(np.abs(f) == 1).tolist())
                """,
                ["2.0 [0, 1, 4]", "1.414 [2]", "1.414 [0, 1, 4]", "0.707 [0, 1, 3, 4]"], 2,
                "The margin width is `2 / ||w||` = 2 / √2 ≈ 1.414. Points with `|w·x + b| = 1` sit on the margin lines: rows 0, 1 and 4. Row 2 (score 3) and row 3 (score -2) are safely beyond the margin and don't affect the boundary.",
                prompt="A trained linear SVM has `w = [1, 1]` and `b = -3`. Support vectors satisfy `|w·x + b| = 1`. What does this print?",
            ),
        ],
    },
    "ai-model-clustering": {
        "hook": hook(
            picture="k-means is placing k tea stalls on a campus. Every student walks to the nearest stall, then each stall moves to the middle of its crowd, students re-pick, and so on until nobody switches. It works when crowds are round blobs. DBSCAN instead looks for packed spots: any tightly packed crowd is a group, whatever its shape, and loners are noise.",
            remember="k-means: assign to the nearest centre, move the centre to the mean, repeat. DBSCAN: dense regions are clusters, sparse points are noise.",
        ),
        "checks": [
            scenario(
                "You cluster delivery-partner GPS pings in a city. The pings form long curved strips along the ring road and the river front. k-means with k = 4 chops the strips into blobs that cut across them. What fits better?",
                ["Raise `n_init` to 100 so k-means finds the right shapes",
                 "Choose k with the lowest inertia",
                 "DBSCAN with a tuned `eps`: it follows dense regions of any shape and marks stray pings as noise",
                 "Scale latitude and longitude to 0-1 and rerun k-means"], 2,
                "k-means always carves space into regions around centres, so long curves get chopped whatever the start. More restarts only find a better version of the same wrong shape. DBSCAN grows clusters through dense neighbourhoods.",
            ),
            fill(
                "One k-means round on 1-D delivery times (minutes), starting with centres at 1 and 4. Fill the blank so the centres move where k-means moves them.",
                """
                import numpy as np

                X = np.array([[1.0], [2.0], [9.0], [10.0], [11.0]])
                centres = np.array([[1.0], [4.0]])
                labels = np.abs(X - centres.T).argmin(axis=1)
                centres = np.array([X[labels == k].____() for k in range(2)]).reshape(-1, 1)
                print(labels.tolist(), centres.ravel().tolist())
                """,
                ["sum", "max", "min", "mean"], 3,
                "After assigning each point to its nearest centre, k-means moves each centre to the mean of its points: 1.5 and 10. That's what minimises the squared distances. Sum or max would move the centre away from its own points.",
                expect="[0, 0, 1, 1, 1] [1.5, 10.0]",
            ),
            predict(
                """
                import numpy as np

                def silhouette(same, other):
                    a, b = np.mean(same), np.mean(other)
                    return round(float((b - a) / max(a, b)), 2)

                print(silhouette([1, 3], [8, 10]), silhouette([6, 8], [2, 4]))
                """,
                ["0.78 0.57", "0.78 -0.57", "-0.78 0.57", "7.0 -4.0"], 1,
                "`a` is the mean distance to its own cluster, `b` to the nearest other one. The first point is well placed: (9 - 2) / 9. The second is closer to the other cluster than its own, so (3 - 7) / 7 is negative: it's probably in the wrong cluster.",
                prompt="Each call passes one point's distances to its own cluster's points and to the nearest other cluster's points. What does this print?",
            ),
        ],
    },
    "ai-model-pca": {
        "hook": hook(
            picture="PCA is photographing an object from the angle that shows the most. Shoot a cricket bat from the side and you see its length and width; from the end, a thin stick. PCA finds the angle with the most spread first, then the next best at a right angle, so a few photos keep most of the shape.",
            remember="Components are perpendicular directions of most variance. Standardise first, fit on train only, and every component mixes all features.",
        ),
        "checks": [
            scenario(
                "A credit-risk team runs PCA on 60 applicant features, keeps 12 components and trains logistic regression on them. A regulator asks which applicant details drove a rejection. What's the honest answer?",
                ["Each component blends all 60 inputs, so 'component 3 was high' isn't an answer; if explanations are required, model the original features instead",
                 "Name the feature with the largest raw value; that's what component 1 is",
                 "PCA kept the 12 most important original columns, so list those",
                 "The explained variance ratio gives each input's share of the decision"], 0,
                "Components are weighted mixes of every feature, chosen without looking at the label. They aren't a subset of columns, and explained variance describes spread in X, not influence on the decision.",
            ),
            order(
                "Arrange the lines to compute PCA's explained variance ratio by hand for two strongly related features.",
                ["import numpy as np",
                 "X = np.array([[1.0, 3.0], [2.0, 2.0], [3.0, 5.0], [4.0, 6.0]])",
                 "Xc = X - X.mean(axis=0)",
                 "cov = Xc.T @ Xc / (len(X) - 1)",
                 "vals = np.linalg.eigvalsh(cov)[::-1]",
                 "print((vals / vals.sum()).round(3).tolist())"],
                "Centre the data, build the covariance matrix, then take its eigenvalues: each one is the variance along a component. `eigvalsh` returns them smallest first, so reverse it. The two features rise together, so one direction holds about 93% of the variance.",
                expect="[0.933, 0.067]",
            ),
            review(
                "An AI wrote this to summarise employee data in 2 components. What's wrong?",
                """
                from sklearn.decomposition import PCA

                cols = ["salary_inr", "age", "years_experience", "rating_1_to_5"]
                pca = PCA(n_components=2).fit(train[cols])
                print(pca.explained_variance_ratio_)   # [0.99998, 0.00002]
                """,
                ["Line 4: `n_components` must equal the number of columns",
                 "Line 5: the ratios must sum to exactly 1, so PCA failed",
                 "Line 4: features aren't standardised, so salary's huge variance becomes component 1 by itself",
                 "Nothing is wrong"], 2,
                "PCA centres but doesn't scale. Salary varies by lakhs while ratings vary by 1-5, so 'most variance' just means 'salary'. Standardise first. Keeping fewer components than columns is the whole point, so the ratios needn't sum to 1.",
            ),
        ],
    },
}
