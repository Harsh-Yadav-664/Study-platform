from lib import card, concept, md, predict, review, topic

STAGE = {"no": 7, "id": "ai-eval", "title": "Evaluating models",
         "goal": "Pick the right metric, read it correctly, diagnose over- and underfitting, and tune without fooling yourself."}

TOPICS = [
    # ------------------------------------------------------------------ confusion matrix
    topic(
        "ai-eval-confusion", "Confusion matrix, precision, recall and F1", "core", 3, 5, 22,
        covers=[
            "TP, FP, FN, TN and scikit-learn's confusion_matrix layout",
            "precision = TP / (TP + FP); recall = TP / (TP + FN)",
            "F1 as the harmonic mean; F-beta to weight recall",
            "which to favour: cost of a false alarm vs cost of a miss",
            "worked numbers by hand",
            "multi-class averaging: macro, micro, weighted",
            "zero_division when nothing is predicted positive",
        ],
        brief=md(r"""
            - **TP**: predicted yes, was yes. **FP**: predicted yes, was no. **FN**: predicted no, was yes. **TN**: predicted no, was no.
            - `confusion_matrix(y_true, y_pred)` for 0/1 labels is `[[TN, FP], [FN, TP]]`: rows are true labels, columns predictions.
            - **Precision** `TP / (TP + FP)`: of the alarms, how many were real.
            - **Recall** `TP / (TP + FN)`: of the real cases, how many we caught.
            - **F1** `2PR / (P + R)`, the harmonic mean: high only when both are high.
            - Favour recall when a miss is costly (cancer, fraud). Favour precision when a false alarm is costly (spam filter hiding real mail).
            - Multi-class: `average="macro"` treats classes equally; `"weighted"` follows class size; `"micro"` pools all counts.
            - **Trap:** mixing up the matrix layout. In scikit-learn the top-left cell is TN, not TP.
        """),
        deep=md(r"""
            ### Worked example
            Seven emails, three are spam (1). The model flags two, one of them correctly.
            ```python
            from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score

            y_true = [1, 1, 1, 0, 0, 0, 0]
            y_pred = [1, 0, 0, 1, 0, 0, 0]
            confusion_matrix(y_true, y_pred)   # [[3, 1],
                                               #  [2, 1]]
            ```
            Read it as rows = truth, columns = prediction, labels in sorted order (0 then 1):
            - TN = 3 (real mail kept), FP = 1 (real mail flagged)
            - FN = 2 (spam missed), TP = 1 (spam caught)

            Precision = 1 / (1 + 1) = 0.5. Recall = 1 / (1 + 2) = 0.333. F1 = 2 · 0.5 · 0.333 / (0.5 + 0.333) = 0.4. Accuracy = 4/7 = 0.571, which says nothing about which mistakes happened.

            `tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()` unpacks the binary case.

            ### Which to favour
            Ask what each mistake costs.
            - Missing a tumour, a fraudulent payment or a failing part is expensive: push **recall** up and accept more false alarms.
            - Sending a customer's real email to spam, or blocking a legitimate card, annoys people: push **precision** up.
            - When both matter and you need one number, use **F1**. Use **F-beta** (`fbeta_score(y, p, beta=2)`) to weight recall more (beta > 1) or precision more (beta < 1).

            Precision and recall trade off through the decision threshold: flag more and recall rises while precision usually falls. The next topic covers choosing that threshold.

            ### Why harmonic mean
            The arithmetic mean of precision 1.0 and recall 0.01 is about 0.5, which flatters a useless model. The harmonic mean is about 0.02: it is dragged toward the smaller value.

            ### Multi-class
            Each class gets its own precision and recall (one-vs-rest). `classification_report(y_true, y_pred)` prints them all. To combine:
            - `average="macro"`: plain mean over classes. A rare class counts as much as a common one.
            - `average="weighted"`: mean weighted by class support.
            - `average="micro"`: sum TP, FP, FN over classes first. For single-label multi-class this equals accuracy.

            ### Edge cases
            If the model never predicts the positive class, precision is 0/0. scikit-learn warns and returns 0; pass `zero_division=0` (or 1) to choose explicitly. `pos_label=` tells binary metrics which label is "positive" when labels are strings.

            **Use it when** you evaluate any classifier: look at the confusion matrix before any single number.
        """),
        interview=[
            card("Define precision and recall, and give a case where each matters most.",
                 "Precision is TP / (TP + FP): how many predicted positives are correct. Recall is TP / (TP + FN): how many actual positives were found. Recall matters most for cancer screening or fraud, where misses are costly; precision for spam filtering or criminal flags, where false accusations are costly.",
                 twists=["A model flags every transaction as fraud. What are its recall and precision (roughly)?",
                         "You can only manually review 50 alerts a day. Which metric best describes how useful those 50 are?"]),
            card("Why is F1 a harmonic mean and not an arithmetic mean?",
                 "The harmonic mean is dominated by the smaller value, so F1 is high only when both precision and recall are high. An arithmetic mean would give a model with perfect precision and near-zero recall a misleading score around 0.5.",
                 twists=["Precision 0.9, recall 0.1: estimate F1 without a calculator. Is it closer to 0.5 or 0.2?"], trap=True),
            card("Lay out a binary confusion matrix as scikit-learn returns it.",
                 "Rows are true labels and columns are predicted labels, both in sorted order. For 0/1 that is `[[TN, FP], [FN, TP]]`.",
                 twists=["`confusion_matrix(y, p)` returns `[[50, 10], [5, 35]]`. What is the recall for class 1?"], trap=True),
            card("Macro vs weighted vs micro averaging: what's the difference?",
                 "Macro takes the unweighted mean of per-class scores, so small classes count equally. Weighted weights each class by its number of true samples. Micro pools TP, FP and FN across classes first; for single-label multi-class problems micro-F1 equals accuracy.",
                 twists=["Your rare class has F1 0.2 and the two big classes 0.95. Which average hides the problem best?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.metrics import confusion_matrix
                y_true = [1, 1, 1, 0, 0, 0, 0]
                y_pred = [1, 0, 0, 1, 0, 0, 0]
                print(confusion_matrix(y_true, y_pred).tolist())
            """, ["[[3, 1], [2, 1]]", "[[1, 2], [1, 3]]", "[[1, 1], [2, 3]]", "[[3, 2], [1, 1]]"], 0,
                    "Rows are true labels (0, then 1), columns are predictions. True 0s: 3 kept, 1 flagged. True 1s: 2 missed, 1 caught."),
            predict(r"""
                from sklearn.metrics import precision_score, recall_score, f1_score
                y_true = [1, 1, 1, 0, 0, 0, 0]
                y_pred = [1, 0, 0, 1, 0, 0, 0]
                print(round(precision_score(y_true, y_pred), 3), round(recall_score(y_true, y_pred), 3), round(f1_score(y_true, y_pred), 3))
            """, ["0.5 0.333 0.4", "0.333 0.5 0.4", "0.5 0.333 0.417", "0.571 0.333 0.4"], 0,
                    "TP=1, FP=1, FN=2. Precision 1/2, recall 1/3, F1 = 2·(1/2)·(1/3) / (1/2 + 1/3) = 0.4."),
            review("An AI wrote these metric helpers. What's wrong?",
                   r"""
                   def precision(tp, fp, fn):
                       return tp / (tp + fn)

                   def recall(tp, fp, fn):
                       return tp / (tp + fp)
                   """,
                   ["The two formulas are swapped: precision uses FP, recall uses FN",
                    "Both should divide by tp + fp + fn",
                    "Line 2: should be fp / (tp + fp)",
                    "Nothing is wrong"], 0,
                   "Precision asks 'of my alarms, how many were right?' so it divides by TP + FP. Recall asks 'of the real cases, how many did I catch?' so it divides by TP + FN."),
            concept("A cancer screening test sends positives for a cheap follow-up scan. Which metric should you prioritise?",
                    ["Recall", "Precision", "Accuracy", "Specificity"], 0,
                    "Missing a cancer is far worse than an extra scan, so you want to catch as many real cases as possible."),
        ],
        skill="ml-metrics",
        docs="https://scikit-learn.org/stable/modules/model_evaluation.html",
    ),

    # ------------------------------------------------------------------ thresholds and AUC
    topic(
        "ai-eval-thresholds-auc", "Thresholds, ROC-AUC and PR-AUC", "interview", 3, 5, 24,
        covers=[
            "predict uses a fixed cut-off; predict_proba gives scores you can threshold",
            "ROC curve: TPR vs FPR across thresholds",
            "ROC-AUC meaning: chance a random positive outranks a random negative",
            "AUC ignores the threshold and calibration; only ranking matters",
            "PR curve and PR-AUC (average precision); baseline equals the positive rate",
            "why PR-AUC is better for rare positives",
            "picking a threshold on validation data from costs or a recall target",
        ],
        brief=md(r"""
            - `predict` turns scores into labels at a fixed cut-off (0.5 probability for most classifiers). `predict_proba(X)[:, 1]` gives the positive-class probability so you can choose your own.
            - **ROC curve**: true positive rate (recall) vs false positive rate, one point per threshold.
            - **ROC-AUC**: the probability that a random positive gets a higher score than a random negative. 0.5 is random, 1.0 is perfect ranking.
            - AUC only cares about ranking: any order-preserving change to the scores leaves it unchanged.
            - **PR curve**: precision vs recall. **PR-AUC** (`average_precision_score`) has a baseline equal to the positive rate, not 0.5.
            - With rare positives, ROC-AUC can look great while precision is poor. Report PR-AUC too.
            - Pick the threshold on **validation** data, from costs or a target like "recall at least 0.9".
            - **Trap:** `roc_auc_score(y, model.predict(X))`. Pass scores, not labels.
        """),
        deep=md(r"""
            A classifier usually outputs a score. The label comes from comparing the score with a threshold, and different thresholds give different confusion matrices. Threshold-free metrics summarise all of them at once.

            ### ROC and ROC-AUC
            Sweep the threshold from high to low. At each step record **TPR** = TP / (TP + FN) and **FPR** = FP / (FP + TN). Plot TPR against FPR and you get the ROC curve; the area under it is ROC-AUC.
            ```python
            from sklearn.metrics import roc_auc_score
            y = [0, 0, 1, 1]
            s = [0.1, 0.4, 0.35, 0.8]
            roc_auc_score(y, s)   # 0.75
            ```
            Check it by counting pairs: (positive, negative) pairs are (0.35, 0.1) correct, (0.35, 0.4) wrong, (0.8, 0.1) correct, (0.8, 0.4) correct. 3 out of 4 = 0.75. That pair-ranking reading is the cleanest way to explain AUC in an interview.

            Consequences:
            - Multiply or shift the scores, or apply any increasing function: AUC doesn't move.
            - AUC says nothing about whether 0.8 really means 80% risk (that's **calibration**).
            - AUC below 0.5 means the ranking is inverted; flipping the scores would give 1 - AUC.

            ### PR curve and rare positives
            With 1 positive in 1,000, FPR has a huge denominator (all the negatives). Flagging 50 negatives moves FPR by only 0.05, so the ROC curve barely notices, yet precision would be terrible. Precision uses FP directly, so the PR curve does notice.
            ```python
            from sklearn.metrics import average_precision_score
            average_precision_score(y_test, scores)   # PR-AUC; a random model scores about the positive rate
            ```
            A PR-AUC of 0.30 is weak when positives are 50% of data, and strong when they are 0.5%. Always state the base rate next to it.

            ### Picking a threshold
            ```python
            import numpy as np
            from sklearn.metrics import precision_recall_curve

            proba = model.predict_proba(X_val)[:, 1]
            prec, rec, thr = precision_recall_curve(y_val, proba)
            ok = rec[:-1] >= 0.90                 # thresholds that keep recall >= 0.9
            best = thr[ok][np.argmax(prec[:-1][ok])]
            y_pred = (model.predict_proba(X_test)[:, 1] >= best).astype(int)
            ```
            `prec` and `rec` have one more entry than `thr`, hence the `[:-1]`. Other strategies: maximise F1, minimise `cost_fp * FP + cost_fn * FN`, or cap alerts to what a team can review per day. scikit-learn's `TunedThresholdClassifierCV` searches the threshold with cross-validation for you.

            Choose on validation data. Choosing on the test set makes the test score optimistic, like any other tuning.

            **Use it when** errors have different costs or positives are rare: compare models with ROC-AUC and PR-AUC, then set the threshold for the business need.
        """),
        interview=[
            card("What does ROC-AUC measure? Explain it intuitively.",
                 "The probability that the model scores a randomly chosen positive higher than a randomly chosen negative. It summarises ranking quality across all thresholds: 0.5 is random guessing, 1.0 is perfect separation.",
                 twists=["If you square every predicted probability, what happens to ROC-AUC?",
                         "Can a model with ROC-AUC 0.95 still be useless in production? How?"]),
            card("When would you prefer PR-AUC over ROC-AUC?",
                 "When positives are rare and you care about the quality of positive predictions. FPR divides by the large number of negatives, so ROC-AUC can stay high even when most alerts are false; precision exposes that.",
                 twists=["Positives are 0.1% of the data. Model A: ROC-AUC 0.97, PR-AUC 0.08. What does that combination tell you?"]),
            card("How do you choose a classification threshold?",
                 "On validation data, based on the business trade-off: maximise expected value using the costs of FP and FN, meet a minimum recall or precision, maximise F1, or match a review capacity. Then apply that fixed threshold to the test set and production.",
                 twists=["Why is 0.5 not automatically the right threshold?",
                         "What goes wrong if you pick the threshold that maximises F1 on the test set?"]),
            card("What's the baseline value for ROC-AUC and for PR-AUC?",
                 "ROC-AUC of a random model is 0.5 regardless of class balance. A random model's PR-AUC is about the positive rate, so it depends on the data.",
                 twists=["Is a PR-AUC of 0.25 good? What do you need to know first?"], trap=True),
        ],
        checks=[
            predict(r"""
                from sklearn.metrics import roc_auc_score
                y = [0, 0, 1, 1]
                s = [0.1, 0.4, 0.35, 0.8]
                print(roc_auc_score(y, s), roc_auc_score(y, [v * 10 - 3 for v in s]))
            """, ["0.75 0.75", "0.75 1.0", "0.5 0.5", "0.75 0.5"], 0,
                    "3 of the 4 positive-negative pairs are ranked correctly. Scaling and shifting keeps the order, so AUC is unchanged."),
            predict(r"""
                import numpy as np
                p = np.array([0.2, 0.55, 0.7, 0.45, 0.9])
                print((p >= 0.5).astype(int).tolist(), int((p >= 0.6).sum()))
            """, ["[0, 1, 1, 0, 1] 2", "[0, 1, 1, 0, 1] 3", "[0, 1, 1, 1, 1] 2", "[1, 0, 0, 1, 0] 2"], 0,
                    "Raising the threshold from 0.5 to 0.6 drops 0.55, so two rows remain positive. Fewer flags usually means higher precision, lower recall."),
            review("An AI wrote this evaluation. What's wrong?",
                   r"""
                   model = RandomForestClassifier(random_state=0).fit(X_train, y_train)
                   y_pred = model.predict(X_test)
                   print("ROC-AUC:", roc_auc_score(y_test, y_pred))
                   """,
                   ["Line 3: passes hard 0/1 labels, so the AUC reflects one threshold; use `predict_proba(X_test)[:, 1]`",
                    "Line 3: arguments are in the wrong order",
                    "Line 1: random forests have no probabilities",
                    "Nothing is wrong"], 0,
                   "ROC-AUC needs scores to rank across thresholds. With labels there is only one threshold, and the result is usually lower and misleading."),
            concept("Positives are 1% of the test set. A random-guessing model's PR-AUC is about:",
                    ["0.01", "0.5", "0.0", "0.99"], 0,
                    "A random ranker's precision at any recall is the positive rate, so average precision is about 0.01. That's why PR-AUC must be read against the base rate."),
        ],
        skill="ml-metrics",
        docs="https://scikit-learn.org/stable/modules/model_evaluation.html",
    ),

    # ------------------------------------------------------------------ regression metrics
    topic(
        "ai-eval-regression-metrics", "Regression metrics", "core", 3, 4, 18,
        covers=[
            "MAE: average absolute error, same units, robust to outliers",
            "MSE: squares errors, punishes big misses, squared units",
            "RMSE: root of MSE, back in target units; root_mean_squared_error",
            "R²: 1 - SS_res / SS_tot; 0 = predicting the mean; can be negative",
            "MAPE: percentage error, explodes near zero, asymmetric; scikit-learn returns a fraction",
            "argument order: y_true first",
        ],
        brief=md(r"""
            - **MAE** `mean(|y - ŷ|)`: in target units, easy to explain, less sensitive to outliers.
            - **MSE** `mean((y - ŷ)²)`: big errors dominate. Units are squared (rupees²).
            - **RMSE** `sqrt(MSE)`: back in target units, still punishes large misses. `root_mean_squared_error` in scikit-learn.
            - RMSE ≥ MAE always. A big gap means a few large errors.
            - **R²** `1 - SS_res / SS_tot`: 1 is perfect, 0 is no better than predicting the mean, negative is worse than that.
            - **MAPE**: mean of `|y - ŷ| / |y|`. Breaks when `y` is near 0 and penalises over-prediction without limit. scikit-learn returns 0.1 for 10%.
            - **Trap:** `r2_score(y_pred, y_true)`. R² isn't symmetric; `y_true` goes first.
        """),
        deep=md(r"""
            ### Worked example
            ```python
            from sklearn.metrics import mean_absolute_error, mean_squared_error, root_mean_squared_error, r2_score

            y = [3, 5, 10]
            p = [2, 5, 14]            # errors: 1, 0, 4
            mean_absolute_error(y, p)       # 5/3  = 1.667
            mean_squared_error(y, p)        # 17/3 = 5.667
            root_mean_squared_error(y, p)   # 2.38
            ```
            MAE treats the 4-unit miss as four times the 1-unit miss. MSE treats it as sixteen times. Pick the one that matches what hurts: if being off by 40 minutes is much worse than twice being off by 20, squared error fits.

            Older code computes RMSE with `mean_squared_error(..., squared=False)`. That argument has been removed; use `root_mean_squared_error` or `np.sqrt(mean_squared_error(...))`.

            ### R²
            R² compares your errors to those of a model that always predicts the mean of `y_true`:
            ```python
            r2_score([1, 2, 3], [2, 2, 2])   # 0.0   (predicting the mean)
            r2_score([1, 2, 3], [3, 2, 1])   # -3.0  (worse than the mean)
            ```
            It is unitless, which helps when comparing across targets, but "good" depends on the problem: 0.3 can be strong for noisy human behaviour and weak for a physics process. On a test set, R² can be negative, which usually means the model is broken or overfit.

            Order matters. `r2_score(y_true, y_pred)` uses the spread of the true values in the denominator; swapping the arguments uses the predictions' spread and gives a different number. MAE and MSE happen to be symmetric, which hides the bug until you switch metric.

            ### MAPE pitfalls
            MAPE is popular with business teams because "8% off" sounds clear. But:
            - If any true value is 0, the error is a division by zero; scikit-learn guards it with a tiny epsilon, so you get an absurdly large number instead of a crash.
            - Near-zero actuals dominate the average.
            - Under-predicting can cost at most 100%; over-predicting has no cap. So models tuned on MAPE tend to under-forecast.
            - `mean_absolute_percentage_error` returns a fraction (0.1), not a percentage (10).
            Alternatives: MAE on a meaningful scale, or weighted APE (`sum(|y - ŷ|) / sum(|y|)`), which handles zeros in individual rows.

            ### Report against a baseline
            Always compare to a dumb model (`DummyRegressor(strategy="mean")` or "same as last week"). An MAE of 12 means nothing until you know the baseline is 15 or 13.

            **Use it when** your model predicts a number: MAE or RMSE for the size of errors in real units, R² for "how much better than the mean", and MAPE only when no actual is near zero.
        """),
        interview=[
            card("MAE vs RMSE: what's the difference and when do you use each?",
                 "Both are in target units. MAE averages absolute errors and weights all errors linearly, so it's robust to outliers. RMSE squares errors before averaging, so large errors dominate. Use RMSE when big misses are disproportionately bad, MAE when every unit of error costs the same or the data has outliers.",
                 twists=["Your RMSE is 3x your MAE. What does that tell you about the errors?",
                         "Which metric would a single huge outlier in the test set move more?"]),
            card("What does R² mean, and can it be negative?",
                 "R² = 1 - SS_res / SS_tot: the fraction of variance in the target explained compared with always predicting the mean. 1 is perfect and 0 equals the mean baseline. It's negative when the model does worse than predicting the mean, which can happen on test data.",
                 twists=["Your test R² is -0.4. Name two likely causes."], trap=True),
            card("What are the problems with MAPE?",
                 "It's undefined or explodes when actual values are zero or near zero, it lets small actuals dominate, and it is asymmetric: under-forecasts are capped at 100% error while over-forecasts aren't, so optimising it biases forecasts low.",
                 twists=["Daily sales include days with 0 units sold. What happens to MAPE and what would you use instead?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.metrics import mean_absolute_error, mean_squared_error, root_mean_squared_error
                y = [3, 5, 10]
                p = [2, 5, 14]
                print(round(mean_absolute_error(y, p), 3), round(mean_squared_error(y, p), 3), round(root_mean_squared_error(y, p), 3))
            """, ["1.667 5.667 2.38", "1.667 2.38 5.667", "5.0 17.0 4.123", "1.667 5.667 1.291"], 0,
                    "Errors are 1, 0, 4. MAE = 5/3, MSE = (1 + 0 + 16)/3 = 17/3, RMSE = sqrt(17/3) ≈ 2.38."),
            predict(r"""
                from sklearn.metrics import r2_score
                print(r2_score([1, 2, 3], [2, 2, 2]), r2_score([1, 2, 3], [3, 2, 1]))
            """, ["0.0 -3.0", "0.0 0.0", "0.5 -1.0", "1.0 -3.0"], 0,
                    "Predicting the mean (2) gives R² = 0. Reversed predictions have SS_res = 8 against SS_tot = 2, so 1 - 8/2 = -3."),
            review("An AI wrote this report for a regression model. What's wrong?",
                   r"""
                   y_pred = model.predict(X_test)
                   print("MAE:", mean_absolute_error(y_test, y_pred))
                   print("R2: ", r2_score(y_pred, y_test))
                   """,
                   ["Line 3: arguments are swapped; R² isn't symmetric, so `y_test` must come first",
                    "Line 2: MAE arguments are swapped",
                    "Line 3: R² should be computed on training data",
                    "Nothing is wrong"], 0,
                   "R² divides by the spread of the first argument, treated as the truth. MAE is symmetric so line 2 is fine either way."),
            predict(r"""
                from sklearn.metrics import mean_absolute_percentage_error
                print(round(mean_absolute_percentage_error([100, 200], [110, 180]), 3))
            """, ["0.1", "10.0", "15.0", "0.15"], 0,
                    "Errors are 10% and 10%, so the mean is 0.1. scikit-learn returns a fraction, not a percentage."),
        ],
        docs="https://scikit-learn.org/stable/modules/model_evaluation.html",
    ),

    # ------------------------------------------------------------------ bias-variance
    topic(
        "ai-eval-bias-variance", "Bias, variance, overfitting and underfitting", "core", 3, 5, 22,
        covers=[
            "bias: error from a model too simple to capture the pattern",
            "variance: error from a model too sensitive to the training sample",
            "underfitting: train and validation both poor; overfitting: train good, validation poor",
            "the train vs validation gap as the main diagnostic",
            "learning curves: what more data would do",
            "fixes for each case",
        ],
        brief=md(r"""
            - **Underfitting / high bias**: the model is too simple. Train and validation scores are both poor and close together.
            - **Overfitting / high variance**: the model memorised noise. Train score is great, validation is much worse.
            - Look at the **gap** between train and validation score first.
            - **Learning curve**: scores vs training-set size. If validation is still rising and the gap is wide, more data will help. If both curves are flat and low, more data won't; you need a better model or features.
            - Fix underfitting: more features, a more flexible model, less regularisation, train longer.
            - Fix overfitting: more data, regularisation, simpler model (`max_depth`), fewer features, early stopping, dropout.
            - **Trap:** reporting the training score. A deep tree scores 100% on its own training data almost always.
        """),
        deep=md(r"""
            Expected error on new data splits into three parts: **bias** (systematic error from wrong assumptions), **variance** (how much the fitted model would change with a different training sample) and irreducible **noise**. Making a model more flexible lowers bias and raises variance. The aim is the flexibility where their sum is lowest.

            ### Seeing it
            ```python
            import numpy as np
            from sklearn.tree import DecisionTreeClassifier

            rng = np.random.default_rng(0)
            X = rng.normal(size=(60, 2))
            y = (X[:, 0] + rng.normal(size=60) > 0).astype(int)   # noisy labels
            X_tr, X_va, y_tr, y_va = X[:30], X[30:], y[:30], y[30:]

            for depth in [1, None]:
                m = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X_tr, y_tr)
                print(depth, m.score(X_tr, y_tr), m.score(X_va, y_va))
            ```
            The unlimited tree reaches 1.0 on training data because it can carve out every noisy point. Its validation score is lower than its training score by a wide margin: that gap is variance. A depth-1 stump can't memorise, so its train and validation scores sit close together.

            ### Reading train vs validation
            - Train low, validation low and close to it: **underfitting** (high bias).
            - Train high, validation much lower: **overfitting** (high variance).
            - Both high and close: a good fit.
            What counts as "low" depends on a baseline and on how noisy the problem is; compare with a dummy model and, if possible, human-level performance.

            ### Learning curves
            ```python
            from sklearn.model_selection import learning_curve
            sizes, train_scores, val_scores = learning_curve(model, X, y, cv=5, train_sizes=[0.2, 0.4, 0.6, 0.8, 1.0])
            ```
            Plot the mean of each row of scores against `sizes`.
            - **High variance**: training score high, validation lower, and the gap shrinks as data grows. More data helps.
            - **High bias**: both curves converge quickly to a low score. More data barely helps; change the model or features.

            A **validation curve** (`validation_curve`) is the same idea with a hyperparameter on the x-axis, like `max_depth`: training score keeps rising with depth while validation peaks and then falls.

            ### Fixes
            Underfitting: add informative features, use a more flexible model (trees instead of a line, more layers), reduce regularisation, train for more epochs.
            Overfitting: get more data or augment it, regularise (L1/L2, dropout, weight decay), constrain the model (`max_depth`, `min_samples_leaf`, fewer layers), use early stopping, remove noisy features, or average many models (bagging, random forests).

            In deep learning, very large networks can generalise well despite fitting training data perfectly, so "train error zero" alone isn't proof of a problem. The validation score is what decides.

            **Use it when** a model disappoints: compare train and validation scores before changing anything, because the fixes for bias and variance point in opposite directions.
        """),
        interview=[
            card("Explain the bias-variance trade-off.",
                 "Bias is error from overly simple assumptions; variance is error from sensitivity to the particular training sample. More flexible models reduce bias but increase variance. Good generalisation comes from the complexity that minimises their combined error on unseen data.",
                 twists=["Does a 1-nearest-neighbour classifier have high bias or high variance? What about k = n?"]),
            card("Your model scores 0.99 on training and 0.72 on validation. What's happening and what do you try?",
                 "Overfitting (high variance). Try regularisation, a simpler or more constrained model, more training data or augmentation, fewer or less noisy features, and early stopping. Also check for leakage between training rows that inflates the training score.",
                 twists=["Would adding more features help here? Why probably not?",
                         "Which is NOT a fix for this: increasing max_depth, adding dropout, collecting more data, increasing alpha?"]),
            card("How do you tell from a learning curve whether more data will help?",
                 "If the validation score is still rising with training size and there's a sizeable gap to the training score, more data should help (variance problem). If both curves have flattened at a similar, unsatisfying score, more data won't; the model is too simple (bias problem).",
                 twists=["Both curves meet at 0.65 by 20% of the data. Your manager offers to label 10x more data. What do you say?"]),
            card("Train 0.70, validation 0.69, and a simple baseline gets 0.68. Diagnosis?",
                 "Underfitting: the model barely beats the baseline and shows no gap. It needs more capacity, better features or less regularisation, not more data or more regularisation.",
                 twists=["Why would adding dropout make this worse?"], trap=True),
        ],
        checks=[
            predict(r"""
                import numpy as np
                from sklearn.tree import DecisionTreeClassifier
                rng = np.random.default_rng(0)
                X = rng.normal(size=(60, 2))
                y = (X[:, 0] + rng.normal(size=60) > 0).astype(int)
                tree = DecisionTreeClassifier(random_state=0).fit(X[:30], y[:30])
                print(tree.score(X[:30], y[:30]), tree.score(X[30:], y[30:]) < 1.0)
            """, ["1.0 True", "1.0 False", "0.5 True", "0.85 True"], 0,
                    "An unlimited tree separates every distinct training point, so training accuracy is 1.0. With noisy labels it can't be perfect on new rows."),
            review("An AI wrote this model report. What's the problem?",
                   r"""
                   model = DecisionTreeClassifier(random_state=0)
                   model.fit(X_train, y_train)
                   acc = model.score(X_train, y_train)
                   print(f"Model accuracy: {acc:.1%}  -> ready to deploy")
                   """,
                   ["Line 3: scores on the training data, which an unconstrained tree memorises; report validation or test accuracy",
                    "Line 1: `random_state` makes the tree overfit",
                    "Line 4: the format string is wrong",
                    "Nothing is wrong"], 0,
                   "Training accuracy measures memorisation, not generalisation. A full-depth tree will usually print 100% here."),
            concept("Train and validation error are both high and close together. Which change is most likely to help?",
                    ["Use a more flexible model or add better features",
                     "Collect more training data",
                     "Increase regularisation strength",
                     "Reduce max_depth"], 0,
                    "Both errors high with a small gap means high bias. More data and more regularisation target variance and won't fix it."),
        ],
        docs="https://scikit-learn.org/stable/modules/learning_curve.html",
    ),

    # ------------------------------------------------------------------ regularisation
    topic(
        "ai-eval-regularisation", "Regularisation: L1 and L2", "interview", 3, 5, 22,
        covers=[
            "regularisation adds a penalty on weight size to the loss",
            "L2 (Ridge): sum of squared weights, shrinks all weights smoothly",
            "L1 (Lasso): sum of absolute weights, drives some weights to exactly zero",
            "why L1 gives sparse weights",
            "alpha vs C: strength vs inverse strength; scikit-learn 1.10 LogisticRegression uses alpha and l1_ratio",
            "Elastic Net; scale features first; intercept not penalised",
            "regularisation in neural nets: weight decay, dropout, early stopping",
        ],
        brief=md(r"""
            - Regularisation adds a penalty for large weights: `loss + alpha * penalty(w)`. Smaller weights mean a smoother, less overfit model.
            - **L2 / Ridge**: penalty `sum(w²)`. Shrinks every weight toward 0, rarely to exactly 0. Good with correlated features.
            - **L1 / Lasso**: penalty `sum(|w|)`. Sets some weights to **exactly 0**, so it also selects features.
            - **Elastic Net** mixes both (`l1_ratio`).
            - `alpha`: bigger means stronger penalty. `C` (SVM, older `LogisticRegression`): bigger means **weaker** penalty, `C = 1/alpha`.
            - Scale features first, or the penalty hits features unevenly.
            - Neural nets: weight decay (L2-style shrinkage), dropout and early stopping play the same role.
            - **Trap:** raising `C` to "regularise more". It does the opposite.
        """),
        deep=md(r"""
            A linear model with many features can fit noise by giving large weights to features that happen to line up with it. Penalising weight size forces it to spend weight only where it buys a real drop in error.

            ```
            Ridge:       minimise  MSE + alpha * sum(w_j ** 2)
            Lasso:       minimise  MSE + alpha * sum(|w_j|)
            Elastic Net: a mix of both, controlled by l1_ratio
            ```
            scikit-learn's exact scaling of each term differs slightly per estimator, but the idea is the same. The intercept is not penalised.

            ### L1 gives exact zeros, L2 doesn't
            ```python
            import numpy as np
            from sklearn.linear_model import Lasso, Ridge

            rng = np.random.default_rng(0)
            X = rng.normal(size=(50, 4))
            y = 3 * X[:, 0] + 0.5 * X[:, 1] + rng.normal(scale=0.5, size=50)   # features 2, 3 are noise

            Lasso(alpha=0.2).fit(X, y).coef_   # about [2.75, 0.25, 0.0, 0.0]
            Ridge(alpha=0.2).fit(X, y).coef_   # four non-zero values
            ```
            Why: look at the penalty's slope near zero. For L2, the slope of `w²` is `2w`, which fades as `w` approaches 0, so the push toward zero becomes tiny and the weight settles at a small non-zero value. For L1, the slope of `|w|` is a constant ±1 however small `w` gets. If a feature's benefit to the loss is smaller than that constant push, the best value is exactly 0. Geometrically, the L1 constraint region is a diamond with corners on the axes, and the optimum often lands on a corner where some coordinates are zero.

            Lasso also shrinks the real weights (3 became about 2.75). With highly correlated features, Lasso tends to keep one and drop the rest somewhat arbitrarily; Ridge spreads weight across them. Elastic Net (`ElasticNet(alpha=..., l1_ratio=0.5)`) gets sparsity with more stability.

            ### Strength knobs
            - `Ridge`, `Lasso`, `ElasticNet`: `alpha`, larger = stronger.
            - `SVC`, `LinearSVC`: `C`, larger = weaker (less penalty, fits training data harder).
            - `LogisticRegression`: in scikit-learn 1.10, strength is `alpha` (with `alpha = 1/C`) and the L1/L2 mix is `l1_ratio` (0 = L2, 1 = L1). `C` still works but is deprecated, and `penalty` is no longer accepted (passing it raises `TypeError`). Code written for earlier versions uses `C` and `penalty="l1"` / `"l2"`; check your installed version's docs.

            Tune the strength on a log scale (`[0.001, 0.01, 0.1, 1, 10, 100]`) with cross-validation. Too much regularisation underfits: all weights collapse toward zero.

            ### Scale first
            The penalty compares weights across features. A feature in kilometres and one in millimetres need weights a million-fold apart for the same effect, so the penalty would crush one and ignore the other. Put a `StandardScaler` before the model in a pipeline.

            ### Beyond linear models
            In neural networks, **weight decay** shrinks every weight a little at each step, the same idea as L2 (`torch.optim.AdamW(params, weight_decay=0.01)`); **dropout** randomly zeroes activations during training, and **early stopping** halts training when validation loss stops improving. Tree models regularise through `max_depth`, `min_samples_leaf` and, in boosting, the learning rate.

            **Use it when** a model overfits or has many features relative to rows. Reach for L1 when you also want a smaller set of features.
        """),
        interview=[
            card("What's the difference between L1 and L2 regularisation?",
                 "L1 penalises the sum of absolute weights and drives some weights to exactly zero, giving sparse models and implicit feature selection. L2 penalises the sum of squared weights and shrinks all weights smoothly without zeroing them, which handles correlated features more gracefully.",
                 twists=["You have 10,000 features and suspect only 50 matter. Which penalty and why?",
                         "Two features are near-duplicates. How do Lasso and Ridge treat them differently?"]),
            card("Why does L1 produce sparse weights?",
                 "The L1 penalty's gradient has constant size no matter how small the weight is, so it keeps pushing a weight toward zero until it's exactly zero whenever the feature's benefit is smaller than that push. L2's gradient shrinks with the weight, so the push fades and weights stay small but non-zero. Geometrically, the L1 constraint has corners on the axes.",
                 twists=["Explain sparsity using the shape of the L1 and L2 constraint regions."]),
            card("In scikit-learn, does increasing `C` increase or decrease regularisation?",
                 "Decrease. `C` is the inverse of regularisation strength (as in SVMs), so a larger `C` fits the training data harder. `alpha` in Ridge/Lasso (and in `LogisticRegression` from scikit-learn 1.10) is the strength itself.",
                 twists=["Your SVM overfits. Do you move `C` from 1 to 10 or to 0.1?"], trap=True),
            card("Why should you scale features before regularised regression?",
                 "The penalty treats all weights equally, but a weight's size depends on its feature's units. Without scaling, features in large units get tiny weights and escape the penalty, while small-unit features are over-penalised.",
                 twists=["What happens to a Lasso model if one feature is in rupees and another in crores, unscaled?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                from sklearn.linear_model import Lasso, Ridge
                rng = np.random.default_rng(0)
                X = rng.normal(size=(50, 4))
                y = 3 * X[:, 0] + 0.5 * X[:, 1] + rng.normal(scale=0.5, size=50)
                lasso = Lasso(alpha=0.2).fit(X, y)
                ridge = Ridge(alpha=0.2).fit(X, y)
                print(int((lasso.coef_ == 0).sum()), int((ridge.coef_ == 0).sum()))
            """, ["2 0", "0 2", "2 2", "0 0"], 0,
                    "Lasso zeroes the two pure-noise features. Ridge shrinks them but leaves them non-zero."),
            predict(r"""
                import numpy as np
                from sklearn.linear_model import Ridge
                rng = np.random.default_rng(0)
                X = rng.normal(size=(50, 1))
                y = 3 * X[:, 0] + rng.normal(scale=0.5, size=50)
                print([round(float(Ridge(alpha=a).fit(X, y).coef_[0]), 1) for a in [0.01, 100, 10000]])
            """, ["[2.9, 0.9, 0.0]", "[0.0, 0.9, 2.9]", "[2.9, 2.9, 2.9]", "[2.9, 0.0, 0.0]"], 0,
                    "Bigger `alpha` means stronger shrinkage. A huge alpha pushes the weight close to zero: the model underfits."),
            review("An AI wrote this to find which features matter. What's the problem?",
                   r"""
                   # columns: income_rupees (~1e5..1e7), age_years (20..80), num_loans (0..10)
                   lasso = Lasso(alpha=1.0).fit(X_train, y_train)
                   for name, w in zip(cols, lasso.coef_):
                       print(name, "important" if w != 0 else "drop")
                   """,
                   ["Line 2: features aren't scaled, so which weights hit zero depends on units, not importance",
                    "Line 2: Lasso can't set weights to zero; use Ridge",
                    "Line 4: should test `w > 0`",
                    "Nothing is wrong"], 0,
                   "Unscaled, `income_rupees` needs only a tiny weight and barely feels the penalty, while small-range features get zeroed. Standardise first (in a pipeline)."),
            concept("Your SVC with `C=1.0` overfits badly. Which change adds regularisation?",
                    ["Set `C=0.1`", "Set `C=10`", "Set `C=1.0` and add more features", "Remove the StandardScaler"], 0,
                    "`C` is inverse regularisation strength. Smaller `C` means a stronger penalty and a simpler decision boundary."),
        ],
        skill="ml-linear-models",
        docs="https://scikit-learn.org/stable/modules/linear_model.html",
    ),

    # ------------------------------------------------------------------ tuning
    topic(
        "ai-eval-tuning", "Hyperparameter tuning", "interview", 3, 5, 24,
        covers=[
            "parameters (learned) vs hyperparameters (chosen)",
            "GridSearchCV: every combination; cost = combinations x folds",
            "RandomizedSearchCV: sample n_iter combinations from distributions",
            "why random search often beats grid search; log scales",
            "best_params_, best_score_, refit and best_estimator_",
            "never tune on the test set; best_score_ is optimistic",
            "nested CV for an unbiased estimate; tuning through a Pipeline",
        ],
        brief=md(r"""
            - **Parameters** are learned in `fit` (weights). **Hyperparameters** are chosen by you (`max_depth`, `alpha`, `n_neighbors`).
            - `GridSearchCV` tries every combination with cross-validation. Cost = combinations × folds fits.
            - `RandomizedSearchCV` samples `n_iter` combinations from lists or distributions. With the same budget it usually finds better values when only a few hyperparameters matter.
            - Search strength-like values on a log scale: `[0.001, 0.01, 0.1, 1, 10]`.
            - After search: `best_params_`, `best_score_`, and `best_estimator_`, refit on all training data (`refit=True`).
            - `best_score_` is optimistic: it's the best of many tries. Confirm on the test set once, or use **nested CV**.
            - Tune a pipeline with `step__param` names so preprocessing is refit per fold.
            - **Trap:** looping over settings and keeping the one with the best test score.
        """),
        deep=md(r"""
            ### Grid search
            ```python
            from sklearn.model_selection import GridSearchCV
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.svm import SVC

            pipe = make_pipeline(StandardScaler(), SVC())
            grid = {"svc__C": [0.1, 1, 10, 100], "svc__gamma": [0.001, 0.01, 0.1]}
            search = GridSearchCV(pipe, grid, cv=5, scoring="f1", n_jobs=-1)
            search.fit(X_train, y_train)      # 4 * 3 combinations * 5 folds = 60 fits (+1 refit)
            search.best_params_, search.best_score_
            search.best_estimator_.predict(X_test)
            ```
            Grid search is exhaustive and easy to reason about, but cost multiplies with every hyperparameter you add. `search.cv_results_` holds every combination's mean and std; load it into a DataFrame to see how sensitive the model is.

            ### Random search
            ```python
            from scipy.stats import loguniform, randint
            from sklearn.model_selection import RandomizedSearchCV
            from sklearn.ensemble import RandomForestClassifier

            dist = {"max_depth": randint(2, 20), "min_samples_leaf": randint(1, 20), "max_features": [0.3, 0.5, 0.8]}
            search = RandomizedSearchCV(RandomForestClassifier(random_state=0), dist, n_iter=40,
                                        cv=5, scoring="roc_auc", random_state=0)
            ```
            Why it often wins: typically only one or two hyperparameters really matter. A 5×5 grid tests just 5 distinct values of the important one; 25 random samples test 25 distinct values. Use `loguniform(1e-4, 1e2)` for strength-like values. Smarter options (Bayesian optimisation with tools like Optuna, or scikit-learn's successive halving) spend more trials in promising regions.

            ### Never tune on the test set
            ```python
            # Wrong
            for a in [0.01, 0.1, 1, 10]:
                score = Ridge(alpha=a).fit(X_train, y_train).score(X_test, y_test)
            ```
            Picking the best `a` this way makes the test set a validation set. The reported score is now biased upward and you have no clean estimate left. Tune with CV on training data; touch the test set once at the end.

            ### Nested CV
            Even `best_score_` is optimistic because it's the maximum over many noisy estimates. **Nested CV** wraps the whole search in an outer loop: the inner CV picks hyperparameters, the outer fold (never seen by the inner search) scores the result.
            ```python
            from sklearn.model_selection import cross_val_score
            inner = GridSearchCV(pipe, grid, cv=3)
            outer_scores = cross_val_score(inner, X, y, cv=5)
            ```
            It estimates how well the *whole procedure* (search plus refit) generalises. It costs outer × inner × combinations fits, so it's used for small datasets or when you need a trustworthy number, such as comparing two model families in a paper.

            ### Practical order
            Get a baseline with defaults. Tune the one or two hyperparameters known to matter most for that model. Stop when CV gains are smaller than the std across folds: past that you are fitting noise in the validation scores.

            **Use it when** defaults aren't good enough. Keep the search inside CV on training data, and leave the test set for the final check.
        """),
        interview=[
            card("What is the difference between a parameter and a hyperparameter?",
                 "Parameters are learned from data during training, like linear weights or tree split thresholds. Hyperparameters are set before training and control how learning happens, like `max_depth`, `alpha`, learning rate or number of neighbours; they're chosen by validation.",
                 twists=["Is the number of trees in a random forest a parameter or a hyperparameter? And the split thresholds inside them?"]),
            card("Grid search vs random search: when would you use each?",
                 "Grid search for a small number of hyperparameters with a few known candidate values. Random search when there are many hyperparameters or wide ranges: with the same budget it tries more distinct values of each, which matters because usually only a few hyperparameters have a big effect.",
                 twists=["With a budget of 25 fits and 2 hyperparameters, only one of which matters, how many distinct values of the important one does a 5x5 grid try vs random search?"]),
            card("Why shouldn't you tune hyperparameters on the test set?",
                 "Selecting settings by test score fits them to that particular test set, so the final test score is optimistically biased and no longer estimates performance on new data. Tune with cross-validation or a validation set and use the test set once.",
                 twists=["You tried 200 configurations on the test set and the best is 0.91. Is the real expected performance higher, lower, or about 0.91?"], trap=True),
            card("What is nested cross-validation and why use it?",
                 "An outer CV loop for evaluation wrapped around an inner CV loop for hyperparameter search. Each outer test fold is never seen by the search, so the averaged outer score is an unbiased estimate of the whole tuning procedure. Plain `best_score_` is biased upward because it's the max over many candidates.",
                 twists=["Nested CV gives 0.84 but GridSearchCV's best_score_ said 0.88. Which do you report and why do they differ?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.model_selection import ParameterGrid
                grid = {"max_depth": [2, 4, 8], "min_samples_leaf": [1, 5]}
                n = len(ParameterGrid(grid))
                print(n, n * 5)
            """, ["6 30", "5 25", "6 6", "3 15"], 0,
                    "3 × 2 = 6 combinations. With `cv=5`, GridSearchCV fits 30 models, plus one final refit on all training data."),
            predict(r"""
                import numpy as np
                from sklearn.linear_model import Ridge
                from sklearn.model_selection import GridSearchCV
                rng = np.random.default_rng(0)
                X = rng.normal(size=(40, 1))
                y = 2 * X[:, 0] + rng.normal(scale=0.3, size=40)
                gs = GridSearchCV(Ridge(), {"alpha": [0.1, 10, 1000]}, cv=4).fit(X, y)
                print(gs.best_params_)
            """, ["{'alpha': 0.1}", "{'alpha': 10}", "{'alpha': 1000}", "{'alpha': [0.1, 10, 1000]}"], 0,
                    "The signal is strong and clean, so the weakest penalty fits best. `alpha=1000` shrinks the slope toward zero and underfits."),
            review("An AI wrote this tuning loop. What's wrong?",
                   r"""
                   best_a, best = None, -1
                   for a in [0.01, 0.1, 1, 10, 100]:
                       m = Ridge(alpha=a).fit(X_train, y_train)
                       s = m.score(X_test, y_test)
                       if s > best:
                           best_a, best = a, s
                   print(f"best alpha={best_a}, expected R2 on new data={best:.3f}")
                   """,
                   ["Line 4: choosing alpha by test score makes the reported R² optimistic; tune with CV on training data",
                    "Line 1: `best` should start at 0",
                    "Line 3: Ridge needs `max_iter`",
                    "Nothing is wrong"], 0,
                   "The test set has become a validation set. Use `GridSearchCV` (or `RidgeCV`) on the training data, then score the chosen model on the test set once."),
            concept("Which number is an unbiased estimate of how well your tuning procedure generalises?",
                    ["The mean outer-fold score from nested CV",
                     "`best_score_` from GridSearchCV",
                     "The best of several test-set scores",
                     "The training score of `best_estimator_`"], 0,
                    "Only the outer folds of nested CV are untouched by the search. `best_score_` is the maximum over candidates and is optimistic."),
        ],
        docs="https://scikit-learn.org/stable/modules/grid_search.html",
    ),
]
