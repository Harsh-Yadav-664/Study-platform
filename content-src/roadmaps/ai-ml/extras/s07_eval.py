from lib import concept, fill, hook, order, predict, review, scenario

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
            scenario(
                "Your UPI fraud model flags 1,000 payments a day for manual review. Reviewers find 50 of them are real fraud. Next month's audit shows 200 frauds happened that day in total. What are the model's precision and recall?",
                ["Precision 5%, recall 25%",
                 "Precision 25%, recall 5%",
                 "Precision 50%, recall 20%",
                 "Precision 5%, recall 20%"], 0,
                "Precision looks at the alarms: 50 real out of 1,000 flagged is 5%. Recall looks at the real frauds: 50 caught out of 200 is 25%. Mixing up the two denominators gives the swapped answer.",
            ),
            scenario(
                "In an interview you're told: 'Our fraud model is 99.2% accurate, and fraud is 0.8% of payments.' What's your first question?",
                ["Which algorithm gave such a high accuracy?",
                 "What are precision and recall on the fraud class? A model that never flags fraud also scores 99.2%",
                 "Was it trained with enough epochs to reach 99.2%?",
                 "Is 99.2% measured with macro or micro averaging?"], 1,
                "With 0.8% fraud, predicting 'not fraud' for everything is right 99.2% of the time and catches zero fraud. Accuracy alone can't tell a useful model from a useless one here. The confusion matrix, or precision and recall on fraud, can.",
            ),
            predict(
                """
                from sklearn.metrics import confusion_matrix
                y_true = [1, 0, 1, 1, 0, 0]
                y_pred = [1, 1, 0, 1, 0, 0]
                tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
                print(tp, fp, fn, tn)
                """, ["2 1 1 2", "2 1 1 3", "1 1 2 2", "2 2 1 1"], 0,
                "scikit-learn puts true labels on rows and predictions on columns, sorted 0 then 1, so `.ravel()` gives TN, FP, FN, TP in that order. Here: two 1s caught (TP 2), one 0 flagged (FP 1), one 1 missed (FN 1), two 0s left alone (TN 2).",
            ),
            fill(
                "Missing a fraud costs far more than a false alarm, so you want a score that weights recall more than precision. Fill the blank.",
                """
                from sklearn.metrics import fbeta_score
                y = [1, 1, 1, 1, 0, 0, 0, 0]
                p = [1, 0, 0, 0, 0, 0, 0, 0]   # precision 1.0, recall 0.25
                print(round(fbeta_score(y, p, beta=____), 3))
                """,
                ["2", "1", "0.5"], 0,
                "Beta above 1 leans towards recall, so this model's weak recall drags the score down to 0.294. Beta 0.5 leans towards precision and would flatter it (0.625). Beta 1 is plain F1 (0.4).",
                expect="0.294",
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
            scenario(
                "Your bank's risk team says the UPI fraud model must catch at least 90% of fraud. The model outputs probabilities. How do you pick the cut-off?",
                ["Keep the default 0.5, because the model was trained for it",
                 "On the validation set, walk the precision-recall curve and take the highest threshold whose recall is at least 90%",
                 "Pick the threshold that gives 90% recall on the test set, then report the test score",
                 "Retrain with class_weight until 0.5 gives 90% recall"], 1,
                "The threshold is a business choice made on validation data: the highest one that meets the recall target keeps false alarms as low as possible. Choosing it on the test set means the test score is no longer an honest estimate.",
            ),
            scenario(
                "Two loan models both have ROC-AUC 0.88. Model B's scores all sit between 0.45 and 0.55. The product team wants to show customers 'your approval chance is X%'. What do you tell them?",
                ["Either model works, since equal AUC means equal quality",
                 "Use model B, because its scores are closer to 50% and so more honest",
                 "AUC only checks ranking, not whether 0.7 really means 70%; check calibration before showing scores as chances",
                 "AUC 0.88 is too low to show any number to customers"], 2,
                "ROC-AUC asks only whether positives get higher scores than negatives. Squeeze or stretch the scores and the AUC stays the same. Showing a score as a probability needs calibration, which is a separate check (for example a reliability curve).",
            ),
            predict(
                """
                import numpy as np
                from sklearn.metrics import roc_auc_score
                y = [0, 1, 0, 1, 1]
                s = np.array([0.2, 0.6, 0.5, 0.4, 0.9])
                print(round(roc_auc_score(y, s), 3), round(roc_auc_score(y, s ** 3), 3))
                """, ["0.833 0.833", "0.833 0.579", "0.833 0.5", "0.667 0.833"], 0,
                "Cubing keeps the order of the scores, and AUC only cares about order: 5 of the 6 positive-negative pairs are ranked right both times. That's why AUC says nothing about whether the numbers themselves are sensible.",
            ),
            order(
                "Arrange the lines to scan thresholds from high to low and print the first one that reaches 75% recall. It prints `0.5`.",
                ["import numpy as np",
                 "y, s = np.array([1, 0, 1, 1, 0, 1, 0, 0]), np.array([0.95, 0.85, 0.8, 0.6, 0.55, 0.5, 0.3, 0.1])",
                 "for t in [0.9, 0.7, 0.5, 0.3]:",
                 "    recall = ((s >= t) & (y == 1)).sum() / (y == 1).sum()",
                 "    if recall >= 0.75:",
                 "        print(t)",
                 "        break"],
                "Going from strict to loose, the first threshold that meets the recall goal is the one with the fewest false alarms. At 0.9 recall is 1/4, at 0.7 it's 2/4, at 0.5 all four positives are caught.",
                expect="0.5",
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
            scenario(
                "A food-delivery ETA model has MAE 4 minutes but RMSE 15 minutes. The ops head asks what that gap means. What do you say?",
                ["The model is biased and always predicts too early",
                 "Most predictions are close, but a few are off by a lot (rain, traffic jams); look at the largest errors",
                 "RMSE is in squared minutes, so it can't be compared with MAE",
                 "The gap means the model is underfitting"], 1,
                "RMSE squares errors before averaging, so a handful of huge misses pushes it far above MAE. A big gap points at the tail. RMSE is back in minutes after the square root, so the two are comparable.",
            ),
            scenario(
                "Two house-price models: model A reports RMSE 4.2 (its target was in lakhs), model B reports RMSE 380,000 (its target was in rupees). A teammate says A is clearly better. Is it?",
                ["Yes, 4.2 is far smaller than 380,000",
                 "No. 4.2 lakh is 420,000 rupees, so B's error is smaller; RMSE is in the target's units",
                 "You can't compare them at all, only R² works across models",
                 "Yes, because models trained in lakhs are always more stable"], 1,
                "MAE and RMSE carry the target's units. Convert to the same units before comparing: A's 4.2 lakh is 420,000 rupees, worse than B. R² is unit-free and would also work, but it isn't the only option.",
            ),
            predict(
                """
                import numpy as np
                y = np.array([10, 10, 10, 10])
                p = np.array([11, 9, 10, 30])
                err = y - p
                print(np.abs(err).mean(), round(float(np.sqrt((err ** 2).mean())), 2))
                """, ["5.5 10.02", "5.5 5.5", "2.75 10.02", "5.5 100.5"], 0,
                "Errors are 1, 1, 0 and 20. MAE averages them to 5.5. RMSE squares first (1, 1, 0, 400), averages to 100.5 and takes the root, about 10.02. One big miss nearly doubles RMSE compared with MAE.",
            ),
            fill(
                "Your dashboard should show MAPE as a percentage. Fill the blank.",
                """
                from sklearn.metrics import mean_absolute_percentage_error
                y, p = [50, 200], [60, 180]
                print(round(mean_absolute_percentage_error(y, p) * ____, 1))
                """,
                ["100", "1", "10"], 0,
                "scikit-learn returns MAPE as a fraction (0.15 here: 20% and 10% averaged). Multiply by 100 to show 15.0%. Leaving it as is would show 0.1, which reads like a tiny error.",
                expect="15.0",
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
            scenario(
                "A demand model for a festival sale has 18% training error and 19% validation error. Experienced planners get about 6% error by hand. What's the diagnosis and the next step?",
                ["High variance; add dropout and more regularisation",
                 "High bias; add better features (holiday flags, last year's sale) or use a more flexible model",
                 "The model is fine, since train and validation agree",
                 "Collect more rows, because the gap is small"], 1,
                "Train and validation are close, so it isn't overfitting. Both are far worse than what's achievable, so the model is too simple for the pattern. More rows won't help a model that can't even fit the training data.",
            ),
            scenario(
                "Your fraud model is retrained every week on a fresh sample. The same payment gets a 0.9 fraud score one week and 0.2 the next, though little changed. Validation accuracy also jumps around. What's most likely going on?",
                ["High bias; the model is too simple",
                 "High variance; the model reacts too much to which rows it saw. Try bagging, more data or stronger regularisation",
                 "Data leakage from the test set",
                 "The threshold of 0.5 is wrong"], 1,
                "A model whose predictions swing a lot when the training sample changes has high variance. Averaging many models (bagging), more data or a simpler model all calm it down.",
            ),
            scenario(
                "In an interview: 'Your learning curve shows training and validation error have met at 22% and stay flat as data doubles. Your manager offers budget for 10x more labels. Do you take it?'",
                ["Yes, more data always helps",
                 "No, not first. The curves have converged at a high error, which is bias; spend on features or a richer model",
                 "Yes, because the curves meeting means the model is overfitting",
                 "No, because 22% error is already good"], 1,
                "More data helps when there's a gap between train and validation (variance). Once the curves meet and go flat, extra rows add little. The model needs more capacity or better inputs.",
            ),
            predict(
                """
                from sklearn.datasets import make_classification
                from sklearn.model_selection import train_test_split
                from sklearn.neighbors import KNeighborsClassifier
                X, y = make_classification(n_samples=300, flip_y=0.2, random_state=0)
                X_tr, X_va, y_tr, y_va = train_test_split(X, y, random_state=0)
                m = KNeighborsClassifier(n_neighbors=1).fit(X_tr, y_tr)
                print(m.score(X_tr, y_tr), m.score(X_va, y_va) < 0.9)
                """, ["1.0 True", "1.0 False", "0.9 True", "0.5 True"], 0,
                "With k = 1, each training point is its own nearest neighbour, so training accuracy is a perfect 1.0. With 20% of labels flipped at random, validation can't get near that. A perfect training score next to a weaker validation score is the classic variance picture.",
            ),
            concept("Which of these changes reduces variance rather than bias?",
                    ["Adding polynomial features",
                     "Using a deeper decision tree",
                     "Averaging many trees trained on bootstrap samples (bagging)",
                     "Lowering the regularisation strength"], 2,
                    "Bagging averages away each tree's quirks, so predictions depend less on the exact sample. The other three all make the model more flexible, which cuts bias and usually adds variance."),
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
            scenario(
                "A credit model uses 400 one-hot columns, mostly pincodes. Compliance wants a short list of the features the model actually relies on. Which approach fits best?",
                ["Ridge (L2), then report every column, since none are zero",
                 "Lasso (L1) or Elastic Net on scaled features, so many weights become exactly zero",
                 "No regularisation, then drop the columns with the smallest weights",
                 "Dropout on the input layer"], 1,
                "L1 pushes weak weights to exactly zero, which gives a natural short list. Elastic Net keeps that while handling groups of correlated columns more gently. Ridge shrinks everything but keeps every column in.",
            ),
            scenario(
                "A churn neural net's training loss keeps falling, but validation loss starts rising after epoch 12. You can't get more data this week. What's a sensible fix?",
                ["Train for more epochs so validation catches up",
                 "Use early stopping around the best validation epoch, and add weight decay or dropout",
                 "Remove all regularisation so the model fits better",
                 "Raise the learning rate"], 1,
                "Rising validation loss with falling training loss is overfitting. Early stopping keeps the weights from the best epoch; weight decay (L2) and dropout make the net less able to memorise.",
            ),
            predict(
                """
                import numpy as np
                from sklearn.linear_model import Ridge
                X = np.arange(10).reshape(-1, 1)
                y = 3 * X.ravel() + 50
                m = Ridge(alpha=1e6).fit(X, y)
                print(round(float(m.coef_[0]), 2), round(float(m.intercept_), 1))
                """, ["0.0 63.5", "0.0 0.0", "3.0 50.0", "0.0 50.0"], 0,
                "A huge penalty crushes the slope to almost zero, but the intercept isn't penalised. With no slope, the best intercept is the mean of y, which is 63.5. So a heavily regularised model predicts the average, not zero.",
            ),
            fill(
                "Only feature 0 really drives `y`. Fill the blank so Lasso keeps feature 0 and zeroes the rest.",
                """
                import numpy as np
                from sklearn.linear_model import Lasso
                rng = np.random.default_rng(0)
                X = rng.normal(size=(200, 5))
                y = 4 * X[:, 0] + 0.5 * X[:, 1] + rng.normal(scale=0.5, size=200)
                print(np.flatnonzero(Lasso(alpha=____).fit(X, y).coef_).tolist())
                """,
                ["1.0", "0.001", "100.0"], 0,
                "Alpha 1.0 is strong enough to zero the weak 0.5 feature and the noise columns but not the strong one. A tiny alpha keeps almost everything. A huge alpha zeroes even feature 0.",
                expect="[0]",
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
            scenario(
                "A teammate tried 500 hyperparameter settings, each scored on the same single validation split. The best got F1 0.81. On next month's fresh data it scores 0.74. What happened?",
                ["Next month's data must be broken",
                 "Picking the best of 500 tries on one split also picks lucky noise in that split; use cross-validation and a held-out test set",
                 "500 tries is too few; try 5,000",
                 "F1 isn't stable; switch to accuracy"], 1,
                "The more settings you compare on the same split, the more the winner is chosen for fitting that split's quirks. The winning score is optimistic. CV spreads the choice over several splits, and a test set you never tuned on gives the honest number.",
            ),
            scenario(
                "GridSearchCV over Ridge `alpha` in [0.01, 0.1, 1, 10, 100] picks alpha = 100. What should you do next?",
                ["Ship it, the search found the best value",
                 "Extend the grid beyond 100 on a log scale (300, 1000, ...), because the best is at the edge",
                 "Switch to a linear grid between 10 and 100",
                 "Lower cv to 2 so it runs faster and try again"], 1,
                "When the winner is the largest value you tried, the true best may be bigger still. Widen the range in the direction of the edge, keeping the log spacing, and search again.",
            ),
            predict(
                """
                import warnings
                from sklearn.model_selection import ParameterSampler
                warnings.simplefilter("ignore")
                grid = {"max_depth": [2, 4, 8], "min_samples_leaf": [1, 5]}
                print(len(list(ParameterSampler(grid, n_iter=10, random_state=0))))
                """, ["6", "10", "60", "Error: ValueError"], 0,
                "When every parameter is a plain list, sampling happens without repeats. There are only 3 x 2 = 6 combinations, so asking for 10 gives 6 (with a warning). Random search only gains from n_iter when there are distributions or a bigger grid to draw from.",
            ),
            fill(
                "After the search, you want the model already refit on all training data with the best settings. Fill the blank.",
                """
                from sklearn.datasets import load_diabetes
                from sklearn.linear_model import Ridge
                from sklearn.model_selection import GridSearchCV
                X, y = load_diabetes(return_X_y=True)
                search = GridSearchCV(Ridge(), {"alpha": [0.1, 1.0]}, cv=3).fit(X, y)
                print(type(search.____).__name__)
                """,
                ["best_estimator_", "best_params_", "best_score_"], 0,
                "With refit on (the default), `best_estimator_` is a fitted Ridge trained on all the data you passed in. `best_params_` is just a dict of settings, and `best_score_` is the mean CV score.",
                expect="Ridge",
            ),
        ],
    },
}
