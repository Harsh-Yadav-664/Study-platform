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
