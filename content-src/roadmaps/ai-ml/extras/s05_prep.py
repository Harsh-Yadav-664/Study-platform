from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-prep-splits": {
        "hook": hook(
            picture="Think of exam prep. Textbook exercises are the training set: you learn from them. Mock tests are the validation set: you use them to decide what to revise next. The board exam is the test set: you sit it once. If you had seen the board paper while revising, your marks would say nothing about what you actually know.",
            remember="Fit on train, choose on validation, report on test once. Anything that shapes your choices stops being a test.",
        ),
        "checks": [
            scenario(
                "Over three weeks your team tried about 40 model variants. After each one you checked the held-out test set and kept whichever scored best. The final report says test accuracy 0.88; the first month in production gives 0.81. What went wrong?",
                ["The production data must have drifted, because the test score was measured on untouched data",
                 "The test set was used to pick among 40 models, so it became a validation set and its score is optimistic",
                 "The test set was too large, so its score was too stable to reflect production",
                 "Accuracy can't be compared across months; switch to F1 and the gap will disappear"], 1,
                "Every time a score guides a choice, that data leaks into the choice. Picking the best of 40 on the test set rewards models that happened to fit its noise. Drift is possible, but the process alone explains an optimistic number; keep a fresh holdout that is touched once.",
            ),
            fill(
                "Rows are NOT sorted by date. You want to train on everything before March and test on March onwards. Fill the blank.",
                """
                import pandas as pd
                df = pd.DataFrame({
                    "date": pd.to_datetime(["2026-01-05", "2026-03-10", "2026-02-01", "2026-04-20", "2026-01-25"]),
                    "units": [12, 30, 18, 41, 15],
                })
                cutoff = pd.Timestamp("2026-03-01")
                train = df[____]
                test = df[df["date"] >= cutoff]
                print(sorted(train["units"].tolist()), sorted(test["units"].tolist()))
                """,
                ['df["date"] < cutoff', "df.index < 3", 'df["date"] > cutoff', "df.index >= 2"], 0,
                "Split on the date itself. `df.index < 3` takes the first three rows, but row 1 is from March, so a future row lands in training. That's the classic mistake with unsorted logs.",
                expect="[12, 15, 18] [30, 41]",
            ),
            predict(
                """
                import numpy as np
                users = np.array([7, 7, 3, 9, 3, 5, 9, 2])   # user id of each row
                in_train = np.arange(8) < 5                 # first 5 rows go to train
                tr, te = set(users[in_train].tolist()), set(users[~in_train].tolist())
                print(len(te), len(tr & te))
                """,
                ["3 0", "2 1", "3 2", "3 1", "5 1"], 3,
                "Train holds users {3, 7, 9} and test holds {2, 5, 9}. User 9 is on both sides, so part of the test score is the model recognising a user it already saw. A group split would keep all of user 9's rows together.",
            ),
        ],
    },
    "ai-prep-cross-validation": {
        "hook": hook(
            picture="Five friends each write one chapter of practice questions. You hold five mock exams: each time one friend's chapter is the exam and you study from the other four. Every question ends up on an exam exactly once, and your average over the five mocks is far fairer than one lucky or unlucky test.",
            remember="k-fold: every row is validated exactly once. Report the mean and look at the spread.",
        ),
        "checks": [
            scenario(
                "A churn model on 1,200 customers scores 0.84 accuracy on one 80/20 split. A teammate reruns it with a different `random_state` and gets 0.77. Your manager asks which number is right. What do you do?",
                ["Report 0.84, since the higher score shows what the model can do",
                 "Average the two numbers and report 0.805",
                 "Run stratified 5-fold CV (repeated if possible) and report the mean with its standard deviation",
                 "Increase `test_size` to 0.5 so the single test set is bigger and more stable"], 2,
                "With 240 test rows, one split's score swings a lot by luck. CV uses every row for validation once and the spread tells you how much to trust the mean. Averaging two splits is a weak version of the same idea, and a 50% test set starves training.",
            ),
            order(
                "Arrange the lines to build 3-fold cross-validation indices by hand with numpy and print each fold's train and validation rows.",
                ["import numpy as np",
                 "idx = np.arange(6)",
                 "folds = np.array_split(idx, 3)",
                 "for k, val in enumerate(folds):",
                 "    train = np.setdiff1d(idx, val)",
                 "    print(k, train.tolist(), val.tolist())"],
                "Each fold takes a turn as validation, and training is everything else. Every row appears in exactly one validation fold, which is what makes the average fair.",
                expect="0 [2, 3, 4, 5] [0, 1]\n1 [0, 1, 4, 5] [2, 3]\n2 [0, 1, 2, 3] [4, 5]",
            ),
            review(
                "An AI wrote this to evaluate an arrhythmia model. What's the biggest problem?",
                """
                # ecg.csv: 9,000 recordings from 1,500 patients (about 6 each)
                df = pd.read_csv("ecg.csv")
                X, y = df.drop(columns=["patient_id", "arrhythmia"]), df["arrhythmia"]
                cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
                scores = cross_val_score(GradientBoostingClassifier(), X, y, cv=cv, scoring="roc_auc")
                print(scores.mean())
                """,
                ["Line 3: dropping `patient_id` throws away a useful feature",
                 "Line 4: `shuffle=True` breaks the stratification",
                 "Line 5: `roc_auc` can't be used as a `cross_val_score` scoring",
                 "Line 4: one patient's recordings land in both training and validation folds; use `StratifiedGroupKFold` with `groups=patient_id`"], 3,
                "A patient's six ECGs look alike, so the model can score well by recognising the patient rather than the condition. Group folds keep each patient on one side. Dropping the id is right: as a feature it would only help memorise patients.",
            ),
        ],
    },
    "ai-prep-leakage": {
        "hook": hook(
            picture="A commentator who 'predicts' the match winner after reading the final scorecard looks brilliant on replays and is useless live. Leakage is any feature or preprocessing step that lets the model see information it will not have at the moment it has to predict.",
            remember="For every feature and every fitted step, ask: would I have this at the exact moment of prediction?",
        ),
        "checks": [
            scenario(
                "To get more data for a plant-disease classifier, a teammate saved 5 rotated and flipped copies of every leaf photo, then randomly split all images 80/20. Test accuracy is 99%. On new photos from farmers' phones it's 71%. What's the most likely cause?",
                ["Phone cameras have lower resolution, so the model needs more augmentation",
                 "Copies of the same leaf sit in both train and test, so the test set mostly checks memorised leaves; split by original photo first, then augment only the training set",
                 "Rotation changes the class of some leaves, so the labels are now wrong",
                 "80/20 is too small a test share; use 50/50 and the score will be realistic"], 1,
                "A rotated copy is a near-duplicate. Splitting after augmenting puts siblings of training images in the test set. Camera quality can matter, but it wouldn't explain a 99% score that collapses on any genuinely new leaf.",
            ),
            fill(
                "You fill gaps in the test column with the mean, without leaking test information. Fill the blank.",
                """
                import pandas as pd
                train = pd.Series([10.0, None, 30.0])
                test = pd.Series([None, 1000.0])
                fill_value = ____
                print(test.fillna(fill_value).tolist())
                """,
                ["train.mean()", "pd.concat([train, test]).mean()", "test.mean()", "train.fillna(0).mean()"], 0,
                "The fill value is learned, so it comes from training data only. Pooling with test pulls the mean up to 346.7 because of the 1000, which is information you wouldn't have at prediction time. Filling train with 0 first drags the mean down to 13.3.",
                expect="[20.0, 1000.0]",
            ),
            predict(
                """
                import pandas as pd
                train = pd.Series(["Refund pls", "where is order", "cancel it"])
                test = pd.Series(["refund pls ", "track order", "CANCEL IT"])
                norm = lambda s: set(s.str.lower().str.strip())
                print(int(test.isin(train).sum()), len(norm(train) & norm(test)))
                """,
                ["0 0", "2 2", "0 2", "1 2", "0 1"], 2,
                "An exact-match check finds no overlap, so the split looks clean. After lowercasing and stripping, two support tickets are the same text on both sides. Near-duplicates leak just like exact ones; normalise before you dedupe.",
            ),
        ],
    },
    "ai-prep-scaling": {
        "hook": hook(
            picture="You compare flats by rent (around ₹25,000) and distance to the metro (around 2 km). Measured on one ruler, a ₹1,000 rent gap dwarfs a 2 km gap, so 'most similar flat' just means 'similar rent'. Scaling puts every column on a comparable ruler before distances or gradients are computed.",
            remember="Distance, gradient and penalty-based models need scaled features; trees don't. Fit the scaler on train only.",
        ),
        "checks": [
            scenario(
                "In a fraud dataset, `amount` is usually ₹200-₹5,000, but a few transfers are ₹50 lakh. After `StandardScaler`, almost every normal transaction sits between -0.05 and 0.0, and a logistic regression can barely tell them apart. What's the better choice?",
                ["Use `MinMaxScaler`, which handles outliers by squeezing everything into [0, 1]",
                 "Drop the scaler, because logistic regression doesn't need scaling",
                 "Use `RobustScaler` (median and IQR) or log-transform `amount` first",
                 "Apply `Normalizer` so each row has length 1"], 2,
                "The huge transfers inflate the mean and standard deviation, crushing normal values together. Median and IQR ignore the extremes, and a log spreads skewed money values out. MinMaxScaler is worse here: the max is ₹50 lakh, so normal amounts all land near 0.",
            ),
            order(
                "Arrange the lines to standardise a test value with the training mean and std, then undo it, printing `2.449 8.0`.",
                ["import numpy as np",
                 "train, test = np.array([2.0, 4.0, 6.0]), np.array([8.0])",
                 "mu, sd = train.mean(), train.std()",
                 "z = (test - mu) / sd",
                 "back = z * sd + mu",
                 "print(round(float(z[0]), 3), float(back[0]))"],
                "Statistics come from train, then get applied to test; this is what `fit` then `transform` does. Undoing it multiplies by the same std and adds the same mean, like `inverse_transform`.",
                expect="2.449 8.0",
            ),
            predict(
                """
                import numpy as np
                X = np.array([[3.0, 4.0], [30.0, 40.0]])   # two customers: [orders, spend]
                rows = X / np.linalg.norm(X, axis=1, keepdims=True)
                cols = (X - X.mean(axis=0)) / X.std(axis=0)
                print(rows.tolist(), cols.tolist())
                """,
                ["[[0.6, 0.8], [0.6, 0.8]] [[-1.0, -1.0], [1.0, 1.0]]",
                 "[[0.6, 0.8], [6.0, 8.0]] [[-1.0, -1.0], [1.0, 1.0]]",
                 "[[0.1, 0.1], [1.0, 1.0]] [[-1.0, -1.0], [1.0, 1.0]]",
                 "[[0.6, 0.8], [0.6, 0.8]] [[0.0, 0.0], [1.0, 1.0]]"], 0,
                "Row normalising (what `Normalizer` does) keeps only each row's direction, so a customer ten times bigger becomes identical to the small one. Column standardising keeps them apart. That's why `Normalizer` is not a substitute for `StandardScaler`.",
            ),
        ],
    },
    "ai-prep-encoding": {
        "hook": hook(
            picture="Number the cities Agra 0, Delhi 1, Pune 2 and a model believes Delhi sits halfway between Agra and Pune, and that Pune is 'twice' Delhi. One-hot encoding gives each city its own yes/no switch, so no city is bigger than another. Only categories with a real order, like S < M < L, get numbers.",
            remember="Numbers only for ordered categories, in the order you set. Everything else gets its own column, fitted on train.",
        ),
        "checks": [
            scenario(
                "A delivery-time model has a `pincode` column with 18,000 distinct values, many seen only once or twice. One-hot encoding made 18,000 sparse columns and the model overfits rare pincodes. What's the most sensible fix?",
                ["Use `OrdinalEncoder` so pincodes become one numeric column",
                 "Use `drop='first'` to remove one of the 18,000 columns",
                 "Replace each pincode with its average delivery time computed on the full dataset",
                 "Bucket rare pincodes (`min_frequency`) or use cross-fitted target encoding, and add features like distance to the hub"], 3,
                "Grouping rare values or a cross-fitted target encoding cuts the columns without inventing an order. Ordinal codes imply 110001 < 400001 means something. Averaging the target over the full dataset leaks test labels into the feature.",
            ),
            fill(
                "T-shirt sizes have a real order. Fill the blank so the codes follow S < M < L < XL.",
                """
                import pandas as pd
                sizes = pd.Series(["M", "XL", "S", "L"])
                order = ["S", "M", "L", "XL"]
                codes = pd.Categorical(sizes, categories=____, ordered=True).codes
                print(codes.tolist())
                """,
                ["sorted(sizes)", "order", "sizes.unique()", "order[::-1]"], 1,
                "Ordinal codes are only meaningful when you state the order. `sorted` gives alphabetical order (L, M, S, XL), so S would rank above M. This is the same trap as `OrdinalEncoder` without `categories=`.",
                expect="[1, 3, 0, 2]",
            ),
            review(
                "An AI wrote this fraud model with a target-encoded merchant feature. What's the biggest problem?",
                """
                means = df.groupby("merchant")["is_fraud"].mean()
                df["merchant_rate"] = df["merchant"].map(means)
                X = df[["amount", "hour", "merchant_rate"]]
                y = df["is_fraud"]
                X_tr, X_te, y_tr, y_te = train_test_split(X, y, stratify=y, random_state=0)
                model = HistGradientBoostingClassifier().fit(X_tr, y_tr)
                print(roc_auc_score(y_te, model.predict_proba(X_te)[:, 1]))
                """,
                ["Line 7: ROC-AUC needs hard labels from `predict`, not probabilities",
                 "Lines 1-2: the encoding uses every row's label, test rows included, so a merchant seen once has its own answer as a feature",
                 "Line 5: `stratify=y` can't be used with a target-encoded column",
                 "Line 6: gradient boosting can't handle a rate between 0 and 1"], 1,
                "Target encoding learns from labels, so it must be fitted on training data only, ideally cross-fitted (scikit-learn's `TargetEncoder` in a pipeline). Here a merchant with one fraud row gets rate 1.0 and the model reads the label off the feature. Line 7 is correct: AUC needs scores.",
            ),
        ],
    },
    "ai-prep-missing": {
        "hook": hook(
            picture="A class attendance register has blank boxes. A blank might mean absent, or the teacher forgot to mark that day. Filling every blank with 'present' hides that. Writing 'was blank' in a side column keeps it, and sometimes which students' boxes are blank is the most telling fact on the page.",
            remember="Find out why it's missing. Impute with training statistics, and keep a was-missing flag when the gap itself could mean something.",
        ),
        "checks": [
            scenario(
                "A smartwatch dataset has a `heart_rate` column. `df.isna().sum()` reports 0 missing, yet the average resting heart rate comes out at 52, lower than expected. Many rows show exactly 0 from times the strap was loose. What should you do first?",
                ["Nothing: the data has no missing values, so the low average is real",
                 "Drop the column, since heart rate is unreliable",
                 "Replace the 0s with NaN, then impute (or let the model handle NaN) and add a was-missing flag",
                 "Standardise the column so the 0s matter less"], 2,
                "A 0 here is a sentinel meaning 'no reading', not a real heart rate. Until it's NaN, every tool treats it as data and drags the mean down. Scaling keeps the fake 0s; dropping the column loses a strong signal.",
            ),
            order(
                "Arrange the lines to fill test gaps with the training median and keep a was-missing flag, printing `[50.0, 40.0] [1, 0]`.",
                ["import pandas as pd",
                 "train, test = pd.Series([30.0, None, 50.0, 90.0]), pd.Series([None, 40.0])",
                 "flag = test.isna().astype(int)",
                 "test = test.fillna(train.median())",
                 "print(test.tolist(), flag.tolist())"],
                "The flag must be taken before filling, or every row looks present. The median comes from train (30, 50, 90 gives 50), never from the data you're filling.",
                expect="[50.0, 40.0] [1, 0]",
            ),
            predict(
                """
                import numpy as np
                import pandas as pd
                s = pd.Series([4.0, np.nan, 8.0, np.nan])
                filled = s.fillna(s.mean())
                print(s.mean(), filled.std(ddof=0) < s.std(ddof=0), int((s == np.nan).sum()))
                """,
                ["3.0 True 2", "6.0 False 2", "6.0 True 0", "nan True 0", "6.0 False 0"], 2,
                "pandas skips NaN, so the mean is 6.0. Filling with the mean adds values at the centre, which shrinks the spread: a side effect of mean imputation. And NaN never equals anything, itself included, so `== np.nan` finds nothing; use `isna()`.",
            ),
        ],
    },
    "ai-prep-pipelines": {
        "hook": hook(
            picture="A pipeline is a recipe card, not a cooked dish. It lists every step in order: wash, chop, season, cook. Hand the card to another kitchen, like a CV fold or a server, and they redo each step with their own ingredients, so nothing from your kitchen sneaks into theirs.",
            remember="Every step that learns from data goes inside the pipeline. Fit, cross-validate, tune and ship that one object.",
        ),
        "checks": [
            scenario(
                "Your API loads a saved `LogisticRegression`. For each request it builds a one-row DataFrame, calls `StandardScaler().fit_transform(row)` and then `model.predict`. Every request gets the same prediction, whatever the inputs. Why?",
                ["The model was saved with the wrong pickle protocol",
                 "Logistic regression can't predict one row at a time",
                 "The scaler needs `with_mean=False` for a single row",
                 "A scaler fitted on one row maps every value to 0, so the model always sees the same input; save and load the fitted Pipeline instead"], 3,
                "Fitting on a single row gives mean = that value and std = 0, so every feature becomes 0. Preprocessing must reuse the training-time statistics, which is exactly what calling `predict` on the saved Pipeline does.",
            ),
            fill(
                "You want GridSearchCV to try mean and median imputation for the numeric columns. Fill in the parameter name.",
                """
                preprocess = ColumnTransformer([
                    ("num", SimpleImputer(), num_cols),
                    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
                ])
                pipe = Pipeline([("prep", preprocess), ("clf", LogisticRegression(max_iter=1000))])
                grid = {"____": ["mean", "median"]}
                search = GridSearchCV(pipe, grid, cv=5).fit(X_train, y_train)
                """,
                ["num__strategy", "prep__num__strategy", "prep__SimpleImputer__strategy", "strategy"], 1,
                "Names chain with double underscores from the outside in: pipeline step `prep`, then transformer `num`, then the parameter. The class name isn't used, and `num__strategy` skips the pipeline step, so GridSearchCV raises an invalid-parameter error.",
            ),
            review(
                "An AI wrote this evaluation. What's wrong?",
                """
                pipe = make_pipeline(
                    ColumnTransformer([("num", StandardScaler(), num_cols),
                                       ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)]),
                    LogisticRegression(max_iter=1000),
                )
                pipe.fit(X_train, y_train)
                clf = pipe.named_steps["logisticregression"]
                print(accuracy_score(y_test, clf.predict(X_test)))
                """,
                ["Line 6: `fit` must be called on each step separately",
                 "Line 7: `make_pipeline` names the step `LogisticRegression`, so this raises KeyError",
                 "Line 8: calls only the final model on raw `X_test`, skipping scaling and encoding; use `pipe.predict(X_test)`",
                 "Line 3: `handle_unknown='ignore'` leaks test categories into training"], 2,
                "The last step was trained on scaled, one-hot columns, but here it gets raw columns with strings. It fails or predicts nonsense. `make_pipeline` lowercases class names, so the lookup itself works.",
            ),
        ],
    },
    "ai-prep-imbalanced": {
        "hook": hook(
            picture="A smoke alarm that never rings is right on 99.9% of days and useless on the one day that matters. When the event you care about is rare, being 'mostly right' is free. Judge the alarm by how many real fires it catches and how many false alarms it raises.",
            remember="With rare positives, ignore accuracy. Look at recall, precision or PR-AUC, and resample only the training data.",
        ),
        "checks": [
            scenario(
                "Fraud is 0.3% of card transactions. With `class_weight='balanced'` your model now flags 9% of all transactions, and the review team can only check about 1%. What's the best next step?",
                ["Remove `class_weight` and go back to the model that flags almost nothing",
                 "Keep the model and raise the decision threshold on validation data until about 1% of transactions are flagged",
                 "Apply SMOTE to the test set so it matches the training balance",
                 "Switch the evaluation metric to accuracy, which is now much higher"], 1,
                "Class weights shift scores toward the rare class; the threshold then sets how many alerts you get. Choosing it on validation data to match review capacity keeps the ranking and fits the business limit. Resampling the test set makes the evaluation fake.",
            ),
            order(
                "Arrange the lines to oversample the positives in the training labels (each positive copied twice more) and print the class counts `[6, 6]`.",
                ["import numpy as np",
                 "y_train = np.array([0, 0, 0, 0, 0, 0, 1, 1])",
                 "pos = np.flatnonzero(y_train == 1)",
                 "extra = np.repeat(pos, 2)",
                 "y_bal = np.concatenate([y_train, y_train[extra]])",
                 "print(np.bincount(y_bal).tolist())"],
                "Find the positive rows, repeat their indices, and append those rows. In a real project you copy the matching X rows the same way, and only after the train/test split.",
                expect="[6, 6]",
            ),
            predict(
                """
                import numpy as np
                y = np.array([0] * 8 + [1] * 2)
                p = np.array([0] * 8 + [1, 0])
                acc = (y == p).mean()
                bal = np.mean([(p[y == c] == c).mean() for c in (0, 1)])
                print(acc, bal)
                """,
                ["0.9 0.9", "0.9 0.75", "0.75 0.9", "0.9 0.5", "0.5 0.75"], 1,
                "Balanced accuracy averages the recall of each class: 8/8 for class 0 and 1/2 for class 1 gives 0.75. Plain accuracy is 0.9 because the big class dominates it.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids ("<topic>#c<n>") never move.
from lib import concept  # noqa: E402

_MORE_CHECKS = {
    "ai-prep-splits": [
        predict(
            """
            from sklearn.model_selection import train_test_split
            X = list(range(20))
            a, _ = train_test_split(X, test_size=0.25, random_state=7)
            b, _ = train_test_split(X, test_size=0.25, random_state=7)
            c, _ = train_test_split(X, test_size=0.25, random_state=8)
            print(len(a), a == b, a == c)
            """,
            ["15 True False", "15 True True", "15 False False", "5 True False"], 0,
            "`test_size=0.25` leaves 15 of 20 rows for training. The same `random_state` gives exactly the same split every time, so results can be reproduced; a different seed gives a different shuffle."),
        scenario("You have only 600 labelled patient records. With a 60/20/20 split, the validation score jumps by ±5% depending on the seed, so you can't tell which model is better. What do you do?",
                 ["Keep the 60/20/20 split and pick the best seed",
                  "Keep a test set aside, and use cross-validation on the rest to compare models",
                  "Drop the test set and use all data for training",
                  "Use a 95/5 split for a bigger training set"], 1,
                 "With small data, one validation set of 120 rows is too noisy. Cross-validation averages over several splits, and the untouched test set still gives one honest final number."),
        scenario("A crop-disease photo dataset has a rare 'rust' class at 2% of images. After a random 80/20 split, the test set has zero rust photos. What should the split have used?",
                 ["A bigger test_size",
                  "`stratify=y`, so each split keeps the 2% rust share",
                  "`shuffle=False`",
                  "A different `random_state` until rust appears"], 1,
                 "Stratifying keeps each class's share the same in train and test, so a rare class can't vanish by chance. Re-rolling seeds until it looks right is just luck, and you still can't trust the proportions."),
        fill("Rows from the same user must never be on both sides. Users 3 and 9 go to test; fill the mask that selects the training rows.",
             r"""
             import numpy as np
             users = np.array([7, 7, 3, 9, 3, 5, 9, 2])
             test_users = [3, 9]
             in_test = np.isin(users, test_users)
             train_users = set(users[____].tolist())
             print(int(in_test.sum()), train_users & set(test_users))
             """,
             ["~in_test", "in_test", ":", "users > 5"], 0,
             "Assign whole users to a side, then take every row that is not in test. The overlap between train users and test users is empty, which is what a group split guarantees.",
             expect="4 set()"),
    ],
    "ai-prep-cross-validation": [
        predict(
            """
            import numpy as np
            from sklearn.model_selection import StratifiedKFold
            y = np.array([0] * 6 + [1] * 3)
            print([int(y[va].sum()) for _, va in StratifiedKFold(n_splits=3).split(np.zeros(9), y)])
            """,
            ["[1, 1, 1]", "[0, 0, 3]", "[0, 1, 2]", "[3, 0, 0]"], 0,
            "StratifiedKFold puts the same share of each class in every fold, so each fold gets one of the three positives. Plain KFold on sorted labels would put all three in the last fold."),
        scenario("5-fold CV picks the best of 30 model settings with 0.86 ± 0.02. A teammate sends 0.86 to the client as the final score. What's the issue?",
                 ["Nothing; CV is the most honest number",
                  "Picking the best of 30 makes that CV score optimistic. Refit the chosen model on all training data and report one score on the untouched test set",
                  "They should report the worst fold",
                  "The ± means the score is useless"], 1,
                 "CV is for choosing. Once you've chosen the winner by its CV score, that score has been selected and is biased upward, so the held-out test set gives the number to report."),
        scenario("To choose a model for forecasting daily sales, a teammate runs `KFold(n_splits=5, shuffle=True)` on two years of data. What's wrong?",
                 ["Nothing; shuffling reduces variance",
                  "Folds train on future days and validate on past ones, which a real forecast can't do. Use `TimeSeriesSplit`",
                  "5 folds is too few",
                  "Sales data can't be cross-validated"], 1,
                 "A forecast always predicts forward. TimeSeriesSplit keeps every training window before its validation window, so the score reflects how the model will really be used."),
        fill("Rows from the same patient must never be split between train and validation. Fill the splitter so the check prints `True`.",
             r"""
             import numpy as np
             from sklearn.model_selection import GroupKFold, KFold, TimeSeriesSplit
             groups = np.array([1, 2, 3, 1, 2, 3])
             X = np.zeros((6, 1))
             ok = all(set(groups[tr]).isdisjoint(groups[va]) for tr, va in ____(n_splits=3).split(X, groups=groups))
             print(ok)
             """,
             ["GroupKFold", "KFold", "TimeSeriesSplit"], 0,
             "GroupKFold keeps all rows of a group in one fold, so no patient sits on both sides. KFold ignores `groups` and splits by row, so patients leak across.",
             expect="True"),
    ],
    "ai-prep-leakage": [
        scenario("A readmission model's best feature is `discharge_summary_word_count`. You learn that doctors update a patient's discharge summary when they come back to hospital. What do you do?",
                 ["Keep it; it's the strongest feature",
                  "It's target leakage: the value grows after the readmission. Use the summary as it was at discharge, or drop the feature",
                  "Scale it first",
                  "Bin it into short and long"], 1,
                 "A feature recorded or changed after the outcome won't look the same at prediction time. Rebuild it from data that existed at the moment of prediction."),
        scenario("In a take-home dataset, `row_id` alone predicts the label with 0.9 AUC. The file was sorted by label before the ids were assigned. What should you conclude?",
                 ["`row_id` is a great feature",
                  "It's leakage from how the file was built; drop `row_id` and check other columns for the same pattern",
                  "Use row_id only in the test set",
                  "Report 0.9 as the baseline"], 1,
                 "An id that predicts the target says something about data collection, not the real world. Flagging it in a take-home shows exactly the judgement interviewers look for."),
        fill("A feature for predicting today's sales should use only past days. Fill the method so today's sales aren't in its own feature.",
             r"""
             import pandas as pd
             sales = pd.Series([10, 20, 30, 40])
             feat = sales.____(1).rolling(2).mean()
             print(feat.tolist())
             """,
             ["shift", "diff", "round"], 0,
             "`shift(1)` moves every value down a day, so the 2-day average on any row covers only earlier days. Without it, the window includes the very value you're predicting.",
             expect="[nan, nan, 15.0, 25.0]"),
        scenario("Your first logistic regression for churn gets AUC 0.995, and one feature, `retention_offer_sent`, carries almost all the weight. What's your next step?",
                 ["Celebrate and deploy",
                  "Check when and why that field is set; offers are probably sent after a customer asks to leave, which leaks the label",
                  "Remove all other features",
                  "Increase regularisation"], 1,
                 "A near-perfect score with one dominant feature is the classic leakage sign. Ask whether the value exists before the prediction moment; if it's a reaction to churn, it can't be used."),
    ],
    "ai-prep-scaling": [
        predict(
            """
            from sklearn.preprocessing import RobustScaler
            r = RobustScaler().fit([[1], [2], [3], [4], [100]])
            print(r.transform([[3], [100]]).ravel().tolist())
            """,
            ["[0.0, 48.5]", "[0.0, 1.0]", "[-0.5, 2.0]", "[0.03, 1.0]"], 0,
            "RobustScaler subtracts the median (3) and divides by the IQR (4 - 2 = 2), so the 100 doesn't affect how normal values get scaled. It still shows up as clearly extreme: (100 - 3) / 2 = 48.5."),
        scenario("Logistic regression on raw features (`income` in rupees up to 50 lakh, `age` in years) stops with a 'failed to converge' warning, even with `max_iter=1000`. What's the likely fix?",
                 ["Remove the `age` feature",
                  "Standardise the features first, inside a pipeline",
                  "Use a smaller dataset",
                  "Switch the labels to -1 and 1"], 1,
                 "Gradient-based solvers take steps that suit one scale; with features differing by a factor of a lakh, the steps are wrong for most of them. Scaling makes the problem easy to optimise."),
        scenario("A Ridge model's penalty seems to crush the `rent_in_lakhs` coefficient while barely touching `rent_in_rupees` in another version of the data. Why does scaling matter for regularised models?",
                 ["It doesn't; Ridge is scale-free",
                  "The penalty acts on coefficient sizes, which depend on units; small units need big coefficients and get punished more. Standardise so the penalty treats features fairly",
                  "Ridge only works on integers",
                  "Lakhs are too rounded"], 1,
                 "The same information in different units needs coefficients 1 lakh times apart, and Ridge penalises large coefficients. Putting features on one scale makes the penalty mean the same for each."),
        fill("Min-max scale test values with the training range. Fill the denominator.",
             r"""
             import numpy as np
             train = np.array([10.0, 20.0, 50.0])
             test = np.array([30.0, 60.0])
             lo, hi = train.min(), train.max()
             print(((test - lo) / (____)).tolist())
             """,
             ["hi - lo", "hi", "lo - hi", "test.max() - lo"], 0,
             "Min-max divides by the training range. A test value above the training max comes out above 1 (here 1.25), which is expected and fine; refitting on test to 'fix' it would leak.",
             expect="[0.5, 1.25]"),
    ],
    "ai-prep-encoding": [
        predict(
            """
            from sklearn.preprocessing import OneHotEncoder
            enc = OneHotEncoder(drop="first", sparse_output=False).fit([["cash"], ["card"], ["upi"]])
            print(enc.get_feature_names_out().tolist(), enc.transform([["card"]]).tolist())
            """,
            ["['x0_cash', 'x0_upi'] [[0.0, 0.0]]",
             "['x0_card', 'x0_cash'] [[1.0, 0.0]]",
             "['x0_cash', 'x0_upi'] [[1.0, 0.0]]",
             "['x0_card', 'x0_cash', 'x0_upi'] [[1.0, 0.0, 0.0]]"], 0,
            "Categories are sorted (card, cash, upi) and `drop='first'` removes 'card'. Card is now the row of all zeros, the reference level, which avoids perfectly collinear columns in an unregularised linear model."),
        scenario("A teammate encodes `city` as Delhi = 0, Mumbai = 1, Pune = 2 and feeds it to linear regression for rent. What's the problem?",
                 ["Nothing; numbers are numbers",
                  "It tells the model Pune is 'twice' Mumbai and that the cities sit in a line. Use one-hot encoding for categories with no order",
                  "The codes should start at 1",
                  "City should be dropped"], 1,
                 "Ordinal codes imply order and equal spacing, which a linear model takes literally. Keep ordinal encoding for real orders like S < M < L."),
        scenario("Your deployed price model crashes on a request from a new city with `ValueError: Found unknown categories ['Agra']`. What's the fix at training time?",
                 ["Add Agra to the training data by hand",
                  "Fit the OneHotEncoder with `handle_unknown='ignore'` (or 'infrequent_if_exist'), so unseen cities become all zeros",
                  "Wrap predict in try/except and return 0",
                  "Drop the city column in production only"], 1,
                 "Production will always see categories training never did. Telling the encoder how to handle them keeps the pipeline running; dropping a column only in production breaks the model's inputs."),
        scenario("You fit plain linear regression with an intercept on all one-hot columns for `payment_method` (UPI, card, cash). Coefficients come out huge and unstable. Why?",
                 ["One-hot always overfits",
                  "The dummy-variable trap: the three columns always add to 1, duplicating the intercept. Drop one column, or use a regularised model",
                  "Payment method needs scaling",
                  "Linear regression can't take categories"], 1,
                 "Perfectly collinear columns let the model shift weight between them and the intercept endlessly. Dropping one category (or adding regularisation) removes the ambiguity."),
        fill("`get_dummies` on test data made different columns from training. Fill the method so the test columns match training exactly.",
             r"""
             import pandas as pd
             train = pd.get_dummies(pd.Series(["a", "b", "c"]), dtype=int)
             test = pd.get_dummies(pd.Series(["b", "d"]), dtype=int)
             test = test.____(columns=train.columns, fill_value=0)
             print(test.columns.tolist(), test.values.tolist())
             """,
             ["reindex", "rename", "filter"], 0,
             "`reindex` forces the training columns: missing ones are added as 0 and the unseen 'd' is dropped. A fitted OneHotEncoder does this for you, which is why it's safer than `get_dummies`.",
             expect="['a', 'b', 'c'] [[0, 1, 0], [0, 0, 0]]"),
    ],
    "ai-prep-missing": [
        predict(
            """
            import numpy as np
            from sklearn.impute import SimpleImputer
            imp = SimpleImputer(strategy="mean", add_indicator=True).fit([[1.0], [np.nan], [5.0]])
            print(imp.transform([[np.nan], [2.0]]).tolist())
            """,
            ["[[3.0, 1.0], [2.0, 0.0]]", "[[3.0], [2.0]]", "[[2.0, 1.0], [2.0, 0.0]]", "[[3.0, 0.0], [2.0, 1.0]]"], 0,
            "The mean of the training values is 3, so a gap becomes 3. `add_indicator=True` adds a column that says 1 where the value was missing, so the model still knows it was a guess."),
        scenario("In loan applications, income is missing far more often for applicants who later default. You're about to fill gaps with the median. What should you add?",
                 ["Nothing; the median handles it",
                  "A was-missing indicator column, because missingness itself predicts default",
                  "Drop all rows with missing income",
                  "Fill with 0 instead"], 1,
                 "Here the gap is information. Imputing alone hides it; an indicator keeps it as a feature, and dropping those rows would remove many of the defaulters."),
        scenario("You have 30 lakh rows with many NaNs across 40 columns and need a strong baseline today. What's quickest?",
                 ["Write a KNNImputer pipeline first",
                  "`HistGradientBoostingClassifier`, which handles NaN natively and learns where missing rows should go",
                  "Drop every row with a NaN",
                  "Fill everything with -1 for any model"], 1,
                 "Histogram gradient boosting sends missing values down whichever branch helps most, so no imputer is needed. KNN imputation on 30 lakh rows is slow, and dropping rows would gut the data."),
        scenario("In a hospital dataset, 30% of rows lack a lab test result, mostly emergency admissions. A teammate drops those rows. What's the risk?",
                 ["Only less data",
                  "The model trains mostly on planned admissions and will be worse on emergencies, the patients who matter most. Impute with an indicator instead",
                  "Lab tests aren't useful anyway",
                  "No risk, as long as the split is random"], 1,
                 "When missingness depends on the kind of case, dropping rows changes who the model learns about. A random split afterwards doesn't undo that bias."),
        fill("Fill missing cities with the word 'unknown'. Fill the strategy.",
             r"""
             import numpy as np
             from sklearn.impute import SimpleImputer
             imp = SimpleImputer(strategy=____, fill_value="unknown")
             print(imp.fit_transform(np.array([["Pune"], [np.nan], ["Goa"]], dtype=object)).ravel().tolist())
             """,
             ['"constant"', '"most_frequent"', '"mean"'], 0,
             "`constant` uses `fill_value` for every gap, which keeps 'unknown' as its own category. `most_frequent` would invent a city, and `mean` fails on text.",
             expect="['Pune', 'unknown', 'Goa']"),
    ],
    "ai-prep-pipelines": [
        predict(
            """
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.linear_model import LinearRegression
            pipe = Pipeline([("scale", StandardScaler()), ("model", LinearRegression())]).fit([[0], [10]], [0, 10])
            preds = pipe.predict([[100], [200]])
            print(preds.round(1).tolist(), pipe.named_steps["scale"].mean_.tolist())
            """,
            ["[100.0, 200.0] [5.0]", "[100.0, 200.0] [150.0]", "[1.0, 1.0] [5.0]", "[100.0, 200.0] [0.0]"], 0,
            "`predict` only transforms with what the scaler learned during `fit` (mean 5); it never refits on new data. That's exactly what you want in production."),
        scenario("You log-transform `amount` with a few lines of pandas before training. In production, the API team forgets that step and predictions are nonsense. How do you prevent this?",
                 ["Write the steps in a README",
                  "Put the transform inside the pipeline (for example `FunctionTransformer(np.log1p)`), and save and load the whole pipeline",
                  "Train without the transform",
                  "Ask the API team to copy your notebook"], 1,
                 "Anything done to the data before the model is part of the model. Inside the pipeline it runs the same way in training, CV and serving, from one saved object."),
        scenario("Your data has numeric columns with gaps (`age`, `income`) and categorical columns with gaps (`city`, `plan`). Which setup is right?",
                 ["One SimpleImputer(strategy='mean') over all columns, then OneHotEncoder over all",
                  "A ColumnTransformer: numeric columns get imputer + scaler, categorical columns get imputer (most frequent or constant) + one-hot",
                  "Scale everything, then one-hot everything",
                  "Fill all gaps with 0 in pandas first"], 1,
                 "Different column types need different steps. ColumnTransformer routes each group to its own mini-pipeline and joins the results."),
        order("Arrange the lines to build a scaling + regression pipeline, train it, and predict for x = 4. It should print `8.0`.",
              ["from sklearn import pipeline, preprocessing, linear_model",
               "pipe = pipeline.make_pipeline(preprocessing.StandardScaler(), linear_model.LinearRegression())",
               "pipe.fit([[1], [2], [3]], [2, 4, 6])",
               "print(round(float(pipe.predict([[4]])[0]), 2))"],
              "Build the pipeline, fit it once on training data (the scaler learns and the model trains), then predict: the same scaling is applied to x = 4 automatically.",
              expect="8.0"),
        concept("After `pipe.fit(X_train, y_train)`, you call `pipe.score(X_test, y_test)`. A teammate worries the scaler inside gets refit on the test set. Are they right?",
                ["Yes, `score` refits every step",
                 "No, `score` only transforms the test data with what was learned on training, then scores the model",
                 "Yes, but only the scaler",
                 "It depends on the random_state"], 1,
                "Only `fit` (and `fit_transform`) learns. `predict`, `transform` and `score` reuse the fitted steps, which is why a pipeline is safe to evaluate and deploy."),
    ],
    "ai-prep-imbalanced": [
        predict(
            """
            from sklearn.metrics import f1_score, precision_score, recall_score
            y = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
            p = [1, 1, 0, 0, 1, 0, 0, 0, 0, 0]
            print(round(precision_score(y, p), 3), recall_score(y, p), round(f1_score(y, p), 3))
            """,
            ["0.667 0.5 0.571", "0.5 0.667 0.571", "0.667 0.5 0.583", "0.8 0.5 0.615"], 0,
            "Of 3 flagged, 2 are real (precision 2/3). Of 4 real positives, 2 were caught (recall 0.5). F1 is their harmonic mean, which sits closer to the lower one: 0.571, not the plain average 0.583."),
        scenario("Fraud is 0.1% of transactions. Your model's ROC-AUC is 0.97, yet the review team says most alerts are false alarms. Which number should you have looked at?",
                 ["Accuracy",
                  "Precision-recall (PR-AUC, or precision at the alert level you'll use), which shows how many alerts are real when positives are rare",
                  "Training loss",
                  "ROC-AUC on the training set"], 1,
                 "ROC-AUC counts false positives relative to the huge number of genuine transactions, so it stays high even when alerts are mostly wrong. Precision speaks directly to the reviewers' experience."),
        scenario("A readmission model has 40% recall at the default 0.5 threshold. The nursing team says they can handle three times more follow-up calls. What's the simplest improvement?",
                 ["Retrain with a deeper model",
                  "Lower the threshold, choosing the value on the validation set that fits the call capacity",
                  "Oversample the test set",
                  "Switch to accuracy"], 1,
                 "The threshold is a business choice, not part of training. Lowering it flags more patients, raising recall at some cost in precision, with no retraining."),
        scenario("You undersample 1 crore genuine transactions down to match 30,000 frauds and train on the 50/50 data. The model's fraud probabilities now average around 0.5 in production. What happened?",
                 ["Undersampling broke the model",
                  "The model learned a 50% fraud rate, so its probabilities are inflated; recalibrate them or adjust for the true base rate, and judge it by ranking metrics",
                  "Production has more fraud",
                  "Probabilities from balanced data are always correct"], 1,
                 "Resampling changes the prior the model sees. Rankings may still be good, but the raw probabilities no longer match reality until you correct them."),
        fill("The model's probabilities are fine but the 0.5 threshold misses positives. Fill a threshold that catches all three positives with no false alarms.",
             r"""
             import numpy as np
             y = np.array([1, 1, 1, 0, 0, 0, 0, 0])
             proba = np.array([0.9, 0.4, 0.35, 0.3, 0.2, 0.1, 0.1, 0.05])
             pred = (proba >= ____).astype(int)
             print(int(pred[y == 1].sum()), int(pred[y == 0].sum()))
             """,
             ["0.35", "0.5", "0.3", "0.1"], 0,
             "At 0.35 all three positives are flagged and the highest negative (0.3) isn't. In real work you pick this on a validation set, never the test set.",
             expect="3 0"),
    ],
}

for _tid, _checks in _MORE_CHECKS.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)
