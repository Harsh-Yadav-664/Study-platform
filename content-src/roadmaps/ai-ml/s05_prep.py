from lib import card, concept, md, predict, review, topic

STAGE = {"no": 5, "id": "ai-prep", "title": "Preparing data for models",
         "goal": "Split, clean, encode and scale data so a model's score is honest and its pipeline survives production."}

TOPICS = [
    # ------------------------------------------------------------------ splits
    topic(
        "ai-prep-splits", "Train, validation and test splits", "core", 3, 4, 18,
        covers=[
            "why three sets: fit on train, choose on validation, report on test once",
            "train_test_split, test_size and random_state",
            "stratify=y keeps class proportions",
            "time-based splits: train on the past, test on the future",
            "group splits: the same user/patient never on both sides",
            "typical sizes and when a separate validation set is replaced by CV",
        ],
        brief=md(r"""
            - **Train** fits the model, **validation** picks settings and models, **test** gives one final honest score.
            - Every time you look at a score and change something, that set stops being unseen. That is why the test set is touched once.
            - `train_test_split(X, y, test_size=0.2, random_state=0)` shuffles, then splits. Call it twice to get train/val/test.
            - `stratify=y` keeps the class ratio the same in each part. Use it for classification, especially with rare classes.
            - Time data: split by date. Train on the past, validate on the future. Never shuffle.
            - Grouped data (many rows per patient, user, house): split by group with `GroupShuffleSplit` or `GroupKFold`.
            - **Trap:** a random split on time-series or grouped rows gives a great score that collapses in production.
        """),
        deep=md(r"""
            A model's score only means something on data it never influenced. The training set influences the weights. The validation set influences your choices: which model, which features, which `max_depth`. So you need a third set that influenced nothing.

            ```python
            from sklearn.model_selection import train_test_split

            X_tmp, X_test, y_tmp, y_test = train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)
            X_train, X_val, y_train, y_val = train_test_split(X_tmp, y_tmp, test_size=0.25, random_state=0, stratify=y_tmp)
            # 60% train, 20% val, 20% test
            ```
            A float `test_size` is a fraction (rounded up to whole rows); an int is a row count. `random_state` makes the shuffle repeatable, so two runs compare the same rows.

            ### Stratify
            With 1,000 rows and 2% positives, a random 20% test set could hold 1 positive or 8. `stratify=y` makes each part keep roughly the same 2%. It only applies to classification labels; for regression you would bin `y` first if you need it.

            ### Time-based splits
            If rows are ordered in time (sales, prices, sensor logs, user events), a shuffled split lets the model train on Friday and be tested on Thursday. It learns from the future and the score lies.
            ```python
            df = df.sort_values("date")
            cut = df["date"] < "2026-07-01"
            train, test = df[cut], df[~cut]
            ```
            In production the model always predicts forward, so evaluate it that way.

            ### Group splits
            Ten X-rays from the same patient are not ten independent examples. If some land in train and some in test, the model can recognise the patient instead of the disease.
            ```python
            from sklearn.model_selection import GroupShuffleSplit

            gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=0)
            train_idx, test_idx = next(gss.split(X, y, groups=patient_id))
            ```
            Ask "what is the unit I will predict for later?" A new patient, a new customer, a new week: split by that.

            ### Sizes
            60/20/20 or 70/15/15 are common starts. With millions of rows, 1-2% can be a large enough test set. With a few hundred rows, a fixed validation set is noisy, so keep only a test set and use **cross-validation** on the rest for model choice.

            **Use it when** you train anything: decide the split before you explore the data, and lock the test set away.
        """),
        interview=[
            card("Why do we need a validation set as well as a test set?",
                 "Choosing hyperparameters or models by their score is a form of fitting: the chosen model is tuned to that set. The validation set absorbs that tuning; the test set, used once at the end, gives an unbiased estimate of performance on new data.",
                 twists=["If you tune on the test set, is your reported test score too high, too low or unbiased? Why?",
                         "You tried 40 models and report the best test score. What's wrong with that number?"]),
            card("What does `stratify=y` do in `train_test_split`, and when do you need it?",
                 "It splits so each part keeps the same class proportions as `y`. You need it for classification with imbalanced or small datasets, where a random split could leave the test set with very few or no positives.",
                 twists=["Your test set ended up with zero fraud cases. Which one argument would have prevented it?"]),
            card("How do you split time-series data?",
                 "By time: train on earlier rows, validate and test on later ones, without shuffling. A shuffled split leaks future information into training and overstates performance.",
                 twists=["A stock-price model scores 95% with a random split but loses money live. Name the most likely cause.",
                         "Which is NOT acceptable for daily sales data: TimeSeriesSplit, a date cutoff, or `train_test_split(shuffle=True)`?"],
                 trap=True),
            card("When would you use a group split?",
                 "When several rows belong to one entity (patient, user, device, house) and you will predict for new entities. A group split keeps all of an entity's rows on one side, so the model can't score well by memorising the entity.",
                 twists=["Your medical image model drops from 0.95 to 0.70 AUC when tested at a new hospital. What split mistake could explain the old 0.95?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.model_selection import train_test_split
                X = list(range(10))
                y = [0] * 8 + [1] * 2
                _, _, y_tr, y_te = train_test_split(X, y, test_size=0.5, stratify=y, random_state=0)
                print(sum(y_tr), sum(y_te), len(y_te))
            """, ["1 1 5", "2 0 5", "0 2 5", "1 1 2"], 0,
                    "With `stratify=y`, the two positives are shared: one in each half. Without it, both could land on one side."),
            predict(r"""
                from sklearn.model_selection import train_test_split
                X = list(range(10))
                X_tmp, X_test = train_test_split(X, test_size=0.2, random_state=0)
                X_train, X_val = train_test_split(X_tmp, test_size=0.25, random_state=0)
                print(len(X_train), len(X_val), len(X_test))
            """, ["6 2 2", "7 1 2", "6 3 1", "8 2 2"], 0,
                    "20% of 10 is 2 test rows. 25% of the remaining 8 is 2 validation rows, leaving 6 for training."),
            review("An AI wrote this to forecast next week's demand. What's wrong?",
                   r"""
                   df = pd.read_csv("daily_sales.csv")       # one row per day, 2023-2026
                   X = df[["day_of_week", "promo", "lag_7"]]
                   y = df["units"]
                   X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
                   model.fit(X_train, y_train)
                   print(model.score(X_test, y_test))
                   """,
                   ["Line 4: a shuffled split mixes future days into training, so the score is optimistic",
                    "Line 4: `random_state=42` biases the split",
                    "Line 4: should pass `stratify=y`",
                    "Nothing is wrong"], 0,
                   "Forecasting means predicting later days from earlier ones. Sort by date and split at a cutoff (or use `TimeSeriesSplit`) so every test day comes after every training day."),
            concept("A dataset has 5 photos per user. The app will be used by new users. Which split gives an honest score?",
                    ["Split by user, so each user's photos are all in train or all in test",
                     "Random 80/20 split of photos with stratify",
                     "Random split, then drop duplicate photos",
                     "Put the first 4 photos of each user in train and the 5th in test"], 0,
                    "The model will meet unseen users, so the test set must contain only unseen users. Any split that puts one user on both sides rewards memorising users."),
        ],
        skill="ml-data-splits",
        docs="https://scikit-learn.org/stable/modules/cross_validation.html",
    ),

    # ------------------------------------------------------------------ cross-validation
    topic(
        "ai-prep-cross-validation", "Cross-validation", "core", 3, 4, 20,
        covers=[
            "k-fold: k fits, each fold is the validation set once",
            "cross_val_score and its default splitter",
            "StratifiedKFold for classification; shuffle with random_state",
            "TimeSeriesSplit: expanding window, always train on the past",
            "GroupKFold for grouped rows",
            "reading the mean and std of fold scores",
            "CV is for model choice; the test set stays separate",
        ],
        brief=md(r"""
            - **k-fold CV** splits the training data into k parts, trains k times, and validates on each part once. Every row gets used for validation exactly once.
            - `cross_val_score(model, X, y, cv=5)` returns k scores. With an int `cv` and a classifier, it uses `StratifiedKFold`; for regressors, `KFold`. Neither shuffles by default.
            - `KFold(5, shuffle=True, random_state=0)` shuffles first. Do it when rows are sorted, never for time series.
            - `TimeSeriesSplit` trains on an expanding past window and validates on the next block.
            - `GroupKFold` keeps each group's rows in one fold.
            - The **mean** estimates performance; the **std** tells you how much that estimate wobbles. A gap between two models smaller than the std is probably noise.
            - **Trap:** CV on the full dataset, then reporting that mean as the final score after tuning on it. Keep a test set.
        """),
        deep=md(r"""
            One validation split gives one noisy number. Cross-validation gives k numbers from k different splits, so you see both the level and the spread.

            ```python
            from sklearn.model_selection import cross_val_score, StratifiedKFold
            from sklearn.ensemble import RandomForestClassifier

            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
            scores = cross_val_score(RandomForestClassifier(random_state=0), X_train, y_train, cv=cv, scoring="f1")
            print(scores.mean(), scores.std())
            ```
            Pass `scoring=` explicitly. The default is the estimator's `score` method: accuracy for classifiers, R² for regressors.

            ### Which splitter
            - `KFold`: plain k parts, in order unless `shuffle=True`. If the file is sorted by label, unshuffled folds can be all one class.
            - `StratifiedKFold`: each fold keeps the class ratio. The default for classification.
            - `GroupKFold`: pass `groups=` to `cross_val_score`; no group appears in two folds.
            - `TimeSeriesSplit`: fold i trains on everything before its validation block.
            ```python
            from sklearn.model_selection import TimeSeriesSplit
            for tr, va in TimeSeriesSplit(n_splits=3).split(range(6)):
                print(tr.tolist(), va.tolist())
            # [0, 1, 2] [3]
            # [0, 1, 2, 3] [4]
            # [0, 1, 2, 3, 4] [5]
            ```
            Its `gap=` parameter skips rows between train and validation, useful when features look a few days back.

            ### Reading the numbers
            Scores of `[0.80, 0.90, 0.70]` give mean 0.80 and std about 0.08. Another model at 0.82 with similar spread is not clearly better. A large std also warns you that performance depends heavily on which rows you get: small data, rare classes, or a few odd groups.

            What CV does not give you: a final score after you used it to choose. The best of 30 configurations' CV means is optimistic, because you picked the luckiest. Report the chosen model's score on the untouched test set (or use nested CV, covered in tuning).

            ### Cost and choice of k
            k-fold costs k fits. 5 or 10 is the usual choice. Leave-one-out (k = n) is rarely worth it beyond tiny datasets.

            After CV picks a model, refit it on all the training data before testing; the k fold models are only for measuring.

            **Use it when** data is small to medium and you're comparing models or settings. With huge data or slow models, one well-sized validation split is often enough.
        """),
        interview=[
            card("Explain k-fold cross-validation.",
                 "Split the training data into k folds. For each fold, train on the other k-1 and score on that fold. You get k scores; their mean estimates generalisation performance and their spread shows how stable that estimate is.",
                 twists=["With 5-fold CV on 1,000 rows, how many rows does each model train on, and how many times is each row used for validation?"]),
            card("What do the mean and standard deviation of CV scores tell you?",
                 "The mean is the performance estimate. The std shows how much the score varies with the data split. If two models differ by less than about the std, you can't claim one is better from these scores alone.",
                 twists=["Model A: 0.81 ± 0.06. Model B: 0.79 ± 0.01. Which would you ship and why might you hesitate?"]),
            card("Why can't you use plain k-fold for time series, and what do you use instead?",
                 "Plain k-fold trains on folds that come after the validation fold, so the model sees the future. `TimeSeriesSplit` always validates on a block that comes after all its training rows.",
                 twists=["Would `KFold(shuffle=True)` fix the time-series problem? Why not?"], trap=True),
            card("Is the CV score of your tuned model an unbiased estimate of test performance?",
                 "No. If you chose the model or hyperparameters by that CV score, the winning score is optimistically biased. Use a held-out test set or nested CV for the final estimate.",
                 twists=["You report 'best CV accuracy 0.93' from GridSearchCV as your production estimate. What will a reviewer ask?"], trap=True),
        ],
        checks=[
            predict(r"""
                from sklearn.model_selection import TimeSeriesSplit
                sizes = [len(tr) for tr, va in TimeSeriesSplit(n_splits=3).split(list(range(6)))]
                print(sizes)
            """, ["[3, 4, 5]", "[4, 4, 4]", "[5, 5, 5]", "[2, 4, 6]"], 0,
                    "`TimeSeriesSplit` grows the training window each fold: rows 0-2, then 0-3, then 0-4, validating on the next row."),
            predict(r"""
                import numpy as np
                from sklearn.model_selection import KFold
                y = np.array([0, 0, 0, 1, 1, 1])
                print([y[va].tolist() for _, va in KFold(n_splits=3).split(y)])
            """, ["[[0, 0], [0, 1], [1, 1]]", "[[0, 1], [0, 1], [0, 1]]", "[[0, 0], [1, 1], [0, 1]]", "[[0, 1], [0, 0], [1, 1]]"], 0,
                    "`KFold` doesn't shuffle by default, so sorted labels give folds that are mostly one class. `StratifiedKFold` would give `[0, 1]` in every fold."),
            review("An AI wrote this to compare two models. What's the biggest problem?",
                   r"""
                   df = pd.read_csv("loans.csv").sort_values("defaulted")   # 0s first, then 1s
                   X, y = df.drop(columns="defaulted"), df["defaulted"]
                   cv = KFold(n_splits=5)
                   for m in [LogisticRegression(), RandomForestClassifier(random_state=0)]:
                       print(type(m).__name__, cross_val_score(m, X, y, cv=cv).mean())
                   """,
                   ["Line 3: unshuffled KFold on label-sorted rows makes folds that are mostly one class",
                    "Line 5: `cross_val_score` needs `shuffle=True`",
                    "Line 4: models must be refit before CV",
                    "Nothing is wrong"], 0,
                   "Passing a `KFold` object overrides the stratified default. With sorted labels the folds barely contain both classes, so scores are meaningless. Use `StratifiedKFold(5, shuffle=True, random_state=0)`."),
            concept("Five-fold CV scores are [0.91, 0.62, 0.90, 0.89, 0.92]. What is the most useful next step?",
                    ["Look at what is different about the rows in fold 2",
                     "Report the mean, 0.85, and move on",
                     "Drop fold 2 and report 0.905",
                     "Switch to 10 folds so the outlier is diluted"], 0,
                    "One fold far below the rest usually means something real: a group, time period or data problem concentrated there. Investigate before trusting the mean."),
        ],
        skill="ml-data-splits",
        docs="https://scikit-learn.org/stable/modules/cross_validation.html",
    ),

    # ------------------------------------------------------------------ leakage
    topic(
        "ai-prep-leakage", "Data leakage", "core", 3, 5, 22,
        covers=[
            "definition: information at training time that won't exist at prediction time",
            "preprocessing leakage: fit scalers, imputers, encoders, feature selection on train only",
            "target leakage: features caused by or recorded after the target",
            "duplicates and near-duplicates across splits",
            "leakage through time: future rows, future-aware features, rolling stats",
            "symptoms: scores that are too good; how to hunt for it",
        ],
        brief=md(r"""
            - **Leakage** is when training uses information the model won't have when it predicts for real. The score looks great; production doesn't.
            - Preprocessing leakage: calling `fit` on scalers, imputers, encoders or feature selectors with all data. Split first, `fit` on train, `transform` the rest.
            - **Target leakage**: a feature that is a consequence of the label, like `refund_issued` when predicting complaints.
            - Duplicates across train and test let the model memorise answers. Deduplicate before splitting.
            - Time leakage: future rows in training, or features computed with future data (a rolling mean that includes today's target).
            - Symptom: a score far better than expected, or one feature with huge importance.
            - **Trap:** `StandardScaler().fit_transform(X)` before `train_test_split`. Small effect for scaling, big for feature selection and target encoding.
        """),
        deep=md(r"""
            The test for leakage is one question per feature and per step: **at the moment of prediction, would I have this exact information?**

            ### Preprocessing leakage
            Every `fit` learns numbers from data: a mean, a category list, which columns correlate with `y`. If test rows are in that `fit`, the test set has shaped the model.
            ```python
            # Leaky
            X_scaled = StandardScaler().fit_transform(X)
            X_train, X_test, ... = train_test_split(X_scaled, y, ...)

            # Correct
            X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)
            scaler = StandardScaler().fit(X_train)
            X_train_s, X_test_s = scaler.transform(X_train), scaler.transform(X_test)
            ```
            For a scaler the damage is usually small. For **feature selection** it can be huge: selecting the 20 columns most correlated with `y` on all rows, then cross-validating, can produce good scores even on pure random noise. In CV the same rule applies per fold, which is why preprocessing belongs inside a `Pipeline`.

            ### Target leakage
            A feature that only exists because of the outcome.
            - Predicting churn with `account_closed_date`.
            - Predicting a diagnosis with `treatment_given`.
            - Predicting loan default with `collections_calls`.
            These look like strong features; they are just the label in disguise. Check when each column is recorded relative to the moment you predict.

            ### Duplicates across splits
            Scraped datasets, augmented images and user logs often repeat rows. If a row is in both train and test, the model is tested on something it saw.
            ```python
            df = df.drop_duplicates()            # before splitting
            leaked = set(map(tuple, X_test.values)) & set(map(tuple, X_train.values))
            ```
            Near-duplicates (the same photo resized, the same text with a typo) need group splits or similarity checks.

            ### Leakage through time
            - Shuffled splits on time-ordered data.
            - Features computed over the whole history: "customer's average spend" calculated using purchases after the prediction date.
            - Rolling windows that include the current row's target: use `.shift(1)` before `.rolling(...)`.
            - Imputing with a mean computed over future data.

            ### Hunting it down
            Be suspicious of a score much higher than similar projects, or than a domain expert expects. Inspect the top feature importances: a single dominant column is often a leak. Train on one feature at a time and see which alone gives near-perfect results. Finally, check the score on a truly later period or a new group.

            **Use it when** you build any feature or preprocessing step: decide what "prediction time" is, and make sure nothing crosses it.
        """),
        interview=[
            card("What is data leakage? Give two examples.",
                 "Using information during training that won't be available at prediction time, which inflates validation scores. Examples: fitting a scaler or feature selector on all data before splitting, and including a feature like `refund_amount` when predicting whether an order will be returned.",
                 twists=["Your model reaches 99.8% accuracy on the first try. What do you check first?"]),
            card("Why should a scaler be fit on the training set only?",
                 "Its mean and std are learned parameters. Fitting on all data lets test rows influence the transformation the model trains with, so the test set is no longer unseen. Fit on train, then transform validation and test with those same parameters.",
                 twists=["Is fitting a scaler on all data a big or small leak compared with doing feature selection on all data? Why?"]),
            card("What is target leakage and how do you detect it?",
                 "A feature that is caused by or recorded after the target, so it encodes the answer. Detect it by checking when each feature is known relative to the prediction moment, and by looking for a single feature with suspiciously high importance or near-perfect solo accuracy.",
                 twists=["Predicting hospital readmission, which is the leak: age, number of prior visits, or 'discharged_to_hospice_after_readmit'?"]),
            card("How can leakage happen through time even with a correct date split?",
                 "Through features. An aggregate like 'average spend over all purchases' or a rolling mean that includes the current day's target uses future information even if the rows are split correctly. Compute features using only data before each row's timestamp.",
                 twists=["`df['avg7'] = df['sales'].rolling(7).mean()` used to predict today's `sales`: what's leaking and what's the one-call fix?"], trap=True),
        ],
        checks=[
            predict(r"""
                import numpy as np
                from sklearn.preprocessing import StandardScaler
                X = np.array([[1.0], [2.0], [3.0], [100.0]])   # last row is the test row
                print(float(StandardScaler().fit(X[:3]).mean_[0]), float(StandardScaler().fit(X).mean_[0]))
            """, ["2.0 26.5", "2.0 2.0", "26.5 26.5", "1.0 25.0"], 0,
                    "Fitting on all rows lets the test row drag the mean from 2.0 to 26.5. The training data would be scaled using information from the test set."),
            review("An AI wrote this preprocessing. What's the leak?",
                   r"""
                   X = df.drop(columns="target")
                   y = df["target"]
                   X = SelectKBest(f_classif, k=20).fit_transform(X, y)
                   X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)
                   model.fit(X_train, y_train)
                   print(model.score(X_test, y_test))
                   """,
                   ["Line 3: features are chosen using the test rows' labels, so the test score is inflated",
                    "Line 4: `random_state=0` leaks the seed",
                    "Line 3: `k=20` is too many features",
                    "Nothing is wrong: selection doesn't use labels"], 0,
                   "`SelectKBest` scores features against `y`, including the test labels. Split first, then fit the selector on training data only, ideally inside a `Pipeline`."),
            concept("You predict at checkout whether an order will be returned. Which feature is target leakage?",
                    ["`refund_processed` (yes/no)", "`item_category`", "`customer_past_return_rate` computed from earlier orders", "`discount_percent`"], 0,
                    "A refund only exists after a return, so it is the label in disguise. Past return rate is fine if computed only from orders before this one."),
            review("An AI built a feature for predicting today's sales. What's wrong?",
                   r"""
                   df = df.sort_values("date")
                   df["avg_7d"] = df["sales"].rolling(7).mean()
                   X = df[["avg_7d", "promo"]]
                   y = df["sales"]
                   """,
                   ["Line 2: the window includes today's sales, which is the target; shift by one day first",
                    "Line 1: sorting by date leaks the future",
                    "Line 2: `rolling` needs `min_periods=1`",
                    "Nothing is wrong"], 0,
                   "`rolling(7)` on row t includes row t, so the feature contains the answer. Use `df['sales'].shift(1).rolling(7).mean()`."),
        ],
        skill="ml-data-splits",
        docs="https://scikit-learn.org/stable/common_pitfalls.html",
    ),

    # ------------------------------------------------------------------ scaling
    topic(
        "ai-prep-scaling", "Scaling and normalisation", "core", 3, 4, 18,
        covers=[
            "StandardScaler: subtract mean, divide by std",
            "MinMaxScaler: map to [0, 1]; values outside the train range go outside [0, 1]",
            "RobustScaler for outliers; Normalizer scales rows, not columns",
            "models that need scaling: distance-based, gradient-based, regularised, PCA",
            "models that don't: trees and tree ensembles",
            "fit on train, transform everything else; inverse_transform",
        ],
        brief=md(r"""
            - **StandardScaler**: `(x - mean) / std` per column, so each feature has mean 0 and std 1.
            - **MinMaxScaler**: `(x - min) / (max - min)`, mapping training data to [0, 1]. New values beyond the training range go below 0 or above 1.
            - **RobustScaler** uses median and IQR, so a few outliers don't squash everything else.
            - Needs scaling: KNN, k-means, SVM, PCA, regularised linear/logistic models, neural nets. They use distances, dot products or gradient steps.
            - Doesn't need it: decision trees, random forests, gradient-boosted trees. They split on thresholds, one feature at a time.
            - Fit on train only, then `transform` val, test and production data with the same object.
            - **Trap:** `scaler.fit_transform(X_test)` re-learns the scale on test data. Use `transform`.
        """),
        deep=md(r"""
            Features often live on very different scales: age in years (20-80), income in rupees (lakhs), a ratio between 0 and 1. Some models treat a bigger number as a bigger effect.

            ### Why some models care
            - **KNN and k-means** measure distance. A feature with range 100,000 dominates one with range 1.
            - **SVM, PCA** use dot products and variance; the widest feature wins.
            - **Regularised linear models** (Ridge, Lasso, logistic regression) penalise weight size. A feature in large units needs a tiny weight, so it is barely penalised, while one in small units is penalised heavily. Scaling puts them on equal footing.
            - **Gradient descent / neural nets** converge much faster when inputs are similar in size.
            - **Trees** ask "is income > 52,000?". Scaling changes the threshold, not which rows go left, so the model is the same.
            - Plain `LinearRegression` gives the same predictions with or without scaling; only the coefficient sizes change.

            ### The scalers
            ```python
            from sklearn.preprocessing import StandardScaler, MinMaxScaler

            z = StandardScaler().fit_transform([[1], [2], [3]])
            # [[-1.225], [0.0], [1.225]]  (std uses n, not n-1)

            mm = MinMaxScaler().fit([[1], [3], [5]])
            mm.transform([[3], [7]])   # [[0.5], [1.5]]  7 is above the training max
            ```
            `MinMaxScaler(clip=True)` caps new values at the training range if you need bounded inputs. `RobustScaler` subtracts the median and divides by the interquartile range, which suits features with outliers.

            ### Normalisation means two things
            People say "normalise" for min-max scaling of columns. scikit-learn's `Normalizer` does something else: it rescales each **row** to unit length. That's for text vectors or embeddings where direction matters, not for tabular features.

            ### The contract
            ```python
            scaler = StandardScaler().fit(X_train)
            X_train_s = scaler.transform(X_train)
            X_test_s = scaler.transform(X_test)      # same mean and std as train
            # later, in the API: scaler.transform(new_rows)
            ```
            Save the fitted scaler with the model (a `Pipeline` does this for you). A model trained on scaled inputs given raw inputs in production will silently produce garbage. Use `inverse_transform` to map scaled values (for example a scaled target) back to original units.

            **Use it when** your model uses distances, dot products, penalties or gradients. Skip it for tree models.
        """),
        interview=[
            card("Which models need feature scaling and which don't?",
                 "Distance- and gradient-based models need it: KNN, k-means, SVM, PCA, regularised linear and logistic regression, neural networks. Tree-based models (decision trees, random forests, gradient boosting) don't, because each split compares one feature to a threshold.",
                 twists=["Would standardising features change a random forest's predictions? Would it change a KNN's?",
                         "Which is NOT affected by feature scale: Lasso, k-means, decision tree, SVM with RBF kernel?"]),
            card("StandardScaler vs MinMaxScaler: when do you use each?",
                 "StandardScaler centres to mean 0, std 1 and is the usual default for linear models, SVMs and neural nets. MinMaxScaler maps to a fixed range, handy when a model or input layer expects bounded values. Both are sensitive to outliers; RobustScaler is the alternative.",
                 twists=["After MinMaxScaler is fit on training data, can a test value become 1.3? Why?"]),
            card("Why does regularisation make scaling necessary?",
                 "The penalty is on weight size. A feature measured in large units needs only a small weight and escapes the penalty; a feature in small units gets penalised hard. Scaling makes the penalty treat all features fairly.",
                 twists=["You change a feature from metres to millimetres. What happens to its Lasso coefficient if you don't scale?"]),
            card("What's the difference between StandardScaler and scikit-learn's Normalizer?",
                 "StandardScaler works per column (feature) using statistics learned in `fit`. Normalizer works per row, rescaling each sample to unit norm, and learns nothing.",
                 twists=["Which one would you use before cosine similarity on embeddings?"], trap=True),
        ],
        checks=[
            predict(r"""
                from sklearn.preprocessing import MinMaxScaler
                mm = MinMaxScaler().fit([[1], [3], [5]])
                print(mm.transform([[3], [7]]).ravel().tolist())
            """, ["[0.5, 1.5]", "[0.5, 1.0]", "[0.0, 1.0]", "[0.6, 1.4]"], 0,
                    "The scaler learned min 1 and max 5. 3 maps to 0.5 and 7 maps to (7-1)/4 = 1.5. It doesn't clip unless you pass `clip=True`."),
            predict(r"""
                from sklearn.preprocessing import StandardScaler
                z = StandardScaler().fit_transform([[1], [2], [3]]).ravel()
                print([round(float(v), 3) for v in z])
            """, ["[-1.225, 0.0, 1.225]", "[-1.0, 0.0, 1.0]", "[0.0, 0.5, 1.0]", "[-0.816, 0.0, 0.816]"], 0,
                    "Mean is 2 and the population std (dividing by n) is about 0.816, so 1 becomes -1/0.816 = -1.225."),
            review("An AI wrote this evaluation. What's wrong?",
                   r"""
                   scaler = StandardScaler()
                   X_train_s = scaler.fit_transform(X_train)
                   X_test_s = scaler.fit_transform(X_test)
                   model = KNeighborsClassifier().fit(X_train_s, y_train)
                   print(model.score(X_test_s, y_test))
                   """,
                   ["Line 3: refits the scaler on test data, so test features are on a different scale; use `transform`",
                    "Line 2: should be `fit` then `transform` in two calls",
                    "Line 4: KNN doesn't need scaling",
                    "Nothing is wrong"], 0,
                   "The test set must be transformed with the training mean and std. Refitting also breaks in production, where you might score one row at a time."),
            concept("Which model gives the same predictions whether or not you standardise the features?",
                    ["Random forest", "K-nearest neighbours", "Ridge regression", "SVM with RBF kernel"], 0,
                    "Tree splits depend only on the order of values within a feature, which scaling preserves."),
        ],
        docs="https://scikit-learn.org/stable/modules/preprocessing.html",
    ),

    # ------------------------------------------------------------------ encoding
    topic(
        "ai-prep-encoding", "Encoding categorical features", "core", 3, 5, 22,
        covers=[
            "one-hot encoding with OneHotEncoder; dense vs sparse output",
            "handle_unknown='ignore' for categories unseen in training",
            "drop='first' and collinearity for unregularised linear models",
            "ordinal encoding: only for ordered categories; set categories explicitly",
            "high cardinality: min_frequency/max_categories, target encoding, hashing",
            "target encoding risks and TargetEncoder's cross fitting",
            "pd.get_dummies on train and test separately misaligns columns",
        ],
        brief=md(r"""
            - Models need numbers. **One-hot** turns a column with k categories into k 0/1 columns: `OneHotEncoder()`.
            - `handle_unknown="ignore"` makes an unseen category encode as all zeros instead of raising an error. You almost always want it in production.
            - **Ordinal** encoding maps categories to 0, 1, 2... Use it only when order is real (`low < medium < high`), and pass `categories=` yourself. The default order is alphabetical.
            - Tree models often cope with ordinal codes even for unordered categories; linear models read them as a fake scale.
            - **High cardinality** (thousands of values): group rare ones with `min_frequency`, or use target encoding or hashing.
            - **Target encoding** replaces a category with the mean target for it. Fit naively, it leaks the label; `TargetEncoder` cross-fits to limit this.
            - **Trap:** `pd.get_dummies` on train and test separately gives different columns.
        """),
        deep=md(r"""
            ### One-hot
            ```python
            from sklearn.preprocessing import OneHotEncoder

            enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
            enc.fit([["red"], ["green"]])
            enc.categories_                      # [array(['green', 'red'], dtype=object)]
            enc.transform([["green"], ["blue"]]) # [[1., 0.], [0., 0.]]  blue was never seen
            ```
            The output is sparse by default, which saves memory when there are many categories. The encoder remembers the training categories, so train and test always get the same columns in the same order. That's the main reason to prefer it over `pd.get_dummies`, which only sees the frame you pass it: a city that appears only in test adds a column, a missing one removes it, and the model receives misaligned features.

            `drop="first"` removes one column per feature. Plain linear regression needs that because the full set of one-hot columns always sums to 1, duplicating the intercept. Regularised models and trees don't need it, and dropping a column clashes with `handle_unknown="ignore"` since an unseen category and the dropped category would both be all zeros.

            ### Ordinal
            ```python
            from sklearn.preprocessing import OrdinalEncoder

            OrdinalEncoder().fit_transform([["low"], ["high"], ["medium"]])
            # [[1.], [0.], [2.]]   alphabetical: high=0, low=1, medium=2
            OrdinalEncoder(categories=[["low", "medium", "high"]]).fit_transform([["low"], ["high"], ["medium"]])
            # [[0.], [2.], [1.]]
            ```
            For unseen values use `handle_unknown="use_encoded_value", unknown_value=-1`.

            ### High cardinality
            A `zip_code` or `product_id` column with 20,000 values makes 20,000 one-hot columns, most of them seen a handful of times.
            - `OneHotEncoder(min_frequency=20)` or `max_categories=50` folds rare values into one "infrequent" column; set `handle_unknown="infrequent_if_exist"` to send unseen values there too.
            - **Target encoding** gives each category one number: the average target for that category, smoothed towards the global average when the category is rare.
            - **Feature hashing** (`FeatureHasher`) maps categories into a fixed number of columns, accepting some collisions.
            - Neural nets learn an **embedding** per category.

            ### Target encoding risks
            If a row's own label goes into its category's mean, the feature partly contains the answer. A category seen once gets exactly its label as the feature, and the model learns to trust it. On new data that trust is misplaced.
            ```python
            from sklearn.preprocessing import TargetEncoder

            te = TargetEncoder()
            X_train_enc = te.fit_transform(X_train[["city"]], y_train)  # cross-fitted
            X_test_enc = te.transform(X_test[["city"]])                 # uses full-train means
            ```
            `fit_transform` encodes each training row using means computed on the other folds, so a row never sees its own label. That is why `fit(X, y).transform(X)` gives different (leakier) values than `fit_transform(X, y)` on training data. Inside a `Pipeline`, this is handled for you.

            **Use it when** any column holds labels instead of numbers. Default to one-hot with `handle_unknown="ignore"`; reach for the others when cardinality or model type calls for it.
        """),
        interview=[
            card("When do you use one-hot encoding vs ordinal encoding?",
                 "One-hot for unordered categories (colour, city), so the model doesn't assume an order or distance. Ordinal only when the order is meaningful (size S/M/L, education level), with the order set explicitly. Tree models can often use ordinal codes even for unordered categories.",
                 twists=["Why is encoding `city` as 0, 1, 2 a problem for logistic regression but often fine for a gradient-boosted tree?"]),
            card("What happens when a category appears in production that wasn't in training?",
                 "By default `OneHotEncoder` raises an error. With `handle_unknown='ignore'` it outputs all zeros for that feature; with `'infrequent_if_exist'` and infrequent categories enabled it maps to the infrequent column. Ordinal encoders can map it to a chosen `unknown_value`.",
                 twists=["Your API crashes on a new product category the day after launch. Which encoder setting would have prevented it?"]),
            card("What is target encoding and what's the risk?",
                 "Replacing each category with the mean target value for that category (usually smoothed). The risk is leakage: if a row's own target is included in its encoding, rare categories basically encode the label, so training scores are inflated. Use cross-fitting, as scikit-learn's `TargetEncoder.fit_transform` does.",
                 twists=["A category appears once in training with label 1. What does naive target encoding give it, and what does the model learn?",
                         "Why does `TargetEncoder().fit(X, y).transform(X)` differ from `fit_transform(X, y)`?"], trap=True),
            card("How do you handle a categorical feature with 50,000 unique values?",
                 "Avoid plain one-hot. Group rare values (`min_frequency`, `max_categories`), use cross-fitted target encoding, feature hashing, or learned embeddings in a neural net. Also ask whether a coarser version of the feature (region instead of zip code) carries most of the signal.",
                 twists=["Which is NOT a reasonable choice for a 50,000-value ID column: hashing, target encoding, one-hot with no grouping, embeddings?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.preprocessing import OneHotEncoder
                enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False).fit([["red"], ["green"]])
                print(enc.transform([["green"], ["blue"]]).tolist())
            """, ["[[1.0, 0.0], [0.0, 0.0]]", "[[0.0, 1.0], [0.0, 0.0]]", "[[1.0, 0.0], [0.0, 1.0]]", "Error: ValueError"], 0,
                    "Categories are sorted, so the columns are green, red. Unseen `blue` becomes all zeros because of `handle_unknown='ignore'`."),
            predict(r"""
                from sklearn.preprocessing import OrdinalEncoder
                print(OrdinalEncoder().fit_transform([["low"], ["high"], ["medium"]]).ravel().tolist())
            """, ["[1.0, 0.0, 2.0]", "[0.0, 2.0, 1.0]", "[0.0, 1.0, 2.0]", "[2.0, 0.0, 1.0]"], 0,
                    "Without `categories=`, the order is alphabetical: high=0, low=1, medium=2. Pass the real order explicitly."),
            review("An AI wrote this preprocessing. What will go wrong?",
                   r"""
                   X_train = pd.get_dummies(train_df[["city", "plan"]])
                   X_test = pd.get_dummies(test_df[["city", "plan"]])
                   model.fit(X_train, y_train)
                   preds = model.predict(X_test)
                   """,
                   ["Lines 1-2: each call sees different categories, so train and test columns can differ in number and order",
                    "Line 1: get_dummies drops the first category by default",
                    "Line 4: predict needs probabilities",
                    "Nothing is wrong"], 0,
                   "If a city appears only in one set, the column sets differ. Fit a `OneHotEncoder(handle_unknown='ignore')` on train and use it to transform test."),
        ],
        docs="https://scikit-learn.org/stable/modules/preprocessing.html#encoding-categorical-features",
    ),

    # ------------------------------------------------------------------ missing values
    topic(
        "ai-prep-missing", "Missing values and imputation", "core", 3, 4, 18,
        covers=[
            "finding missing values: isna().sum(), NaN vs None vs sentinel values like -1 or 0",
            "why dropping rows blindly loses data and biases the sample",
            "SimpleImputer strategies: mean, median, most_frequent, constant",
            "add_indicator / MissingIndicator: missingness can be a signal",
            "KNNImputer and IterativeImputer",
            "fit the imputer on train only; models that accept NaN natively",
        ],
        brief=md(r"""
            - Count first: `df.isna().sum()`. Also look for hidden missing values like `-1`, `0`, `"?"` or `"unknown"`.
            - `dropna()` drops a row if **any** column is missing. With many columns, that can delete most of your data and skew what's left.
            - `SimpleImputer(strategy="median")` fills with the training median. Options: `"mean"` (default), `"median"`, `"most_frequent"`, `"constant"`.
            - Median beats mean when a column has outliers or is skewed.
            - `add_indicator=True` adds a 0/1 "was missing" column. Missingness often predicts the target.
            - `KNNImputer` and `IterativeImputer` fill from other features; slower, sometimes better.
            - `HistGradientBoosting` models accept NaN directly.
            - **Trap:** dropping NaN rows from `X` but not from `y`, so rows no longer line up.
        """),
        deep=md(r"""
            ### Find it
            ```python
            df.isna().sum()                     # per column
            df.isna().mean().sort_values()      # fraction missing
            (df["age"] == 0).sum()              # sentinel values pandas won't flag
            ```
            Convert sentinels to NaN early (`df.replace({"age": {0: np.nan}})`) so every tool sees them as missing.

            ### Why not just drop
            ```python
            df = pd.DataFrame({"age": [25, None, 40, 31], "city": ["A", "B", None, "A"]})
            len(df.dropna())   # 2: half the rows gone for two empty cells
            ```
            Worse, missing values are rarely random. If income is missing mostly for self-employed applicants, dropping those rows trains a model on a different population than the one it will serve. And at prediction time you can't drop a customer: the model must handle missing inputs anyway.

            Dropping a **column** that is mostly empty and uninformative is often fine. Dropping rows with a missing **target** is normal: you can't learn from them.

            ### SimpleImputer
            ```python
            from sklearn.impute import SimpleImputer
            import numpy as np

            imp = SimpleImputer(strategy="median", add_indicator=True)
            imp.fit_transform([[1.0], [np.nan], [3.0], [10.0]])
            # [[1., 0.], [3., 1.], [3., 0.], [10., 0.]]
            ```
            The median (3) ignores the outlier 10; the mean would be 4.67. `most_frequent` works for categories; `constant` with `fill_value="missing"` makes missingness its own category, which one-hot encoding then turns into a column.

            By default imputers drop columns that are entirely missing during `fit`; `keep_empty_features=True` keeps them.

            ### Missingness as a feature
            A blank "previous loan amount" might mean "no previous loan". The indicator column lets the model learn that, while the imputed value keeps the original column usable.

            ### Smarter imputers
            - `KNNImputer(n_neighbors=5)` fills a gap with the average of the most similar rows. Scale features first so distances are fair.
            - `IterativeImputer` models each column from the others, round after round.
            Both cost more and can still leak if fitted on all data.

            ### Same rules as any transformer
            The imputer learns a statistic, so fit it on training data only and put it in the `Pipeline`. Some models handle NaN natively: `HistGradientBoostingClassifier`/`Regressor` learn which branch missing values should take.

            **Use it when** any feature has gaps. Start with median plus indicator for numbers and a constant "missing" category for strings, then try better ones if the score justifies it.
        """),
        interview=[
            card("How do you handle missing values in a dataset?",
                 "First find out how much is missing and why. Then impute (median/mean for numbers, most frequent or a 'missing' category for categoricals), add missing-indicator columns when missingness may carry signal, or use a model that handles NaN natively. Drop columns that are mostly empty; avoid dropping rows blindly. Fit the imputer on training data only.",
                 twists=["Why might dropping all rows with any NaN make your model worse in production even if validation looks fine?"]),
            card("Mean or median imputation: which and why?",
                 "Median is robust to outliers and skew, so it's the safer default for things like income or prices. Mean is fine for roughly symmetric features. Both shrink variance and hide uncertainty, which is why adding an indicator column helps.",
                 twists=["A column has values [1, 2, 3, 1000] and one NaN. What does each strategy fill in?"]),
            card("Why add a missing-indicator column?",
                 "Because the fact that a value is missing can be predictive (no credit history, a test the doctor chose not to order). The indicator keeps that information after imputation erases it.",
                 twists=["After median imputation, can a model tell an imputed 50 from a real 50? What fixes that?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                from sklearn.impute import SimpleImputer
                X = [[1.0], [np.nan], [3.0], [10.0]]
                print(SimpleImputer(strategy="median", add_indicator=True).fit_transform(X).tolist())
            """, ["[[1.0, 0.0], [3.0, 1.0], [3.0, 0.0], [10.0, 0.0]]",
                  "[[1.0], [3.0], [3.0], [10.0]]",
                  "[[1.0, 0.0], [4.667, 1.0], [3.0, 0.0], [10.0, 0.0]]",
                  "[[1.0, 1.0], [3.0, 0.0], [3.0, 1.0], [10.0, 1.0]]"], 0,
                    "The median of 1, 3, 10 is 3. The indicator column is 1 only for the row that was missing."),
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"age": [25, None, 40, 31], "city": ["A", "B", None, "A"]})
                print(len(df.dropna()), int(df["age"].isna().sum()))
            """, ["2 1", "3 1", "2 2", "4 1"], 0,
                    "`dropna()` removes any row with a missing cell in any column: rows 1 and 2 go. Only one `age` is missing."),
            review("An AI wrote this training code. What's the bug?",
                   r"""
                   X = df[["age", "income", "tenure"]].dropna()
                   y = df["churned"]
                   X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)
                   """,
                   ["Line 1: rows are dropped from X but not y, so X and y no longer line up",
                    "Line 1: `dropna` should be `fillna(0)`",
                    "Line 3: needs `stratify=y`",
                    "Nothing is wrong"], 0,
                   "`X` loses rows, `y` doesn't, and `train_test_split` raises because the lengths differ. Drop on the whole frame (or impute) before separating `X` and `y`."),
        ],
        docs="https://scikit-learn.org/stable/modules/impute.html",
    ),

    # ------------------------------------------------------------------ pipelines
    topic(
        "ai-prep-pipelines", "Pipelines and ColumnTransformer", "core", 3, 5, 24,
        covers=[
            "the fit/transform/predict contract",
            "Pipeline and make_pipeline; step names",
            "ColumnTransformer for numeric vs categorical columns; remainder='drop' default",
            "pipelines in cross_val_score refit preprocessing per fold, avoiding leakage",
            "step__param names for set_params and GridSearchCV",
            "one object to save and deploy",
        ],
        brief=md(r"""
            - A **transformer** has `fit` (learn) and `transform` (apply). A **predictor** has `fit` and `predict`.
            - `Pipeline([("scale", StandardScaler()), ("model", Ridge())])` chains them. `fit` runs `fit_transform` on each step, then `fit` on the last.
            - `make_pipeline(StandardScaler(), Ridge())` names steps automatically: `"standardscaler"`, `"ridge"`.
            - `ColumnTransformer` sends different columns to different steps: scale numbers, one-hot strings.
            - It **drops** columns you don't list (`remainder="drop"`). Use `remainder="passthrough"` to keep them.
            - Pass a pipeline to `cross_val_score` and every fold refits preprocessing on its own training part: no leakage.
            - Tune inner settings with `step__param`: `{"model__alpha": [0.1, 1, 10]}`.
            - **Trap:** scaling `X` once, then cross-validating the model alone. The scaler saw every fold.
        """),
        deep=md(r"""
            Without a pipeline you juggle a scaler, an imputer, an encoder and a model, and must remember to `fit` each on the right rows and apply them in the same order in production. A pipeline makes that one object.

            ### The contract
            ```python
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.linear_model import Ridge

            pipe = Pipeline([("scale", StandardScaler()), ("model", Ridge(alpha=1.0))])
            pipe.fit(X_train, y_train)   # scaler.fit_transform(X_train) -> ridge.fit(...)
            pipe.predict(X_test)         # scaler.transform(X_test) -> ridge.predict(...)
            ```
            Every step but the last must be a transformer. `pipe.named_steps["model"].coef_` reaches inside.

            ### Mixed column types
            ```python
            from sklearn.compose import ColumnTransformer
            from sklearn.impute import SimpleImputer
            from sklearn.preprocessing import OneHotEncoder
            from sklearn.pipeline import make_pipeline
            from sklearn.ensemble import RandomForestClassifier

            num = ["age", "income"]
            cat = ["city", "plan"]
            pre = ColumnTransformer([
                ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), num),
                ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                      OneHotEncoder(handle_unknown="ignore")), cat),
            ])
            clf = Pipeline([("pre", pre), ("model", RandomForestClassifier(random_state=0))])
            clf.fit(X_train, y_train)    # X_train is a DataFrame with those column names
            ```
            Output columns come out in transformer order: numeric first, then the one-hot columns. `pre.get_feature_names_out()` gives names like `num__age` and `cat__city_Pune`. Any column not listed is dropped unless you set `remainder="passthrough"`.

            ### Why it prevents leakage in CV
            ```python
            from sklearn.model_selection import cross_val_score
            cross_val_score(clf, X_train, y_train, cv=5, scoring="roc_auc")
            ```
            Each fold clones the whole pipeline and fits it on that fold's training rows only. The imputer's medians, the encoder's categories and the scaler's means never see the validation fold. Scaling `X` once beforehand would leak all of them.

            ### Tuning through the pipeline
            ```python
            from sklearn.model_selection import GridSearchCV
            grid = {"model__max_depth": [4, 8, None], "pre__num__simpleimputer__strategy": ["mean", "median"]}
            search = GridSearchCV(clf, grid, cv=5).fit(X_train, y_train)
            ```
            Double underscores walk down the step names. `clf.get_params().keys()` lists every valid name.

            ### Deploying
            Save the fitted pipeline (`joblib.dump(clf, "model.joblib")`) and load it in the API. Raw input rows go in; predictions come out. There is no separate preprocessing code to drift out of sync. Only load joblib/pickle files you trust, since loading runs code.

            **Use it when** there is any preprocessing at all. It is the default way to build scikit-learn models.
        """),
        interview=[
            card("Why use a scikit-learn Pipeline?",
                 "It bundles preprocessing and the model into one estimator, so the same steps run in the same order in training, CV and production. In cross-validation and grid search it refits preprocessing inside each fold, preventing leakage, and it lets you tune preprocessing and model parameters together.",
                 twists=["What would break if you deployed the model but rewrote the preprocessing by hand in the API code?"]),
            card("What does `Pipeline.fit` actually call on each step?",
                 "For every step except the last it calls `fit_transform` on the current data and passes the output on; for the last step it calls `fit`. `predict` calls `transform` on each earlier step and `predict` on the last.",
                 twists=["Does `pipe.predict(X_test)` refit the scaler on `X_test`?"], trap=True),
            card("What is ColumnTransformer for, and what happens to columns you don't mention?",
                 "It applies different transformers to different column subsets (for example scale numeric columns, one-hot categorical ones) and concatenates the results. Unlisted columns are dropped by default; set `remainder='passthrough'` to keep them.",
                 twists=["You added a new numeric feature to the DataFrame but the model's score didn't change at all. What's the likely ColumnTransformer cause?"]),
            card("How do you grid-search a parameter of a model inside a pipeline?",
                 "Prefix it with the step name and a double underscore: `{'model__alpha': [...]}`. Nested steps chain further, like `pre__num__simpleimputer__strategy`.",
                 twists=["`GridSearchCV(pipe, {'alpha': [1, 10]})` raises an error. Why?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.pipeline import make_pipeline
                from sklearn.preprocessing import StandardScaler
                from sklearn.linear_model import Ridge
                pipe = make_pipeline(StandardScaler(), Ridge())
                print(list(pipe.named_steps))
            """, ["['standardscaler', 'ridge']", "['StandardScaler', 'Ridge']", "['step0', 'step1']", "['scaler', 'model']"], 0,
                    "`make_pipeline` names each step with its class name in lowercase. Use `Pipeline([...])` to choose names yourself."),
            predict(r"""
                import pandas as pd
                from sklearn.compose import ColumnTransformer
                from sklearn.preprocessing import StandardScaler, OneHotEncoder
                df = pd.DataFrame({"size": [50, 80, 120, 65], "city": ["Pune", "Delhi", "Pune", "Goa"], "id": [1, 2, 3, 4]})
                ct = ColumnTransformer([("num", StandardScaler(), ["size"]),
                                        ("cat", OneHotEncoder(sparse_output=False), ["city"])])
                print(ct.fit_transform(df).shape)
            """, ["(4, 4)", "(4, 5)", "(4, 3)", "(4, 6)"], 0,
                    "One scaled column plus three city columns. `id` isn't listed, so the default `remainder='drop'` removes it."),
            review("An AI wrote this evaluation. What's the problem?",
                   r"""
                   X_scaled = StandardScaler().fit_transform(X_train)
                   X_imputed = SimpleImputer().fit_transform(X_scaled)
                   scores = cross_val_score(SVC(), X_imputed, y_train, cv=5)
                   print(scores.mean())
                   """,
                   ["Lines 1-2: preprocessing is fit on all training rows, so each CV fold's validation data leaks into it; use a Pipeline",
                    "Line 2: imputing after scaling raises an error",
                    "Line 3: SVC can't be cross-validated",
                    "Nothing is wrong"], 0,
                   "`make_pipeline(SimpleImputer(), StandardScaler(), SVC())` passed to `cross_val_score` refits the preprocessing inside each fold, and also imputes before scaling, which is the usual order."),
        ],
        docs="https://scikit-learn.org/stable/modules/compose.html",
    ),

    # ------------------------------------------------------------------ imbalanced data
    topic(
        "ai-prep-imbalanced", "Imbalanced data", "core", 3, 4, 20,
        covers=[
            "why accuracy misleads when one class is rare",
            "better metrics: precision, recall, F1, PR-AUC, balanced accuracy",
            "stratified splits and StratifiedKFold",
            "class_weight='balanced' and its formula",
            "resampling: oversampling, undersampling, SMOTE; only on training data",
            "threshold moving as an alternative",
        ],
        brief=md(r"""
            - With 99% negatives, predicting "negative" always scores 99% accuracy and catches nothing.
            - Judge with **recall**, **precision**, **F1**, **PR-AUC** or **balanced accuracy**, chosen by what a miss and a false alarm cost.
            - Always `stratify=y` and use `StratifiedKFold`, so every split has some positives.
            - `class_weight="balanced"` weights each class by `n_samples / (n_classes * class_count)`, so mistakes on the rare class cost more.
            - **Resampling** copies minority rows (oversampling), removes majority rows (undersampling) or synthesises them (SMOTE, from the `imbalanced-learn` library).
            - Resample **only the training data**, inside each CV fold. Never the test set.
            - Moving the decision threshold often helps as much as any of the above.
            - **Trap:** oversampling before splitting puts copies of the same rows in train and test.
        """),
        deep=md(r"""
            Fraud, disease, churn, defects: the class you care about is usually the rare one.

            ### Accuracy lies
            ```python
            from sklearn.metrics import accuracy_score, recall_score
            y = [0] * 95 + [1] * 5
            always_zero = [0] * 100
            accuracy_score(y, always_zero), recall_score(y, always_zero)   # (0.95, 0.0)
            ```
            A model that does nothing looks 95% accurate. Compare every model against this baseline (`DummyClassifier(strategy="most_frequent")` builds it), and report metrics that focus on the positive class. **Balanced accuracy** averages recall over classes, so the do-nothing model scores 0.5.

            ### Class weights
            Most scikit-learn classifiers accept `class_weight`:
            ```python
            from sklearn.utils.class_weight import compute_class_weight
            import numpy as np
            compute_class_weight("balanced", classes=np.array([0, 1]), y=np.array([0] * 8 + [1] * 2))
            # [0.625, 2.5]   10 / (2 * 8) and 10 / (2 * 2)
            ```
            Errors on a positive now count four times as much as errors on a negative. No data is copied or thrown away, so this is the simplest first move. You can also pass a dict like `{0: 1, 1: 10}` when you know the real cost ratio.

            ### Resampling
            - **Random oversampling** duplicates minority rows. Easy, but the model may memorise them.
            - **Random undersampling** drops majority rows. Fast, but discards information.
            - **SMOTE** creates synthetic minority points between neighbours. Works on numeric features; less clear with categoricals.
            These come from `imbalanced-learn`, which also has its own `Pipeline` that applies samplers during `fit` only:
            ```python
            from imblearn.pipeline import make_pipeline
            from imblearn.over_sampling import SMOTE
            pipe = make_pipeline(StandardScaler(), SMOTE(random_state=0), LogisticRegression())
            ```
            Validation and test sets keep their real class ratio, because that is what production looks like. Resampling before the split leaks: a duplicated fraud case lands in both train and test.

            ### Thresholds
            Weights and resampling mainly shift predicted probabilities upward for the rare class. You can get a similar effect by keeping the model as is and lowering the threshold on `predict_proba` (covered in the evaluation stage). Note that resampling and weighting distort the probabilities themselves, which matters if you need calibrated risk scores.

            ### What to try, in order
            1. Stratified splits and the right metric.
            2. `class_weight="balanced"` or a cost-based dict.
            3. Tune the threshold on validation data.
            4. Resampling, if the above isn't enough.
            Also check whether you can get more positive examples; that beats every trick.

            **Use it when** the positive class is a small fraction of the data, especially below about 10%.
        """),
        interview=[
            card("Why is accuracy a bad metric for imbalanced data?",
                 "Because the majority class dominates it. With 1% positives, always predicting negative gives 99% accuracy while finding zero positives. Precision, recall, F1, PR-AUC or balanced accuracy show how the model does on the class you care about.",
                 twists=["A fraud model reports 99.2% accuracy and fraud is 0.8% of transactions. What's the first number you ask for?"], trap=True),
            card("How do you deal with class imbalance?",
                 "Use stratified splits and suitable metrics, then try class weights, threshold tuning on validation data, and resampling (over/under-sampling or SMOTE) applied only to training folds. Collecting more minority examples helps most if possible.",
                 twists=["Which is NOT a valid fix: oversampling the training folds, oversampling the whole dataset before splitting, class weights, lowering the threshold?"]),
            card("What does `class_weight='balanced'` compute?",
                 "Weights inversely proportional to class frequency: `n_samples / (n_classes * count_of_class)`. With 900 negatives and 100 positives that's about 0.56 and 5.0, so each positive's errors count about nine times as much.",
                 twists=["With 80 negatives and 20 positives, what weights does `'balanced'` give?"]),
            card("Why must resampling happen only on the training data?",
                 "Test and validation data must reflect the real class distribution to give honest metrics, and resampling before splitting copies or blends rows across splits, which is leakage. Apply it inside each CV fold, for example with an imbalanced-learn Pipeline.",
                 twists=["After SMOTE on the full dataset, your CV recall is 0.97, but 0.55 on new data. Explain."]),
        ],
        checks=[
            predict(r"""
                from sklearn.metrics import accuracy_score, recall_score
                y = [0] * 95 + [1] * 5
                pred = [0] * 100
                print(accuracy_score(y, pred), recall_score(y, pred))
            """, ["0.95 0.0", "0.95 0.95", "0.05 0.0", "0.5 0.0"], 0,
                    "Predicting all zeros is right 95 times out of 100, but catches none of the 5 positives, so recall is 0."),
            predict(r"""
                import numpy as np
                from sklearn.utils.class_weight import compute_class_weight
                y = np.array([0] * 8 + [1] * 2)
                print(compute_class_weight("balanced", classes=np.array([0, 1]), y=y).tolist())
            """, ["[0.625, 2.5]", "[0.8, 0.2]", "[1.0, 4.0]", "[0.2, 0.8]"], 0,
                    "`n / (k * count)`: 10 / (2 * 8) = 0.625 and 10 / (2 * 2) = 2.5."),
            review("An AI wrote this to handle a 2% positive rate. What's wrong?",
                   r"""
                   pos = df[df["fraud"] == 1]
                   df_bal = pd.concat([df] + [pos] * 40)          # oversample positives
                   X, y = df_bal.drop(columns="fraud"), df_bal["fraud"]
                   X_train, X_test, y_train, y_test = train_test_split(X, y, stratify=y, random_state=0)
                   model.fit(X_train, y_train)
                   print(recall_score(y_test, model.predict(X_test)))
                   """,
                   ["Lines 2-4: oversampling before the split puts copies of the same fraud rows in train and test, inflating recall",
                    "Line 4: `stratify` is wrong after oversampling",
                    "Line 6: should report accuracy",
                    "Nothing is wrong"], 0,
                   "Split first, then oversample only the training part. The test set must keep the real 2% rate and contain no copies of training rows."),
        ],
        skill="ml-metrics",
        docs="https://scikit-learn.org/stable/modules/generated/sklearn.utils.class_weight.compute_class_weight.html",
    ),
]
