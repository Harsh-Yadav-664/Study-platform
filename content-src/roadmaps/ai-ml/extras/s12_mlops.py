from lib import concept, fill, hook, order, predict, review, scenario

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
            scenario(
                "Auditors want retraining to give bit-identical weights. You turn on PyTorch's deterministic mode and seed everything. Training is now about 25% slower, and one layer raises an error saying it has no deterministic version. Is something broken?",
                ["Yes, deterministic mode should have no cost",
                 "No, that's the known trade-off: deterministic kernels can be slower, and some operations don't have one, so you swap that layer or accept small differences there",
                 "Yes, the seeds must be set after training",
                 "No, but you should switch to CPU float16 to fix it"], 1,
                "Fast GPU kernels often use parallel tricks whose order of additions varies. Forcing a fixed order costs speed, and a few operations can't guarantee it at all. Decide whether bit-exactness is worth that.",
            ),
            scenario(
                "Two training runs with the same seed give different results only when the DataLoader uses `num_workers=4` with random augmentations. With 0 workers they match. What's missing?",
                ["Nothing; multiple workers are always random",
                 "Each worker process needs its own seed derived from the main seed (a seeded generator and a worker init function), or augmentation randomness differs per run",
                 "Seeding NumPy is enough",
                 "Set num_workers to 4 in both runs"], 1,
                "Worker processes run augmentation with their own random state. Unless that state is seeded from your main seed, it changes between runs. PyTorch's DataLoader takes a generator and a worker_init_fn for this.",
            ),
            scenario(
                "Last week's run and this week's run used the same code and seed, yet F1 changed. A teammate admits re-exporting `train.csv` but says 'nothing really changed'. How do you catch this next time?",
                ["Trust the teammate's description",
                 "Record a content hash of the exact data snapshot with every run (or version it with a tool like DVC), so any change shows up",
                 "Only compare file names",
                 "Compare the number of rows only"], 1,
                "A hash changes if a single byte changes, even when row counts and names stay the same. Logging it with each run ties every result to its exact data.",
            ),
            predict(
                """
                import hashlib
                a = hashlib.sha256(b"id,label\\n1,0\\n2,1\\n").hexdigest()[:8]
                b = hashlib.sha256(b"id,label\\n1,0\\n2,1\\n\\n").hexdigest()[:8]
                print(a == b, len(a))
                """, ["False 8", "True 8", "False 64", "True 64"], 0,
                "One extra blank line gives a completely different hash. That's why a hash is a reliable fingerprint for a data snapshot: if it matches, the bytes match. Keeping the first 8 characters is just for display.",
            ),
            fill(
                "With NumPy's newer Generator API, fill the blank so both generators produce the same numbers.",
                """
                import numpy as np
                rng1 = np.random.default_rng(7)
                rng2 = ____
                print(np.array_equal(rng1.random(3), rng2.random(3)))
                """,
                ["np.random.default_rng(7)", "rng1", "np.random.default_rng()"], 0,
                "Two generators built with the same seed give the same stream. Reusing `rng1` moves on to its next numbers, and `default_rng()` with no seed is random each run. `np.random.seed` doesn't affect these generators at all.",
                expect="True",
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
            scenario(
                "Your team logs only the final validation F1 of each run. A run ends at 0.78, and you can't tell whether it peaked earlier and then overfitted. What should you change?",
                ["Log only the best score instead",
                 "Log train and validation metrics every epoch (per-step), so you can see the curves and where they split",
                 "Log the final test score too",
                 "Run each experiment twice"], 1,
                "Final numbers hide the story. Per-epoch curves show when validation stopped improving, whether training was still going down, and where early stopping should have kicked in.",
            ),
            scenario(
                "Two runs with identical hyperparameters give F1 0.84 and 0.79 a month apart. The tracker shows params and metrics but nothing else. What should have been logged to explain it?",
                ["The GPU temperature",
                 "The data version (hash or snapshot id), the git commit, the environment (library versions) and the seed",
                 "The run's start time only",
                 "The name of the person who ran it"], 1,
                "Results depend on data, code and environment as much as on hyperparameters. Logging all of them lets you spot what actually changed between the runs.",
            ),
            predict(
                """
                val_f1 = [0.70, 0.78, 0.81, 0.80, 0.79]     # logged once per epoch
                best = max(range(len(val_f1)), key=val_f1.__getitem__)
                print(best + 1, val_f1[best])
                """, ["3 0.81", "2 0.81", "5 0.79", "3 0.79"], 0,
                "The best validation score is 0.81 at index 2, which is epoch 3 when counting from 1. That's the checkpoint to keep, and per-step logging is what lets you find it.",
            ),
            fill(
                "In MLflow, record the learning rate you chose for this run. Fill the blank.",
                """
                import mlflow
                with mlflow.start_run():
                    mlflow.____("lr", 0.01)
                    mlflow.log_metric("val_f1", 0.81)
                """,
                ["log_param", "log_metric", "log_artifact"], 0,
                "Settings you choose before training are params; numbers you measure are metrics; files like plots or saved models are artifacts. Logging the learning rate as a param lets you filter and compare runs by it.",
            ),
            concept("Which tool is mainly built for viewing training curves of deep learning runs, rather than managing a model registry?",
                    ["TensorBoard",
                     "A model registry",
                     "A lock file",
                     "DVC"], 0,
                    "TensorBoard plots per-step metrics, histograms and graphs while you train. MLflow and similar trackers add run comparison and a registry; DVC versions data; a lock file pins packages."),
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
            scenario(
                "A model saved with joblib under an old scikit-learn version is loaded on a server with a much newer version. It loads with warnings, and some predictions look off. What's the right fix?",
                ["Ignore the warnings; pickles are portable",
                 "Serve with the same library versions used in training (pinned), or retrain and re-save under the new version; consider skops or ONNX for a more stable format",
                 "Convert the pickle to JSON by hand",
                 "Upgrade NumPy only"], 1,
                "A pickle stores Python objects tied to a library's internal layout, which can change between versions. Matching versions avoids silent differences. Formats like skops (safer loading) or ONNX are designed for moving models.",
            ),
            scenario(
                "A teammate saved a PyTorch model with `torch.save(model, 'model.pt')`. After someone renamed a module in the code, loading fails. What's the better practice?",
                ["Never rename code",
                 "Save the `state_dict` (or a safetensors file) and rebuild the model class before loading the weights, loading with weights-only mode",
                 "Pickle the model twice",
                 "Save the model as a CSV"], 1,
                "Saving the whole model pickles references to your code, so refactors break loading. A state_dict is just named tensors. Weights-only loading and safetensors also avoid running arbitrary code from the file.",
            ),
            scenario(
                "The mobile team's app is written in Kotlin and the backend scoring service in C#. They need to run your trained model without a Python runtime. What do you suggest?",
                ["Rewrite the model by hand in each language",
                 "Export the model to ONNX and run it with ONNX Runtime in their stack",
                 "Send them the joblib file",
                 "Call a Jupyter notebook from the app"], 1,
                "ONNX stores the model as a portable graph of operations. ONNX Runtime runs it from many languages and devices, so the model doesn't need Python at serving time. A joblib pickle needs Python and the same libraries.",
            ),
            predict(
                """
                import io, joblib
                from sklearn.linear_model import LinearRegression
                from sklearn.pipeline import make_pipeline
                from sklearn.preprocessing import StandardScaler
                pipe = make_pipeline(StandardScaler(), LinearRegression()).fit([[1000.0], [2000.0], [3000.0]], [1.0, 2.0, 3.0])
                buf = io.BytesIO()
                joblib.dump(pipe, buf)
                buf.seek(0)
                loaded = joblib.load(buf)
                print(round(float(loaded.predict([[4000.0]])[0]), 2), type(loaded).__name__)
                """, ["4.0 Pipeline", "4.0 LinearRegression", "4000.0 Pipeline", "Error: NotFittedError"], 0,
                "Saving the whole Pipeline keeps the fitted scaler with the model, so raw inputs work after loading. Save only the regressor and you'd have to repeat the scaling yourself, exactly as in training.",
            ),
            fill(
                "Fill the blank so the model is loaded once when the service starts, not on every request.",
                """
                loads = 0
                def load_model():
                    global loads
                    loads += 1
                    return lambda x: x * 2
                MODEL = ____
                def predict(x):
                    return MODEL(x)
                for x in [1, 2, 3]:
                    predict(x)
                print(loads)
                """,
                ["load_model()", "load_model", "None"], 0,
                "Calling `load_model()` at import time stores the loaded model, and every request reuses it, so it loads once. Storing the function itself means each request calls `load_model` with a feature value, which fails.",
                expect="1",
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
            scenario(
                "Right after a big festival sale, your e-commerce fraud model's precision dropped and input drift alarms fired on order value and new-account rate. What's a sensible response?",
                ["Retrain immediately on the sale week only",
                 "Check whether the shift is the expected festival pattern (compare with last year's sale), watch live metrics as labels arrive, and decide on retraining or a temporary threshold change from that",
                 "Turn off the drift alarms during festivals",
                 "Ignore it; precision always recovers"], 1,
                "Drift during a known event may be temporary and seasonal. Retraining only on spike data can hurt normal weeks. Compare with past events, then act on evidence, possibly with event features so the next sale isn't a surprise.",
            ),
            scenario(
                "Loan defaults take up to a year to show up, so you won't have true labels for months. How do you monitor the new credit model now?",
                ["You can't; wait a year",
                 "Watch input drift on key features, the score and approval-rate distributions, and early proxy labels like missed first payments",
                 "Retrain monthly regardless",
                 "Measure accuracy on the training set every week"], 1,
                "When labels are delayed, watch what you can see now: inputs, outputs and early signals that correlate with the final label. They don't prove the model is wrong, but they tell you where to look early.",
            ),
            predict(
                """
                from scipy.stats import ks_2samp
                train = [1, 2, 3, 4, 5]
                live = [3, 4, 5, 6, 7]
                print(round(float(ks_2samp(train, live).statistic), 2))
                """, ["0.4", "2.0", "0.6", "0.0"], 0,
                "The KS statistic is the largest gap between the two samples' cumulative share curves. Up to value 2, 40% of training data sits below it and none of the live data, so the gap is 0.4. Unlike a mean check, it reacts to any change in shape.",
            ),
            fill(
                "A data-quality monitor should flag columns where more than 30% of live values are missing. Fill the blank.",
                """
                import pandas as pd
                live = pd.DataFrame({"income": [50, None, None, 40], "age": [30, 41, None, 25]})
                rate = live.____().mean()
                print(rate[rate > 0.3].index.tolist())
                """,
                ["isna", "notna", "count"], 0,
                "`isna()` marks missing cells as True, and the column mean is the share missing: income 0.5, age 0.25. `notna` measures the opposite. Missing-value spikes are often the first sign of a broken upstream feed.",
                expect="['income']",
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
            scenario(
                "Your review-sentiment model gives a different label when only the reviewer's name changes, from 'Rahul' to 'Priya'. Which kind of test should catch this, and what does it suggest?",
                ["A unit test of the tokenizer; it's a tokenisation bug",
                 "An invariance test: changes that shouldn't matter (like names) must not change the prediction. Failing it suggests the model learned a bias",
                 "A data schema test",
                 "A latency test"], 1,
                "Behavioural tests check what the model should and shouldn't care about. Names shouldn't flip sentiment. A batch of such pairs run in CI catches this before users do.",
            ),
            scenario(
                "Your full model evaluation takes two hours. The team runs it on every commit, so pull requests wait all day. What's a better setup?",
                ["Stop evaluating the model",
                 "Run fast unit, data-validation and smoke tests on every change, and the heavy evaluation on a schedule and before each release",
                 "Run the full evaluation only once a year",
                 "Evaluate on 10 rows to make it fast"], 1,
                "Tests should match their cost to how often they run. Quick checks catch most breakages in minutes. Heavier metric tests still run often enough to block a bad release.",
            ),
            scenario(
                "A release went out where the saved model file loaded fine in training, but the service crashed on its first request because the preprocessing step wasn't in the artifact. Which test would have caught it before release?",
                ["A test that the training accuracy is high",
                 "A smoke test that loads the saved artifact in a clean environment and predicts on a few known raw rows",
                 "A test that the model file exists",
                 "A test of the learning rate"], 1,
                "A smoke test exercises the real path: load the exact file you'll ship and call predict on raw inputs. Checking that the file exists says nothing about whether it works.",
            ),
            predict(
                """
                import pandas as pd
                y = pd.Series([0] * 97 + [1] * 3)
                share = y.value_counts(normalize=True)
                print(share.min(), share.idxmin())
                """, ["0.03 1", "3 1", "0.97 0", "0.03 0"], 0,
                "A label-balance check shows the minority class is only 3%. Data validation should flag this before training, because it decides the metric (not accuracy) and maybe how you sample.",
            ),
            fill(
                "Fix the debt-to-income feature: zero income should give a missing value for the imputer, not infinity. Fill the blank.",
                """
                import numpy as np
                debt, income = np.array([100.0, 50.0]), np.array([1000.0, 0.0])
                with np.errstate(divide="ignore"):
                    ratio = np.where(income == 0, ____, debt / income)
                print(ratio.tolist())
                """,
                ["np.nan", "0", "debt"], 0,
                "NaN says 'unknown', which the pipeline's imputer can handle. A 0 would claim this person has no debt burden, which is the opposite of the truth, and using the debt amount mixes up units. A unit test with income 0 pins this down.",
                expect="[0.1, nan]",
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
            scenario(
                "A hiring screener shortlists 30% of applicants from group A and 20% from group B. The ratio is 0.67. What does the four-fifths rule tell you?",
                ["It proves illegal discrimination",
                 "The ratio is below 0.8, so it's a red flag that needs investigation: check the data, features and per-group error rates",
                 "Nothing, because 20% is not zero",
                 "The model is fair because both groups are shortlisted"], 1,
                "The four-fifths rule is a screening test: a selection-rate ratio under 0.8 calls for a closer look. It isn't proof on its own; the reasons behind the gap matter.",
            ),
            scenario(
                "Default rates differ between two applicant groups. Your lead wants the model to have equal approval rates and equal precision across groups at the same time. What should you explain?",
                ["Both are always achievable with enough data",
                 "When base rates differ, these fairness definitions usually can't all hold at once; pick the one that matches the harm you most want to avoid, and document the choice",
                 "Fairness only means removing the group column",
                 "Equal accuracy guarantees both"], 1,
                "Demographic parity, equal opportunity and predictive parity measure different things. With different base rates, satisfying one generally breaks another. The choice is a value judgment that should be explicit.",
            ),
            scenario(
                "Your team will release a skin-condition classifier. Most training images come from lighter skin tones. What should the model card say?",
                ["Only the overall accuracy, to keep it simple",
                 "The intended use, where the data came from, metrics broken down by skin tone, and the known limitation for darker skin tones",
                 "Nothing about the data, since it's confidential",
                 "That the model works for everyone"], 1,
                "A model card tells users where the model can and can't be trusted. Per-group metrics and stated limits stop it from being used where it performs poorly.",
            ),
            predict(
                """
                import pandas as pd
                df = pd.DataFrame({"g": list("AAAABBBB"),
                                   "y":    [0, 0, 0, 1, 0, 0, 0, 1],
                                   "pred": [1, 0, 0, 1, 1, 1, 0, 1]})
                fpr = df[df["y"] == 0].groupby("g")["pred"].mean()
                print(fpr.round(2).tolist())
                """, ["[0.33, 0.67]", "[0.5, 0.75]", "[1.0, 1.0]", "[0.67, 0.33]"], 0,
                "The false positive rate looks only at true negatives: group A has 1 of 3 wrongly flagged, group B 2 of 3. Equal opportunity compares TPRs; equalized odds also needs these FPRs to match. Both groups' TPR is 1.0 here, but the FPRs differ.",
            ),
            fill(
                "Compute the four-fifths ratio from each group's selection rate. Fill the blank.",
                """
                import pandas as pd
                rates = pd.Series({"A": 0.30, "B": 0.20})
                ratio = rates.min() / rates.____()
                print(round(float(ratio), 2))
                """,
                ["max", "mean", "sum"], 0,
                "The rule compares the lowest group's selection rate with the highest group's: 0.20 / 0.30 = 0.67, below 0.8. Dividing by the mean or sum gives a number the rule isn't defined on.",
                expect="0.67",
            ),
        ],
    },
}
