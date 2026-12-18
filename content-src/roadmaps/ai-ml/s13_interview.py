from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {"no": 13, "id": "ai-interview", "title": "ML interviews",
         "goal": "Answer theory rapid-fire, design an ML system out loud and defend your own project under follow-up questions."}

TOPICS = [
    # ------------------------------------------------------------------ rapid-fire theory
    topic(
        "ai-int-rapid-fire", "ML theory questions interviewers love", "interview", 3, 5, 30,
        covers=[
            "bias vs variance",
            "fixing overfitting (and underfitting)",
            "L1 vs L2 regularisation",
            "bagging vs boosting",
            "precision vs recall",
            "ROC-AUC vs PR-AUC",
            "gradient descent: batch, stochastic, mini-batch",
            "curse of dimensionality",
            "generative vs discriminative models",
            "parametric vs non-parametric models",
            "why and when to scale features",
            "data leakage",
            "cross-validation",
            "class imbalance",
            "reading a confusion matrix",
        ],
        brief=md(r"""
            - **Bias vs variance**: too simple misses the pattern; too flexible learns the noise.
            - **Overfitting fixes**: more data, simpler model, regularisation, early stopping.
            - **L1** zeroes some weights (feature selection); **L2** shrinks all of them smoothly.
            - **Bagging**: parallel models, cuts variance. **Boosting**: sequential models fixing errors, cuts bias.
            - **Precision**: of flagged, how much was right. **Recall**: of real positives, how much you caught.
            - **PR-AUC** is more honest than ROC-AUC when positives are rare.
            - **Gradient descent**: batch (all rows), stochastic (one), mini-batch (the default).
            - **Curse of dimensionality**: more features, sparser data, distances lose meaning.
            - **Generative** models `P(x|y)P(y)`; **discriminative** models `P(y|x)`.
            - **Parametric**: fixed parameter count. **Non-parametric**: grows with data (kNN, trees).
            - **Scale** for distance- and gradient-based models, not trees.
            - **Leakage**: information unavailable at prediction time sneaks into training.
            - **Cross-validation**: k folds, each one validates once.
            - **Imbalance**: right metric, class weights, threshold tuning.
            - **Trap:** quoting accuracy on a 99:1 dataset.
        """),
        deep=md(r"""
            Rapid-fire rounds check whether you can say each idea in one clean line and survive one follow-up. A reliable pattern: **definition, one example, one trade-off**, then stop. Each answer below is that short version, with the topic that teaches it fully in italics.

            ### Fitting the data
            - **Bias vs variance.** High bias: the model is too simple, so training and validation scores are both poor. High variance: it fits noise, so training looks great and validation much worse. *Bias, variance, overfitting and underfitting*.
            - **Fixing overfitting.** More or cleaner data, a simpler model, regularisation, early stopping, dropout for networks, fewer or better features. Underfitting needs the opposite: more capacity or better features. More data barely helps high bias.
            - **L1 vs L2.** Both penalise large weights. L1 (sum of absolute values) pushes some weights to exactly zero, so it selects features. L2 (sum of squares) shrinks all weights smoothly and spreads weight across correlated features. *Regularisation: L1 and L2*.

            ### Models
            - **Bagging vs boosting.** Bagging trains models in parallel on bootstrap samples and averages them, which mainly cuts variance (random forest). Boosting trains them in sequence, each fixing the previous errors, which mainly cuts bias (gradient boosting) and can overfit if it runs too long. *Random forests and bagging*, *Gradient boosting*.
            - **Generative vs discriminative.** Generative models learn how each class produces data, `P(x | y)` and `P(y)`, then apply Bayes' rule (naive Bayes). Discriminative models learn `P(y | x)` or the boundary directly (logistic regression, SVM). *SVMs and naive Bayes*.
            - **Parametric vs non-parametric.** Parametric: a fixed number of parameters whatever the data size (linear and logistic regression, a neural network of fixed shape). Non-parametric: capacity grows with the data (kNN keeps every row, a tree keeps adding splits). *k-nearest neighbours*, *Decision trees*.

            ### Measuring
            - **Confusion matrix.** Counts of actual vs predicted classes: TP, FP, FN, TN. In scikit-learn, rows are actual and columns predicted. *Confusion matrix, precision, recall and F1*.
            - **Precision vs recall.** Precision = TP / (TP + FP); recall = TP / (TP + FN). Raising the threshold usually trades recall for precision.
            - **ROC-AUC vs PR-AUC.** ROC plots true-positive rate against false-positive rate. With very few positives, a tiny false-positive rate can still mean thousands of false alarms, so ROC-AUC looks rosy. PR-AUC focuses on the positive class and is the honest summary for rare events. *Thresholds, ROC-AUC and PR-AUC*.

            ```python
            tp, fp, fn = 40, 10, 60
            print(tp / (tp + fp), tp / (tp + fn))   # 0.8 0.4: precise, but misses most
            ```

            ### Data
            - **Why scale features.** Distance-based methods (kNN, k-means, SVM with an RBF kernel), PCA, penalised models and gradient descent all care about units; trees don't. Fit the scaler on training data only. *Scaling and normalisation*.
            - **Data leakage.** Information that won't exist at prediction time reaches training: a feature recorded after the event, preprocessing fitted on all rows, duplicates across splits. Symptom: great offline, poor live. *Data leakage*.
            - **Cross-validation.** Split into k folds, train on k-1, validate on the one left out, rotate and average. Steadier than one split; use grouped or time-ordered folds when rows aren't independent. *Cross-validation*.
            - **Class imbalance.** Choose a metric that sees the minority class, use class weights, tune the threshold, and resample only inside training folds. *Imbalanced data*.
            - **Curse of dimensionality.** As features grow, the space grows so fast that data gets sparse and the nearest and farthest neighbours end up at similar distances. Distance-based methods weaken and overfitting gets easier. Feature selection and PCA help. *PCA and dimensionality reduction*.

            ### Optimisation
            - **Gradient descent variants.** Batch uses every row per step (smooth, costly per step); stochastic uses one row (noisy, cheap); mini-batch uses tens to hundreds of rows and is the standard. Momentum and Adam adapt the steps. *Optimisers and the learning rate*.

            **Use it when** you have a day before an interview and want to check every classic in one pass.
        """),
        interview=[
            card("Training accuracy is 99% and validation accuracy is 71%. Bias or variance, and what do you try?",
                 "High variance: the model fits the training set's noise. Try regularisation, a simpler model or shallower trees, more data, early stopping, or fewer noisy features, and confirm with a learning curve.",
                 twists=["Training is 72%, validation 71%, and you need 90%. Will collecting more data help?"], trap=True),
            card("What is the difference between L1 and L2 regularisation?",
                 "L1 penalises the sum of absolute weights and drives some weights to exactly zero, giving feature selection. L2 penalises the sum of squared weights and shrinks all of them smoothly without zeroing them.",
                 twists=["Two features are near-copies of each other. What does L1 tend to do with them, and what does L2 do?",
                         "Why does L1 produce exact zeros when L2 doesn't?"]),
            card("Bagging vs boosting?",
                 "Bagging trains independent models on bootstrap samples and averages them, mainly reducing variance; random forest is the example. Boosting trains models one after another, each focusing on the previous errors, mainly reducing bias; gradient boosting is the example.",
                 twists=["Which overfits if you keep adding trees: a random forest or gradient boosting?"], trap=True),
            card("Precision vs recall: when do you favour each?",
                 "Favour recall when missing a positive is costly (disease screening, fraud you must catch). Favour precision when false alarms are costly (spam filtering that hides real mail, auto-blocking accounts). The threshold moves you between them.",
                 twists=["Users complain that real emails keep vanishing into spam. Which metric dropped?",
                         "A model flags everything as positive. What are its recall and precision?"]),
            card("When is PR-AUC better than ROC-AUC?",
                 "When positives are rare. ROC-AUC uses the false-positive rate, which stays tiny when negatives are huge, so it can look excellent while precision is poor. PR-AUC tracks precision directly and exposes that.",
                 twists=["ROC-AUC is 0.95 on transactions with 0.1% fraud, yet the fraud team is unhappy. Why?"]),
            card("Batch, stochastic and mini-batch gradient descent?",
                 "Batch computes the gradient on all rows per step: stable but slow per step. Stochastic uses one row: noisy but cheap. Mini-batch uses a small batch: the usual compromise and a good fit for GPUs.",
                 twists=["Why can the noise in mini-batch updates help instead of hurt?"]),
            card("What is the curse of dimensionality?",
                 "As the number of features grows, data becomes sparse in the space and distances between points become similar, so distance-based methods struggle and models overfit more easily without far more data.",
                 twists=["Why does kNN get worse when you add 500 random features to 10 useful ones?"]),
            card("Generative vs discriminative models?",
                 "Generative models learn how the data of each class is produced, `P(x | y)` and `P(y)`, and classify with Bayes' rule. Discriminative models learn `P(y | x)` or the decision boundary directly.",
                 twists=["Is naive Bayes generative or discriminative? And logistic regression?"]),
            card("Parametric vs non-parametric models?",
                 "Parametric models have a fixed number of parameters regardless of data size, like linear regression. Non-parametric models grow in complexity with the data, like kNN or decision trees.",
                 twists=["A neural network has millions of parameters. Is it non-parametric?"], trap=True),
            card("Why scale features, and which models need it?",
                 "Models that use distances, penalties on weight size, or gradient descent are affected by units, so a feature in rupees swamps one in years. Trees split one feature at a time and don't care.",
                 twists=["Which of these does NOT need scaling: kNN, SVM with RBF kernel, random forest, L2 logistic regression?"]),
            card("What is data leakage? Give an example.",
                 "Training data containing information that wouldn't be available when predicting, so offline scores are inflated. Examples: a churn feature computed after the customer left, or a scaler fitted on all rows before splitting.",
                 twists=["Your model is 99% accurate offline and 60% in production. What do you check first?"]),
            card("How does k-fold cross-validation work, and when is plain k-fold wrong?",
                 "Split the data into k folds, train on k-1 and validate on the remaining one, rotate through all folds and average. Plain shuffled k-fold is wrong for time series (future leaks into the past) and for grouped data such as several rows per patient.",
                 twists=["Why shouldn't you shuffle sales data by day before cross-validating a forecast?"]),
            card("How do you handle class imbalance?",
                 "Use a metric that reflects the minority class (recall, precision, PR-AUC), try class weights, tune the decision threshold, and if you resample, do it only on training folds. Compare against the majority-class baseline.",
                 twists=["You ran SMOTE on the whole dataset, then split. Why is the test score too good?"]),
            card("Explain a confusion matrix.",
                 "A table counting predictions against true labels: true positives, false positives, false negatives and true negatives. Precision, recall, accuracy and F1 all come from it.",
                 twists=["In scikit-learn's `confusion_matrix`, are rows the predictions or the actual labels?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                y_true = np.array([1, 1, 1, 0, 0, 0, 0, 0, 1, 0])
                y_pred = np.array([1, 0, 1, 0, 1, 0, 0, 0, 0, 0])
                tp = int(((y_true == 1) & (y_pred == 1)).sum())
                fp = int(((y_true == 0) & (y_pred == 1)).sum())
                fn = int(((y_true == 1) & (y_pred == 0)).sum())
                print(round(tp / (tp + fp), 2), round(tp / (tp + fn), 2))
            """, ["0.5 0.67", "0.67 0.5", "0.8 0.5", "0.67 0.67"], 1,
                    "TP is 2, FP is 1 and FN is 2, so precision is 2/3 and recall 2/4. Swapping the two is the classic slip."),
            predict(r"""
                import numpy as np
                rng = np.random.default_rng(0)
                for d in (2, 1000):
                    X = rng.random((200, d))
                    q = rng.random(d)
                    dist = np.linalg.norm(X - q, axis=1)
                    print(d, round(float(dist.min() / dist.max()), 2))
            """, ["2 0.89\n1000 0.0", "2 0.5\n1000 0.5", "2 0.0\n1000 0.89", "2 0.0\n1000 0.01"], 2,
                    "In 2 dimensions some point sits almost on top of the query. In 1,000 dimensions the nearest point is still about 89% as far as the farthest, so 'nearest' means little."),
            scenario("""
                In a mock interview you present a loan-default model with 97% accuracy. The interviewer says 3% of
                applicants default. What should you say next?
            """, ["Accuracy is fine because the test set was held out",
                  "Add more trees to push accuracy to 99%",
                  "Switch to ROC-AUC since it ignores imbalance",
                  "Always predicting 'no default' also scores 97%, so I'd report recall, precision and PR-AUC on defaulters"], 3,
                     "With 3% positives the do-nothing baseline already gets 97%. Metrics on the minority class show whether the model catches defaulters; ROC-AUC can still look rosy on rare classes."),
            scenario("""
                A churn model scores AUC 0.98 on validation and 0.62 in its first month live. One feature is
                `support_calls_last_30d`, computed on the day the data was exported, weeks after customers had already left.
            """, ["The model is overfitting; add L2",
                  "Leakage: the feature describes the period after the prediction date, so rebuild it as of each prediction date",
                  "Validation was too small; use 10 folds",
                  "Production data is noisier; retrain weekly"], 1,
                     "Customers who were leaving called support, and the feature saw those calls after the fact. Features must be computed only from data available at prediction time. Regularisation can't fix information that shouldn't be there."),
            scenario("""
                A hospital gives you 200 patients and 5,000 gene-expression features and asks which genes matter for a
                disease. Which first model makes most sense?
            """, ["L1-regularised logistic regression on scaled features, with the penalty strength picked by cross-validation",
                  "kNN on all 5,000 features",
                  "Unregularised logistic regression",
                  "A decision tree grown to full depth"], 0,
                     "Far more features than rows calls for strong regularisation, and L1 zeroes most weights, leaving a short list of genes. kNN suffers the curse of dimensionality, and the other two overfit badly."),
            fill("Fill the slice so each of the 5 folds gets 2 different validation rows.",
                 r"""
                 n, k = 10, 5
                 idx = list(range(n))
                 size = n // k
                 for i in range(k):
                     val = idx[____]
                     print(val, end=" ")
                 """,
                 ["i:i + size", "i * k:(i + 1) * k", "i * size:(i + 1) * size", "i * size:i + size"], 2,
                 "Fold `i` starts at `i * size` and ends one fold later. `i:i + size` makes folds overlap, and `i * k` jumps by the number of folds instead of the fold size, leaving empty folds.",
                 expect="[0, 1] [2, 3] [4, 5] [6, 7] [8, 9]"),
            review("An AI wrote this to handle a 2% positive class. What's wrong?",
                   r"""
                   X_res, y_res = SMOTE(random_state=0).fit_resample(X, y)
                   X_tr, X_te, y_tr, y_te = train_test_split(X_res, y_res, test_size=0.2, random_state=0)
                   model.fit(X_tr, y_tr)
                   print(f1_score(y_te, model.predict(X_te)))
                   """,
                   ["Line 4: F1 is the wrong metric for imbalance",
                    "Line 2: `test_size=0.2` is too small",
                    "Line 1: oversampling before the split puts synthetic copies of test neighbours in training and makes the test set 50:50",
                    "Nothing is wrong"], 2,
                   "SMOTE builds new points from neighbours, so test rows' neighbours leak into training, and the test set no longer looks like real data. Split first, resample only the training part, ideally inside a pipeline. F1 is a reasonable metric here."),
            concept("Which model's results do NOT change if you rescale a feature from rupees to lakhs?",
                    ["kNN", "SVM with an RBF kernel", "L2-regularised logistic regression", "Random forest"], 3,
                    "Trees split on one feature's order, which rescaling doesn't change. kNN and RBF use distances, and the L2 penalty depends on weight sizes, which depend on units."),
            scenario(
                "Interview: 'A single deep decision tree overfits your data; a single shallow tree underfits. Which ensemble fits each problem?'",
                ["Boosting for the deep tree, bagging for the shallow tree",
                 "Bagging (like a random forest) for the deep, high-variance tree; boosting for the shallow, high-bias tree",
                 "Bagging for both",
                 "Neither; ensembles only help speed"], 1,
                "Bagging trains many deep trees in parallel on bootstrap samples and averages them, which cuts variance. Boosting adds shallow trees one by one, each fixing the last one's errors, which cuts bias.",
            ),
            scenario(
                "Your kNN model's saved file grows every time you add training data, while your logistic regression file stays the same size. An interviewer asks why.",
                ["kNN stores more hyperparameters",
                 "kNN is non-parametric: it keeps the training data to compare against; logistic regression is parametric and keeps a fixed set of weights",
                 "Logistic regression compresses the data",
                 "kNN saves predictions for every row"], 1,
                "A parametric model's size is fixed by its design, whatever the data size. A non-parametric model's capacity grows with the data, and kNN literally stores it. That also makes kNN slower to predict as data grows.",
            ),
            predict(
                """
                import math
                n = 1000
                print(1, n, math.ceil(n / 32))
                """, ["1 1000 32", "1000 1 32", "1 1000 31", "1 32 1000"], 0,
                "Updates per epoch on 1,000 rows: batch gradient descent makes 1 (all rows at once), stochastic makes 1,000 (one row each), and mini-batches of 32 make 32 (the last batch holds only 8 rows).",
            ),
        ],
        docs="https://scikit-learn.org/stable/supervised_learning.html",
        hook=hook(
            picture="A rapid-fire round is a viva with the external examiner. They flip through the whole syllabus and ask one line from each chapter. Nobody wants an essay. They want a crisp answer and an example, then they push once to see whether you understood or memorised.",
            remember="Definition, one example, one trade-off. Then stop and let them ask the follow-up.",
        ),
    ),

    # ------------------------------------------------------------------ system design
    topic(
        "ai-int-system-design", "ML system design interviews", "interview", 2, 5, 30,
        covers=[
            "a repeatable structure: clarify, metrics, data, features, model, offline evaluation, online evaluation, serving, monitoring and iteration",
            "clarifying questions: users, scale, latency budget, what exists today, cost of each error",
            "business metric, model metric and guardrail metrics",
            "labels: where they come from, how delayed and how noisy",
            "baseline first, then a better model",
            "offline evaluation on a time-based split; online A/B test",
            "serving: batch vs real-time; candidate generation then ranking",
            "cold start, feedback loops and exploration",
            "monitoring drift and retraining; pacing a 45-minute round",
        ],
        brief=md(r"""
            - Use one structure every time: **clarify → metrics → data → features → model → offline eval → online eval → serving → monitoring**.
            - **Clarify** first: who uses it, how many requests, latency budget, what exists today, which mistake costs more. Then state your assumptions.
            - Name three kinds of metric: **business** (sales from the feed), **model** (recall@k, precision), **guardrails** (latency, complaints).
            - **Labels**: where they come from, how late they arrive, how noisy they are.
            - Propose a simple **baseline** before anything clever.
            - Evaluate **offline** on a time-based split, then **online** with an A/B test.
            - Big catalogues: **candidate generation** (fast, high recall) then **ranking** (slower, precise). Not personalised? **Precompute** in batch.
            - Plan for **cold start**, **feedback loops** and **drift**.
            - **Trap:** opening with "I'd use a transformer" before asking a single question.
        """),
        deep=md(r"""
            An ML design round is not about the cleverest model. The interviewer wants to see you turn a vague product wish into a system that can be measured, built, served and kept healthy. A fixed structure stops you from rambling and from forgetting whole parts.

            ### The structure, worked through
            Prompt: *"Design 'similar products' for the product page of a shopping app."*

            **1. Clarify (3-5 minutes).** Ask, then state assumptions out loud:
            - How big? Say 5 million products, 20 million product-page views a day.
            - Personalised, or the same list for everyone on a product? Assume the same.
            - Latency budget for the page? Assume 200 ms total, so the list must come from a cache.
            - What exists today? Assume "same category, sorted by sales".

            **2. Metrics.** Business: purchases or add-to-carts that start from the widget, per session. Model (offline): recall@10 of products users actually viewed or bought next. Guardrails: page latency, share of out-of-stock items shown, returns.

            **3. Data and labels.** Co-views and co-purchases from session logs give pairs of related products for free. They are noisy (accidental clicks) and biased toward what was already shown and popular. Catalogue data (title, category, price, images) covers products with no history.

            **4. Features.** Text and image embeddings of each product, category and price band, brand, co-view counts, popularity, stock status.

            **5. Model.** Baseline: the current same-category bestsellers. Then two stages:
            - **Candidate generation:** nearest neighbours in an embedding space plus top co-viewed items, a few hundred per product, chosen for recall.
            - **Ranking:** a gradient-boosted model scoring each candidate with richer features (price gap, same brand, stock, co-view strength), trained on whether the pair led to a click or purchase.

            **6. Offline evaluation.** Train on earlier weeks, test on later weeks; a random split lets the future leak into the past. Compare against the baseline, also by segment: new products, cheap vs expensive items.

            **7. Online evaluation.** A/B test against the current widget for a fixed period. Watch the business metric and guardrails; offline wins don't always survive contact with users.

            **8. Serving.** The list doesn't depend on the user, so compute the top 20 for every product in a nightly batch job and store it in a key-value cache. New or changed products get updated during the day by a small job. The page does one cache lookup.

            ```python
            def nightly_job(products):
                for p in products:
                    cands = ann_index.search(embed(p), k=300) + top_coviewed(p, k=100)
                    cands = [c for c in set(cands) if c != p and in_stock(c)]
                    cache.set(p.id, rank(p, cands)[:20])
            ```

            **9. Monitoring and iteration.** Track click-through and conversion from the widget, the share of empty or out-of-stock lists, embedding drift as the catalogue changes, and job failures. Retrain the ranker on fresh logs regularly.

            ### Problems to raise before they ask
            - **Cold start:** a product added an hour ago has no co-views; content embeddings from title and image still place it.
            - **Feedback loop:** the model learns from what it showed, so it keeps showing the same popular items. Reserve a small share of slots for exploration.
            - **Near-duplicates:** five sellers of the same phone case is not a useful list; deduplicate by product family.

            ### Pacing a 45-minute round
            About 5 minutes clarifying, 5 on metrics, 10 on data and features, 10 on the model, 10 on evaluation and serving, the rest on monitoring and questions. If the interviewer pulls you deeper into one step, follow them: they are telling you what they care about.

            **Use it when** you face any open "design a system that predicts or recommends X" question, from spam filters to delivery-time estimates.
        """),
        interview=[
            card("How do you structure an ML system design answer?",
                 "Clarify the goal and constraints, define business, model and guardrail metrics, describe data and labels, features, a baseline and then a better model, offline evaluation, an online A/B test, serving within the latency budget, and monitoring with retraining. State assumptions aloud as you go.",
                 twists=["The interviewer says 'design a spam filter' and goes silent. What are your first three questions?"]),
            card("Why split recommendation or search into candidate generation and ranking?",
                 "Scoring millions of items with a rich model per request is far too slow. A cheap stage (embeddings with approximate nearest neighbours, co-occurrence, rules) narrows to a few hundred candidates with high recall, then a heavier model ranks only those with precise features.",
                 twists=["Why not run the ranking model over all 5 million products?"]),
            card("Offline metrics improved but the A/B test showed no gain. What could explain it?",
                 "The offline metric may not track the business goal, offline labels are biased by what the old system showed, the training data may differ from live traffic, the change may hurt something else such as latency, or the test was too short or underpowered.",
                 twists=["Your new model's recall@10 is up 8% offline but revenue per session fell. Name two possible causes."]),
            card("How do you handle cold start?",
                 "For new items, use content features (text, image, category, price) so they can be placed without history. For new users, start with popular or context-based results and adapt as signals arrive. Some exploration helps new items collect feedback.",
                 twists=["A product added an hour ago has zero views. How does it get into anyone's 'similar products' list?"]),
            card("What is a feedback loop in an ML system, and how do you limit it?",
                 "The model's outputs shape the data it later trains on: it only gets clicks on items it chose to show, so it keeps favouring them. Limit it with a small share of exploration traffic, logging what was shown, and correcting for position and exposure.",
                 twists=["Your spam filter learns only from mails users report. What does it gradually miss?"], trap=True),
            card("Design a spam filter: which metric matters most?",
                 "Precision on the spam class at a high recall target, because hiding a real email costs far more than letting one spam through. Guardrails include false-positive reports and latency, and you watch for drift because spammers adapt.",
                 twists=["Why is a spam model's accuracy almost meaningless if 90% of mail is legitimate?"]),
        ],
        checks=[
            scenario("""
                Two minutes into a design round for "a spam filter for a college email system", you have said nothing
                about the model yet. The interviewer looks at you. What do you do next?
            """, ["Propose fine-tuning a large language model on emails",
                  "Ask about mail volume, what happens to flagged mail, and whether a missed spam or a hidden real email costs more",
                  "Start drawing the Kubernetes deployment",
                  "Say you would collect a million labelled emails first"], 1,
                     "Clarifying scale, the user-facing action and the cost of each error decides the metric, latency budget and model. Jumping to a model or infrastructure before that is the most common way to lose the round."),
            scenario("""
                Your new "similar products" ranker raises offline recall@10 by 8%, but the A/B test shows revenue per session
                falling. Looking at examples, its lists are often five sellers of the same phone case.
            """, ["Near-duplicates crowd the list; deduplicate by product family and add diversity before re-testing",
                  "The A/B test is wrong because offline metrics are reliable",
                  "Increase k from 10 to 50",
                  "Retrain with a deeper ranker"], 0,
                     "Recall@10 rewards the 'right' items even when they are copies of each other, while users want choices. The offline metric didn't match the goal; fix the list, then measure again online."),
            scenario("""
                The interviewer adds: the similar-products list is the same for every user, the page must load in 200 ms,
                and only a few thousand of the 5 million products change each day. How do you serve it?
            """, ["Run candidate generation and ranking on every page view",
                  "Call a large language model to pick similar items per request",
                  "Precompute the top 20 per product in a nightly batch job, refresh changed products during the day, and serve from a key-value cache",
                  "Rebuild the whole index every minute"], 2,
                     "Nothing depends on the user, so the answer can be computed ahead of time and looked up in a millisecond or two. Real-time scoring would spend the latency budget for no gain."),
            order("Put the parts of an ML system design answer in the order you would present them.",
                  ["Clarify users, scale, latency and the cost of each error",
                   "Define business, model and guardrail metrics",
                   "Describe data sources and how labels are obtained",
                   "Design features",
                   "Propose a baseline, then a better model",
                   "Evaluate offline on a time-based split",
                   "Serve it and run an A/B test against the current system",
                   "Monitor drift and metrics, and retrain"],
                  "Each step depends on the one before: metrics need the goal, labels need the metric, the model needs features, and you can't test online until it is served."),
            fill("Make a time-based split so the model is tested only on days after the cutoff.",
                 r"""
                 import pandas as pd
                 df = pd.DataFrame({
                     "day": pd.to_datetime(["2026-01-01", "2026-01-05", "2026-01-02", "2026-01-03", "2026-01-04"]),
                     "clicked": [1, 0, 1, 0, 1],
                 })
                 cutoff = pd.Timestamp("2026-01-04")
                 train = df[____]
                 test = df[df["day"] >= cutoff]
                 print(train["day"].max().date(), len(train))
                 """,
                 ['df["day"] <= cutoff', 'df["day"] < cutoff', "df.index < 3", 'df["day"] > cutoff'], 1,
                 "Training takes strictly earlier days, so its last day is 3 January. `<=` puts the cutoff day in both sets, and slicing by row position grabs 5 January because the rows aren't sorted by date.",
                 expect="2026-01-03 3"),
            review("An AI wrote this evaluation for a fraud model trained on transactions from 2024 to 2026. What's the main problem?",
                   r"""
                   df = df.sample(frac=1, random_state=42)
                   train, test = df.iloc[:800_000], df.iloc[800_000:]
                   model.fit(train[FEATURES], train["is_fraud"])
                   scores = model.predict_proba(test[FEATURES])[:, 1]
                   """,
                   ["Line 4: `predict_proba` should be `predict`",
                    "Line 1: shuffling mixes years, so the model trains on future fraud patterns; split by time instead",
                    "Line 2: 800,000 rows is too many for training",
                    "Nothing is wrong, the seed is fixed"], 1,
                   "Fraud patterns change over time, and a random split lets 2026 behaviour help predict 2025. Train on earlier months and test on later ones to estimate live performance. Probabilities are what you want for ranking and thresholds."),
            concept("Which is a guardrail metric for a similar-products widget?",
                    ["Recall@10 on next-viewed products", "Purchases starting from the widget per session",
                     "95th-percentile page load time", "Training loss of the ranker"], 2,
                    "Guardrails are things that must not get worse while you chase the main goal, like latency or complaints. Recall@10 is the model metric and purchases are the business metric."),
            scenario(
                "Interviewer: 'Design fraud detection for UPI payments.' What are the most useful first questions?",
                ["Which deep learning framework should I use?",
                 "How fast must we decide per payment, how many payments a day, how quickly fraud labels arrive, and what a missed fraud costs compared with blocking a genuine payment",
                 "What colour is the app?",
                 "Can I use the test set for tuning?"], 1,
                "Latency, scale, label delay and error costs shape everything after: model size, features, threshold and monitoring. Asking them first shows you design for the problem, not for a favourite model.",
            ),
            scenario(
                "In a design round on a news-feed recommender, the interviewer asks what happens when the model is trained only on clicks from items it chose to show. What's the risk and a fix?",
                ["No risk; clicks are perfect labels",
                 "A feedback loop: the model only learns about what it already shows, so popular items get more popular. Add some exploration and log what was shown, not just clicked",
                 "The model will train faster, which is good",
                 "The only fix is to stop using clicks"], 1,
                "Items never shown never get clicks, so the model never learns they might be good. A small amount of exploration and logging impressions keep the data from narrowing over time.",
            ),
            scenario(
                "Thirty minutes into a 45-minute design round, you're still comparing model architectures. What should you do?",
                ["Keep going; the model is the most important part",
                 "Summarise the model choice in a sentence, then cover offline and online evaluation, serving and monitoring in the time left",
                 "Ask the interviewer to extend the time",
                 "Stop and write code instead"], 1,
                "Interviewers score the whole system. Running out of time before evaluation, serving and monitoring leaves big gaps. Pacing yourself is part of the skill.",
            ),
            predict(
                """
                items, seconds_per_item = 5_000_000, 0.001   # heavy ranker: 1 ms per item
                print(items * seconds_per_item, 500 * seconds_per_item)
                """, ["5000.0 0.5", "5000.0 500.0", "0.5 5000.0", "5.0 0.5"], 0,
                "Scoring all 5 million items with a heavy ranker takes 5,000 seconds per request. Retrieving 500 candidates cheaply first and ranking only those takes half a second. That's why real systems use candidate generation, then ranking.",
            ),
        ],
        docs="https://developers.google.com/machine-learning/guides/rules-of-ml",
        hook=hook(
            picture="Designing an ML system is planning the kitchen for a wedding, not cooking one dish. First you ask how many guests, which dishes, by what time, and the budget. Then you plan supplies, cooking, serving, and what happens if the dal runs out. The recipe is one step of many.",
            remember="Clarify, metrics, data, model, evaluate, serve, monitor. The model is one step of nine.",
        ),
    ),

    # ------------------------------------------------------------------ your project
    topic(
        "ai-int-explain-project", "Explaining your ML project so it survives follow-ups", "interview", 3, 4, 25,
        covers=[
            "a two-minute story: problem, data, baseline, approach, result, limits, next step",
            "numbers to know cold: rows, features, class balance, split, baseline score, final score, latency or cost",
            "defending the metric choice for this problem",
            "defending the baseline and showing the gain is real (same split, cross-validation spread, test used once)",
            "absolute vs relative improvements",
            "honest limits and what you would do next",
            "red flags interviewers probe: leakage, tuning on the test set, no baseline, accuracy on imbalanced data, one lucky split",
            "talking about AI-generated code: what you wrote, what you checked, what you can explain",
            "preparing a one-page project sheet and practising follow-ups",
        ],
        brief=md(r"""
            - Tell it in about two minutes: **problem → data → baseline → approach → result → limits → next step**.
            - Know cold: rows, features, **class balance**, how you split, **baseline score**, final score.
            - Defend the **metric**: why recall or PR-AUC, not accuracy, for *this* problem.
            - Every result needs a **baseline** and the same test set: "0.83 PR-AUC vs 0.71 for TF-IDF + logistic regression".
            - Give **absolute** numbers; "30% better" invites "30% of what?"
            - Say the **limits** before they find them.
            - Interviewers probe for **leakage**, **tuning on the test set**, no baseline, accuracy on imbalanced data, one lucky split.
            - Using **AI-written code** is fine. Not being able to explain a line you shipped is not.
            - **Trap:** a headline number you can't explain, such as "98% accuracy" on 97% negatives.
        """),
        deep=md(r"""
            When an interviewer says "tell me about your project", they are checking three things: you really did it, you understand why it works, and you would be safe to trust with real data. Each follow-up question tests one of those. Prepare for them and the project becomes your strongest part of the interview.

            ### The two-minute story
            A worked example, for a fake job-posting detector:

            > "Job portals carry fake listings that collect applicants' personal data. I built a classifier on about 18,000 postings, 4.8% labelled fake. Because fakes are rare, I measured PR-AUC and recall at 90% precision: always predicting 'real' already scores 95% accuracy. A TF-IDF plus logistic regression baseline reached 0.71 PR-AUC. Adding features about the company profile and salary fields, and switching to gradient boosting, reached 0.83 on a test set I evaluated once at the end. The main limit is that the data comes from one site and is a few years old, so scam wording has moved on. Next I'd test it on fresh postings."

            Problem, data, metric and why, baseline, what changed, result, limit, next step. Nothing more until they ask.

            ### Numbers to know cold
            Write a one-page sheet and learn it: rows and features, class balance, how you split (stratified? by time? grouped?), baseline and final score with the metric, cross-validation mean and spread, training time, prediction latency or cost if relevant, and the single biggest improvement. Check the do-nothing baseline yourself:

            ```python
            import pandas as pd
            y = pd.Series(["real"] * 191 + ["fake"] * 9)
            print((y == y.mode()[0]).mean())   # 0.955: 'always real' already scores 95.5%
            ```

            ### Defending choices
            - **Metric:** tie it to the cost of mistakes. "A missed fake costs an applicant their data, a false alarm costs a recruiter a review, so I favoured recall at a fixed precision."
            - **Baseline:** a simple model on the same split. A gain means nothing without it.
            - **Is the gain real?** Report cross-validation mean and spread (0.80 ± 0.02), try a few seeds, and use the test set once. A 0.4-point gain on one split is noise.
            - **Absolute vs relative:** "F1 from 0.62 to 0.81" is clear. "31% better" hides the starting point.

            ### Red flags they probe
            - **Leakage:** "Which features would you not know at prediction time?" "When did you fit the scaler?" Have an answer: preprocessing inside a pipeline, fitted per fold.
            - **Tuning on the test set:** "How did you pick hyperparameters?" The right answer names a validation set or cross-validation.
            - **No baseline:** "What did a simple model get?"
            - **Accuracy on imbalanced data:** "What's the class balance?"
            - **One lucky split:** "How stable is that number?"

            If you find one of these in your own project while preparing, fix it, or say it plainly: "I tuned on the test set at first; I later redid it with cross-validation and the score dropped from 0.86 to 0.83." Spotting your own mistake reads as maturity.

            ### Talking about AI-generated code
            Many projects now include code an assistant wrote, and interviewers know it. Be straightforward: say which parts the assistant wrote, which you wrote, and how you checked them (tests, comparing with a baseline, reading every line). The standard is that you can explain any line you shipped and why it is there. If they point to something you can't explain, say so honestly, say what you think it does, and how you would check. Claiming you wrote everything and then failing to explain `stratify=y` is far worse than saying an assistant suggested it.

            ### Limits and next steps
            Name the real ones: small or old data, one source, no production test, a metric chosen without user input. Pair each with what you would do next. Interviewers trust candidates who know where their model breaks.

            **Use it when** preparing any project you list on your resume, the week before interviews start.
        """),
        interview=[
            card("Walk me through your ML project.",
                 "In about two minutes: the problem and why it matters, the data (size, source, class balance), the metric and why, the baseline score, what you changed, the final score on a held-out test set, the main limit and the next step.",
                 twists=["You have 60 seconds instead of two minutes. What do you cut, and what must stay?"]),
            card("Why did you choose that metric?",
                 "Because of the cost of each kind of mistake in this problem: for rare, costly positives, recall at a fixed precision or PR-AUC; for balanced classes with equal costs, accuracy or F1 can be fine. Show you know what the metric hides.",
                 twists=["Your write-up reports 96% accuracy on data with 4% positives. How do you defend it?"], trap=True),
            card("How do you know your improvement is real?",
                 "It beats a simple baseline on the same split, the gain holds across cross-validation folds and seeds with a spread smaller than the gain, and the final number comes from a test set used once after all choices were made.",
                 twists=["Your model beats the baseline by 0.4 F1 points on a single split. Is that a result?"]),
            card("How did you avoid data leakage?",
                 "By splitting before any fitting, keeping preprocessing inside a pipeline fitted on training folds only, checking that every feature is available at prediction time, removing duplicates across splits, and splitting by time or group where rows are related.",
                 twists=["Which of your features would not be known at the moment you make a prediction?"]),
            card("Did you use AI tools to write the code?",
                 "Answer honestly: say what the assistant wrote, what you wrote, and how you verified it with tests, baselines and reading the code. Then show you can explain the key parts, such as the split, the pipeline and the evaluation.",
                 twists=["The interviewer points at a function in your repo that you don't recognise. What do you say?"]),
            card("What are your project's limitations?",
                 "Name the real ones (data size, age or single source, no live test, a metric chosen without users) and pair each with the next step you would take. Avoid fake modesty and vague 'more data would help'.",
                 twists=["What is the most likely way your model fails in production?"]),
        ],
        checks=[
            scenario("""
                You say your attendance-shortfall model reaches 98% accuracy. The interviewer asks for the class balance,
                and you remember that 97% of students had no shortfall. What is the best reply?
            """, ["Admit accuracy hides it: 'always no shortfall' gets 97%; give recall and precision on shortfall students against that baseline",
                  "Say 98% is still higher than 97%, so it works",
                  "Say the test set was held out, so accuracy is reliable",
                  "Say you would switch to a deep network"], 0,
                     "A one-point gain over the do-nothing baseline says almost nothing. Owning that and giving minority-class metrics shows you understand evaluation; defending raw accuracy shows you don't."),
            scenario("""
                Your resume says "improved model accuracy by 30%". The interviewer asks, "30% of what?" Your F1 went from 0.62
                to 0.81. What do you say?
            """, ["'It was a 30% relative improvement, which is significant'",
                  "'F1 went from 0.62 to 0.81 on the same test set; a TF-IDF baseline scored 0.62'",
                  "'Accuracy and F1 are basically the same here'",
                  "'I don't remember the exact numbers'"], 1,
                     "Absolute before-and-after numbers on the same test set, with what the baseline was, answer the question. Relative percentages hide the starting point, and calling F1 accuracy invites the next hard question."),
            scenario("""
                The interviewer asks why your split uses `stratify=y`. An AI assistant wrote that line and you never looked
                into it. What is the best answer?
            """, ["Say you always use it out of habit",
                  "Change the subject to your model architecture",
                  "Say an assistant suggested it, then explain it keeps the class ratio the same in train and test, which matters with 5% positives",
                  "Say the dataset required it"], 2,
                     "Honesty plus a correct explanation is the strongest answer. Bluffing falls apart on the next follow-up, and the real lesson is to understand every line you ship before the interview."),
            predict(r"""
                import pandas as pd
                y = pd.Series(["real"] * 191 + ["fake"] * 9)
                majority = y.mode()[0]
                print(majority, (y == majority).mean())
            """, ["fake 0.045", "real 191", "real 0.955", "real 0.5"], 2,
                    "The most common label is 'real', and predicting it every time is right 191 out of 200 times. That is the accuracy any model must clearly beat."),
            fill("Report the cross-validation result as mean ± spread.",
                 r"""
                 import numpy as np
                 scores = np.array([0.81, 0.78, 0.84, 0.80, 0.77])
                 print(f"F1 {scores.____():.3f} ± {scores.std():.3f}")
                 """,
                 ["max", "mean", "sum", "min"], 1,
                 "The mean across folds is the estimate and the standard deviation shows how stable it is. Reporting the best fold (`max`) is cherry-picking.",
                 expect="F1 0.800 ± 0.024"),
            review("An AI wrote this for your project's final results section. What would an interviewer object to?",
                   r"""
                   best_f1, best_c = 0, None
                   for c in [0.01, 0.1, 1, 10]:
                       model = LogisticRegression(C=c, max_iter=1000).fit(X_train, y_train)
                       f1 = f1_score(y_test, model.predict(X_test))
                       if f1 > best_f1:
                           best_f1, best_c = f1, c
                   print(f"Final test F1: {best_f1:.3f} (C={best_c})")
                   """,
                   ["Line 3: `max_iter=1000` is too high",
                    "Line 2: the C values should be on a linear scale",
                    "Nothing is wrong",
                    "Lines 4-7: C is chosen by test score and that same score is reported, so the result is optimistic"], 3,
                   "Picking the best of several settings on the test set and then reporting it is tuning on the test set. Choose C with a validation set or cross-validation, then evaluate once on the test set. A log scale for C is standard."),
            order("Put the parts of a two-minute project story in order.",
                  ["The problem and who it affects",
                   "The data: size, source and class balance",
                   "The metric and why it fits",
                   "The baseline and its score",
                   "What you changed and the final score on the test set",
                   "Limits and the next step"],
                  "Each part sets up the next: the metric only makes sense after the class balance, and the final score only means something after the baseline."),
            concept("Which sentence in a project write-up most worries an interviewer?",
                    ["My final model is only 3 points above the baseline",
                     "I scaled the whole dataset before the train/test split",
                     "An AI assistant wrote my plotting code",
                     "The data comes from a single source"], 1,
                    "Fitting the scaler on all rows leaks test statistics into training, so every reported number is suspect. A small honest gain, a stated limit or AI-written plotting code are not red flags."),
            scenario(
                "You say your new model beats the baseline: F1 0.81 against 0.79 on one test split. The interviewer asks, 'How do you know that's not luck?' What's the strongest answer?",
                ["Because 0.81 is higher than 0.79",
                 "I compared both on the same cross-validation folds: the new model won on every fold and the mean gain was larger than the spread across folds",
                 "Because I trained the new model longer",
                 "Because I tested it once on the test set"], 1,
                "A 0.02 gain on one split can be noise. Comparing on the same folds, with the spread, shows whether the gain holds up. That's what interviewers want to hear.",
            ),
            scenario(
                "The interviewer asks, 'What would break if this went live tomorrow?' Your data came from one college's 2025 records. What's a strong answer?",
                ["Nothing; the model is accurate",
                 "Name concrete limits: one college and one year, so other colleges and later years may differ; labels may be noisy; then say what you'd do, like test on another college's data and monitor drift",
                 "I would retrain it with more epochs",
                 "Say you'd need to ask your team"], 1,
                "Honest, specific limits show you understand your model. Pairing each with a next step shows you'd handle it in a real job. Claiming nothing would break is a red flag.",
            ),
            predict(
                """
                import numpy as np
                a = np.array([0.80, 0.78, 0.83, 0.79, 0.81])   # baseline, per fold
                b = np.array([0.82, 0.79, 0.85, 0.80, 0.83])   # new model, same folds
                print(round(float((b - a).mean()), 3), int((b > a).sum()))
                """, ["0.016 5", "0.016 3", "0.08 5", "0.81 5"], 0,
                "Comparing fold by fold on the same splits, the new model wins all 5 folds with an average gain of 0.016. That's stronger evidence than two overall means, because each fold is a fair head-to-head.",
            ),
        ],
        docs="https://scikit-learn.org/stable/common_pitfalls.html",
        hook=hook(
            picture="Explaining your project is a batter reviewing an innings with the coach. 'I scored 80' isn't enough. The coach asks about the pitch, the bowlers, the risky shots and the dropped catch that saved you. The batter who knows every number and admits the lucky moments is the one picked again.",
            remember="Know your numbers, compare with a baseline, and say the limits before they find them.",
        ),
    ),
]
