from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-eval-confusion": {
        "hook": hook(
            picture="Think of the metal detector at a railway station. Precision asks: of the people it beeped at, how many really carried metal? Recall asks: of the people carrying metal, how many did it beep at? Turn the sensitivity up and recall rises, but so do the innocent beeps.",
            remember="Precision is how far you can trust an alarm. Recall is the share of real cases caught. Favour the one whose mistake costs more.",
        ),
        "checks": [
            scenario(
                "A support-ticket classifier sorts tickets into 5 categories. 'Fraud report' is only 2% of tickets but the one the bank cares about most. Weighted F1 is 0.91, macro F1 is 0.62. Your manager wants one number for the slide. What do you advise?",
                ["Report weighted F1, because it reflects how many tickets are handled correctly",
                 "Report macro F1 and show per-class recall, because the gap means small classes like fraud are handled badly",
                 "Report accuracy, since it's the same as micro F1 and easier to explain",
                 "Average weighted and macro F1 to balance the two views"], 1,
                "Weighted F1 is dominated by the big classes, so it hides a weak fraud class. Macro F1 gives every class an equal vote, and the 0.29 gap is a warning. Showing the fraud row of the per-class report makes the problem concrete.",
            ),
            order(
                "Arrange the lines to compute precision, recall and F1 by hand, printing `0.6 0.75 0.667`.",
                ["import numpy as np",
                 "y, p = np.array([1, 0, 1, 1, 0, 0, 1, 0]), np.array([1, 1, 0, 1, 0, 0, 1, 1])",
                 "tp, fp, fn = [int(((p == a) & (y == b)).sum()) for a, b in [(1, 1), (1, 0), (0, 1)]]",
                 "precision, recall = tp / (tp + fp), tp / (tp + fn)",
                 "f1 = 2 * precision * recall / (precision + recall)",
                 "print(round(precision, 2), round(recall, 2), round(f1, 3))"],
                "Counts first (TP 3, FP 2, FN 1), then the two ratios, then their harmonic mean. F1 sits nearer the smaller of the two, which is why it punishes a lopsided model.",
                expect="0.6 0.75 0.667",
            ),
            predict(
                """
                # a fraud model on a quiet day: it flagged nothing, and 4 frauds happened
                tp, fp, fn = 0, 0, 4
                print(tp / (tp + fn))
                print(tp / (tp + fp))
                """,
                ["0.0\nError: ZeroDivisionError", "0.0\n0.0", "0.0\n1.0", "Error: ZeroDivisionError", "1.0\n0.0"], 0,
                "Recall is 0/4 = 0.0. Precision is 0/0, which is undefined: plain Python raises. scikit-learn warns and uses `zero_division` (0 by default) instead, which can quietly hide a model that never predicts positive.",
            ),
        ],
    },
    "ai-eval-thresholds-auc": {
        "hook": hook(
            picture="ROC-AUC is a tournament of pairs. Pick one real fraud and one honest transaction at random and ask which one the model scored as more suspicious. AUC is how often the fraud wins. It never asks where you draw the line between 'flag' and 'pass', only whether the order is right.",
            remember="AUC grades the ranking. The threshold is a separate business decision, chosen on validation data.",
        ),
        "checks": [
            scenario(
                "A teammate's model for a disease affecting 0.5% of patients has ROC-AUC 0.93, and they call it ready. At the threshold you'd actually use, 9 of every 10 alerts turn out to be healthy people. How can both be true?",
                ["The ROC-AUC must be miscalculated; a 0.93 model can't have such poor precision",
                 "ROC-AUC uses FPR, whose denominator is the huge negative class, so a small FPR still means many false alarms; check PR-AUC and precision at the threshold",
                 "The threshold is too high; lowering it will raise precision",
                 "ROC-AUC measures calibration, and the probabilities are just too high"], 1,
                "With 199 healthy people per patient, even a 3% false positive rate swamps the true positives. ROC-AUC stays high because FPR looks small. PR-AUC and precision at the operating point show what doctors will experience. Lowering the threshold usually lowers precision further.",
            ),
            fill(
                "A screening rule must catch at least 3 of the 4 positives with as few false alarms as possible. Fill in the threshold.",
                """
                import numpy as np
                y = np.array([1, 0, 1, 0, 1, 0, 0, 1])
                s = np.array([0.9, 0.8, 0.7, 0.4, 0.35, 0.3, 0.2, 0.1])
                t = ____
                pred = s >= t
                print(int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum()))
                """,
                ["0.5", "0.3", "0.35", "0.1"], 2,
                "At 0.35 you catch 0.9, 0.7 and 0.35 (3 positives) with 2 false alarms (0.8, 0.4). At 0.3 you still catch 3 but add a third false alarm; at 0.5 you catch only 2. Choose the highest threshold that meets the recall target.",
                expect="3 2",
            ),
            predict(
                """
                import numpy as np
                pos = np.array([0.9, 0.5])              # scores of real positives
                neg = np.array([0.5, 0.2, 0.6, 0.95])   # scores of negatives
                wins = (pos[:, None] > neg).sum() + 0.5 * (pos[:, None] == neg).sum()
                print(wins / (len(pos) * len(neg)))
                """,
                ["0.5", "0.625", "0.75", "0.5625", "0.4375"], 3,
                "This is ROC-AUC computed from pairs: 8 positive-negative pairs, 4 clear wins and one tie worth half, so 4.5 / 8. Ignoring the tie gives 0.5 and counting it as a win gives 0.625.",
            ),
        ],
    },
    "ai-eval-regression-metrics": {
        "hook": hook(
            picture="Over five rides, cab app A's arrival estimate is 3 minutes off every time. App B is spot on four times and 15 minutes off once. Both have an MAE of 3 minutes. But RMSE squares each miss first, so B's one bad ride pushes its RMSE to 6.7. Pick the metric that hurts the way your users hurt.",
            remember="MAE is the typical miss, RMSE punishes big misses, R² compares you with guessing the mean, MAPE breaks near zero.",
        ),
        "checks": [
            scenario(
                "You forecast daily sales for each item in a kirana chain. Many items sell 0-3 units a day. The forecast's MAPE is 340%, yet store managers say the forecasts are fine. What's going on?",
                ["The model is badly overfitting; retrain with stronger regularisation",
                 "MAPE should be multiplied by 100 to compare properly",
                 "MAPE divides by the actual value, so a miss of 2 on a day that sold 1 counts as 200%; use MAE or total absolute error / total sales (WAPE)",
                 "MAPE ignores small items, so the error must come from the big sellers"], 2,
                "Percentage error explodes when actuals are near zero and is undefined at zero. A two-unit miss is tiny for a store but huge as a percentage of one. MAE, or summing absolute errors over summed sales, measures what managers feel.",
            ),
            order(
                "Arrange the lines to compute R² by hand, printing `0.915`.",
                ["import numpy as np",
                 "y, p = np.array([10.0, 20.0, 30.0]), np.array([12.0, 18.0, 33.0])",
                 "ss_res, ss_tot = ((y - p) ** 2).sum(), ((y - y.mean()) ** 2).sum()",
                 "r2 = 1 - ss_res / ss_tot",
                 "print(round(float(r2), 3))"],
                "The model's squared error (17) is compared with the error of always predicting the mean (200). R² = 1 - 17/200. A model worse than the mean makes the ratio exceed 1 and R² negative.",
                expect="0.915",
            ),
            review(
                "An AI wrote this RMSE helper. What's wrong?",
                """
                import numpy as np

                def rmse(y_true, y_pred):
                    err = np.asarray(y_true) - np.asarray(y_pred)
                    return np.sqrt(np.mean(err) ** 2)
                """,
                ["Line 4: `y_true - y_pred` gives negative errors, so RMSE can come out negative",
                 "Line 5: it should use `np.mean(np.abs(err))`",
                 "Line 5: it squares the mean error instead of averaging squared errors, so +10 and -10 cancel to 0",
                 "Nothing is wrong"], 2,
                "RMSE is `sqrt(mean(err ** 2))`. Squaring after the mean lets over- and under-predictions cancel, so a model that is 10 off both ways scores 0. `np.abs` would give MAE, a different metric, and the sign of `err` doesn't matter once you square each error.",
            ),
        ],
    },
    "ai-eval-bias-variance": {
        "hook": hook(
            picture="Two students prepare for a maths exam. One learnt a single formula and uses it on every question: wrong in the same way each time (high bias). The other memorised the answers to last year's paper: perfect on that paper, lost the moment the numbers change (high variance).",
            remember="Train poor and validation poor: underfitting, add capacity. Train great, validation poor: overfitting, add data or constrain.",
        ),
        "checks": [
            scenario(
                "Your learning curve: as training rows grow from 2,000 to 20,000, validation accuracy climbs from 0.71 to 0.83 and is still rising, while training accuracy drops from 0.99 to 0.93. A labelling vendor offers 30,000 more labelled rows for ₹2 lakh. Is it worth it?",
                ["No: training accuracy is falling, so more data is making the model worse",
                 "No: the gap shows high bias, which more data can't fix",
                 "Only if you also switch to a simpler model",
                 "Probably yes: the gap is closing and validation is still rising, the signature of variance that more data reduces"], 3,
                "Falling train and rising validation scores that haven't met yet mean the model is still learning from more examples. If both curves had flattened together at a low score, more data would be wasted money. A falling training score here is the model memorising less, which is good.",
            ),
            fill(
                "Five points, one polynomial. Which degree makes the training error exactly zero (the textbook overfit)?",
                """
                import numpy as np
                x = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
                y = np.array([1.0, 2.9, 5.2, 7.1, 8.8])
                coef = np.polyfit(x, y, ____)
                train_err = np.abs(np.polyval(coef, x) - y).max()
                print(train_err < 1e-6)
                """,
                ["1", "2", "4", "3"], 2,
                "A degree-4 polynomial has 5 coefficients, enough to pass through 5 points exactly, noise included. Zero training error says nothing about new x values. The data is nearly a straight line, so degree 1 is the honest model.",
                expect="True",
            ),
            review(
                "An AI suggested this fix. What's wrong?",
                """
                # train accuracy 0.99, validation accuracy 0.71 -> model is underfitting, make it bigger
                model = RandomForestClassifier(n_estimators=500, max_depth=None, min_samples_leaf=1)
                model.fit(X_train, y_train)
                """,
                ["Line 2: 500 trees will overfit far more than the default 100",
                 "Line 1: a 0.99 vs 0.71 gap is overfitting; limit depth or raise `min_samples_leaf`, or get more data",
                 "Line 3: the model should be fitted on the validation set too",
                 "Nothing is wrong: forests can't overfit"], 1,
                "A high training score with a much lower validation score is high variance, so making trees bigger is the wrong direction. Adding trees to a random forest doesn't increase overfitting; it only averages more trees. Forests can still overfit through very deep trees and tiny leaves.",
            ),
        ],
    },
    "ai-eval-regularisation": {
        "hook": hook(
            picture="Regularisation is a luggage fee on weights. Ridge (L2) charges by the square: heavy bags cost a lot, but the last few grams cost almost nothing, so everything gets lighter and nothing is left behind. Lasso (L1) charges the same per kilo all the way down, so items that barely help get left at home.",
            remember="Bigger penalty, smaller weights. L2 shrinks all, L1 zeroes some. Scale first. In scikit-learn bigger alpha is stronger, bigger C is weaker.",
        ),
        "checks": [
            scenario(
                "A Lasso model for patient risk has two near-identical features, `height_cm` and `height_in`. It keeps one, zeroes the other, and which one survives changes between CV folds. A doctor reads the report and asks why height in inches 'doesn't matter'. What do you say and do?",
                ["Inches is less accurate than cm, so Lasso correctly dropped it",
                 "Lasso picks one of a group of correlated features fairly arbitrarily; drop the duplicate yourself or use Elastic Net or Ridge, and don't read a zero weight as 'unimportant'",
                 "Increase alpha until both weights are zero, then add them back one by one",
                 "Standardising the two columns will make Lasso keep both"], 1,
                "With duplicated information, L1 can get the same fit from either column, so it keeps one and drops the other, and the choice is unstable. L2 or Elastic Net share the weight between them. Scaling is still needed but doesn't stop L1 from choosing one.",
            ),
            order(
                "Arrange the lines to fit a one-feature ridge regression by hand (no intercept) for two penalties, printing `0.0 2.0` then `14.0 1.0`.",
                ["import numpy as np",
                 "X, y = np.array([[1.0], [2.0], [3.0]]), np.array([2.0, 4.0, 6.0])",
                 "for lam in [0.0, 14.0]:",
                 "    w = np.linalg.solve(X.T @ X + lam * np.eye(1), X.T @ y)",
                 "    print(lam, round(float(w[0]), 2))"],
                "Ridge's closed form adds the penalty to XᵀX (here 14). With no penalty the weight is 28/14 = 2; adding 14 makes it 28/28 = 1. Same data, smaller weight: that is shrinkage.",
                expect="0.0 2.0\n14.0 1.0",
            ),
            predict(
                """
                import numpy as np
                w = np.array([3.0, 0.4, 0.2])    # unpenalised weights, standardised features
                lam = 0.5
                l1 = np.sign(w) * np.maximum(np.abs(w) - lam, 0)   # lasso-style shrink
                l2 = w / (1 + lam)                                  # ridge-style shrink
                print(l1.tolist(), np.round(l2, 2).tolist())
                """,
                ["[2.5, -0.1, -0.3] [2.0, 0.27, 0.13]", "[2.0, 0.27, 0.13] [2.5, 0.0, 0.0]",
                 "[2.5, 0.0, 0.0] [2.5, 0.0, 0.0]", "[2.5, 0.0, 0.0] [2.0, 0.27, 0.13]",
                 "[1.5, 0.2, 0.1] [2.0, 0.27, 0.13]"], 3,
                "For uncorrelated standardised features, L1 subtracts a fixed amount and stops at zero, so small weights vanish. L2 divides every weight by the same factor, so nothing reaches zero. That's why Lasso selects features and Ridge doesn't.",
            ),
        ],
    },
    "ai-eval-tuning": {
        "hook": hook(
            picture="Tuning is adjusting a recipe: salt, spice, cooking time. You taste after each change (validation), keep the best version, then serve it to a guest who never tasted it (test). If the guest had tasted every attempt and you served their favourite, their verdict would no longer be a fair review.",
            remember="Tune on validation or CV, open the test set once at the end. best_score_ is always slightly optimistic.",
        ),
        "checks": [
            scenario(
                "You want to tune 6 gradient-boosting hyperparameters with 5 candidate values each, using 5-fold CV. One fit takes 40 seconds. GridSearchCV would need 78,125 fits, about 36 days. What do you do?",
                ["Run the grid anyway on a bigger machine; anything less will miss the best combination",
                 "Use RandomizedSearchCV with around 60 iterations over sensible ranges (log scale for rates), or successive halving",
                 "Tune each hyperparameter on the test set one at a time to save time",
                 "Drop to 2-fold CV so the grid takes half as long"], 1,
                "Usually only a few hyperparameters matter, and random sampling tries many distinct values of each, so 60 draws typically land close to the grid's best at a fraction of the cost. Halving the folds still leaves about two weeks of compute and noisier scores; tuning on the test set ruins your final estimate.",
            ),
            fill(
                "`C` matters on a log scale between 0.001 and 1000. Fill the blank so RandomizedSearchCV samples each order of magnitude equally often.",
                """
                from scipy.stats import loguniform, uniform
                params = {"clf__C": ____}
                search = RandomizedSearchCV(pipe, params, n_iter=40, cv=5, random_state=0)
                search.fit(X_train, y_train)
                """,
                ["uniform(1e-3, 1e3)", "[1e-3, 1e3]", "loguniform(1e-3, 1e3)", "range(1, 1000)"], 2,
                "`loguniform` spreads draws evenly across 0.001-0.01, 0.01-0.1 and so on. `uniform(1e-3, 1e3)` means loc 0.001 and width 1000, so almost every draw is above 1. A two-item list only ever tries the two ends.",
            ),
            review(
                "An AI wrote this tuning script. What's the biggest problem?",
                """
                search = GridSearchCV(pipe, grid, cv=5, scoring="f1")
                search.fit(X_train, y_train)
                print("CV F1:", search.best_score_)
                best = search.best_estimator_
                best.fit(X_test, y_test)
                print("Test F1:", f1_score(y_test, best.predict(X_test)))
                """,
                ["Line 4: `best_estimator_` is unfitted until you call `fit` again",
                 "Line 1: GridSearchCV only supports `scoring='accuracy'`",
                 "Line 3: `best_score_` is measured on the test set",
                 "Line 5: it refits the model on the test set, so the test F1 measures memorisation, not generalisation"], 3,
                "With the default `refit=True`, `best_estimator_` is already refitted on all of `X_train`. Fitting it on the test data and scoring on the same data gives a meaningless, inflated number. `best_score_` is the mean CV score on training folds: slightly optimistic, but not test data.",
            ),
        ],
    },
}
