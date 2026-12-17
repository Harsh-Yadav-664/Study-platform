from lib import card, concept, md, predict, review, topic

STAGE = {"no": 6, "id": "ai-classical", "title": "Classical machine learning",
         "goal": "Pick, train and explain the standard scikit-learn models for tabular data, and know when each one fails."}

TOPICS = [
    # ------------------------------------------------------------------ what a model learns
    topic(
        "ai-model-basics", "What a model learns", "core", 3, 4, 18,
        covers=[
            "features (X) and labels (y), one row per example",
            "parameters are learned from data; hyperparameters are set by you",
            "the fit / predict / transform API and trailing-underscore attributes",
            "supervised (has y) vs unsupervised (no y)",
            "regression vs classification",
            "a model is only as good as how it does on data it never saw",
        ],
        brief=md(r"""
            - **Features** `X` are the inputs, a 2-D table of shape `(n_samples, n_features)`. The **label** `y` is what you want to predict, one value per row.
            - **Parameters** are learned during training (`coef_`, tree splits). **Hyperparameters** are chosen by you before training (`max_depth`, `n_neighbors`, `C`).
            - scikit-learn API: `model.fit(X, y)` learns, `model.predict(X_new)` uses what was learned. Transformers use `fit` + `transform`.
            - Learned attributes end in `_`: `coef_`, `classes_`, `cluster_centers_`. They exist only after `fit`.
            - **Supervised** learning has `y` (regression for numbers, classification for categories). **Unsupervised** has no `y` (clustering, PCA).
            - The real test is data the model never saw, so you hold some out.
            - **Trap:** tuning hyperparameters on the test set. Use a validation split or cross-validation; the test set is for the final number only.
        """),
        deep=md(r"""
            A model is a function with knobs. Training means turning the knobs so the function's outputs match the labels on examples you have. Everything in this stage is a different shape of function and a different way of turning the knobs.

            ### Features and labels
            Each row is one example (a house, a customer, an email). Each column of `X` is a **feature**. `y` holds the answer for each row.
            ```python
            X = [[1200, 3], [800, 2], [1500, 4]]   # size, bedrooms
            y = [55, 38, 70]                       # price in lakhs
            ```
            `X` must be 2-D even with one feature: `[[1200], [800]]`, or `df[["size"]]` (double brackets), not `df["size"]`.

            ### Parameters vs hyperparameters
            - **Parameters** are learned by `fit`: linear weights `coef_`, tree split thresholds, k-means centroids. The training algorithm chooses them.
            - **Hyperparameters** are set by you before `fit`: `max_depth`, `n_neighbors`, `C`, `learning_rate`. You choose them with a validation set or cross-validation.

            ### The estimator API
            Every scikit-learn model follows the same pattern, which is why swapping models is a one-line change:
            ```python
            from sklearn.linear_model import LinearRegression

            model = LinearRegression()        # hyperparameters go in the constructor
            model.fit([[1], [2], [3], [4]], [3, 5, 7, 9])
            print(model.coef_, model.intercept_)   # learned: about [2.] and 1.0
            print(model.predict([[10]]))           # about [21.]
            ```
            Calling `predict` before `fit` raises `NotFittedError`. Preprocessors such as `StandardScaler` have `fit` (learn the mean and std) and `transform` (apply them). `fit_transform` does both on the same data, so only call it on training data.

            ### Kinds of learning
            - **Supervised**: you have `y`. Predicting a number is **regression** (price, demand). Predicting a category is **classification** (spam or not, which digit).
            - **Unsupervised**: no `y`. The model finds structure: groups of similar rows (clustering) or a smaller set of directions that keep most of the information (PCA).
            - Clustering models still use `fit` and often `predict`, but `fit(X)` takes no labels.

            ### Generalisation
            A model that memorises the training rows scores perfectly on them and badly on new rows. That gap is **overfitting**. A model too simple to capture the pattern does badly on both: **underfitting**. So the workflow is: split off a test set first, choose hyperparameters with cross-validation on the training part, then report one score on the test set.

            **Use it when** reading any model in this stage: ask what its parameters are, which hyperparameters control its flexibility, and how you will check it on unseen data.
        """),
        interview=[
            card("What's the difference between a parameter and a hyperparameter?",
                 "Parameters are learned from data by `fit`, like linear regression weights or tree split thresholds. Hyperparameters are set before training and control how learning happens, like `max_depth` or the regularisation strength `C`. You pick hyperparameters with a validation set or cross-validation.",
                 twists=["Is the number of trees in a random forest a parameter or a hyperparameter? What about the split thresholds inside each tree?",
                         "Which is NOT a hyperparameter: k in k-NN, `learning_rate` in boosting, the centroids in k-means, `C` in an SVM?"]),
            card("What's the difference between supervised and unsupervised learning?",
                 "Supervised learning trains on examples with known labels and learns to predict them (regression or classification). Unsupervised learning has no labels and finds structure in `X` alone, such as clusters or low-dimensional directions.",
                 twists=["You have 1 million customer rows and no churn labels. Which kind of learning can you do today, and what would you need for the other?"]),
            card("Why can't you pick hyperparameters by checking which one scores best on the test set?",
                 "Then the test set has been used for training decisions, so its score is optimistic and no longer estimates performance on new data. Tune on a validation split or with cross-validation, and touch the test set once at the end.",
                 twists=["You tried 50 settings and report the best test accuracy. Why is that number too high even though the model never trained on the test rows?"],
                 trap=True),
            card("What is overfitting, and how do you spot it?",
                 "The model fits noise in the training data and does worse on new data. You see it as a high training score with a much lower validation score. Fixes: a simpler model or stronger regularisation, more data, or fewer noisy features.",
                 twists=["Training accuracy 99%, validation 70%. Would adding more trees to a gradient boosting model probably help or hurt?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.linear_model import LinearRegression

                m = LinearRegression()
                m.fit([[1], [2], [3], [4]], [3, 5, 7, 9])
                print(round(float(m.coef_[0]), 3), round(float(m.intercept_), 3), m.predict([[10]]).round(3).tolist())
            """, ["2.0 1.0 [21.0]", "1.0 2.0 [12.0]", "2.0 1.0 [20.0]", "Error: NotFittedError"], 0,
                    "The data is exactly `y = 2x + 1`, so fit learns weight 2 and intercept 1, and predicts 21 for x = 10."),
            predict(r"""
                from sklearn.linear_model import LinearRegression

                m = LinearRegression()
                print(m.predict([[1.0]]))
            """, ["Error: NotFittedError", "[0.]", "[1.]", "Error: AttributeError"], 0,
                    "No parameters exist until `fit` runs, so scikit-learn raises `NotFittedError`."),
            review("An AI wrote this to scale features and evaluate a model. What's wrong?",
                   r"""
                   from sklearn.preprocessing import StandardScaler
                   from sklearn.model_selection import train_test_split

                   X_scaled = StandardScaler().fit_transform(X)
                   X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y, random_state=0)
                   model.fit(X_tr, y_tr)
                   print(model.score(X_te, y_te))
                   """,
                   ["Line 4: the scaler learns its mean and std from test rows too, which leaks test information",
                    "Line 5: `random_state` makes the split biased",
                    "Line 7: `score` should be called on the training data",
                    "Nothing is wrong"], 0,
                   "Split first, then fit the scaler on the training rows only (a `Pipeline` does this for you). Otherwise the test set influenced preprocessing."),
            concept("Which of these is learned by `fit`, not set by you?",
                    ["The split thresholds inside a decision tree", "`max_depth` of a decision tree", "`n_neighbors` in k-NN", "`n_clusters` in k-means"], 0,
                    "Split thresholds are parameters found from the data. The other three are hyperparameters passed to the constructor."),
        ],
        docs="https://scikit-learn.org/stable/getting_started.html",
    ),

    # ------------------------------------------------------------------ linear regression
    topic(
        "ai-model-linear-regression", "Linear regression", "core", 3, 5, 22,
        covers=[
            "prediction is a weighted sum plus an intercept",
            "least squares: minimise the sum of squared errors",
            "closed-form solution vs gradient descent view",
            "what a coefficient means (holding other features fixed)",
            "assumptions: linearity, independent errors, constant variance, little multicollinearity",
            "coefficients are only comparable when features are on the same scale",
            "Ridge and Lasso as regularised versions",
        ],
        brief=md(r"""
            - Prediction: `y_hat = w1*x1 + w2*x2 + ... + b`. The weights are `coef_`, `b` is `intercept_`.
            - **Least squares** picks the weights that minimise the sum of squared errors. There is a closed-form answer, so `LinearRegression` needs no learning rate.
            - **Gradient descent** reaches the same answer step by step: move each weight against the gradient of the error. It scales to huge data (`SGDRegressor`).
            - A coefficient means: one unit more of that feature changes the prediction by `w`, **holding the other features fixed**.
            - Assumptions: a roughly linear relationship, independent errors with constant spread, and features that aren't near-copies of each other.
            - **Ridge** (L2) shrinks weights; **Lasso** (L1) can set some to exactly zero.
            - **Trap:** comparing raw coefficient sizes as "importance" when features use different units. Standardise first.
        """),
        deep=md(r"""
            ### The model
            Linear regression predicts a number as a weighted sum of the features plus a constant. Training finds the weights that make the **mean squared error** (MSE) on the training data as small as possible. Squaring makes every error positive and punishes big misses much more than small ones, which is also why a few outliers can drag the line.

            ```python
            from sklearn.linear_model import LinearRegression

            X = [[1], [2], [3], [4]]
            y = [3, 5, 7, 9]
            m = LinearRegression().fit(X, y)
            m.coef_, m.intercept_      # (array([2.]), 1.0) up to float rounding
            ```

            ### Two ways to solve it
            **Closed form.** The best weights solve the normal equations, `w = (XᵀX)⁻¹ Xᵀy`. scikit-learn uses a least-squares solver rather than an explicit inverse, which is more stable. It's exact and fast for thousands of features, but slow when the feature count is huge.

            **Gradient descent.** Start with any weights, compute how the error changes as each weight changes (the gradient), and step the other way:
            ```python
            import numpy as np
            x = np.array([1., 2., 3.]); y = np.array([2., 4., 6.])
            w, lr = 0.0, 0.1
            for _ in range(50):
                grad = 2 * np.mean((w * x - y) * x)   # d(MSE)/dw
                w -= lr * grad
            # w is now very close to 2.0
            ```
            Same answer, but it works on data too big for memory and is the exact idea neural networks use. Too large a learning rate makes it diverge; unscaled features make it slow.

            ### Reading coefficients
            With features `size_sqft` and `bedrooms`, a `bedrooms` weight of `-2` means: two houses of the **same size**, one with an extra bedroom, differ by -2 in predicted price. It does not mean bedrooms lower prices in general. Coefficients are about the effect while the other features stay put.

            Two warnings. Raw coefficient sizes depend on units (price per sqft vs per sqm changes the number), so standardise features before comparing them. And when two features are nearly copies of each other (**multicollinearity**), their weights become unstable: they can swap sign between runs while predictions barely change.

            ### Assumptions
            - **Linearity**: the target changes linearly with each feature. Fix curves by adding features such as `x**2` or `log(x)`.
            - **Independent errors**: one row's error tells you nothing about another's. Time series often break this.
            - **Constant variance**: errors are about as spread out for small and large predictions.
            - **Normal errors**: needed for confidence intervals and p-values, not for making predictions.
            Check by plotting residuals (`y - y_hat`) against predictions: you want a shapeless cloud.

            ### Regularisation
            `Ridge(alpha=1.0)` adds a penalty on the squared weights, which shrinks them and calms multicollinearity. `Lasso` penalises absolute weights and can push some to exactly zero, acting as feature selection. Bigger `alpha` means simpler models. Both need scaled features, since the penalty treats every weight the same.

            **Use it when** you need a fast, explainable baseline for a numeric target. Always fit it before reaching for boosting.
        """),
        interview=[
            card("How does linear regression find its coefficients?",
                 "It minimises the sum (or mean) of squared errors on the training data. That has a closed-form least-squares solution, `w = (XᵀX)⁻¹Xᵀy` in math, which libraries compute with a stable solver. Gradient descent reaches the same minimum iteratively and is used when data is huge.",
                 twists=["Why squared error and not absolute error? What does squaring do to outliers?",
                         "When would you choose gradient descent over the closed-form solution?"]),
            card("How do you interpret a coefficient of 3 on feature `x1`?",
                 "Increasing `x1` by one unit, while holding every other feature fixed, raises the prediction by 3. It's a conditional effect, and its size depends on the units of `x1`.",
                 twists=["Your model gives `bedrooms` a negative weight, but bigger houses cost more. Is the model broken?"],
                 trap=True),
            card("What are the assumptions of linear regression?",
                 "A linear relationship between features and target, independent errors, constant error variance (homoscedasticity), and no strong multicollinearity. Normally distributed errors matter for confidence intervals and p-values, not for point predictions.",
                 twists=["Which assumption does a time series of daily sales usually break?",
                         "Which is NOT required to get good predictions: linearity, independent errors, normally distributed errors?"]),
            card("What's multicollinearity and why does it matter?",
                 "Two or more features are highly correlated. Predictions stay fine, but individual coefficients become unstable and hard to interpret, and can even flip sign. Ridge regression, dropping one feature, or combining them helps.",
                 twists=["You add `size_sqm` next to `size_sqft`. What happens to the two coefficients?"]),
            card("What's the difference between Ridge and Lasso?",
                 "Both add a penalty on weight size to reduce overfitting. Ridge (L2) shrinks all weights smoothly toward zero. Lasso (L1) can set some weights exactly to zero, so it also selects features.",
                 twists=["Why must you scale features before Ridge or Lasso but not for plain `LinearRegression` predictions?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np

                x = np.array([1.0, 2.0, 3.0])
                y = np.array([2.0, 4.0, 6.0])
                w = 0.0
                grad = 2 * np.mean((w * x - y) * x)
                w -= 0.1 * grad
                print(round(float(grad), 3), round(float(w), 3))
            """, ["-18.667 1.867", "18.667 -1.867", "-9.333 0.933", "-18.667 2.0"], 0,
                    "At w = 0 every prediction is too low, so the gradient is negative and the step moves w up toward the true value 2."),
            predict(r"""
                import numpy as np
                from sklearn.linear_model import LinearRegression

                sizes = np.array([50, 80, 120])
                prices = np.array([30, 48, 72])
                LinearRegression().fit(sizes, prices)
                print("trained")
            """, ["Error: ValueError", "trained", "Error: TypeError", "Error: NotFittedError"], 0,
                    "`X` must be 2-D: shape `(n_samples, n_features)`. Use `sizes.reshape(-1, 1)` or `df[[\"size\"]]`."),
            review("An AI wrote this to find the most important feature for house price. What's wrong?",
                   r"""
                   from sklearn.linear_model import LinearRegression

                   cols = ["size_sqft", "bedrooms", "age_years"]
                   model = LinearRegression().fit(df[cols], df["price"])
                   ranking = sorted(zip(model.coef_, cols), reverse=True)
                   print("Most important:", ranking[0][1])
                   """,
                   ["Line 5: raw coefficients depend on each feature's units, and negative weights sort last, so this isn't importance",
                    "Line 4: `df[cols]` must be converted to a NumPy array first",
                    "Line 4: linear regression needs the target scaled",
                    "Nothing is wrong"], 0,
                   "A weight per square foot is tiny next to a weight per bedroom. Standardise features and compare absolute values, or use permutation importance."),
            concept("You add a near-duplicate of an existing feature. What most likely happens?",
                    ["Predictions barely change but the two coefficients become unstable", "Training error goes up", "The model refuses to fit", "Both coefficients double"], 0,
                    "With multicollinearity many weight combinations give the same predictions, so the individual weights are poorly determined."),
        ],
        skill="ml-linear-models",
        docs="https://scikit-learn.org/stable/modules/linear_model.html",
    ),

    # ------------------------------------------------------------------ logistic regression
    topic(
        "ai-model-logistic-regression", "Logistic regression", "core", 3, 5, 22,
        covers=[
            "it's a classifier despite the name",
            "sigmoid turns a linear score into a probability",
            "log loss (cross-entropy) and why not MSE",
            "decision boundary is linear; threshold 0.5 by default",
            "predict vs predict_proba, choosing a threshold",
            "multiclass with softmax",
            "regularisation strength: alpha in scikit-learn 1.10, C (inverse strength) in older code",
        ],
        brief=md(r"""
            - A **classifier**: it computes a linear score `z = w·x + b`, then squashes it with the **sigmoid** `1 / (1 + e^-z)` into a probability between 0 and 1.
            - `z = 0` gives 0.5. The **decision boundary** is where `w·x + b = 0`: a straight line (hyperplane) in feature space.
            - Trained by minimising **log loss**: `-log(p)` of the probability given to the true class. Confident wrong answers cost a lot.
            - `predict_proba(X)[:, 1]` is the probability of `classes_[1]`. `predict` thresholds at 0.5; pick your own threshold when costs differ.
            - More than two classes: the default solver fits a **softmax** (multinomial) model.
            - Regularisation strength is `alpha` in scikit-learn 1.10 (bigger `alpha`, simpler model). Older code uses `C = 1/alpha`, the **inverse** strength; `C` still works but is deprecated.
            - **Trap:** reading `predict_proba(X)[:, 0]` as the positive class. Column order follows `classes_`.
        """),
        deep=md(r"""
            ### From score to probability
            Logistic regression starts like linear regression, a weighted sum `z = w·x + b`, then passes it through the sigmoid:
            ```python
            import math
            sigmoid = lambda z: 1 / (1 + math.exp(-z))
            sigmoid(0), sigmoid(2), sigmoid(-2)   # 0.5, ~0.881, ~0.119
            ```
            Large positive `z` approaches 1, large negative approaches 0. The output is read as `P(y = 1 | x)`. The score `z` itself is the **log-odds**: `log(p / (1 - p))`. So each weight says how much one unit of a feature moves the log-odds, holding the others fixed.

            ### Log loss
            For a row whose true class is 1, the loss is `-log(p)`; for class 0 it's `-log(1 - p)`. Averaged over rows, this is **log loss** or binary cross-entropy.
            - p = 0.9 for the true class: loss ≈ 0.105
            - p = 0.1: loss ≈ 2.303
            - p = 0.01: loss ≈ 4.605
            Confidently wrong predictions are punished hard. MSE on sigmoid outputs gives a non-convex objective with weak gradients, while log loss is convex for this model, so the optimiser finds the global minimum.

            ### Boundary and threshold
            `predict` returns class 1 when `p >= 0.5`, which is the same as `z >= 0`. That set of points is a straight line in 2-D, a plane in 3-D. Logistic regression cannot draw a curved boundary unless you give it curved features (squares, interactions).

            The 0.5 threshold is a default, not a law. For fraud detection you might flag at 0.2 to catch more fraud at the cost of more false alarms:
            ```python
            proba = model.predict_proba(X_val)[:, 1]   # column 1 = classes_[1]
            flags = proba >= 0.2
            ```
            Choose the threshold on validation data using the metric you care about (precision, recall, cost).

            ### Multiclass
            With three or more classes, the model learns one weight vector per class, computes a score for each, and turns the scores into probabilities with **softmax** (exponentiate, divide by the sum). The probabilities in each row sum to 1. With scikit-learn's default solver this multinomial model is used automatically. The older alternative is one-vs-rest: one binary model per class.

            ### Regularisation
            `LogisticRegression` applies L2 regularisation by default (`l1_ratio=0`). In scikit-learn 1.10 the strength is `alpha` (default 1.0): `alpha=100` shrinks weights hard, `alpha=0.01` barely at all. Older code and most tutorials use `C`, the inverse strength (`C = 1/alpha`, so `C=0.01` is strong); `C` is deprecated in 1.10 and `penalty=` is no longer accepted. Scale features first, since the penalty treats all weights the same and the solver converges faster on scaled data. A `ConvergenceWarning` usually means: scale your features or raise `max_iter`.

            ### Perfectly separable data
            If a line separates the classes perfectly, the unregularised loss keeps shrinking as the weights grow toward infinity. Regularisation is what keeps the weights finite.

            **Use it when** you need a fast, well-calibrated, explainable classifier or a baseline. It's the standard first model for binary problems.
        """),
        interview=[
            card("Why is it called logistic regression if it's used for classification?",
                 "It regresses the log-odds of the positive class on the features with a linear model, then the logistic (sigmoid) function turns that into a probability. Classification comes from thresholding the probability.",
                 twists=["What does logistic regression actually output before you apply a threshold?"]),
            card("Why use log loss instead of mean squared error for logistic regression?",
                 "Log loss is convex for this model, so optimisation finds the global minimum, and it punishes confident wrong predictions heavily. MSE through a sigmoid is non-convex and gives tiny gradients when the model is confidently wrong.",
                 twists=["The model gives the true class probability 0.01. Roughly what is the log loss for that row, and what would it be at 0.9?"]),
            card("Is the decision boundary of logistic regression linear?",
                 "Yes. The prediction flips where `w·x + b = 0`, a hyperplane in feature space. You get curved boundaries only by adding non-linear features such as squares or interactions.",
                 twists=["Which is NOT true: logistic regression outputs probabilities; its boundary is linear in the input features; it can separate XOR data with the raw two features."],
                 trap=True),
            card("How do you handle a case where missing a positive is far worse than a false alarm?",
                 "Keep the model, lower the decision threshold on `predict_proba` so more rows are flagged, and choose the threshold on validation data using recall or a cost function. Class weights (`class_weight='balanced'`) are another lever.",
                 twists=["Why is 0.5 the wrong threshold for a cancer screen, and where would you pick the new one?"]),
            card("What does `C` control in `LogisticRegression`?",
                 "It's the inverse of regularisation strength. Small `C` means a strong penalty and smaller weights (simpler model); large `C` means weak regularisation and a closer fit to the training data. scikit-learn 1.10 deprecates `C` in favour of `alpha = 1/C`, which is the strength itself.",
                 twists=["Your model overfits. Do you raise or lower `C`?"]),
        ],
        checks=[
            predict(r"""
                import math

                def sigmoid(z):
                    return 1 / (1 + math.exp(-z))

                print(sigmoid(0), round(sigmoid(2), 3), round(sigmoid(-2), 3))
            """, ["0.5 0.881 0.119", "0 0.881 -0.881", "0.5 0.119 0.881", "0.0 1.0 0.0"], 0,
                    "The sigmoid maps 0 to 0.5 and is symmetric: `sigmoid(-z) = 1 - sigmoid(z)`."),
            predict(r"""
                import math

                for p in [0.9, 0.1, 0.01]:
                    print(round(-math.log(p), 3))
            """, ["0.105\n2.303\n4.605", "0.1\n0.9\n0.99", "0.046\n1.0\n2.0", "0.105\n0.105\n0.105"], 0,
                    "Log loss for one row is `-log(p_true)`. It grows fast as the probability on the true class drops."),
            review("An AI wrote this to flag fraud. The labels are 0 = normal, 1 = fraud. What's wrong?",
                   r"""
                   model = LogisticRegression(max_iter=1000).fit(X_train, y_train)
                   fraud_prob = model.predict_proba(X_test)[:, 0]
                   flagged = X_test[fraud_prob > 0.8]
                   """,
                   ["Line 2: column 0 is the probability of class 0 (normal), so it flags the most normal rows",
                    "Line 1: `max_iter` should be left at its default",
                    "Line 3: thresholds above 0.5 are not allowed",
                    "Nothing is wrong"], 0,
                   "`predict_proba` columns follow `model.classes_`, here `[0, 1]`. Fraud probability is `[:, 1]`."),
            concept("Which change makes a `LogisticRegression` more strongly regularised?",
                    ["Lower `C` (in scikit-learn 1.10, raise `alpha`)", "Raise `C`", "Raise `max_iter`", "Lower the decision threshold"], 0,
                    "`C` is inverse strength, so smaller `C` means a bigger penalty on the weights. In scikit-learn 1.10 the same change is a larger `alpha`, since `alpha = 1/C`."),
        ],
        skill="ml-linear-models",
        docs="https://scikit-learn.org/stable/modules/linear_model.html",
    ),

    # ------------------------------------------------------------------ k-NN
    topic(
        "ai-model-knn", "k-nearest neighbours", "interview", 2, 4, 18,
        covers=[
            "predict by vote (or average) of the k closest training rows",
            "distance metrics: Euclidean, Manhattan",
            "choosing k: small overfits, large underfits; odd k for binary ties",
            "feature scaling is mandatory",
            "lazy learner: fit is cheap, prediction is slow",
            "curse of dimensionality",
        ],
        brief=md(r"""
            - To predict a row, find the **k closest** training rows and take a majority vote (classification) or the mean (regression).
            - Distance is usually **Euclidean**; Manhattan (sum of absolute differences) is the other common one.
            - Small k (like 1) follows noise and overfits. Large k smooths too much and underfits. Pick k with cross-validation; odd k avoids ties in binary problems.
            - **Scale features first.** Otherwise the feature with the biggest units decides every distance.
            - It's a **lazy** learner: `fit` just stores the data, so prediction does all the work and gets slow on large datasets.
            - In many dimensions all points look about equally far apart, so k-NN weakens.
            - **Trap:** running k-NN on raw income (in rupees) and age (in years). Income alone picks the neighbours.
        """),
        deep=md(r"""
            ### How it works
            k-NN has no weights. It keeps the training set and, for each new row:
            1. computes the distance to every training row,
            2. takes the k nearest,
            3. votes (classifier) or averages their targets (regressor).

            `KNeighborsClassifier(n_neighbors=5)` is the default. `weights="distance"` lets closer neighbours count more.

            ### Distance
            Euclidean distance is the straight-line distance: square root of the summed squared differences. Manhattan sums absolute differences and is less dominated by one large difference. In scikit-learn both are the Minkowski metric with `p=2` and `p=1`.

            ### Why scaling is mandatory
            ```python
            import numpy as np
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.preprocessing import StandardScaler

            X = np.array([[25, 50000], [60, 52000], [30, 90000], [65, 91000]], dtype=float)  # age, income
            y = [0, 1, 0, 1]          # class follows age
            q = [[62, 88000]]

            KNeighborsClassifier(n_neighbors=1).fit(X, y).predict(q)         # [0]: income decides
            sc = StandardScaler().fit(X)
            KNeighborsClassifier(n_neighbors=1).fit(sc.transform(X), y).predict(sc.transform(q))  # [1]
            ```
            A 2000-rupee income gap outweighs a 30-year age gap in raw units. After standardising, both features count. Put the scaler and the model in a `Pipeline` so the scaler learns only from training folds.

            ### Choosing k
            - `k=1`: training accuracy is (nearly) perfect since each point is its own neighbour. The boundary is jagged and noisy.
            - Large k: the boundary gets smooth; at `k = n` every prediction is the majority class.
            Use cross-validation over a range such as 1 to 30. For binary classification, odd values avoid tied votes.

            ### Cost
            Training is almost free. Prediction compares the query to stored rows. Brute force costs about `n × d` per query; scikit-learn can build a KD-tree or ball tree to speed this up in low dimensions, but the advantage fades as dimensions grow. Memory holds the whole training set. For millions of rows, use an approximate nearest-neighbour library (the same idea used for vector search over embeddings).

            ### Curse of dimensionality
            As the number of features grows, the gap between the nearest and farthest point shrinks relative to the distances themselves, so "nearest" carries less meaning. Irrelevant features add noise to every distance. Reduce dimensions (PCA, feature selection) before k-NN on wide data.

            **Use it when** data is small to medium, low-dimensional, and you want a simple non-linear baseline, or for similarity lookup ("find items like this one").
        """),
        interview=[
            card("How does k-NN make a prediction, and what does it learn during training?",
                 "It learns nothing beyond storing the training data. At prediction time it finds the k closest training rows by a distance metric and returns their majority class or mean value.",
                 twists=["Why is k-NN called a lazy learner, and what does that mean for latency in production?"]),
            card("Why must you scale features before k-NN?",
                 "Distances add up differences across features, so a feature with large units (income in rupees) swamps one with small units (age in years). Standardising puts features on comparable scales so each one contributes.",
                 twists=["What would break if you fit the `StandardScaler` on the full dataset before splitting?"],
                 trap=True),
            card("How do you choose k?",
                 "Cross-validate over a range of values. Small k has low bias and high variance (noisy, overfits); large k has high bias and low variance (oversmooths). Use odd k for binary classification to avoid ties.",
                 twists=["With `k=1`, what is the training accuracy, and why does that tell you nothing?",
                         "What does k-NN predict for every row when k equals the number of training rows?"]),
            card("Why does k-NN degrade with many features?",
                 "In high dimensions distances concentrate: nearest and farthest neighbours end up at similar distances, so neighbourhoods stop being meaningful, and irrelevant features add noise to every distance.",
                 twists=["Which is NOT a fix for k-NN on 500 features: PCA, feature selection, raising k to 500?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                from sklearn.neighbors import KNeighborsClassifier
                from sklearn.preprocessing import StandardScaler

                X = np.array([[25, 50000], [60, 52000], [30, 90000], [65, 91000]], dtype=float)
                y = [0, 1, 0, 1]
                q = [[62, 88000]]
                raw = KNeighborsClassifier(n_neighbors=1).fit(X, y).predict(q)
                sc = StandardScaler().fit(X)
                scaled = KNeighborsClassifier(n_neighbors=1).fit(sc.transform(X), y).predict(sc.transform(q))
                print(raw.tolist(), scaled.tolist())
            """, ["[0] [1]", "[1] [1]", "[0] [0]", "[1] [0]"], 0,
                    "Unscaled, the income column dominates and the nearest row is (30, 90000). Scaled, age counts too and (65, 91000) wins."),
            concept("A k-NN model is accurate but each prediction takes 2 seconds on 5 million rows. What's the cause?",
                    ["Prediction compares each query to the stored training rows", "`fit` is retraining on every call", "k is too small", "The features are scaled"], 0,
                    "k-NN does its work at prediction time. Use an index (tree or approximate nearest neighbours), fewer rows, or a different model."),
            review("An AI wrote this k-NN pipeline for loan approval. What's the main problem?",
                   r"""
                   from sklearn.neighbors import KNeighborsClassifier

                   features = ["age", "annual_income", "loan_amount", "num_cards"]
                   knn = KNeighborsClassifier(n_neighbors=7)
                   knn.fit(train[features], train["approved"])
                   print(knn.score(test[features], test["approved"]))
                   """,
                   ["Line 5: features are unscaled, so income and loan amount dominate every distance",
                    "Line 4: k must be even for binary labels",
                    "Line 6: k-NN cannot be scored on a test set",
                    "Nothing is wrong"], 0,
                   "Wrap a `StandardScaler` and the classifier in a `Pipeline` so all features contribute and the scaler fits on training data only."),
        ],
        docs="https://scikit-learn.org/stable/modules/neighbors.html",
        skill="ml-knn",
    ),

    # ------------------------------------------------------------------ decision trees
    topic(
        "ai-model-decision-trees", "Decision trees", "core", 3, 5, 22,
        covers=[
            "a tree is a series of if/else splits on one feature at a time",
            "how a split is chosen: biggest impurity decrease",
            "Gini impurity vs entropy (information gain)",
            "regression trees split on squared error and predict leaf means",
            "depth and overfitting; max_depth, min_samples_leaf, pruning",
            "no scaling needed; interpretable; unstable",
        ],
        brief=md(r"""
            - A tree asks yes/no questions like `income <= 40000?` and follows branches until a **leaf**, which holds the prediction.
            - At each node it tries candidate splits and keeps the one that makes child nodes most **pure** (one class dominates).
            - **Gini** impurity is `1 - Σ p²`; **entropy** is `-Σ p log2 p`. Both are 0 for a pure node; at 50/50 Gini is 0.5 and entropy is 1. They usually pick similar splits; Gini is the default.
            - Regression trees split to reduce squared error and predict the mean of each leaf.
            - An unlimited tree memorises training data. Limit `max_depth`, raise `min_samples_leaf`, or prune with `ccp_alpha`.
            - No scaling needed, easy to explain, but small data changes can reshape the whole tree.
            - **Trap:** a 100% training accuracy from a deep tree proves nothing.
        """),
        deep=md(r"""
            ### How a tree is grown
            scikit-learn builds binary trees with the CART approach. At a node holding some training rows it:
            1. tries every feature and many thresholds,
            2. scores each split by how much it lowers **impurity**, weighted by the size of each child,
            3. keeps the best one and repeats on each child,
            4. stops when a node is pure or a limit (`max_depth`, `min_samples_split`, `min_samples_leaf`) is hit.

            This is **greedy**: each split is the best one right now, with no look-ahead, so the tree isn't guaranteed to be the best tree overall.

            ### Gini vs entropy
            ```python
            import math
            def gini(counts):
                n = sum(counts)
                return 1 - sum((c / n) ** 2 for c in counts)
            def entropy(counts):
                n = sum(counts)
                return -sum((c / n) * math.log2(c / n) for c in counts if c)

            gini([5, 5]), entropy([5, 5])   # 0.5, 1.0   (worst for two classes)
            gini([8, 2]), entropy([8, 2])   # 0.32, ~0.722
            ```
            **Information gain** is the drop in entropy from parent to the weighted children. Gini is slightly cheaper (no logarithm) and is the default (`criterion="gini"`); `"entropy"` and `"log_loss"` use entropy. In practice the trees come out very similar, and the choice rarely matters as much as depth.

            For regression (`DecisionTreeRegressor`), the default criterion is squared error and each leaf predicts the mean target of its rows. The output is a step function, so a tree cannot extrapolate beyond the range of targets it saw.

            ### Depth and overfitting
            With no limits, a tree keeps splitting until every leaf is pure. On data without duplicate rows that conflict, training accuracy hits 100%, even on random labels. Control it with:
            - `max_depth`: hard cap on questions per path.
            - `min_samples_leaf`: each leaf needs at least this many rows, which smooths predictions.
            - `ccp_alpha`: cost-complexity pruning; grow fully then cut branches that don't earn their complexity.
            Tune these with cross-validation.

            ### Strengths and weaknesses
            - Splits compare one feature against a threshold, so scaling does nothing and mixed units are fine.
            - Shallow trees are readable: `sklearn.tree.export_text(model, feature_names=cols)` prints the rules.
            - They capture interactions and non-linear patterns without feature engineering.
            - They are **high variance**: a few changed rows can change the top split and everything under it.
            - Boundaries are axis-aligned staircases, so a diagonal boundary needs many splits.

            The instability is exactly what random forests and boosting fix by combining many trees.

            **Use it when** you need rules a person can read, or as the building block for forests and boosting. A single tree is rarely the most accurate choice.
        """),
        interview=[
            card("How does a decision tree decide where to split?",
                 "It tries candidate thresholds on each feature and picks the split that most reduces impurity (Gini or entropy for classification, squared error for regression), weighted by child size. It does this greedily, node by node.",
                 twists=["Why is a greedy tree not guaranteed to be the best possible tree?"]),
            card("What's the difference between Gini impurity and entropy?",
                 "Both measure how mixed the classes in a node are and are zero for a pure node. Gini is `1 - Σp²` (max 0.5 for two classes); entropy is `-Σ p log2 p` (max 1 for two classes). They usually choose similar splits; Gini avoids the logarithm and is scikit-learn's default.",
                 twists=["A node has 8 of class A and 2 of class B. What is its Gini impurity?"]),
            card("Why do decision trees overfit, and how do you stop it?",
                 "Without limits they keep splitting until leaves are pure, memorising noise. Limit `max_depth`, require more samples per leaf (`min_samples_leaf`), prune with `ccp_alpha`, or use an ensemble.",
                 twists=["Your tree has 100% training accuracy and 68% test accuracy. Name two hyperparameters you'd change and in which direction."]),
            card("Do decision trees need feature scaling?",
                 "No. Each split compares one feature against a threshold, so rescaling a feature just moves the threshold; the tree's predictions are unchanged.",
                 twists=["Which model in this list does NOT care whether income is in rupees or lakhs: k-NN, SVM with RBF kernel, decision tree?"],
                 trap=True),
            card("Can a regression tree predict a value higher than any training target?",
                 "No. Each leaf predicts the mean of its training rows, so predictions stay within the range of seen targets. Trees and tree ensembles can't extrapolate trends.",
                 twists=["Prices rise every year. Why might a random forest trained on 2020-2024 underpredict 2026 prices?"]),
        ],
        checks=[
            predict(r"""
                def gini(counts):
                    n = sum(counts)
                    return round(1 - sum((c / n) ** 2 for c in counts), 3)

                print(gini([5, 5]), gini([10, 0]), gini([8, 2]))
            """, ["0.5 0.0 0.32", "1.0 0.0 0.8", "0.5 1.0 0.32", "0.25 0.0 0.68"], 0,
                    "A 50/50 node scores 0.5, a pure node 0, and an 80/20 node `1 - (0.64 + 0.04) = 0.32`."),
            predict(r"""
                import numpy as np
                from sklearn.tree import DecisionTreeClassifier

                rng = np.random.default_rng(0)
                X = rng.normal(size=(40, 2))
                y = rng.integers(0, 2, size=40)      # random labels
                tree = DecisionTreeClassifier(random_state=0).fit(X, y)
                print(tree.score(X, y))
            """, ["1.0", "0.5", "0.75", "Error: ValueError"], 0,
                    "An unlimited tree keeps splitting until every leaf is pure, so it fits even random labels perfectly on training data."),
            review("An AI wrote this and reports the model is production-ready. What's wrong?",
                   r"""
                   from sklearn.tree import DecisionTreeClassifier

                   tree = DecisionTreeClassifier()
                   tree.fit(X_train, y_train)
                   acc = tree.score(X_train, y_train)
                   print(f"Accuracy: {acc:.2%}")   # Accuracy: 100.00%
                   """,
                   ["Line 5: it scores on training data; an unlimited tree memorises it, so 100% says nothing",
                    "Line 3: trees need `criterion='entropy'` to be accurate",
                    "Line 4: features must be scaled before fitting a tree",
                    "Nothing is wrong"], 0,
                   "Evaluate on held-out data and limit depth or leaf size; a training score from a full-depth tree is always near perfect."),
        ],
        docs="https://scikit-learn.org/stable/modules/tree.html",
        skill="ml-decision-trees",
    ),

    # ------------------------------------------------------------------ random forests
    topic(
        "ai-model-random-forests", "Random forests and bagging", "core", 3, 5, 22,
        covers=[
            "bagging: train many models on bootstrap samples and average",
            "bootstrap samples contain about 63% of unique rows; out-of-bag rows",
            "feature subsampling at each split (max_features) decorrelates trees",
            "why averaging lowers variance and why correlation limits it",
            "more trees don't overfit; deep trees are fine",
            "feature importance: impurity-based bias vs permutation importance",
        ],
        brief=md(r"""
            - **Bagging** = bootstrap + aggregate: train many models, each on a random sample of rows drawn **with replacement**, then vote or average.
            - A bootstrap sample of n rows holds about **63%** of the unique rows. The rest are **out-of-bag** (OOB) and give a free validation score (`oob_score=True`).
            - A **random forest** adds **feature subsampling**: each split considers only a random subset of features (`max_features`, `"sqrt"` for classifiers).
            - Averaging cuts **variance**. It works best when trees make different mistakes, which is what feature subsampling buys.
            - Adding trees doesn't overfit; it just stops helping. Individual trees can be deep.
            - `feature_importances_` is impurity-based: computed on training data and biased toward high-cardinality features.
            - **Trap:** trusting a customer-ID column as the "most important feature". Use permutation importance on held-out data.
        """),
        deep=md(r"""
            ### Bagging
            A deep decision tree has low bias but high variance: retrain it on slightly different data and you get a different tree. Bagging attacks the variance:
            1. Draw B bootstrap samples, each the same size as the training set, sampling rows **with replacement**.
            2. Train one model per sample.
            3. Average the predictions (regression) or vote / average probabilities (classification).

            The chance a given row is left out of one bootstrap sample of size n is `(1 - 1/n)^n`, which approaches `1/e ≈ 0.368`. So each tree sees about 63.2% of unique rows. The unseen rows are that tree's **out-of-bag** set; scoring each row only with trees that didn't see it gives an OOB estimate close to cross-validation at no extra cost.

            ### Why averaging helps, and its limit
            If B models each have prediction variance σ² and pairwise correlation ρ, the variance of their average is `ρσ² + (1 - ρ)σ² / B`. More trees shrink the second term toward zero, but the first term stays. Correlated trees (all splitting on the same dominant feature first) cap the gain.

            ### The random forest twist
            Random forests lower ρ by letting each split consider only a random subset of features. A strong feature can't dominate every tree, so trees disagree more and the average is more stable.
            ```python
            from sklearn.ensemble import RandomForestClassifier

            rf = RandomForestClassifier(n_estimators=300, max_features="sqrt",
                                        oob_score=True, n_jobs=-1, random_state=0)
            rf.fit(X_train, y_train)
            rf.oob_score_          # accuracy on out-of-bag rows
            ```
            Defaults: `max_features="sqrt"` for `RandomForestClassifier`, `1.0` (all features) for `RandomForestRegressor`, `bootstrap=True`, trees grown with no depth limit. More trees never hurts accuracy; it costs time and memory. Tune `max_features` and `min_samples_leaf` if anything.

            Forests keep the tree strengths: no scaling, handle mixed feature types, capture interactions. They lose readability, and like trees they can't extrapolate beyond seen target values.

            ### Feature importance caveats
            `rf.feature_importances_` (sums to 1) adds up impurity decreases from every split on each feature. Two problems:
            - It's computed on **training** data, so a feature the forest used to memorise noise can look important.
            - It favours features with **many unique values** (IDs, timestamps, continuous noise), since they offer more split points.
            - Correlated features **share** importance, so each can look weak although together they matter.

            Prefer **permutation importance** on a validation set: shuffle one column, measure how much the score drops.
            ```python
            from sklearn.inspection import permutation_importance
            r = permutation_importance(rf, X_val, y_val, n_repeats=10, random_state=0)
            r.importances_mean
            ```
            Even this only says what the model relies on, not what causes the outcome.

            **Use it when** you want a strong tabular model with almost no tuning. It's a reliable baseline before gradient boosting.
        """),
        interview=[
            card("How does a random forest differ from bagging plain decision trees?",
                 "Both train trees on bootstrap samples and average them. A random forest also picks a random subset of features at every split, which decorrelates the trees so averaging removes more variance.",
                 twists=["If you set `max_features=None` (all features), what is a random forest reduced to?"]),
            card("Why does averaging many trees reduce variance but not bias?",
                 "Each tree's errors partly cancel when averaged, so the spread of predictions shrinks. But if every tree is systematically wrong in the same direction, the average is wrong the same way. Correlation between trees limits how much variance drops.",
                 twists=["Why does a forest of 1000 near-identical trees barely beat one tree?"]),
            card("Does adding more trees to a random forest cause overfitting?",
                 "No. Extra trees just make the average more stable, with diminishing returns. Overfitting is controlled by tree depth, leaf size and `max_features`, not tree count.",
                 twists=["Which is NOT true: more trees cost more memory; more trees lower test accuracy after a point; more trees give a smoother OOB estimate."],
                 trap=True),
            card("What is the out-of-bag score?",
                 "Each tree's bootstrap sample leaves out about 37% of rows. Scoring each row using only the trees that didn't train on it gives a validation estimate without a separate hold-out set.",
                 twists=["Where does the 63% / 37% split come from?"]),
            card("Why can a random forest's `feature_importances_` mislead you?",
                 "It's impurity-based, computed on training data, biased toward high-cardinality features like IDs, and splits importance between correlated features. Permutation importance on held-out data is more trustworthy.",
                 twists=["`customer_id` comes out as the top feature. What happened, and what do you check instead?"]),
        ],
        checks=[
            predict(r"""
                n = 1000
                p_in = 1 - (1 - 1 / n) ** n
                print(round(p_in, 3))
            """, ["0.632", "0.5", "0.368", "1.0"], 0,
                    "The chance a row is never drawn in n draws is `(1 - 1/n)^n ≈ 1/e ≈ 0.368`, so about 63.2% of unique rows land in each bootstrap sample."),
            predict(r"""
                import numpy as np
                from sklearn.ensemble import RandomForestClassifier

                rng = np.random.default_rng(0)
                X = rng.normal(size=(60, 4))
                y = (X[:, 0] > 0).astype(int)
                rf = RandomForestClassifier(n_estimators=25, random_state=0).fit(X, y)
                print(len(rf.estimators_), round(float(rf.feature_importances_.sum()), 3))
            """, ["25 1.0", "25 4.0", "4 1.0", "60 1.0"], 0,
                    "`estimators_` holds one fitted tree per `n_estimators`, and impurity importances are normalised to sum to 1."),
            review("An AI wrote this to drop useless features from a churn model. What's the problem?",
                   r"""
                   rf = RandomForestClassifier(n_estimators=500, random_state=0)
                   rf.fit(X_train, y_train)          # X_train includes customer_id
                   imp = pd.Series(rf.feature_importances_, index=X_train.columns)
                   keep = imp.sort_values(ascending=False).index[:10]
                   print(keep[0])                    # customer_id
                   """,
                   ["Lines 3-4: impurity importance on training data favours high-cardinality columns like IDs; drop the ID and use permutation importance on validation data",
                    "Line 1: 500 trees overfit",
                    "Line 3: importances must be normalised first",
                    "Nothing is wrong"], 0,
                   "An ID offers many split points to memorise rows, so it looks important on training data while being useless for new customers."),
        ],
        docs="https://scikit-learn.org/stable/modules/ensemble.html",
    ),

    # ------------------------------------------------------------------ gradient boosting
    topic(
        "ai-model-gradient-boosting", "Gradient boosting", "interview", 3, 5, 24,
        covers=[
            "trees built sequentially, each fitting the current errors (residuals / negative gradient)",
            "learning rate (shrinkage) and number of trees trade off",
            "shallow trees, early stopping",
            "HistGradientBoosting, XGBoost, LightGBM",
            "boosting vs random forest: bias vs variance, parallel vs sequential",
            "boosting can overfit with too many trees",
        ],
        brief=md(r"""
            - Boosting builds trees **one after another**. Each new tree predicts what the current model still gets wrong (the **residuals** for squared error; the negative gradient of the loss in general).
            - New prediction = old prediction + `learning_rate` × new tree. A small learning rate needs more trees but usually generalises better.
            - Trees are **shallow** (depth 3-8). Each one only fixes a bit, so the ensemble lowers **bias** step by step.
            - Unlike random forests, boosting **can overfit** with too many trees. Use **early stopping** on a validation set.
            - Tools: scikit-learn `HistGradientBoostingClassifier/Regressor` (fast, handles missing values), and the separate libraries **XGBoost** and **LightGBM**.
            - Usually the most accurate choice on tabular data, at the price of more tuning.
            - **Trap:** `learning_rate=1.0` with thousands of deep trees. It memorises the training set.
        """),
        deep=md(r"""
            ### The idea
            Start with a constant prediction (the mean for regression). Then repeat:
            1. compute the residuals `y - current_prediction`,
            2. fit a small tree to those residuals,
            3. add a fraction of that tree's output: `pred += learning_rate * tree.predict(X)`.

            Here's the update by hand, pretending each tree fits the residuals exactly:
            ```python
            import numpy as np
            y = np.array([10., 20., 30.])
            pred = np.full(3, y.mean())          # [20, 20, 20]
            for _ in range(2):
                pred += 0.1 * (y - pred)         # step toward the target
            pred                                  # [18.1, 20., 21.9]
            ```
            Every round shrinks the remaining error. For squared error the residual is exactly the negative gradient of the loss with respect to the prediction, which is where the name comes from: it's gradient descent in function space. Other losses (log loss for classification, absolute error, Huber) use their own gradients, so the same machinery works for any differentiable loss.

            ### Learning rate and number of trees
            These two trade off. `learning_rate=0.1` with 100 trees can land near `0.05` with 200. Smaller rates with more trees tend to generalise better but train longer. Trees are kept shallow (`max_depth` 3-8, or a leaf count limit) because each tree only needs to correct a little.

            Too many rounds and the model starts fitting noise in the residuals. **Early stopping** watches a validation score and stops when it hasn't improved for some rounds:
            ```python
            from sklearn.ensemble import HistGradientBoostingClassifier

            model = HistGradientBoostingClassifier(
                learning_rate=0.05, max_iter=1000,
                early_stopping=True, validation_fraction=0.1, n_iter_no_change=20,
                random_state=0)
            model.fit(X_train, y_train)
            model.n_iter_          # rounds actually used
            ```
            `HistGradientBoosting*` turns early stopping on automatically when there are more than 10,000 samples.

            ### The implementations
            - `GradientBoostingClassifier/Regressor`: the classic scikit-learn version. Fine for small data, slow for large.
            - `HistGradientBoostingClassifier/Regressor`: bins each feature into at most 255 buckets before searching splits, which is much faster on tens of thousands of rows or more. Handles missing values natively and supports categorical features. Its design was inspired by LightGBM.
            - **XGBoost** and **LightGBM**: separate libraries with the same core idea plus extra regularisation, GPU support and speed tricks. They're the usual choice in competitions and production tabular ML.

            ### Boosting vs random forest
            - **Random forest**: deep trees built independently (in parallel), mainly reduces variance, more trees never hurt accuracy, little tuning.
            - **Gradient boosting**: shallow trees built in sequence, each fixing the last, mainly reduces bias, too many trees overfit (use early stopping), tune learning rate, trees, depth and leaves.

            Boosting is sensitive to label noise, since it keeps trying to fit the hard (possibly mislabelled) rows. Like all tree models, it needs no scaling and can't extrapolate beyond seen targets.

            **Use it when** you have a tabular problem and care about accuracy. Start with `HistGradientBoosting` and early stopping; compare against a random forest.
        """),
        interview=[
            card("How does gradient boosting work?",
                 "It builds shallow trees sequentially. Each new tree is fit to the negative gradient of the loss with respect to the current predictions, which for squared error is just the residuals, and its output is added scaled by a learning rate. The ensemble improves step by step.",
                 twists=["Why is it called *gradient* boosting if you're fitting residuals?",
                         "What does tree number 50 learn from: the original targets or something else?"]),
            card("Compare random forest and gradient boosting.",
                 "Random forests train deep trees independently on bootstrap samples and average them, mainly cutting variance; more trees never hurt. Boosting trains shallow trees in sequence, each correcting the previous errors, mainly cutting bias; too many rounds overfit. Boosting is usually more accurate but needs tuning.",
                 twists=["Which one can you train on 32 cores in parallel across trees, and why not the other?",
                         "Which is NOT true of boosting: it's sequential; it reduces bias; adding trees can never overfit?"],
                 trap=True),
            card("What does the learning rate do in boosting?",
                 "It scales each tree's contribution. Lower rates take smaller steps, need more trees, and usually generalise better; higher rates converge fast and overfit more easily. Learning rate and number of trees are tuned together, typically with early stopping.",
                 twists=["You halve the learning rate. Roughly what happens to the number of trees early stopping picks?"]),
            card("What makes HistGradientBoosting faster than classic GradientBoosting?",
                 "It bins each feature into at most 255 buckets, so finding the best split scans bins instead of every sorted value. It also handles missing values natively and supports categorical features.",
                 twists=["Your data has 2 million rows and missing values. Which scikit-learn boosting estimator do you reach for, and why?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np

                y = np.array([10.0, 20.0, 30.0])
                pred = np.full(3, y.mean())
                for _ in range(2):
                    residual = y - pred
                    pred = pred + 0.1 * residual
                print(pred.round(3).tolist())
            """, ["[18.1, 20.0, 21.9]", "[19.0, 20.0, 21.0]", "[10.0, 20.0, 30.0]", "[12.0, 20.0, 28.0]"], 0,
                    "Round 1 moves from 20 to 19/21, round 2 adds 10% of the remaining residual: 19 - 0.9 = 18.1, 21 + 0.9 = 21.9."),
            concept("Validation loss for a boosting model starts rising after round 300 of 2000. What's the right fix?",
                    ["Use early stopping so training stops near round 300", "Add more rounds; boosting can't overfit", "Raise the learning rate", "Make the trees deeper"], 0,
                    "Boosting overfits once later trees fit noise. Early stopping on a validation set picks the round count."),
            review("An AI tuned this boosting model. What's the main risk?",
                   r"""
                   from sklearn.ensemble import GradientBoostingRegressor

                   model = GradientBoostingRegressor(
                       n_estimators=3000, learning_rate=1.0, max_depth=10)
                   model.fit(X_train, y_train)
                   print(model.score(X_train, y_train))   # 0.9999
                   """,
                   ["Lines 4-5: huge rounds, full learning rate and deep trees memorise the training data, and only a training score is reported",
                    "Line 4: `max_depth` is ignored by boosting",
                    "Line 6: R² cannot be above 0.99",
                    "Nothing is wrong"], 0,
                   "Use a small learning rate, shallow trees and early stopping, and judge on validation data."),
        ],
        docs="https://scikit-learn.org/stable/modules/ensemble.html",
    ),

    # ------------------------------------------------------------------ SVM and naive Bayes
    topic(
        "ai-model-svm-naive-bayes", "SVMs and naive Bayes", "interview", 2, 5, 20,
        covers=[
            "SVM: maximum-margin boundary, support vectors",
            "C controls how many margin violations are tolerated",
            "kernels (RBF, polynomial) give curved boundaries; gamma",
            "SVMs need scaled features and scale poorly to huge datasets",
            "naive Bayes: Bayes' rule with the naive independence assumption",
            "Gaussian, Multinomial and Bernoulli NB; smoothing",
            "when to use each",
        ],
        brief=md(r"""
            - An **SVM** picks the boundary with the widest **margin** (gap) to the nearest points of each class. Those nearest points are the **support vectors**; the rest don't affect the boundary.
            - `C` sets how much it tolerates points inside the margin: small `C` = wider, softer margin; large `C` = tighter fit, more overfitting risk.
            - **Kernels** let it draw curved boundaries by comparing points with a similarity function. `kernel="rbf"` is the default; `gamma` sets how local each point's influence is.
            - Scale features first. Training gets slow beyond tens of thousands of rows.
            - **Naive Bayes** applies Bayes' rule assuming features are independent given the class. Wrong in practice, but it often still classifies well.
            - Fast, needs little data, a strong baseline for text (`MultinomialNB` on word counts).
            - **Trap:** trusting naive Bayes probabilities as calibrated. They're usually too extreme.
        """),
        deep=md(r"""
            ### SVM in plain words
            Many lines can separate two classes. An SVM picks the one that sits in the middle of the widest empty street between them. Only the points on the edge of the street, the **support vectors**, decide where it goes; moving any other point (without crossing the street) changes nothing.
            ```python
            from sklearn.svm import SVC
            X = [[0], [1], [3], [4]]
            y = [0, 0, 1, 1]
            svm = SVC(kernel="linear", C=1000).fit(X, y)
            svm.support_vectors_      # [[1.], [3.]]: boundary sits at 2
            ```

            ### C: soft margins
            Real data overlaps, so the SVM allows some points inside or across the margin, at a cost scaled by `C`.
            - Small `C`: cheap violations, wide margin, smoother boundary (more bias).
            - Large `C`: violations are expensive, the boundary bends to fit every point (more variance).

            ### Kernels
            A linear boundary can't separate a ring of class A around a blob of class B. A **kernel** measures similarity between two points as if they had been mapped into a richer feature space, without building that space. The **RBF** (Gaussian) kernel scores points as similar when they're close. Its `gamma` sets the reach: large `gamma` means each point influences only its immediate area (wiggly boundary, overfitting); small `gamma` gives smooth boundaries. `C` and `gamma` are tuned together on a grid. The polynomial kernel is the other common choice.

            Practical notes:
            - Distances drive everything, so **scale features**.
            - `SVC` training time grows at least quadratically with the number of samples. For large data use `LinearSVC` or `SGDClassifier`, or another model.
            - `SVC` gives `decision_function` scores. Older code gets `predict_proba` with `SVC(probability=True)`, which runs an extra internal cross-validation; that parameter is deprecated (since scikit-learn 1.9), and the replacement is `CalibratedClassifierCV(SVC(), ensemble=False)`.

            ### Naive Bayes
            Bayes' rule says `P(class | features) ∝ P(class) × P(features | class)`. Estimating `P(features | class)` for every combination is impossible with many features, so naive Bayes assumes the features are **independent given the class**:
            `P(x1, x2, ... | class) = P(x1 | class) × P(x2 | class) × ...`
            Each factor is easy to estimate by counting. Training is one pass over the data.

            Variants:
            - `GaussianNB`: continuous features, each modelled as a normal distribution per class.
            - `MultinomialNB`: counts, such as word counts in documents. The classic spam filter.
            - `BernoulliNB`: binary features (word present or absent).

            **Smoothing** (`alpha=1.0` in `MultinomialNB`, Laplace smoothing) adds a small count to every feature so a word never seen with a class doesn't force that class's probability to zero.

            The independence assumption is almost always false ("free" and "offer" appear together in spam), so the probabilities come out overconfident. The ranking of classes is often still right, which is all classification needs.

            ### When to use each
            - **SVM**: small-to-medium data, many features, clear margins (text with a linear kernel works well). Less used now for big tabular data, where boosting usually wins.
            - **Naive Bayes**: very fast baselines, text classification, tiny datasets, streaming updates. Not when you need trustworthy probabilities.

            **Use it when** you need a quick, honest baseline: `LinearSVC` or `MultinomialNB` on TF-IDF features is a standard first text classifier.
        """),
        interview=[
            card("What is a support vector, and why does an SVM only care about them?",
                 "Support vectors are the training points on or inside the margin. The maximum-margin boundary is fully determined by them; points farther away can move without changing the boundary.",
                 twists=["You delete half the training points but none of the support vectors. What happens to the boundary?"]),
            card("Explain the kernel trick in plain words.",
                 "Some data isn't separable by a straight line in its original features. A kernel computes similarities as if the points were mapped into a richer feature space, so the SVM finds a linear boundary there, which is curved in the original space, without ever building the big feature vectors.",
                 twists=["What do large values of `gamma` do to an RBF SVM's boundary?"]),
            card("What does `C` do in an SVM?",
                 "It's the penalty for margin violations. Small `C` allows more violations for a wider, smoother margin; large `C` tries to classify every training point correctly, risking overfitting.",
                 twists=["Your RBF SVM overfits. Name two hyperparameters and which direction to move each."]),
            card("What is 'naive' about naive Bayes, and why does it still work?",
                 "It assumes features are conditionally independent given the class, which is rarely true. It still works because classification only needs the correct class to get the highest score, and the simplified model needs little data to estimate.",
                 twists=["Which is NOT true: naive Bayes trains fast; its probabilities are usually well calibrated; it is a common text baseline."],
                 trap=True),
            card("Why does naive Bayes need smoothing?",
                 "Without it, a feature value never seen with a class gets probability zero, and because the probabilities are multiplied, that single zero wipes out the whole class. Laplace smoothing adds a small count to every feature.",
                 twists=["A test email contains a word that never appeared in any training spam. What happens with `alpha=0`?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.svm import SVC

                X = [[0], [1], [3], [4]]
                y = [0, 0, 1, 1]
                svm = SVC(kernel="linear", C=1000).fit(X, y)
                print(svm.support_vectors_.ravel().tolist(), svm.predict([[1.9], [2.1]]).tolist())
            """, ["[1.0, 3.0] [0, 1]", "[0.0, 4.0] [0, 1]", "[1.0, 3.0] [1, 1]", "[0.0, 1.0, 3.0, 4.0] [0, 1]"], 0,
                    "The closest points of each class, 1 and 3, are the support vectors, and the boundary sits midway at 2."),
            concept("Which model is the most natural fast baseline for classifying short texts from word counts?",
                    ["MultinomialNB", "SVC with RBF kernel on raw counts and 5 million rows", "KMeans", "PCA"], 0,
                    "Multinomial naive Bayes models word counts directly, trains in one pass, and works with little data."),
            review("An AI wrote this RBF SVM for predicting loan default. What's the main problem?",
                   r"""
                   from sklearn.svm import SVC

                   cols = ["annual_income", "age", "num_late_payments"]
                   svm = SVC(kernel="rbf", C=10, gamma="scale")
                   svm.fit(train[cols], train["default"])
                   print(svm.score(test[cols], test["default"]))
                   """,
                   ["Line 5: features aren't scaled, so income dominates the RBF distances",
                    "Line 4: `gamma='scale'` is not a valid value",
                    "Line 4: RBF SVMs need `probability=True` to predict",
                    "Nothing is wrong"], 0,
                   "The RBF kernel works on distances, so put `StandardScaler` and `SVC` in a `Pipeline`."),
        ],
        docs="https://scikit-learn.org/stable/modules/svm.html",
    ),

    # ------------------------------------------------------------------ clustering
    topic(
        "ai-model-clustering", "Clustering: k-means and DBSCAN", "interview", 2, 5, 22,
        covers=[
            "clustering groups unlabelled rows by similarity",
            "k-means: assign to nearest centroid, move centroids, repeat",
            "k-means++ init, n_init, local minima; scale features",
            "choosing k: elbow on inertia, silhouette score",
            "k-means assumes round, similar-size clusters",
            "DBSCAN: density-based, finds odd shapes, labels noise -1, no k",
            "cluster labels are arbitrary ids",
        ],
        brief=md(r"""
            - Clustering groups rows with no labels. Output: a cluster id per row.
            - **k-means**: pick k centroids, assign each row to the nearest, move each centroid to the mean of its rows, repeat until stable. It minimises **inertia** (sum of squared distances to centroids).
            - It can land in a local minimum, so it runs several starts (`n_init`) with smart **k-means++** seeding. Scale features first.
            - Choose k with the **elbow** (where inertia stops dropping fast) or the **silhouette score** (-1 to 1, higher is better).
            - k-means assumes roughly round, similar-size clusters.
            - **DBSCAN** groups points in dense regions, finds odd shapes, needs no k, and marks sparse points as noise (`-1`). Tune `eps` and `min_samples`.
            - **Trap:** picking k with the lowest inertia. Inertia always falls as k grows.
        """),
        deep=md(r"""
            ### k-means
            ```python
            from sklearn.cluster import KMeans
            km = KMeans(n_clusters=3, n_init=10, random_state=0)
            labels = km.fit_predict(X_scaled)
            km.cluster_centers_, km.inertia_
            ```
            The loop:
            1. place k centroids (k-means++ spreads the starting ones apart),
            2. assign every row to its nearest centroid,
            3. move each centroid to the mean of its assigned rows,
            4. repeat until assignments stop changing.

            Each step lowers inertia, so it always converges, but possibly to a poor local minimum. Running several initialisations (`n_init`) and keeping the best fixes most of that.

            It uses Euclidean distance, so scale features; otherwise the column with the biggest units decides the clusters.

            ### Choosing k
            - **Elbow**: plot inertia for k = 1..10. It always decreases (k = n gives inertia 0), so look for the bend where adding a cluster stops helping much. The bend is often vague.
            - **Silhouette**: for each row, compare `a` (mean distance to its own cluster) with `b` (mean distance to the nearest other cluster): `(b - a) / max(a, b)`. Near 1 means well placed, near 0 on a border, negative probably misassigned. `sklearn.metrics.silhouette_score(X, labels)` averages it; pick the k with the highest value.
            - Business sense often matters more: five customer segments that marketing can act on beat a mathematically optimal 13.

            ### Where k-means fails
            Assigning each row to its nearest centroid draws straight boundaries halfway between centres. So k-means struggles with:
            - elongated or curved clusters (two interleaved moons),
            - clusters of very different sizes or densities,
            - outliers, which drag centroids.

            ### DBSCAN
            DBSCAN defines a cluster as a dense region. A point with at least `min_samples` neighbours within distance `eps` is a **core** point. Clusters grow by linking core points that are within `eps` of each other; points near a cluster but not core join it as border points; everything else is **noise** with label `-1`.
            ```python
            import numpy as np
            from sklearn.cluster import DBSCAN
            X = np.array([[0, 0], [0, 1], [1, 0], [10, 10], [10, 11], [11, 10], [50, 50]])
            DBSCAN(eps=1.5, min_samples=2).fit(X).labels_    # [0, 0, 0, 1, 1, 1, -1]
            ```
            Strengths: any shape, no k, built-in outlier detection. Weaknesses: one `eps` must fit every cluster, so mixed densities are hard (HDBSCAN, also in scikit-learn, handles varying density better). Choosing `eps` takes trial; plotting each point's distance to its k-th nearest neighbour in sorted order and looking for the bend is a common heuristic. It also needs scaled features.

            ### Labels are arbitrary
            Cluster `0` in one run may be cluster `2` in the next. Never compare cluster ids to true labels with plain accuracy. Use `adjusted_rand_score`, which ignores how ids are numbered.

            **Use it when** you want segments, structure discovery or outlier detection without labels: k-means for quick round groups, DBSCAN for odd shapes and noise.
        """),
        interview=[
            card("Walk me through the k-means algorithm.",
                 "Initialise k centroids (k-means++ by default), assign each point to its nearest centroid, recompute each centroid as the mean of its points, and repeat until assignments stop changing. It minimises within-cluster squared distance (inertia) and can get stuck in local minima, so run several initialisations.",
                 twists=["Why can two runs of k-means on the same data give different clusters, and how do you make it stable?"]),
            card("How do you choose k for k-means?",
                 "Plot inertia against k and look for the elbow, compute the silhouette score for each k and take the highest, and sanity-check that the clusters are useful for the task. Never just minimise inertia.",
                 twists=["Why does the k with the lowest inertia always equal the largest k you tried?"],
                 trap=True),
            card("When would you use DBSCAN instead of k-means?",
                 "When clusters have irregular shapes, when you don't know k, or when you want outliers flagged instead of forced into a cluster. DBSCAN groups dense regions and labels sparse points as noise.",
                 twists=["Which is NOT true of DBSCAN: it needs k in advance; it can label points as noise; it struggles when clusters have very different densities?"]),
            card("What assumptions does k-means make about clusters?",
                 "Roughly spherical clusters of similar size and spread, separable by straight boundaries halfway between centroids, in a space where Euclidean distance is meaningful (so features are scaled). Outliers pull centroids.",
                 twists=["Two interleaved half-moon shapes: what does k-means with k=2 do to them?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                from sklearn.cluster import DBSCAN

                X = np.array([[0, 0], [0, 1], [1, 0], [10, 10], [10, 11], [11, 10], [50, 50]], dtype=float)
                labels = DBSCAN(eps=1.5, min_samples=2).fit(X).labels_
                print(labels.tolist())
            """, ["[0, 0, 0, 1, 1, 1, -1]", "[0, 0, 0, 1, 1, 1, 2]", "[0, 0, 0, 0, 0, 0, -1]", "[1, 1, 1, 0, 0, 0, -1]"], 0,
                    "Two dense groups become clusters 0 and 1 in the order they're found. The lone point at (50, 50) has no neighbours within `eps`, so it's noise: `-1`."),
            predict(r"""
                import numpy as np
                from sklearn.cluster import KMeans

                X = np.array([[0, 0], [0, 1], [1, 0], [10, 10], [10, 11], [11, 10]], dtype=float)
                km = KMeans(n_clusters=2, n_init=10, random_state=0).fit(X)
                print(sorted(np.bincount(km.labels_).tolist()), len(set(km.labels_.tolist())))
            """, ["[3, 3] 2", "[2, 4] 2", "[6] 1", "[3, 3] 6"], 0,
                    "The two well-separated groups become two clusters of three. Which group gets id 0 is arbitrary, which is why the sizes are sorted."),
            review("An AI wrote this to pick the number of customer segments. What's wrong?",
                   r"""
                   from sklearn.cluster import KMeans

                   scores = {}
                   for k in range(2, 11):
                       km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(X_scaled)
                       scores[k] = km.inertia_
                   best_k = min(scores, key=scores.get)
                   """,
                   ["Line 7: inertia always drops as k grows, so this always picks 10; use the elbow or silhouette",
                    "Line 5: `n_init=10` makes the result random",
                    "Line 4: k must start at 1",
                    "Nothing is wrong"], 0,
                   "More centroids always mean smaller distances to the nearest one. Compare silhouette scores or look for the elbow instead."),
        ],
        docs="https://scikit-learn.org/stable/modules/clustering.html",
        skill="ml-kmeans",
    ),

    # ------------------------------------------------------------------ PCA
    topic(
        "ai-model-pca", "PCA and dimensionality reduction", "interview", 2, 5, 20,
        covers=[
            "why reduce dimensions: speed, noise, visualisation, curse of dimensionality",
            "principal components are directions of maximum variance, orthogonal",
            "explained variance ratio and choosing the number of components",
            "scale features first",
            "fit on training data only, transform test",
            "PCA is not feature selection; components mix all features",
            "PCA ignores the label and is linear",
        ],
        brief=md(r"""
            - **PCA** finds new axes (**principal components**) along which the data varies most. Component 1 has the most variance, component 2 the most of what's left, and each is perpendicular to the previous ones.
            - Keep the first few components to shrink 100 features to 10 while keeping most of the information.
            - `explained_variance_ratio_` gives each component's share of variance. `PCA(n_components=0.95)` keeps enough components for 95%.
            - PCA centres the data but doesn't scale it. **Standardise first**, or the feature with the biggest units becomes component 1.
            - Fit on training data, then `transform` the test set with the same fitted PCA.
            - Each component mixes **all** original features, so PCA is **not feature selection**.
            - It ignores `y` and only finds linear structure.
            - **Trap:** calling `fit_transform` separately on the test set. You get different axes.
        """),
        deep=md(r"""
            ### Why reduce dimensions
            - Faster training and less memory.
            - Less noise: low-variance directions are often noise.
            - Plotting: squash many features into 2 for a scatter plot.
            - Distance-based models (k-NN, k-means, SVM) suffer when features are many.

            ### What PCA computes
            PCA centres each feature at zero mean, then finds the direction through the data cloud with the largest variance. That's component 1. Component 2 is the direction of largest remaining variance that's perpendicular to component 1, and so on. Mathematically these are the eigenvectors of the covariance matrix; scikit-learn computes them with an SVD. Projecting onto the first k components gives the best k-dimensional linear summary in the squared-error sense.

            ```python
            import numpy as np
            from sklearn.decomposition import PCA
            X = np.array([[0, 0], [1, 1], [2, 2], [3, 3]], dtype=float)
            PCA().fit(X).explained_variance_ratio_   # about [1.0, 0.0]: all points lie on one line
            ```

            ### How many components
            - Sum `explained_variance_ratio_` and keep enough to reach a target such as 90-95%: `PCA(n_components=0.95)`.
            - For plotting, just take 2.
            - When PCA feeds a model, treat `n_components` as a hyperparameter and pick it with cross-validation.

            ### Scale first
            Variance depends on units. A feature in rupees has a huge variance compared with one in years, and PCA will call it the main direction just because of its units.
            ```python
            from sklearn.preprocessing import StandardScaler
            X = np.array([[1, 100], [2, 300], [3, 200], [4, 400]], dtype=float)
            PCA().fit(X).explained_variance_ratio_                       # about [1.0, 0.0]
            PCA().fit(StandardScaler().fit_transform(X)).explained_variance_ratio_  # [0.9, 0.1]
            ```
            Unscaled, the second column wins on units alone. Scaled, the result reflects how the two features move together.

            ### Fit on train only
            ```python
            from sklearn.pipeline import make_pipeline
            pipe = make_pipeline(StandardScaler(), PCA(n_components=0.95), LogisticRegression())
            pipe.fit(X_train, y_train)
            pipe.score(X_test, y_test)
            ```
            The pipeline learns the scaling and the components from training data and applies the same transformation to test data. Fitting PCA again on the test set would produce different axes, so the model would receive numbers that mean something else.

            ### What PCA is not
            - **Not feature selection.** Each component is a weighted mix of every original feature, so you still need all the original columns at prediction time, and components are hard to name. To drop columns, use feature selection (Lasso, permutation importance, `SelectKBest`).
            - **Not supervised.** It keeps high-variance directions, which may not be the ones that predict `y`. A low-variance direction can be the most predictive.
            - **Linear only.** Curved structure (a spiral) needs other methods. For visualising, t-SNE and UMAP are common non-linear choices, but their output distances shouldn't be over-interpreted.

            `inverse_transform` maps reduced data back to the original space (approximately), which is useful for checking how much detail was lost.

            **Use it when** you have many correlated numeric features and want speed, less noise, or a 2-D picture, and you don't need to name the inputs.
        """),
        interview=[
            card("What does PCA do?",
                 "It finds orthogonal directions of maximum variance in the centred data (the principal components) and projects the data onto the first few, reducing dimensions while keeping as much variance as possible. It's computed from the covariance matrix's eigenvectors, usually via SVD.",
                 twists=["Why are principal components perpendicular to each other?"]),
            card("Why should you standardise before PCA?",
                 "PCA ranks directions by variance, and variance depends on units. Without scaling, the feature with the largest numeric range dominates the first component regardless of how informative it is.",
                 twists=["Income in rupees and age in years go into PCA unscaled. What will component 1 basically be?"],
                 trap=True),
            card("Is PCA a feature selection method?",
                 "No. Each component is a linear combination of all original features, so nothing is dropped from the input and you still collect every column. Feature selection keeps a subset of original columns.",
                 twists=["Which is NOT true: PCA reduces the number of columns the model sees; PCA lets you stop collecting some raw features; PCA components mix all features."]),
            card("How do you choose the number of principal components?",
                 "Keep enough to explain a target share of variance (for example 95%) from the cumulative explained variance ratio, or tune the number with cross-validation when PCA feeds a model. For visualisation use 2 or 3.",
                 twists=["Why might the components that keep 95% of the variance still drop the signal that predicts `y`?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                from sklearn.decomposition import PCA
                from sklearn.preprocessing import StandardScaler

                X = np.array([[1, 100], [2, 300], [3, 200], [4, 400]], dtype=float)
                raw = PCA().fit(X).explained_variance_ratio_.round(3).tolist()
                scaled = PCA().fit(StandardScaler().fit_transform(X)).explained_variance_ratio_.round(3).tolist()
                print(raw, scaled)
            """, ["[1.0, 0.0] [0.9, 0.1]", "[0.9, 0.1] [0.9, 0.1]", "[0.5, 0.5] [0.9, 0.1]", "[1.0, 0.0] [1.0, 0.0]"], 0,
                    "Unscaled, the second column's large units take almost all the variance. Scaled, the split reflects the features' correlation (0.8), giving 0.9 and 0.1."),
            concept("After PCA to 10 components, which statement is true?",
                    ["You still need all original features to compute the components", "You can stop collecting 90% of the raw columns", "Each component equals one original feature", "The components are chosen to best predict y"], 0,
                    "Each component is a weighted mix of every original feature, chosen by variance, not by `y`."),
            review("An AI wrote this to reduce dimensions before a classifier. What's wrong?",
                   r"""
                   from sklearn.decomposition import PCA

                   X_train_p = PCA(n_components=10).fit_transform(X_train_scaled)
                   X_test_p = PCA(n_components=10).fit_transform(X_test_scaled)
                   clf.fit(X_train_p, y_train)
                   print(clf.score(X_test_p, y_test))
                   """,
                   ["Line 4: a second PCA fitted on test data has different axes; reuse the training PCA's `transform`",
                    "Line 3: `n_components` must be a fraction",
                    "Line 5: PCA output can't be used for classification",
                    "Nothing is wrong"], 0,
                   "Fit one PCA on training data and call `.transform(X_test_scaled)`. A pipeline does this automatically."),
        ],
        docs="https://scikit-learn.org/stable/modules/decomposition.html",
    ),
]
