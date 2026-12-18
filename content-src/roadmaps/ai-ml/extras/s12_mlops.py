from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-ops-reproducibility": {
        "hook": hook(
            picture="Reproducing a result is cooking a family recipe again. You need the same recipe (code), ingredients from the same batch (data), the same kitchen and stove (environment), and the same hand tossing the spices (seed). Change any one and it tastes a little different, even though you followed the recipe exactly.",
            remember="Same code, data, environment and seed, each pinned and recorded, or you can't get the same number twice.",
        ),
        "checks": [
            scenario(
                "Your model scored 0.912 F1 in March. In June the same git commit gives 0.897. `requirements.txt` says `scikit-learn>=1.3`, and training reads `clean.csv` from a shared drive that the data team refreshes every week. What's the most likely cause, and the fix?",
                ["The random seed drifts over months; set a new one",
                 "Git commits can change silently; tag the commit instead",
                 "Both the installed library version and the data file have probably changed; pin exact versions in a lock file and train from an immutable, hashed data snapshot",
                 "Floating-point error builds up between runs; use float64 everywhere"], 2,
                "The code was pinned but the environment (`>=` allows upgrades) and the data (overwritten weekly) were not. A seed is a fixed number; it doesn't change on its own. Float precision can't explain a drop of this size.",
            ),
            fill(
                "Fill the blank so the second draw repeats the first and the code prints `True`.",
                """
                import numpy as np

                np.random.seed(0)
                a = np.random.rand(3)
                np.random.seed(0)
                b = ____
                print(np.array_equal(a, b))
                """,
                ["np.random.default_rng(0).random(3)",
                 "np.random.rand(3)",
                 "np.random.rand(4)[1:]",
                 "np.random.RandomState(1).rand(3)"], 1,
                "Re-seeding the legacy global generator and drawing the same way repeats the numbers. `default_rng(0)` uses a different algorithm (PCG64, not Mersenne Twister), so the same seed number gives different numbers. A matching seed only helps with the same generator.",
                expect="True",
            ),
            review(
                "An AI wrote this weekly retraining job. Three months later an auditor asks you to rebuild the model that was live in August. What's the problem?",
                """
                def retrain(df):
                    model = make_pipeline().fit(df[FEATURES], df["label"])
                    joblib.dump(model, "models/model_latest.joblib")
                    df.to_csv("data/train.csv", index=False)
                """,
                ["Line 4: `index=False` drops rows from the saved data",
                 "Line 3: pipelines can't be saved with joblib",
                 "Line 2: the model should be trained on a NumPy array",
                 "Lines 3-4: both files are overwritten in place with no version, data hash or commit, so August's model and data are gone"], 3,
                "Each run destroys the previous model and the data it was trained on. Save to versioned paths (or a registry) and record the data hash, code commit and config with each model. `index=False` only skips the index column.",
            ),
        ],
    },
    "ai-ops-experiment-tracking": {
        "hook": hook(
            picture="Experiment tracking is a cricket scorer's book. Every ball is written down: who bowled, the field set, what happened. Weeks later you can answer 'what changed in the over where it went wrong?' without guessing. Without the book, you remember only the good overs, and you remember them wrong.",
            remember="Log params, metrics, data version, commit and artifacts for every run. Pick by validation, report test once.",
        ),
        "checks": [
            scenario(
                "You ran 120 random-search trials. The best has validation F1 0.861, the second 0.858, and they differ only in the random seed. Your lead wants to ship trial #1 'because it's the best'. What's the sound next step?",
                ["Ship #1; the highest score is the best model",
                 "Score the top 10 on the test set and ship whichever wins",
                 "Run 1,000 more trials until one passes 0.9",
                 "Treat the gap as noise: rerun the top few configs over several seeds or CV folds, pick on the mean, then score the test set once"], 3,
                "A 0.003 gap that changes with the seed is noise, and the best of 120 trials is luckily high. Averaging over seeds or folds shows the real ranking. Picking among finalists on the test set turns it into another validation set.",
            ),
            order(
                "Arrange the lines so a tiny run log picks the run with the best validation F1 and reports that run's test F1, printing `0.03 0.79`.",
                ["import pandas as pd",
                 "runs = pd.DataFrame(columns=[\"lr\", \"val_f1\", \"test_f1\"])",
                 "for lr, val, test in [(0.1, 0.74, 0.73), (0.03, 0.81, 0.79), (0.01, 0.79, 0.82)]:",
                 "    runs.loc[len(runs)] = [lr, val, test]",
                 "best = runs.loc[runs[\"val_f1\"].astype(float).idxmax()]",
                 "print(best[\"lr\"], best[\"test_f1\"])"],
                "Selection uses validation F1, so lr = 0.03 wins, and you report its test score, 0.79. The run with 0.82 test F1 is not 'the best'; choosing it by test score would make the number optimistic.",
                expect="0.03 0.79",
            ),
            review(
                "An AI wrote this training loop with MLflow logging. What's wrong?",
                """
                for epoch in range(20):
                    train_one_epoch(model, train_loader)
                    val_f1 = evaluate(model, val_loader)
                    mlflow.log_metric("val_f1", val_f1, step=epoch)
                    torch.save(model.state_dict(), "best.pt")
                mlflow.log_artifact("best.pt")
                """,
                ["Line 4: metrics can't be logged inside a loop",
                 "Line 5: it overwrites `best.pt` every epoch, so it holds the last epoch, not the best; save only when `val_f1` improves",
                 "Line 3: validation should use the training loader",
                 "Nothing is wrong"], 1,
                "If validation F1 peaked at epoch 9, the file named best still holds epoch 20, and the logged artifact matches neither the name nor the best metric. Logging per step is exactly right.",
            ),
        ],
    },
    "ai-ops-serving": {
        "hook": hook(
            picture="Serving a model is running a restaurant kitchen. You prep before opening (load the model once), not for every order. Orders must come on the proper slip (validated input). The recipe card must include the prep steps (the whole Pipeline), or the new cook serves raw onions. And you never cook from a recipe a stranger slipped under the door (an untrusted pickle).",
            remember="Save the whole Pipeline, load it once, validate input, and never unpickle a file you don't trust.",
        ),
        "checks": [
            scenario(
                "A bank needs two things: next-day offer scores for 40 lakh customers, and a fraud score at checkout within 100 ms per payment. How do you serve them?",
                ["Offers as a nightly batch job writing scores to a table; fraud as an online endpoint with the model loaded in memory",
                 "One FastAPI endpoint for both, called 40 lakh times overnight for offers",
                 "Both as a nightly batch, so fraud scores are ready in the morning",
                 "Export both to ONNX; that removes the need to choose"], 0,
                "Offers aren't needed instantly, so scoring everyone in bulk is cheaper and simpler. Fraud needs a fresh score for a payment that didn't exist last night, so it must be online. ONNX is a model format, not a serving pattern.",
            ),
            fill(
                "One customer arrives at the API with three feature values. Fill the blank so the array has the shape `predict` expects for a single row.",
                """
                import numpy as np

                row = np.array([5.2, 3.1, 1.4])
                X = row.____
                print(X.shape)
                """,
                ["reshape(-1, 1)", "ravel()", "reshape(1, -1)", "T"], 2,
                "`predict` wants (n_samples, n_features), so one customer is (1, 3). `reshape(-1, 1)` gives (3, 1): three customers with one feature each, which a 3-feature model rejects. `.T` on a 1-D array changes nothing.",
                expect="(1, 3)",
            ),
            review(
                "An AI wrote this training and serving code. Live predictions look strange but nothing errors. Why?",
                """
                # train.py
                scaler = StandardScaler().fit(X_train)
                model = LogisticRegression().fit(scaler.transform(X_train), y_train)
                joblib.dump(model, "model.joblib")

                # serve.py
                model = joblib.load("model.joblib")
                @app.post("/predict")
                def predict(a: Applicant):
                    return {"p": float(model.predict_proba([[a.income, a.age]])[0, 1])}
                """,
                ["serve.py: the model should be loaded inside the function",
                 "train.py line 4: only the model is saved, so serving feeds raw, unscaled values; save a Pipeline of scaler + model",
                 "serve.py: `predict_proba` needs a DataFrame, not a list",
                 "Nothing is wrong"], 1,
                "The model learned on standardised inputs; at serving, income arrives in rupees, far outside anything it saw, so probabilities saturate without an error. A Pipeline ships the scaler with the model. Loading once at module level is correct.",
            ),
        ],
    },
    "ai-ops-monitoring": {
        "hook": hook(
            picture="A deployed model is a weather forecaster who learned from last year's seasons. If the climate shifts, forecasts quietly get worse and nobody receives an error. Data drift is new kinds of days showing up; concept drift is the same clouds now meaning something else. Monitoring is checking forecasts against what happened, and watching the sky while you wait.",
            remember="Models fail silently. Watch inputs, outputs and live metrics; drift is a reason to check, not proof to retrain.",
        ),
        "checks": [
            scenario(
                "A ride-pricing model was trained on `trip_distance` in km from the warehouse. A new app release sends it in metres. Nothing errors; for a day, fares are absurd until riders complain. Which monitor would have caught this within minutes?",
                ["A weekly accuracy report once actual fares are reconciled",
                 "Input checks against training statistics: range and distribution of `trip_distance` jumped about 1000x",
                 "A fixed monthly retraining schedule",
                 "GPU and memory usage alerts on the serving box"], 1,
                "This is training-serving skew, and it shows up instantly in the inputs: values far outside the training range. Label-based metrics arrive too late, retraining on bad inputs makes it worse, and system metrics look normal.",
            ),
            order(
                "A loan model normally approves about 50% of applicants. Arrange the lines to flag days where the 3-day average approval rate moves more than 8 points from the first 3 days' level. It prints `[5, 6]`.",
                ["import pandas as pd",
                 "daily = pd.Series([0.50, 0.52, 0.49, 0.51, 0.62, 0.64, 0.66])",
                 "rolling = daily.rolling(3).mean()",
                 "alerts = rolling[(rolling - daily.iloc[:3].mean()).abs() > 0.08]",
                 "print(alerts.index.tolist())"],
                "Watching the prediction distribution needs no labels, so it works while labels are delayed. The rolling mean smooths one odd day; day 4 alone jumps, but the average only crosses 8 points on days 5 and 6.",
                expect="[5, 6]",
            ),
            predict(
                """
                import numpy as np

                train = np.array([48, 49, 50, 51, 52])
                live = np.array([30, 40, 50, 60, 70])
                print(train.mean() == live.mean(), round(float(live.std() / train.std()), 1))
                """,
                ["True 10.0", "False 10.0", "True 1.0", "False 1.0"], 0,
                "The means are identical, so a mean-only check stays silent, yet the spread is 10 times wider. Compare whole distributions (PSI, a KS-style test, quantiles), not just the mean.",
                prompt="Your drift monitor only compares means. What does this print, and would the monitor fire?",
            ),
        ],
    },
    "ai-ops-testing": {
        "hook": hook(
            picture="Testing an ML system is a car's pre-delivery inspection. Check each part on its own (unit tests for feature code), check the fuel going in (data validation), check it beats walking (a dummy baseline), then test road behaviour: turning up the radio shouldn't move the steering, and pressing the brake harder must never speed you up.",
            remember="Test feature code, validate data, beat a dummy baseline, and check behaviour, not one accuracy number.",
        ),
        "checks": [
            scenario(
                "A hospital readmission model has a directional test: raise `prior_admissions` from 1 to 6 for the same patient. Predicted risk drops from 0.31 to 0.12, so the test fails. What do you do?",
                ["Delete the test; models are allowed to be non-monotonic",
                 "Treat it as a real failure: check that feature's pipeline and the data for a bug, leakage or confounding before shipping",
                 "Drop `prior_admissions` so the test passes",
                 "Raise the alert threshold so fewer patients are flagged"], 1,
                "More past admissions lowering risk contradicts domain knowledge, so something is off: a broken join, a reversed encoding, or a confounder like frequent patients getting extra follow-up. Dropping the feature hides the symptom without finding the cause.",
            ),
            fill(
                "Before training, a validation step must flag negative ages and repeated patient IDs. Fill the blank so it prints `['age', 'id']`.",
                """
                import pandas as pd

                df = pd.DataFrame({"age": [34, 51, -2, 28], "id": [101, 102, 103, 103]})
                problems = []
                if (df["age"] < 0).any():
                    problems.append("age")
                if ____:
                    problems.append("id")
                print(problems)
                """,
                ["df[\"id\"].isna().any()",
                 "df[\"id\"].is_unique",
                 "df[\"id\"].nunique() == len(df)",
                 "df[\"id\"].duplicated().any()"], 3,
                "`duplicated().any()` is True when some ID repeats, which is the problem to flag. `is_unique` and `nunique() == len(df)` are True when everything is fine, so they test the opposite. There are no nulls here.",
                expect="['age', 'id']",
            ),
            review(
                "An AI wrote this unit test for a feature function. Why is it weak?",
                """
                def add_ratio(df):
                    df["debt_to_income"] = df["debt"] / df["income"]
                    return df

                def test_add_ratio():
                    df = pd.DataFrame({"debt": [100, 300], "income": [1000, 1500]})
                    out = add_ratio(df)
                    assert out["debt_to_income"].equals(df["debt"] / df["income"])
                """,
                ["Line 2: it should use `//` for ratios",
                 "Line 6: tests shouldn't build DataFrames",
                 "Line 8: the expected value repeats the function's own formula, so a wrong formula still passes; assert hand-worked values like [0.1, 0.2] and add a zero-income case",
                 "Nothing is wrong"], 2,
                "A test that recomputes the answer the same way can only ever agree with the code. Write down known answers by hand and cover edge cases such as income of 0, which gives `inf`.",
            ),
        ],
    },
    "ai-ops-responsible-ml": {
        "hook": hook(
            picture="Judging a model by its overall score is like a school bus service that's 'on time 95% of days' while one route is late every single morning. The average looks fine; the kids on that route still miss first period. Fairness work checks each route separately, and deleting the route name from the report doesn't change who waits.",
            remember="Measure every metric per group. Dropping the sensitive column hides bias; it doesn't remove it.",
        ),
        "checks": [
            scenario(
                "Your team sends a vendor 'anonymised' customer data in which each 10-digit mobile number is replaced by its unsalted SHA-256 hash. Is it anonymised?",
                ["Yes; SHA-256 can't be reversed",
                 "Yes, as long as the country code is removed first",
                 "No; there are only about 10 billion mobile numbers, so anyone can hash them all and look each one up. Treat it as personal data and share only what's needed",
                 "No; SHA-256 hashes collide often, so customers get mixed up"], 2,
                "A hash can't be inverted mathematically, but a small input space can be brute-forced in minutes on a laptop. That makes it pseudonymised at best. SHA-256 collisions are not a practical problem.",
            ),
            order(
                "A scholarship model is checked for equal opportunity. Arrange the lines to compute the true positive rate per group and the ratio of the lower to the higher.",
                ["import pandas as pd",
                 "df = pd.DataFrame({\"group\": [\"urban\"] * 3 + [\"rural\"] * 3, \"y\": [1, 1, 0, 1, 1, 0], \"pred\": [1, 1, 0, 1, 0, 1]})",
                 "deserving = df[df[\"y\"] == 1]",
                 "tpr = deserving.groupby(\"group\")[\"pred\"].mean()",
                 "print(tpr.to_dict(), round(float(tpr.min() / tpr.max()), 2))"],
                "Equal opportunity compares true positive rates, so first keep only the students who truly deserve the scholarship (y = 1), then average the predictions per group. Rural deserving students are selected half as often.",
                expect="{'rural': 0.5, 'urban': 1.0} 0.5",
            ),
            predict(
                """
                import pandas as pd

                df = pd.DataFrame({"g": list("AAAAABBBBB"),
                                   "y": [1, 1, 1, 1, 0, 1, 0, 0, 0, 0]})
                df["p"] = df["y"]            # a perfect model
                sel = df.groupby("g")["p"].mean().tolist()
                tpr = df[df.y == 1].groupby("g")["p"].mean().tolist()
                print(sel, tpr)
                """,
                ["[1.0, 1.0] [1.0, 1.0]", "[0.8, 0.2] [0.8, 0.2]", "[0.5, 0.5] [1.0, 1.0]", "[0.8, 0.2] [1.0, 1.0]"], 3,
                "A perfect model copies the base rates, so selection rates are 0.8 and 0.2 (a ratio of 0.25, far below four-fifths) while true positive rates are equal. When base rates differ, demographic parity and equal opportunity can't both hold.",
            ),
        ],
    },
}
