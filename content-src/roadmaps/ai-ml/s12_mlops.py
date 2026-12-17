from lib import card, concept, md, predict, review, topic

STAGE = {"no": 12, "id": "ai-mlops", "title": "Shipping ML",
         "goal": "Take a model from notebook to a reproducible, tested, monitored service you can explain and defend."}

TOPICS = [
    # ------------------------------------------------------------------ reproducibility
    topic(
        "ai-ops-reproducibility", "Reproducibility", "interview", 2, 4, 20,
        covers=[
            "seeding Python, NumPy, scikit-learn and PyTorch",
            "np.random.seed does not affect default_rng()",
            "pinned environments: exact versions, lock files, containers",
            "data versioning: immutable snapshots, hashes, tools like DVC",
            "model versioning and linking a model to its data and code",
            "why GPU results still differ: float non-associativity, parallel reductions, algorithm choice",
            "deterministic mode in PyTorch and its cost",
        ],
        brief=md(r"""
            - A result is reproducible when the same **code + data + environment + seed** gives the same number. Pin all four.
            - Seed every source of randomness: `random.seed`, `np.random.default_rng(0)`, `random_state=0` in scikit-learn, `torch.manual_seed(0)`.
            - `np.random.seed(0)` seeds only the legacy global generator; a `default_rng()` with no seed ignores it.
            - Pin exact package versions (`numpy==2.5.0`) with a lock file or a Docker image, not loose ranges.
            - Version data like code: never overwrite a training file in place; record a hash or a DVC version.
            - Version models by linking each saved file to the data version, code commit and config that made it.
            - GPUs can differ run to run: float addition is not associative and parallel sums finish in varying order.
            - **Trap:** a fixed seed does not make a run reproducible on a different library version or GPU.
        """),
        deep=md(r"""
            Reproducibility matters for two reasons: you need to debug a model ("why did F1 drop?") and you need to rebuild exactly what is in production. Four things decide a result: code, data, environment and randomness. Fix all four or you are guessing.

            ### Seeds
            Every library has its own generator, so seed each one you use.
            ```python
            import random
            import numpy as np
            import torch

            SEED = 0
            random.seed(SEED)
            rng = np.random.default_rng(SEED)   # pass rng around; don't rely on globals
            torch.manual_seed(SEED)             # also seeds CUDA devices
            # scikit-learn: pass random_state=SEED to splits and models
            ```
            Two easy misses. First, `np.random.seed(0)` only seeds the old global `RandomState`; `np.random.default_rng()` without an argument draws fresh entropy and ignores it. Second, PyTorch `DataLoader` workers and shuffling have their own state: pass `generator=torch.Generator().manual_seed(SEED)` and, if workers use NumPy, seed them in `worker_init_fn`. Python's string hashing is also randomised per process (`PYTHONHASHSEED`), so iterating a `set` of strings can change order between runs.

            ### Pinned environments
            `scikit-learn>=1.0` installs whatever is newest today. A default can change between versions and silently change your numbers. Pin exact versions with a lock file (`uv.lock`, `poetry.lock`, or `pip freeze > requirements.txt`) and, for serving, build a Docker image so the OS libraries and Python version are fixed too. Record the CUDA and driver versions for GPU work.

            ### Data and model versioning
            "train.csv" is not a version. Data changes when someone re-runs an export, fixes labels or appends a month. Options, from simple to complete:
            - write snapshots to immutable, dated paths and never edit them;
            - store a content hash of the training file with every run;
            - use a tool such as **DVC**, which keeps small pointer files in git and the data in object storage.

            A model version is a saved file plus the data version, code commit, config and metrics that produced it. A **model registry** (MLflow has one) stores that link and marks which version is in staging or production.

            ### Why GPUs still differ
            Floating-point addition is not associative:
            ```python
            print((0.1 + 0.2) + 0.3)   # 0.6000000000000001
            print(0.1 + (0.2 + 0.3))   # 0.6
            ```
            A GPU sums thousands of numbers in parallel, and some kernels use atomic adds whose order depends on thread timing. Different order, slightly different sum, and training amplifies tiny differences over many steps. cuDNN may also benchmark and pick a different convolution algorithm each run. You can ask for determinism:
            ```python
            torch.use_deterministic_algorithms(True)  # errors on ops with no deterministic version
            torch.backends.cudnn.benchmark = False
            ```
            Some CUDA operations also need the `CUBLAS_WORKSPACE_CONFIG=:4096:8` environment variable. Deterministic mode is often slower, and it still only promises identical results on the same hardware and software stack.

            In practice, aim for bit-identical results on CPU tests and "same within noise" on GPU training. When comparing two ideas, run several seeds and compare the spread, not one number.

            **Use it when** you report a metric, compare experiments, or need to rebuild the model that is serving traffic.
        """),
        interview=[
            card("How do you make an ML experiment reproducible?",
                 "Fix code, data, environment and randomness: commit the code and log the commit hash, version the data snapshot, pin exact package versions (lock file or container), and seed every random generator. Then record all of these alongside the run's metrics.",
                 twists=["You set `random_state=42` everywhere but a colleague gets a different accuracy. List three other things that could differ.",
                         "Which of these does NOT help reproducibility: pinning versions, logging the data hash, `pip install -U` before every run?"]),
            card("Why can two GPU training runs with the same seed give different results?",
                 "Floating-point addition isn't associative, and GPU kernels sum in parallel with an order that can vary (atomic adds, different reduction trees). cuDNN may also choose different algorithms. Small differences compound over training steps.",
                 twists=["`torch.use_deterministic_algorithms(True)` is on. Will your results match a colleague's on a different GPU model?"], trap=True),
            card("What does data versioning mean in practice?",
                 "Every training run can point to the exact bytes it used: immutable snapshot paths, a stored content hash, or a tool like DVC that tracks data versions next to the code in git.",
                 twists=["Someone fixed 2% of labels in `train.csv` in place last week. What can you no longer do?"]),
            card("What should a model version record besides the weights file?",
                 "The data version, code commit, config and hyperparameters, environment, and evaluation metrics, so the model can be rebuilt and compared. A model registry keeps that link and tracks which version is in production."),
        ],
        checks=[
            predict(r"""
                a = (0.1 + 0.2) + 0.3
                b = 0.1 + (0.2 + 0.3)
                print(a == b, round(a, 6) == round(b, 6))
            """, ["False True", "True True", "False False", "True False"], 0,
                    "Changing the order of float additions changes the last bits. This is why parallel GPU sums can vary run to run."),
            review("An AI wrote this to make a shuffled split reproducible. What's wrong?",
                   r"""
                   import numpy as np

                   np.random.seed(0)
                   rng = np.random.default_rng()
                   idx = rng.permutation(len(X))
                   train_idx, test_idx = idx[:800], idx[800:]
                   """,
                   ["Line 4: `default_rng()` with no seed ignores `np.random.seed`, so the split changes every run",
                    "Line 3: the seed must be set after creating the generator",
                    "Line 5: `permutation` modifies `X` in place",
                    "Nothing is wrong"], 0,
                   "`np.random.seed` seeds only the legacy global generator. Use `np.random.default_rng(0)` and pass that generator around."),
            concept("You pinned versions and seeded everything, then moved training from CPU to GPU. Loss curves differ slightly. Most likely cause?",
                    ["Parallel floating-point reductions sum in a different order",
                     "The seed is ignored on GPUs",
                     "The data was reshuffled by the GPU driver",
                     "GPUs use lower precision for every operation by default"], 0,
                    "Different hardware and kernels add numbers in a different order, and float addition isn't associative."),
        ],
    ),

    # ------------------------------------------------------------------ experiment tracking
    topic(
        "ai-ops-experiment-tracking", "Experiment tracking", "interview", 2, 4, 16,
        covers=[
            "what to log: params, metrics, data version, code commit, environment, artifacts",
            "per-step metrics vs final metrics",
            "choose runs by validation score, report the test score once",
            "tools in general: MLflow, Weights & Biases, TensorBoard",
            "MLflow basics: experiment, run, log_param, log_metric, log_artifact",
            "comparing runs and spotting overfitting from train vs validation",
        ],
        brief=md(r"""
            - Tracking turns "I think lr=0.01 was best" into a searchable record of every run.
            - Log per run: **params** (hyperparameters, seed), **metrics** (train and validation, per epoch and final), **data version**, **code commit**, environment, and **artifacts** (model file, plots, confusion matrix).
            - Tools: **MLflow** (open source, self-hosted, includes a model registry), Weights & Biases (hosted), TensorBoard (training curves).
            - MLflow: `with mlflow.start_run(): mlflow.log_params(cfg); mlflow.log_metric("val_f1", f1, step=epoch)`.
            - Compare runs on the validation metric. Touch the test set once, for the final chosen model.
            - A big train/validation gap in the logs means overfitting.
            - **Trap:** picking the best run by test score makes the reported test score optimistic.
        """),
        deep=md(r"""
            Without tracking, experiments live in notebook cells and memory. Two weeks later nobody knows which config produced the model in the slide deck. A tracker stores each **run** (one training job) inside an **experiment** (a group of related runs) with everything needed to compare and rebuild it.

            ### What to log
            - **Params:** every hyperparameter and the seed. Log the whole config dict, not just the ones you changed.
            - **Metrics:** training and validation loss/score, per step or epoch so you can see curves, plus final values.
            - **Data version:** dataset path plus a hash or DVC version, and the split definition.
            - **Code commit:** the git SHA, and whether the working tree had uncommitted changes.
            - **Environment:** Python and key package versions, GPU type.
            - **Artifacts:** the saved model, the confusion matrix, feature importances, a sample of predictions.

            ### MLflow in a few lines
            ```python
            import mlflow

            mlflow.set_experiment("churn")
            with mlflow.start_run():
                mlflow.log_params({"lr": 0.01, "max_depth": 6, "seed": 0})
                mlflow.set_tag("git_commit", commit_sha)
                mlflow.set_tag("data_version", data_hash)
                for epoch in range(20):
                    train_loss, val_f1 = train_one_epoch(...)
                    mlflow.log_metric("train_loss", train_loss, step=epoch)
                    mlflow.log_metric("val_f1", val_f1, step=epoch)
                mlflow.log_artifact("confusion_matrix.png")
            ```
            `mlflow ui` opens a local page to sort and compare runs. `mlflow.autolog()` logs params and metrics for common libraries automatically, but still add the data version and commit yourself. Weights & Biases and others follow the same idea with a hosted dashboard.

            ### Comparing runs honestly
            Once runs are in a table, picking the winner is one line:
            ```python
            import pandas as pd
            runs = pd.DataFrame({"lr": [0.1, 0.01, 0.001],
                                 "train_f1": [0.99, 0.85, 0.76],
                                 "val_f1": [0.71, 0.78, 0.74]})
            best = runs.loc[runs["val_f1"].idxmax()]
            print(best["lr"])  # 0.01
            ```
            Two things to read from that table. The `lr=0.1` run has a 0.28 gap between train and validation: classic overfitting. And the choice uses **validation**, not test. If you choose by test score, the test set has become part of tuning and its number is no longer an honest estimate. Evaluate the chosen model on test once and log that as a separate, final metric.

            Also log failed and bad runs. Knowing what didn't work saves the next person a week.

            **Use it when** you run more than a handful of experiments, work in a team, or need to explain where a production model came from.
        """),
        interview=[
            card("What would you log for each training run?",
                 "Hyperparameters and seed, train and validation metrics over time, the data version, the git commit (and whether it was dirty), package versions, and artifacts like the model file and evaluation plots. Enough to compare runs and rebuild the winner.",
                 twists=["Your tracker shows the best run but you can't reproduce it. Which two things did you most likely forget to log?"]),
            card("How do you choose the best run, and what do you report?",
                 "Pick by the validation metric (or cross-validation score). Then evaluate only that model on the held-out test set once and report that number. Selecting by test score leaks the test set into tuning.",
                 twists=["You tried 200 configs and reported the best test accuracy. Why is that number too high?",
                         "Which is NOT a reason to keep a test set untouched until the end: honest estimate, avoiding selection bias, faster training?"], trap=True),
            card("What does MLflow give you?",
                 "An open-source tracker: experiments and runs with params, metrics, tags and artifacts, a UI to compare runs, and a model registry for versioned models with stages like staging and production. Weights & Biases and similar tools offer the same core idea.",
                 twists=["What's the difference between a run, an experiment and a registered model version?"]),
            card("Your logged curves show train loss falling and validation loss rising after epoch 8. What do you do?",
                 "It's overfitting after epoch 8. Use early stopping on validation loss (keep the epoch-8 checkpoint), add regularisation or more data, and compare those runs in the tracker."),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                runs = pd.DataFrame({"lr": [0.1, 0.01, 0.001],
                                     "train_f1": [0.99, 0.85, 0.76],
                                     "val_f1": [0.71, 0.78, 0.74]})
                best = runs.loc[runs["val_f1"].idxmax()]
                gap = (runs["train_f1"] - runs["val_f1"]).round(2).tolist()
                print(float(best["lr"]), gap)
            """, ["0.01 [0.28, 0.07, 0.02]", "0.1 [0.28, 0.07, 0.02]", "0.001 [0.28, 0.07, 0.02]", "0.01 [0.71, 0.78, 0.74]"], 0,
                    "`idxmax` finds the row with the highest validation F1 (lr=0.01). The 0.28 gap at lr=0.1 shows overfitting."),
            review("An AI wrote this hyperparameter search with tracking. What's wrong?",
                   r"""
                   best = None
                   for lr in [0.1, 0.01, 0.001]:
                       model = train(X_train, y_train, lr=lr)
                       score = f1(model, X_test, y_test)
                       log_run(params={"lr": lr}, metrics={"test_f1": score})
                       if best is None or score > best[1]:
                           best = (lr, score)
                   print("final test F1:", best[1])
                   """,
                   ["Line 4: tuning on the test set, so the final test F1 is optimistic",
                    "Line 5: params should be logged after metrics",
                    "Line 6: should use `>=` to break ties",
                    "Nothing is wrong"], 0,
                   "Selecting the learning rate by test score turns the test set into a validation set. Tune on a validation split or CV, then test once."),
            concept("Which item is LEAST useful to log for rebuilding a model later?",
                    ["The laptop's screen resolution", "The git commit hash", "The data snapshot hash", "The random seed"], 0,
                    "Code, data and seed decide the result. Display settings don't."),
        ],
    ),

    # ------------------------------------------------------------------ saving and serving
    topic(
        "ai-ops-serving", "Saving and serving models", "core", 3, 5, 25,
        covers=[
            "joblib/pickle to save scikit-learn models; save the whole Pipeline",
            "unpickling untrusted files can run arbitrary code",
            "pickles break across library versions; skops as a safer sklearn format",
            "PyTorch: save state_dict, torch.load weights_only, safetensors",
            "ONNX: portable model graph served with ONNX Runtime",
            "a FastAPI prediction endpoint with validated input, model loaded once",
            "predict expects 2D input",
            "batch vs online prediction",
        ],
        brief=md(r"""
            - Save a scikit-learn model with `joblib.dump(pipe, "model.joblib")`. Save the whole **Pipeline** so preprocessing ships with it.
            - Unpickling runs code. Never `joblib.load`/`pickle.load` a file from an untrusted source.
            - Pickles are tied to library versions: load with the same scikit-learn version you saved with. `skops.io` is a safer sklearn format.
            - PyTorch: save `model.state_dict()`; `torch.load(..., weights_only=True)` refuses arbitrary objects. Hugging Face uses **safetensors** (no code).
            - **ONNX** exports the model as a graph that ONNX Runtime can serve without your Python classes.
            - Serve online with **FastAPI**: a Pydantic input model, the model loaded once at startup, `predict` on a 2D row.
            - **Batch**: score many rows on a schedule. **Online**: one request, low latency.
            - **Trap:** `model.predict([4.0])` fails; it needs `[[4.0]]`.
        """),
        deep=md(r"""
            ### Saving scikit-learn models
            ```python
            import joblib
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.linear_model import LogisticRegression

            pipe = make_pipeline(StandardScaler(), LogisticRegression()).fit(X_train, y_train)
            joblib.dump(pipe, "model.joblib")
            pipe = joblib.load("model.joblib")
            ```
            Save the **pipeline**, not just the estimator. If you save only `LogisticRegression`, the serving code must recreate the scaler with the exact training mean and std, and that is where bugs creep in.

            ### Why untrusted pickles are dangerous
            `pickle` (and `joblib`, which uses it) stores instructions for rebuilding objects, and those instructions can call any function, such as `os.system`. Loading a pickle **is running code**. Only load files you produced or got from a verified source; never accept model uploads from users as pickles. Pickles also break across versions: scikit-learn warns when the saved and installed versions differ, and results may be wrong. Record the version next to the file. For a safer scikit-learn format, `skops.io` loads only types you mark as trusted.

            For PyTorch, save the weights, not the whole module:
            ```python
            torch.save(model.state_dict(), "model.pt")
            model = MyNet()
            model.load_state_dict(torch.load("model.pt", weights_only=True))
            model.eval()
            ```
            `weights_only=True` (the default since PyTorch 2.6) refuses arbitrary Python objects. **safetensors**, used on the Hugging Face Hub, stores only tensors, so loading cannot run code.

            ### ONNX
            **ONNX** is an open format that describes the model as a graph of standard operations. Export with `torch.onnx.export` or `skl2onnx` for scikit-learn, then serve with **ONNX Runtime** from Python, C++, Java or JavaScript, often faster and without your training code. Not every model or custom layer converts, so check predictions match the original on sample data.

            ### A FastAPI endpoint
            ```python
            import joblib
            import pandas as pd
            from fastapi import FastAPI
            from pydantic import BaseModel

            class Customer(BaseModel):
                age: float
                monthly_spend: float

            app = FastAPI()
            model = joblib.load("model.joblib")   # once, at startup

            @app.post("/predict")
            def predict(c: Customer):
                row = pd.DataFrame([c.model_dump()])   # one row, 2D
                proba = model.predict_proba(row)[0, 1]
                return {"churn_probability": float(proba)}
            ```
            Run it with `uvicorn app:app`. Pydantic rejects bad input with a 422 before it reaches the model. Loading inside the handler would reread the file on every request. `float(...)` converts the NumPy value so it serialises to JSON. Scikit-learn always expects 2D input, shape `(n_rows, n_features)`: one sample is `[[...]]`, not `[...]`.

            ### Batch vs online
            - **Batch:** a scheduled job scores many rows (nightly churn scores for every customer) and writes them to a table. Simple, cheap, easy to retry, but predictions can be hours old.
            - **Online:** an API scores one request in milliseconds (fraud check at payment time). Needs low latency, scaling, and every feature available at request time.

            Pick batch unless the decision needs fresh inputs right now.

            **Use it when** a model must leave the notebook and be used by another system.
        """),
        interview=[
            card("How do you save and load a scikit-learn model, and what's the main risk?",
                 "`joblib.dump` / `joblib.load` of the whole Pipeline. Loading uses pickle, which can execute arbitrary code, so only load trusted files, and load with the same scikit-learn version you saved with.",
                 twists=["A user uploads `model.pkl` to your platform and you call `pickle.load` on it. What can they do?",
                         "Your model saved with scikit-learn 1.4 loads in 1.10 with a warning. Is it safe to ignore?"], trap=True),
            card("Why save the whole Pipeline instead of just the model?",
                 "The preprocessing (scaling, encoding, imputing) was fit on training data. Shipping it inside the Pipeline guarantees serving uses exactly the same transformation, which prevents training-serving skew.",
                 twists=["What breaks if you save only the classifier and refit a StandardScaler on each incoming request?"]),
            card("What is ONNX and why use it?",
                 "An open format that represents a model as a graph of standard operators. You can serve it with ONNX Runtime from many languages without your Python training code, often with lower latency. Not every model or custom op converts, so verify outputs match."),
            card("Batch vs online prediction: how do you choose?",
                 "Batch scores many rows on a schedule and stores results: cheaper and simpler, but stale. Online answers each request in real time: needed when the decision depends on fresh inputs, but needs low latency and features available at request time.",
                 twists=["Recommending products in a nightly email vs blocking a fraudulent card swipe: which is which, and why?"]),
            card("Name two mistakes in a first FastAPI model endpoint.",
                 "Loading the model inside the request handler (slow), passing a 1D row to `predict`, returning NumPy types that don't serialise, or skipping input validation. Use a Pydantic model, load once at startup, pass a 2D row, convert outputs to Python types."),
        ],
        checks=[
            predict(r"""
                from sklearn.linear_model import LinearRegression
                m = LinearRegression().fit([[1.0], [2.0], [3.0]], [2.0, 4.0, 6.0])
                print(round(float(m.predict([[4.0]])[0]), 2))
                m.predict([4.0])
            """, ["8.0\nError: ValueError", "8.0\n8.0", "8.0", "Error: ValueError"], 0,
                    "The first call passes one row as 2D and prints 8.0. The second passes a 1D list, which scikit-learn rejects with ValueError."),
            review("An AI wrote this endpoint so customers can score data with their own model. What's wrong?",
                   r"""
                   import pickle
                   from fastapi import FastAPI, UploadFile

                   app = FastAPI()

                   @app.post("/score")
                   async def score(model_file: UploadFile, rows: list[list[float]]):
                       model = pickle.loads(await model_file.read())
                       return {"pred": model.predict(rows).tolist()}
                   """,
                   ["Line 8: unpickling an uploaded file lets the uploader run arbitrary code on the server",
                    "Line 9: `.tolist()` can't be serialised to JSON",
                    "Line 7: `rows` must be a NumPy array",
                    "Nothing is wrong"], 0,
                   "A pickle can call any function while loading. Accept a safe format (ONNX, safetensors, skops with trusted types) or don't accept user models."),
            review("An AI wrote this serving code. What's the main problem?",
                   r"""
                   @app.post("/predict")
                   def predict(c: Customer):
                       model = joblib.load("model.joblib")
                       row = pd.DataFrame([c.model_dump()])
                       return {"p": float(model.predict_proba(row)[0, 1])}
                   """,
                   ["Line 3: the model is reloaded from disk on every request",
                    "Line 4: the row should be 1D",
                    "Line 5: `float` loses the prediction",
                    "Nothing is wrong"], 0,
                   "Load the model once at startup. Reading and unpickling it per request adds latency to every call."),
        ],
        docs="https://scikit-learn.org/stable/model_persistence.html",
    ),

    # ------------------------------------------------------------------ monitoring
    topic(
        "ai-ops-monitoring", "Monitoring models in production", "interview", 3, 5, 22,
        covers=[
            "data drift (covariate shift): P(X) changes",
            "concept drift: P(y | X) changes",
            "label/prior shift: P(y) changes",
            "training-serving skew: features computed differently",
            "drift statistics: mean shift, PSI, KS-style comparisons",
            "delayed labels and proxy signals",
            "what to alert on: data quality, drift on key features, prediction distribution, live metrics, latency and errors",
            "retraining as a response, not a schedule by default",
        ],
        brief=md(r"""
            - Models decay silently: the code still runs, the answers get worse.
            - **Data drift**: inputs change (new user segment, new device). **Concept drift**: the input-to-label relationship changes (fraudsters change tactics). **Prior shift**: the label rate changes.
            - **Training-serving skew**: the same feature is computed differently in training and serving (units, missing-value fill, different code).
            - Measure drift per feature against the training data: mean shift in standard deviations, **PSI**, or a two-sample test.
            - Labels often arrive late, so watch proxies: the prediction distribution and input drift.
            - Alert on data quality (nulls, schema, out-of-range), sustained drift on important features, live metrics once labels land, and latency/error rate.
            - **Trap:** drift alone doesn't prove accuracy dropped; check performance before retraining.
        """),
        deep=md(r"""
            Once a model is live, the world keeps moving and the model doesn't. Monitoring catches that before users do.

            ### Kinds of change
            - **Data drift (covariate shift):** the distribution of inputs `P(X)` changes. A loan model trained on salaried applicants starts seeing gig workers.
            - **Concept drift:** `P(y | X)` changes. The same transaction pattern that was safe last year is fraud now. Inputs can look identical while accuracy falls, so input checks alone miss it.
            - **Prior (label) shift:** the base rate `P(y)` changes, such as a seasonal spike in returns.
            - **Training-serving skew:** not a change in the world but a bug. The feature pipeline in production differs from training: rupees vs paise, a different fill for missing values, a timezone, or training features that accidentally used future data. Fix: share one feature code path, or log serving features and compare them with training features.

            ### Measuring drift
            Compare a recent window of serving data with a reference (usually the training set), per feature.
            ```python
            import numpy as np
            train = np.array([50, 52, 48, 51, 49])
            serve = np.array([55, 57, 53, 56, 54])
            shift = (serve.mean() - train.mean()) / train.std()
            print(round(float(shift), 2))   # 3.54 standard deviations
            ```
            **PSI** (population stability index) bins a feature, then compares the share of rows per bin:
            ```python
            expected = np.array([0.25, 0.25, 0.25, 0.25])   # training
            actual   = np.array([0.10, 0.20, 0.30, 0.40])   # last week
            psi = np.sum((actual - expected) * np.log(actual / expected))
            print(round(float(psi), 3))   # 0.228
            ```
            A common rule of thumb reads PSI under 0.1 as stable, 0.1 to 0.25 as moderate, above 0.25 as large; treat these as starting points, not laws. Empty bins make the log blow up, so add a small epsilon. For numeric features a two-sample Kolmogorov-Smirnov test is also common, but with large samples it flags tiny, harmless differences, so look at effect size too.

            ### Delayed labels
            You often learn the true label days or months later (did the loan default?). Until then, watch proxies: the distribution of predicted scores, the share of positive predictions, and input drift. When labels arrive, compute the real metric on recent data and compare it with the validation score.

            ### What to alert on
            - **Data quality:** schema changes, null rate jumps, out-of-range values, unseen categories. These are cheap and catch most incidents.
            - **Drift** on the features that matter most to the model, sustained over a window, not one noisy hour.
            - **Prediction distribution:** sudden change in mean score or positive rate.
            - **Model quality** once labels arrive, overall and on key segments.
            - **Service health:** latency, error rate, throughput.

            Too many alerts get ignored, so start with a few that map to an action. When drift fires, first check for a pipeline bug, then check whether performance actually dropped, then retrain on recent data and compare with the current model before swapping.

            **Use it when** any model serves real traffic for more than a few days.
        """),
        interview=[
            card("What's the difference between data drift and concept drift?",
                 "Data drift is a change in the input distribution `P(X)`. Concept drift is a change in the relationship `P(y | X)`: the same inputs now map to different correct answers. Concept drift can happen with no visible input drift.",
                 twists=["Input feature distributions look unchanged, but precision dropped from 0.9 to 0.7. Which drift is likely, and how would you confirm it?",
                         "Which is NOT an example of concept drift: new fraud tactics, a price change that alters who buys, a new phone model sending more traffic?"]),
            card("What is training-serving skew and how do you prevent it?",
                 "A mismatch between how features are produced in training and in serving, such as different code, units or missing-value handling. Prevent it by sharing one feature pipeline (or saving it in the model Pipeline), logging serving features and comparing them with training features.",
                 twists=["Offline AUC is 0.92, online AUC is 0.70 from day one. Is that drift or skew?"], trap=True),
            card("How would you detect drift on a numeric feature?",
                 "Compare a recent serving window with the training reference: mean and std shift, PSI over bins, or a two-sample KS test. Watch effect size, since tests on huge samples flag trivial differences.",
                 twists=["Your KS test flags drift on every feature every day with p < 0.001. What's going on?"]),
            card("Labels arrive 60 days late. What do you monitor meanwhile?",
                 "Data quality, input drift on important features, and the prediction distribution (mean score, positive rate). When labels arrive, compute the real metric on recent data and on key segments."),
            card("Drift alert fired. What do you do?",
                 "Check for a pipeline or data bug first. Then check whether model performance actually dropped. If it did, retrain on recent data, validate against the current model, and deploy only if it wins.",
                 twists=["Why is \"retrain automatically every time drift fires\" risky?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                expected = np.array([0.25, 0.25, 0.25, 0.25])
                actual = np.array([0.10, 0.20, 0.30, 0.40])
                psi = np.sum((actual - expected) * np.log(actual / expected))
                print(round(float(psi), 3))
            """, ["0.228", "0.0", "0.15", "0.5"], 0,
                    "Each bin adds (actual - expected) * ln(actual / expected), which is never negative. The bins sum to about 0.228, moderate drift by the usual rule of thumb."),
            predict(r"""
                import numpy as np
                train = np.array([50, 52, 48, 51, 49])
                serve = np.array([55, 57, 53, 56, 54])
                print(round(float((serve.mean() - train.mean()) / train.std()), 2))
            """, ["3.54", "5.0", "1.0", "0.0"], 0,
                    "The mean moved by 5 and the training std is sqrt(2), about 1.414, so the shift is about 3.54 standard deviations."),
            review("An AI wrote this training and serving code. What will hurt live accuracy?",
                   r"""
                   # train.py
                   X["income"] = X["income"].fillna(X["income"].median())
                   model.fit(X, y)

                   # serve.py
                   income = payload.get("income") or 0
                   pred = model.predict(pd.DataFrame([{"income": income, **rest}]))
                   """,
                   ["serve.py line 2: missing income becomes 0 at serving but the median in training (skew)",
                    "train.py line 2: median should be mean",
                    "serve.py line 3: DataFrame with one row is invalid",
                    "Nothing is wrong"], 0,
                   "Training and serving fill missing values differently, so the model sees inputs it never saw in training. Put imputation inside the saved Pipeline."),
            concept("Input distributions are stable but the model's precision keeps dropping. Which is most likely?",
                    ["Concept drift", "Covariate shift", "A larger serving batch size", "Prediction latency increase"], 0,
                    "If `P(X)` is stable but quality drops, the mapping from inputs to labels has changed."),
        ],
    ),

    # ------------------------------------------------------------------ testing
    topic(
        "ai-ops-testing", "Testing ML code", "interview", 2, 4, 20,
        covers=[
            "unit tests for feature functions, including edge cases",
            "data validation: schema, types, ranges, nulls, uniqueness, label balance",
            "model must beat a dummy baseline",
            "metric thresholds on a fixed holdout; choose the right metric",
            "behavioural tests: invariance and directional expectations",
            "smoke test of the saved model",
            "CI: fast tests on every change, heavier evaluation on a schedule",
        ],
        brief=md(r"""
            - Test **feature code** like any code with pytest: known input, known output, plus edge cases (zero, NaN, empty, unseen category).
            - **Validate data** before training: columns and dtypes, ranges, null rates, unique IDs, label balance. Tools like pandera or Great Expectations help.
            - Assert the model **beats a baseline** such as `DummyClassifier`, on a fixed holdout, with a metric that fits the problem.
            - Behavioural tests: changing an irrelevant field (name) shouldn't change the prediction; raising a risk factor shouldn't lower the risk score.
            - Smoke-test the saved model: it loads and returns the right shape and range.
            - In **CI**, run unit tests, data checks and a tiny training run on every change; full evaluation nightly.
            - **Trap:** `assert accuracy > 0.9` passes for a model that always predicts the majority class on 95/5 data.
        """),
        deep=md(r"""
            ML code fails quietly: a bug rarely crashes, it just makes the model a bit worse. Tests are how you notice.

            ### Unit tests for features
            Feature functions are plain functions, so test them with pytest.
            ```python
            import numpy as np
            import pandas as pd

            def debt_ratio(df):
                return (df["debt"] / df["income"].replace(0, np.nan)).fillna(0)

            def test_debt_ratio_handles_zero_income():
                df = pd.DataFrame({"debt": [100, 50], "income": [1000, 0]})
                assert debt_ratio(df).tolist() == [0.1, 0.0]
            ```
            Without the `replace`, pandas divides by zero to `inf` instead of raising, and `inf` flows straight into training. Cover zeros, NaN, empty frames, unseen categories and extreme values.

            ### Data validation
            Check every new batch before you train or score on it:
            ```python
            assert set(EXPECTED_COLS) <= set(df.columns)
            assert df["age"].between(0, 120).all()
            assert df["customer_id"].is_unique
            assert df["income"].isna().mean() < 0.05
            assert 0.01 < df["label"].mean() < 0.5
            ```
            Libraries such as **pandera** and **Great Expectations** turn these into declared schemas with readable reports. A failed check should stop the pipeline, not log a warning nobody reads.

            ### Model tests
            - **Beats a baseline.** A model must outperform `DummyClassifier(strategy="most_frequent")` or `DummyRegressor(strategy="mean")` on the same split. On 90/10 data the dummy already scores 0.9 accuracy, so "0.88 accuracy" is worse than doing nothing.
            - **Threshold on the right metric.** Use a fixed, versioned holdout and a metric that fits: recall or PR-AUC for rare positives, MAE for regression. Thresholds catch regressions between versions.
            - **Behavioural tests.** Invariance: changing a customer's name shouldn't change the score. Direction: more missed payments shouldn't lower default risk. A few hand-written examples with an obvious right answer.
            - **Smoke test** the saved artifact: it loads, accepts one row, returns the expected shape and probabilities in [0, 1].

            Keep model tests deterministic: fixed seed, fixed data sample. A test that fails one run in ten gets ignored.

            ### CI
            On every pull request run the fast set: unit tests, data-schema checks on a small sample, a tiny training run, and the smoke test. Run the full evaluation against the baseline and the current production model nightly or before a release, and block the release if it loses.

            **Use it when** more than one person touches the pipeline or the model will be retrained more than once.
        """),
        interview=[
            card("How do you test an ML pipeline?",
                 "Unit-test feature functions with edge cases, validate input data (schema, ranges, nulls, uniqueness), check the trained model beats a dummy baseline and a metric threshold on a fixed holdout, add behavioural tests, and smoke-test the saved model. Run the fast parts in CI on every change.",
                 twists=["Your model has no bugs that crash, yet it got worse after a refactor. Which test would have caught it?"]),
            card("Why compare against a dummy baseline?",
                 "It tells you whether the model learned anything. On imbalanced data a majority-class predictor gets high accuracy, so a model must beat it on a meaningful metric before you trust it.",
                 twists=["Fraud is 1% of transactions and your model has 98.5% accuracy. Is that good?"], trap=True),
            card("What is data validation and where does it run?",
                 "Automated checks on each batch of data: expected columns and types, value ranges, null rates, unique keys, label distribution. It runs before training and before batch scoring, and a failure stops the pipeline."),
            card("What are invariance and directional tests?",
                 "Invariance: a change that shouldn't matter (renaming a customer) leaves the prediction unchanged. Directional: a change with a known effect moves the prediction the right way (more late payments, higher risk). They catch bad behaviour that average metrics hide.",
                 twists=["Your sentiment model flips from positive to negative when you replace one person's name with another. Which test catches this?"]),
        ],
        checks=[
            predict(r"""
                from sklearn.dummy import DummyClassifier
                y = [0] * 90 + [1] * 10
                X = [[i] for i in range(100)]
                dummy = DummyClassifier(strategy="most_frequent").fit(X, y)
                print(dummy.score(X, y))
            """, ["0.9", "0.5", "0.1", "1.0"], 0,
                    "Always predicting the majority class is right 90% of the time here. A model with 0.88 accuracy is worse than this baseline."),
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"debt": [100, 50], "income": [1000, 0]})
                print((df["debt"] / df["income"]).tolist())
            """, ["[0.1, inf]", "Error: ZeroDivisionError", "[0.1, nan]", "[0.1, 0.0]"], 0,
                    "pandas follows float rules: dividing a positive number by zero gives `inf`, not an error. A unit test with zero income catches this."),
            review("An AI wrote this test for a churn model (5% of customers churn). What's wrong?",
                   r"""
                   def test_model_is_good():
                       model = train(X_train, y_train)
                       acc = accuracy_score(y_test, model.predict(X_test))
                       assert acc > 0.9
                   """,
                   ["Line 4: a model that never predicts churn scores 0.95 and passes; compare with a baseline on recall or F1",
                    "Line 3: arguments to `accuracy_score` are in the wrong order",
                    "Line 2: tests must never train a model",
                    "Nothing is wrong"], 0,
                   "On 95/5 data accuracy rewards predicting the majority. Assert the model beats `DummyClassifier` on a metric that sees the rare class."),
        ],
    ),

    # ------------------------------------------------------------------ responsible ML
    topic(
        "ai-ops-responsible-ml", "Responsible ML: fairness, privacy, model cards", "interview", 2, 5, 22,
        covers=[
            "measure metrics per group, not only overall",
            "demographic parity (selection rate), equal opportunity (TPR), equalized odds (TPR and FPR), predictive parity (precision)",
            "the four-fifths rule as a screening ratio",
            "fairness definitions conflict when base rates differ",
            "dropping the sensitive column doesn't remove bias: proxies",
            "privacy and PII: minimise, don't log raw PII, hashing is weak, models can memorise",
            "model cards: intended use, data, metrics by group, limitations",
        ],
        brief=md(r"""
            - An overall metric can hide a group the model fails. Report metrics **per group**.
            - **Demographic parity**: equal selection rates. **Equal opportunity**: equal true positive rates. **Equalized odds**: equal TPR and FPR. **Predictive parity**: equal precision.
            - A selection-rate ratio below 0.8 (the **four-fifths rule** from US hiring guidance) is a common red flag.
            - When base rates differ between groups, these definitions can't all hold at once; pick the one that matches the harm.
            - Dropping `gender` doesn't make a model fair: **proxies** like postcode carry it. You need the attribute to measure fairness.
            - **PII**: collect the minimum, keep it out of logs and trackers, restrict access. Hashing phone numbers is easy to reverse by brute force.
            - A **model card** documents intended use, data, metrics by group and limitations.
            - **Trap:** "we removed the sensitive column, so it's fair."
        """),
        deep=md(r"""
            ### Measure per group
            A model can be 92% accurate overall and 70% accurate for a minority group. Always slice metrics by relevant groups (and by other segments such as region or device).
            ```python
            import pandas as pd
            df = pd.DataFrame({"group": list("AAAABBBB"),
                               "y":     [1, 1, 0, 0, 1, 1, 0, 0],
                               "pred":  [1, 1, 0, 0, 1, 0, 1, 0]})
            print(df.groupby("group")["pred"].mean().to_dict())            # selection rate
            # {'A': 0.5, 'B': 0.5}
            print(df[df.y == 1].groupby("group")["pred"].mean().to_dict())  # true positive rate
            # {'A': 1.0, 'B': 0.5}
            ```
            Both groups are approved at the same rate, so demographic parity holds, but qualified people in group B are approved half as often, so equal opportunity fails. Which metric you check changes the verdict.

            ### Common fairness definitions
            - **Demographic parity:** equal positive-prediction rates. Ignores whether the positives were deserved.
            - **Equal opportunity:** equal TPR (recall) among truly positive people. Fits when missing a deserving person is the main harm, such as loan approvals.
            - **Equalized odds:** equal TPR and equal FPR.
            - **Predictive parity:** equal precision; a positive prediction means the same thing in every group.

            A ratio of selection rates (lowest over highest) below 0.8, the **four-fifths rule** from US employment guidelines, is a common screening threshold. When groups have different base rates, a classifier that isn't perfect generally can't satisfy predictive parity and equal error rates together, so the choice is a product and policy decision, not just a technical one. Libraries such as **Fairlearn** compute these metrics per group and offer mitigation methods.

            ### Proxies
            Removing the sensitive column doesn't remove its signal. Postcode, college, first name or shopping patterns can predict it. Worse, without the column you can no longer measure the gap. Keep it out of the features if policy requires, but keep it for evaluation.

            ### Privacy and PII
            **PII** is anything that identifies a person: name, email, phone, address, government ID, precise location.
            - Collect only what the model needs, and set a retention period.
            - Keep raw PII out of logs, experiment trackers, monitoring dashboards and prompts sent to third-party APIs.
            - Pseudonymise IDs, but know that hashing a phone number is weak: there are few enough numbers to hash them all and match.
            - Restrict access and record who used which data and why. Data-protection laws such as the EU's GDPR and India's DPDP Act set rules on consent, purpose and deletion.
            - Models can memorise training data. Large language models have reproduced training text verbatim, and membership-inference attacks can reveal whether a record was in the training set. Differential privacy adds calibrated noise during training to limit this, at some cost to accuracy.

            ### Model cards
            A **model card** is a short document shipped with the model:
            - model details: version, type, owner, date;
            - intended use and out-of-scope uses;
            - training and evaluation data;
            - metrics overall and **by group**;
            - limitations, known failure cases, ethical considerations.

            On the Hugging Face Hub, the model card is the repository's README. Write it while the facts are fresh, and update it with each new version.

            **Use it when** a model makes or influences decisions about people.
        """),
        interview=[
            card("Explain demographic parity vs equal opportunity.",
                 "Demographic parity asks for equal positive-prediction rates across groups. Equal opportunity asks for equal true positive rates among people who truly qualify. A model can satisfy one and violate the other.",
                 twists=["Both groups get 50% approvals, but qualified applicants in one group are approved half as often. Which definition passes and which fails?"]),
            card("We removed the gender column. Is the model fair now?",
                 "Not necessarily. Other features act as proxies (postcode, first name, purchase history), so the model can still treat groups differently. And without the attribute you can't measure it. Keep it for evaluation and check per-group metrics.",
                 twists=["Which is NOT a likely proxy for a protected attribute: postcode, first name, the row index?"], trap=True),
            card("Can a model satisfy all fairness definitions at once?",
                 "Generally no. When base rates differ between groups, a classifier that isn't perfect can't have equal precision and equal error rates across groups simultaneously. You choose the definition that matches the harm you care about.",
                 twists=["Your manager wants equal precision AND equal false positive rates for two groups with different default rates. What do you tell them?"]),
            card("How do you handle PII in an ML project?",
                 "Collect the minimum, keep raw PII out of logs, trackers and third-party prompts, pseudonymise identifiers, restrict access, set retention, and follow the applicable data-protection law. Remember models can memorise training data."),
            card("What goes in a model card?",
                 "Model details, intended and out-of-scope uses, training and evaluation data, metrics overall and broken down by group, limitations and ethical considerations. It tells users when they should and shouldn't trust the model."),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"group": list("AAAABBBB"),
                                   "pred": [1, 1, 1, 0, 1, 0, 0, 0]})
                rates = df.groupby("group")["pred"].mean()
                print(rates.to_dict(), round(float(rates.min() / rates.max()), 2))
            """, ["{'A': 0.75, 'B': 0.25} 0.33", "{'A': 0.75, 'B': 0.25} 3.0", "{'A': 3, 'B': 1} 0.33", "{'A': 0.5, 'B': 0.5} 1.0"], 0,
                    "Selection rates are 0.75 and 0.25. Their ratio 0.33 is far below the 0.8 four-fifths screening threshold."),
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"g": list("AAAABBBB"),
                                   "y": [1, 1, 0, 0, 1, 1, 0, 0],
                                   "p": [1, 1, 0, 0, 1, 0, 1, 0]})
                sel = df.groupby("g")["p"].mean().tolist()
                tpr = df[df.y == 1].groupby("g")["p"].mean().tolist()
                print(sel, tpr)
            """, ["[0.5, 0.5] [1.0, 0.5]", "[0.5, 0.5] [1.0, 1.0]", "[1.0, 0.5] [0.5, 0.5]", "[0.5, 0.5] [0.5, 0.5]"], 0,
                    "Equal selection rates (demographic parity holds) but unequal true positive rates (equal opportunity fails)."),
            review("An AI wrote this to build a fair loan model. What's wrong?",
                   r"""
                   features = df.drop(columns=["gender", "applicant_id"])
                   # features: income, postcode, employer, loan_amount
                   model.fit(features, df["approved"])
                   print("gender removed, so the model is fair")
                   """,
                   ["Line 4: the claim is untested; postcode and employer can proxy gender, so measure per-group metrics",
                    "Line 1: `applicant_id` should be kept as a feature",
                    "Line 3: labels must be dropped from `df` first",
                    "Nothing is wrong"], 0,
                   "Removing a column doesn't remove its signal. Keep gender for evaluation and compare selection rates and TPR across groups."),
        ],
    ),
]
