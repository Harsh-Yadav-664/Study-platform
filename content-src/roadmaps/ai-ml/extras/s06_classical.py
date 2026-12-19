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


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids ("<topic>#c<n>") never move.

_MORE_CHECKS = {
    "ai-model-basics": [
        predict(
            """
            from sklearn.preprocessing import StandardScaler
            sc = StandardScaler()
            before = hasattr(sc, "mean_")
            sc.fit([[2.0], [4.0]])
            print(before, hasattr(sc, "mean_"), sc.mean_.tolist())
            """,
            ["False True [3.0]", "True True [3.0]", "False False [3.0]", "False True [2.0, 4.0]"], 0,
            "In scikit-learn, anything learned from data gets a trailing underscore and only exists after `fit`. Checking for it is a quick way to tell a fitted object from an unfitted one."),
        scenario("An interview take-home gives house listings with a column `sold_within_30_days` (yes/no). A candidate trains `LinearRegression` on it as 0/1 and reports R². What should they have done?",
                 ["Nothing; regression works on 0/1",
                  "Treated it as classification: use a classifier like logistic regression and report precision, recall or AUC",
                  "Clustered the listings first",
                  "Predicted the house price instead"], 1,
                 "A yes/no target is a classification problem. Linear regression can predict -0.3 or 1.4, which aren't valid answers, and R² says little about how well yes and no are separated."),
        scenario("A teammate picks a decision tree's `max_depth` by trying depths 2 to 30 and keeping the one with the highest training accuracy. They choose 30, at 100%. What's wrong?",
                 ["Nothing; 100% is ideal",
                  "Training accuracy rewards memorising. Choose depth by validation or CV score, data the model didn't train on",
                  "They should have used depth 1",
                  "max_depth is learned by fit, so it can't be chosen"], 1,
                 "`max_depth` is a hyperparameter, and the deepest tree always fits training data best. What you care about is performance on unseen rows."),
        fill("`alpha` is a hyperparameter you set before training; the slope is a parameter `fit` learns. Fill the `alpha` that makes the learned slope exactly 1.0 on this data.",
             r"""
             from sklearn.linear_model import Ridge
             m = Ridge(alpha=____).fit([[1], [2], [3]], [2, 4, 6])
             print(round(float(m.coef_[0]), 2))
             """,
             ["2", "0", "1", "10"], 0,
             "Without a penalty the slope would be 2. Ridge shrinks it to 4 / (2 + alpha) here, so alpha = 2 halves it. The data didn't choose alpha; you did, and it changed what the model learned.",
             expect="1.0"),
    ],
    "ai-model-linear-regression": [
        predict(
            """
            import numpy as np
            from sklearn.linear_model import LinearRegression
            X = np.array([[1, 0], [0, 1], [1, 1], [2, 1]])
            y = 3 * X[:, 0] + 2 * X[:, 1] + 5
            m = LinearRegression().fit(X, y)
            print(m.coef_.round(2).tolist(), round(float(m.intercept_), 2))
            """,
            ["[3.0, 2.0] 5.0", "[5.0, 3.0] 2.0", "[3.0, 2.0] 0.0", "[2.5, 2.5] 5.0"], 0,
            "With no noise, least squares recovers the exact weights and intercept the data was built from. Each coefficient is the change in y for one unit of that feature, holding the other fixed."),
        scenario("In a flat-price model with both `area_sqft` and `bedrooms`, the bedrooms coefficient comes out negative. A manager says, 'So bedrooms lower the price?' What's the better reading?",
                 ["Yes, buyers dislike bedrooms",
                  "Holding area fixed, one more bedroom means smaller rooms, which lowers the price. The coefficient is about that, not bedrooms alone",
                  "The model is broken; coefficients can't be negative",
                  "Bedrooms should be dropped"], 1,
                 "Each coefficient is read with the other features held constant. Bedrooms on their own go up with price, because bigger flats have more, but at the same area extra bedrooms cut room size."),
        scenario("You have 200 features for predicting crop yield and suspect only about 10 really matter. You want a linear model that keeps only those. What fits?",
                 ["Plain LinearRegression",
                  "Lasso, whose L1 penalty pushes many coefficients exactly to zero",
                  "Ridge, which removes weak features",
                  "Add more features to balance it"], 1,
                 "Lasso can set coefficients to exactly 0, so it selects features. Ridge shrinks all coefficients but rarely to zero, so it keeps everything."),
        scenario("A residual plot for a house-price regression shows a funnel: errors are small for cheap houses and huge for expensive ones. What does it suggest?",
                 ["The model is perfect",
                  "Error variance isn't constant; modelling log(price) often fixes it",
                  "There's a data leak",
                  "You need more cheap houses"], 1,
                 "Linear regression assumes errors are about the same size everywhere. Prices vary in percentages, so predicting the log makes errors similar in relative terms."),
        fill("Least squares picks the weights that make this number smallest. Fill the blank to compute the mean squared error.",
             r"""
             import numpy as np
             y = np.array([3.0, 5.0, 7.0, 9.0])
             pred = np.array([2.0, 5.0, 9.0, 9.0])
             print(float(____))
             """,
             ["np.mean((y - pred) ** 2)", "np.mean(y - pred)", "np.mean(np.abs(y - pred))", "np.sum((y - pred) ** 2)"], 0,
             "Square each error, then average: (1 + 0 + 4 + 0) / 4 = 1.25. The plain mean of errors lets +1 and -2 cancel out, and the absolute version is MAE, a different loss.",
             expect="1.25"),
    ],
    "ai-model-logistic-regression": [
        predict(
            """
            import math
            w, b = 2.0, -6.0
            p = lambda x: 1 / (1 + math.exp(-(w * x + b)))
            print([round(p(x), 2) for x in [2, 3, 4]], [int(p(x) >= 0.5) for x in [2, 3, 4]])
            """,
            ["[0.12, 0.5, 0.88] [0, 1, 1]", "[0.12, 0.5, 0.88] [0, 0, 1]", "[0.27, 0.5, 0.73] [0, 1, 1]", "[0.0, 0.5, 1.0] [0, 1, 1]"], 0,
            "The score `2x - 6` is 0 at x = 3, where the sigmoid gives exactly 0.5. That point is the decision boundary: below it class 0, at or above it class 1."),
        scenario("A bank's loan-default logistic regression uses the default 0.5 threshold. Missing a defaulter costs about ten times more than wrongly rejecting a good customer. What do you change?",
                 ["Retrain with more iterations",
                  "Use `predict_proba` and a lower threshold, chosen on validation data to balance the two costs",
                  "Switch to linear regression",
                  "Raise the threshold to 0.9"], 1,
                 "`predict` always uses 0.5. With unequal costs you want to flag more risky borrowers, so you set the threshold yourself from the probabilities."),
        scenario("Telecom customers churn if their usage is very low or very high. Logistic regression on `usage` alone performs barely better than guessing. Why?",
                 ["Logistic regression can't handle churn",
                  "Its decision boundary is linear in the features, so one cut on usage can't capture 'too low or too high'. Add a squared term or use a tree model",
                  "The threshold must be 0.3",
                  "It needs more regularisation"], 1,
                 "With one feature, a linear boundary is a single cut point. A U-shaped pattern needs a feature like usage² or a model that can make two cuts."),
        fill("`predict_proba` returns one column per class, ordered as `classes_ = [0, 1]`. Fill the blank to turn the probability of class 1 into labels.",
             r"""
             import numpy as np
             proba = np.array([[0.7, 0.3], [0.2, 0.8], [0.45, 0.55]])
             labels = (proba[:, ____] >= 0.5).astype(int)
             print(labels.tolist())
             """,
             ["1", "0", ":"], 0,
             "Column 1 holds P(class 1). Using column 0 flips every label, a common bug when someone assumes the first column is the 'positive' one.",
             expect="[0, 1, 1]"),
    ],
    "ai-model-knn": [
        predict(
            """
            import numpy as np
            from sklearn.neighbors import KNeighborsClassifier
            X = np.array([[0], [1], [2], [3], [4], [10], [11], [12]])
            y = np.array([0, 0, 0, 1, 0, 1, 1, 1])
            print([int(KNeighborsClassifier(n_neighbors=k).fit(X, y).predict([[3.2]])[0]) for k in [1, 5]])
            """,
            ["[1, 0]", "[0, 1]", "[1, 1]", "[0, 0]"], 0,
            "With k = 1 the answer copies the single closest point (3, an odd one out labelled 1). With k = 5 the neighbours 3, 4, 2, 1 and 0 vote, and 0 wins. Small k follows noise; larger k smooths it."),
        scenario("For a k-NN churn model, k = 1 gives 100% training accuracy and 71% on validation; k = 200 gives about 60% on both. What do you do?",
                 ["Pick k = 1, best on training",
                  "k = 1 overfits and k = 200 underfits. Try values in between with cross-validation and pick the best validation score",
                  "Pick k = 200, because the scores match",
                  "k doesn't matter once features are scaled"], 1,
                 "Tiny k memorises, huge k averages everything into the majority class. The right k is found on data the model didn't train on."),
        scenario("Your binary spam classifier uses k = 4, and some emails get 2 'spam' and 2 'ham' votes. What's the simple fix?",
                 ["Use an odd k such as 3 or 5, or weight votes by distance",
                  "Always break ties as spam",
                  "Use k = 2",
                  "Remove duplicate emails"], 0,
                 "With two classes, an odd k can't tie. Distance weighting also settles ties by trusting closer neighbours more."),
        scenario("k-NN on 2,000 one-hot and TF-IDF features gives poor accuracy, and the distances from a query to all rows are almost equal. What's going on?",
                 ["k is too small",
                  "The curse of dimensionality: in very high dimensions everything is roughly equally far away. Reduce dimensions (for example PCA) or use another model",
                  "The data needs more rows only",
                  "Manhattan distance would fix it"], 1,
                 "As dimensions grow, the nearest and farthest points end up at similar distances, so 'nearest' stops meaning much. Fewer, more meaningful dimensions help k-NN."),
        fill("Customers are [age, income]. Fill the blank so both the training rows and the query are scaled the same way before finding the nearest neighbour.",
             r"""
             import numpy as np
             X = np.array([[25, 300000], [26, 900000], [60, 310000]], dtype=float)
             q = np.array([27, 320000.0])
             mu, sd = X.mean(axis=0), X.std(axis=0)
             Xs, qs = ____
             print(int(np.argmin(((Xs - qs) ** 2).sum(axis=1))))
             """,
             ["(X - mu) / sd, (q - mu) / sd", "X, q", "(X - mu) / sd, q"], 0,
             "Scaled with the training mean and std, the 27-year-old matches the 25-year-old with a similar income (row 0). Unscaled, income gaps swamp age and row 2, a 60-year-old, wins. Scaling only the training rows compares apples with oranges.",
             expect="0"),
    ],
    "ai-model-decision-trees": [
        predict(
            """
            from sklearn.tree import DecisionTreeRegressor
            X = [[1], [2], [3], [10], [11], [12]]
            y = [5, 6, 7, 50, 52, 54]
            t = DecisionTreeRegressor(max_depth=1).fit(X, y)
            print(t.predict([[0], [100]]).tolist(), t.tree_.threshold[0])
            """,
            ["[6.0, 52.0] 6.5", "[5.0, 54.0] 6.5", "[6.0, 52.0] 3.0", "[-10.0, 200.0] 6.5"], 0,
            "One split at the midpoint 6.5 gives two leaves, and a regression tree predicts each leaf's mean. Inputs far outside the data still get the edge leaf's mean, so trees never extrapolate."),
        scenario("A readmission decision tree trained with default settings has many leaves holding just one patient, and validation recall is poor. What do you change?",
                 ["Nothing; detailed leaves are more accurate",
                  "Limit growth with `max_depth` or `min_samples_leaf`, tuned with cross-validation",
                  "Scale the features",
                  "Switch from Gini to entropy"], 1,
                 "Single-patient leaves are memorised rows. Requiring more patients per leaf or a shallower tree forces it to learn patterns that repeat."),
        scenario("A bank's regulator wants every loan decision explained as a short set of plain rules. Which model fits best?",
                 ["A shallow decision tree, whose path from root to leaf reads as if/else rules",
                  "A 500-tree random forest",
                  "An RBF SVM",
                  "A deep neural network"], 0,
                 "A shallow tree is a flowchart anyone can follow. Ensembles and kernel models may score higher but can't be read as a few rules."),
        scenario("A teammate spends a week comparing `criterion='gini'` and `criterion='entropy'` on a churn tree. What do you suggest?",
                 ["Keep going; it's the most important setting",
                  "They usually give very similar trees. Time is better spent on depth, leaf size and features",
                  "Entropy is always better",
                  "Gini only works for two classes"], 1,
                 "Both measure how mixed a node is, and they almost always pick similar splits. How far the tree grows matters much more."),
        order("Arrange the lines into a hand-written decision tree that checks missed EMIs first. It should print `approve reject`.",
              ["def decide(income, missed_emis):",
               "    if missed_emis > 2:",
               "        return 'reject'",
               "    if income < 30000:",
               "        return 'review'",
               "    return 'approve'",
               "print(decide(50000, 0), decide(20000, 3))"],
              "A tree is nested if/else on one feature at a time. The root split (missed EMIs) is checked first, so the second applicant is rejected before income is even looked at.",
              expect="approve reject"),
    ],
    "ai-model-random-forests": [
        predict(
            """
            import numpy as np
            rng = np.random.default_rng(0)
            single = rng.normal(0, 1, size=10000)
            avg25 = rng.normal(0, 1, size=(10000, 25)).mean(axis=1)
            print(round(float(single.std()), 1), round(float(avg25.std()), 1))
            """,
            ["1.0 0.2", "1.0 1.0", "1.0 0.04", "0.2 1.0"], 0,
            "Averaging 25 independent noisy guesses cuts the spread by sqrt(25) = 5. That's why bagging works, and also why it helps less when trees are similar: correlated guesses don't cancel out."),
        scenario("A teammate keeps a random forest at 50 trees 'so it doesn't overfit'. What do you tell them?",
                 ["Right, more trees always overfit",
                  "Adding trees doesn't make a forest overfit; the score levels off. More trees only cost time",
                  "Use 5 trees instead",
                  "Trees should equal the number of features"], 1,
                 "Each extra tree is one more vote in an average, so the result settles rather than overfits. Overfitting is controlled by tree settings and data, not tree count."),
        scenario("You have only 800 labelled rows and want a quick, honest estimate of a random forest's accuracy without carving out a validation set. What can you use?",
                 ["Training accuracy",
                  "The out-of-bag score (`oob_score=True`): each tree is tested on the rows its bootstrap sample left out",
                  "Accuracy on the bootstrap samples",
                  "Feature importances"], 1,
                 "About a third of rows are left out of each tree's sample. Scoring each row only with trees that never saw it gives a free validation estimate."),
        scenario("A house-price forest shows low permutation importance for both `area_sqft` and `num_rooms`, yet dropping both makes the model much worse. Why?",
                 ["Permutation importance is broken",
                  "The two are strongly correlated: shuffle one and the forest uses the other, so each looks unimportant alone. Permute them together",
                  "Area should be scaled",
                  "The forest has too few trees"], 1,
                 "Correlated features cover for each other, splitting the credit. Grouping them, or checking the correlation first, gives a fair picture."),
        fill("Five trees vote on three customers (1 = churn). Fill the blank so the forest returns the majority vote.",
             r"""
             import numpy as np
             votes = np.array([[1, 0, 1], [1, 1, 0], [0, 0, 1], [1, 0, 0], [1, 1, 1]])   # 5 trees x 3 customers
             print((votes.____(axis=0) > 0.5).astype(int).tolist())
             """,
             ["mean", "sum", "max", "min"], 0,
             "The share of trees voting churn is the column mean: 0.8, 0.4, 0.6. Above half means churn. `sum` counts votes but compared with 0.5 it flags anyone with a single vote.",
             expect="[1, 0, 1]"),
    ],
    "ai-model-gradient-boosting": [
        predict(
            """
            import numpy as np

            def boost(lr, rounds):
                y = np.array([10.0, 20.0, 30.0])
                pred = np.zeros(3)
                for _ in range(rounds):
                    pred = pred + lr * (y - pred)
                return pred.round(1).tolist()

            print(boost(1.0, 1), boost(0.1, 10))
            """,
            ["[10.0, 20.0, 30.0] [6.5, 13.0, 19.5]",
             "[10.0, 20.0, 30.0] [10.0, 20.0, 30.0]",
             "[1.0, 2.0, 3.0] [6.5, 13.0, 19.5]",
             "[10.0, 20.0, 30.0] [1.0, 2.0, 3.0]"], 0,
            "With learning rate 1 one round fixes all the error at once, which also fits any noise. With 0.1 each round fixes only 10% of what's left, so 10 rounds reach about 65%. Smaller steps need more trees but usually generalise better."),
        scenario("Your labels are noisy (many mislabelled rows) and you have almost no time to tune. Random forest or gradient boosting?",
                 ["Gradient boosting with 5,000 rounds and no early stopping",
                  "A random forest is the safer default: it averages away noise and works well with little tuning",
                  "Neither works on noisy labels",
                  "Gradient boosting with learning rate 1.0"], 1,
                 "Boosting keeps chasing remaining errors, including the wrong labels, unless you tune rounds and use early stopping. Forests reduce variance by averaging and are forgiving out of the box."),
        scenario("A teammate sets `max_depth=20` for each tree in a gradient boosting model, and validation loss starts rising after a few rounds. What's the usual practice?",
                 ["Deeper trees are always better in boosting",
                  "Boosting works best with shallow trees (depth 3 to 8, or a leaf limit); each tree only needs to correct part of the error",
                  "Use depth 1 with learning rate 1.0",
                  "Remove the learning rate"], 1,
                 "Boosting builds a strong model from many weak learners. Very deep trees each fit the data closely, so the ensemble overfits in a few rounds."),
        scenario("A random forest trains in 2 minutes on 32 cores; a gradient boosting model with the same number of trees takes 40 minutes. Why can't boosting use the cores the same way?",
                 ["Boosting code is badly written",
                  "Each boosting tree is fitted to the errors left by the previous ones, so trees are built one after another. Forest trees are independent and train in parallel",
                  "Boosting trees are always deeper",
                  "Boosting needs a GPU"], 1,
                 "Libraries can parallelise work inside each tree, but the trees themselves form a sequence. Forest trees can all be grown at once."),
        fill("For squared error, the next boosting tree is fit to the negative gradient. Fill the blank so it equals the residual `y - pred`.",
             r"""
             import numpy as np
             y = np.array([3.0, 8.0])
             pred = np.array([5.0, 5.0])
             grad = 2 * (pred - y)        # gradient of (pred - y)**2 with respect to pred
             target_for_next_tree = ____
             print(target_for_next_tree.tolist())
             """,
             ["-grad / 2", "grad", "grad / 2", "y"], 0,
             "The negative gradient points the way that reduces the loss. Dropping the constant 2, it's exactly `y - pred`: [-2.0, 3.0]. That's why boosting is described as fitting residuals.",
             expect="[-2.0, 3.0]"),
    ],
    "ai-model-svm-naive-bayes": [
        predict(
            """
            import numpy as np
            from sklearn.naive_bayes import MultinomialNB
            X = np.array([[2, 0], [3, 0], [0, 2], [0, 3]])   # counts of ["free", "meeting"]
            y = ["spam", "spam", "ham", "ham"]
            nb = MultinomialNB(alpha=1.0).fit(X, y)
            print(nb.predict([[1, 0], [0, 1]]).tolist(), round(float(nb.predict_proba([[0, 0]])[0, 0]), 2))
            """,
            ["['spam', 'ham'] 0.5", "['ham', 'spam'] 0.5", "['spam', 'ham'] 0.0", "['spam', 'spam'] 0.5"], 0,
            "'free' appears only in spam and 'meeting' only in ham. A message with no known words has no evidence either way, so the answer falls back to the prior: 2 of 4 training messages, 0.5."),
        scenario("You classify SMS messages using only whether each of 1,000 keywords appears or not (yes/no), not how often. Which naive Bayes fits?",
                 ["GaussianNB", "BernoulliNB", "MultinomialNB with negative counts", "None; NB needs counts"], 1,
                 "Bernoulli NB models present/absent features, and it also counts a missing keyword as evidence. Gaussian NB is for continuous measurements like sensor readings."),
        scenario("An RBF SVC on 20 lakh rows has been training for two days. What do you do?",
                 ["Wait; it will finish soon",
                  "Kernel SVMs scale badly with rows. Use a linear SVM (LinearSVC or SGDClassifier), sample the data, or switch to gradient boosting",
                  "Increase C",
                  "Add more features"], 1,
                 "Training time for kernel SVMs grows roughly with the square of the rows or worse. Linear models and boosting handle millions of rows comfortably."),
        scenario("Your naive Bayes spam filter gives 0.99999 spam probability to an email that repeats 'free' 50 times. Can you trust that number as a real probability?",
                 ["Yes; it's exactly right",
                  "Not really: NB treats each word as independent evidence, so repeated or related words pile up and probabilities become overconfident, though the ranking is often still useful",
                  "No, NB can't give probabilities",
                  "Yes, as long as smoothing is on"], 1,
                 "The 'naive' independence assumption double-counts related evidence. Use NB for its ranking, and calibrate if you need honest probabilities."),
        fill("The word 'airdrop' never appeared in the spam training emails. Fill the blank so Laplace smoothing keeps its probability above zero.",
             r"""
             count_in_spam, total_spam_words, vocab_size = 0, 100, 50
             p = (count_in_spam + ____) / (total_spam_words + vocab_size)
             print(round(p, 4))
             """,
             ["1", "0", "vocab_size", "-1"], 0,
             "Add 1 to every word's count and the vocabulary size to the total. An unseen word then gets a small probability instead of 0, which would otherwise wipe out the whole spam score.",
             expect="0.0067"),
    ],
    "ai-model-clustering": [
        predict(
            """
            from sklearn.metrics import adjusted_rand_score
            a = [0, 0, 1, 1]
            b = [1, 1, 0, 0]
            print(adjusted_rand_score(a, b), sum(x == y for x, y in zip(a, b)))
            """,
            ["1.0 0", "0.0 0", "-1.0 0", "1.0 4"], 0,
            "Both runs found the same two groups; only the names 0 and 1 swapped. Cluster labels are arbitrary ids, so compare clusterings with a score like adjusted Rand, never by matching label numbers."),
        scenario("You cluster customers on `annual_spend` (₹) and `visits_per_month`. The clusters split only by spend; visits seem ignored. Why?",
                 ["Visits don't matter for customers",
                  "Spend is in lakhs and visits in single digits, so distances are almost all spend. Standardise features before k-means",
                  "k is too small",
                  "Use more iterations"], 1,
                 "k-means uses distance, so the feature with the biggest numbers dominates. Scaling gives each feature a fair say."),
        scenario("Your data has one huge, dense group of customers and one small group far away. k-means with k = 2 splits the big group in half and lumps the small one with part of it. What's going on?",
                 ["k-means is working correctly",
                  "k-means favours round clusters of similar size; it can do better by cutting the big group. Try DBSCAN or a Gaussian mixture, or check the result on a plot",
                  "The data has too few rows",
                  "You need k = 1"], 1,
                 "k-means minimises distances to centres, which can mean splitting a big blob instead of finding a small separate group. Methods that model density or cluster shape handle this better."),
        scenario("You run KMeans twice with `n_init=1` and different seeds and get noticeably different customer segments. What's happening, and what helps?",
                 ["The data changed between runs",
                  "k-means can get stuck in a local minimum depending on its starting centres. Use k-means++ init with several starts (`n_init`) and keep the best",
                  "k-means is random, so results can't be trusted",
                  "Lower the number of clusters"], 1,
                 "Each run starts from different centres and settles in the nearest good solution, not always the best. Several starts and keeping the lowest inertia make results stable."),
        fill("DBSCAN marks points that belong to no dense region with a special label. Fill it in to count the noise points.",
             r"""
             import numpy as np
             labels = np.array([0, 0, 0, 1, 1, -1, 1, -1])
             print(int((labels == ____).sum()), len(set(labels.tolist()) - {-1}))
             """,
             ["-1", "0", "1", "None"], 0,
             "DBSCAN labels noise as -1, so there are 2 noise points and 2 real clusters. Forgetting this and counting -1 as a cluster is a common mistake when reporting results.",
             expect="2 2"),
    ],
    "ai-model-pca": [
        predict(
            """
            import numpy as np
            evr = np.array([0.55, 0.25, 0.1, 0.06, 0.04])   # explained_variance_ratio_
            cum = np.cumsum(evr)
            print(cum.round(2).tolist(), int(np.argmax(cum >= 0.9)) + 1)
            """,
            ["[0.55, 0.8, 0.9, 0.96, 1.0] 3", "[0.55, 0.8, 0.9, 0.96, 1.0] 2", "[0.55, 0.25, 0.1, 0.06, 0.04] 3", "[0.55, 0.8, 0.9, 0.96, 1.0] 4"], 0,
            "Add up the ratios until you pass your target. Three components keep 90% of the variance, so you can go from 5 dimensions to 3 and lose only 10%."),
        predict(
            """
            import numpy as np
            from sklearn.decomposition import PCA
            rng = np.random.default_rng(0)
            X = rng.normal(size=(100, 3)) @ np.array([[2.0, 1.0, 0.0], [0.0, 1.0, 1.0], [0.0, 0.0, 0.5]])
            p = PCA().fit(X)
            print(round(float(abs(p.components_[0] @ p.components_[1])), 6), round(float(p.explained_variance_ratio_.sum()), 3))
            """,
            ["0.0 1.0", "1.0 1.0", "0.0 0.9", "0.5 1.0"], 0,
            "Principal components are at right angles to each other, so their dot product is 0. Keeping all of them keeps all the variance; you only lose information when you drop some."),
        scenario("In a fraud dataset, the strongest signal is a low-variance feature (a rare merchant flag). After PCA to 5 components, the classifier gets much worse. Why?",
                 ["PCA always hurts",
                  "PCA keeps directions of high variance and ignores the label, so a small but predictive feature can be thrown away",
                  "The features weren't encoded",
                  "5 components is always too many"], 1,
                 "Variance isn't the same as usefulness. If you need fewer features for prediction, check the model's score after PCA, or use a method that looks at the target."),
        scenario("You want a 2-D picture of data that lies on a curved, rolled-up surface. The 2-D PCA plot is an overlapping mess. Why, and what can you try?",
                 ["Use more PCA components in the plot",
                  "PCA is linear: it can only flatten along straight directions. For visualising curved structure, try t-SNE or UMAP",
                  "Scale the data again",
                  "PCA needs labels"], 1,
                 "PCA projects onto flat directions, so a rolled-up shape gets squashed onto itself. Non-linear methods unroll neighbourhoods for plotting, though they're for pictures, not for features."),
        fill("Let PCA choose how many components keep at least 95% of the variance. Fill `n_components`.",
             r"""
             import numpy as np
             from sklearn.decomposition import PCA
             rng = np.random.default_rng(0)
             X = rng.normal(size=(200, 5)) * np.array([10, 5, 1, 0.5, 0.1])
             p = PCA(n_components=____).fit(X)
             print(p.n_components_)
             """,
             ["0.95", "0.5", "5"], 0,
             "A number between 0 and 1 means 'keep enough components for this share of variance'. Here the first two columns hold over 95%, so PCA keeps 2. A whole number means an exact count.",
             expect="2"),
    ],
}

for _tid, _checks in _MORE_CHECKS.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)
