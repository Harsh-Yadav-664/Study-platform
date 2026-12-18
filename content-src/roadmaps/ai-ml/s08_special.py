from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {"no": 8, "id": "ai-special", "title": "Special kinds of ML problems",
         "goal": "Spot recommendation, forecasting, anomaly, basket and reinforcement problems, and pick the right baseline, split and metric for each."}

TOPICS = [
    # ------------------------------------------------------------------ recommenders
    topic(
        "ai-special-recommenders", "Recommender systems", "interview", 2, 5, 25,
        covers=[
            "popularity baseline: recommend what most people pick",
            "content-based: match item features to what the user liked",
            "collaborative filtering: user-user and item-item similarity",
            "matrix factorisation: users and items as short vectors of hidden tastes",
            "cold start for new users and new items",
            "explicit feedback (ratings) vs implicit feedback (clicks, buys, watch time)",
            "evaluation: precision@k and recall@k, time-based holdout, offline vs online A/B tests",
        ],
        brief=md(r"""
            - **Popularity baseline**: show the bestsellers. Hard to beat for new users; always compare against it.
            - **Content-based**: recommend items whose features (genre, brand, price band) match what this user liked. Works for a brand-new item.
            - **Collaborative filtering** uses only the user-item table. **User-user**: find people like you, show what they liked. **Item-item**: "people who bought this also bought", via similarity between item columns.
            - **Matrix factorisation** learns a short vector per user and per item; their dot product predicts interest. Trained on observed entries only.
            - **Cold start**: no history, no collaborative signal. Fall back to popularity, content features or a quick onboarding question.
            - **Explicit** feedback is ratings. **Implicit** is clicks, buys, watch time: plentiful, but a missing click isn't a dislike.
            - Evaluate offline with **precision@k** / **recall@k** on each user's later interactions, then confirm with an online A/B test.
            - **Trap:** trusting offline gains. The A/B test on clicks or orders is the real verdict.
        """),
        deep=md(r"""
            A recommender answers one question: of the thousands of items this user hasn't touched, which few should we show? It ranks; it rarely needs an exact rating.

            ### Three families
            **Popularity.** Count interactions per item and show the top ones, minus what the user already has.
            ```python
            import pandas as pd
            orders = pd.DataFrame({"user": [1, 1, 2, 3, 3, 4, 4, 5],
                                   "item": ["phone", "case", "phone", "case", "novel", "phone", "charger", "case"]})
            orders["item"].value_counts().head(2)   # phone 3, case 3
            ```
            Not personal, but strong. Any model that can't beat it isn't worth shipping.

            **Content-based.** Describe each item with features (category, brand, text embedding). Build a user profile from items they liked and rank other items by similarity to it. It handles new items on day one, but it keeps showing more of the same.

            **Collaborative filtering.** Ignore what items are; use only who interacted with what. Put it in a user × item matrix. **Item-item** compares columns: two items are similar if the same users picked both.
            ```python
            import numpy as np
            # rows = users, cols = phone, case, charger, novel (1 = bought)
            R = np.array([[1, 1, 1, 0],
                          [1, 1, 0, 0],
                          [0, 0, 0, 1],
                          [1, 0, 1, 0],
                          [0, 1, 0, 0]])
            norms = np.linalg.norm(R, axis=0)
            sim = (R.T @ R) / np.outer(norms, norms)   # cosine between item columns
            print(sim[0].round(2))                     # [1.   0.67 0.82 0.  ]
            ```
            Phone is closest to charger (0.82), then case. Notice cosine divides by each item's popularity; raw co-purchase counts would rank the bestsellers next to everything. **User-user** compares rows instead. Item-item is usually preferred in shops: there are fewer items than users, item similarities change slowly, so they can be precomputed.

            ### Matrix factorisation
            Most of the matrix is empty. Factorisation assumes a few hidden tastes explain it: each user gets a vector `u` (say 32 numbers) and each item a vector `v`, and the predicted score is `u · v`. The vectors are learned by minimising error on the **observed** cells only, with regularisation, using SGD or alternating least squares. Filling blanks with 0 and running plain SVD would teach the model that every unseen item is disliked. The learned vectors are embeddings, the same idea as word embeddings.

            ### Cold start
            A new user has no row, a new item has no column, so collaborative methods have nothing to work with. Fixes: popularity (perhaps per city or age band), content features for new items, onboarding ("pick 3 genres"), and blending in collaborative scores as history grows.

            ### Explicit vs implicit feedback
            Ratings say like or dislike but are rare. Clicks, adds-to-cart, purchases and watch time are abundant, yet only positive: an unclicked item may simply never have been seen. Implicit models treat interactions as confidence, not ratings, and sample unseen items as weak negatives.

            ### Evaluation
            Hold out each user's **latest** interactions (a time-based split), recommend `k` items, and measure:
            ```python
            recommended = ["case", "charger", "earbuds", "novel", "stand"]
            bought_later = {"charger", "stand", "cable"}
            hits = sum(item in bought_later for item in recommended[:3])
            hits / 3                   # precision@3 = 0.33
            hits / len(bought_later)   # recall@3   = 0.33
            ```
            Ranking metrics such as NDCG also reward putting hits near the top. Offline numbers have blind spots: logs only contain items the old system chose to show, and a hit might be something the user was buying anyway. So the final check is an **online A/B test** on clicks, orders or watch time. Watch for popularity bias and filter bubbles too: a little diversity often helps.

            **Use it when** you must rank many items per user. Start with popularity, add item-item, then factorisation or a learned ranker once you have enough interaction data.
        """),
        interview=[
            card("What's the difference between content-based and collaborative filtering?",
                 "Content-based uses item features and recommends things similar to what the user liked. Collaborative filtering uses only the user-item interaction matrix: users who behaved alike, or items picked by the same users. Collaborative finds surprising links but needs history; content-based works for new items but stays narrow.",
                 twists=["Which of the two can recommend a product listed five minutes ago? Which can suggest a cookbook to someone who only bought cricket gear?",
                         "Your catalogue has rich text descriptions but almost no purchase history. Which approach do you start with?"]),
            card("What is the cold start problem and how do you handle it?",
                 "New users or items have no interactions, so collaborative methods can't score them. Use popularity (segmented by region or device), content features, onboarding questions, and blend collaborative scores in as history builds up.",
                 twists=["A music app user signs up and skips onboarding. What do you show in the first session, and what do you log to fix it by the third?"]),
            card("Explicit vs implicit feedback: what changes in how you model them?",
                 "Explicit ratings give positive and negative signal but are scarce. Implicit signals (clicks, buys, watch time) are plentiful but only positive, and missing doesn't mean dislike. So implicit models treat interactions as confidence and sample unseen items as weak negatives.",
                 twists=["A user never clicked a product that was never shown to them. Is that a negative example? What if it was shown 20 times?"],
                 trap=True),
            card("Explain matrix factorisation for recommendations.",
                 "Represent each user and item by a short vector of hidden factors, and predict interest as their dot product. Learn the vectors by minimising error on observed interactions only, with regularisation, using SGD or alternating least squares.",
                 twists=["Why is filling the missing ratings with 0 and running plain SVD a bad idea?",
                         "How would you find items similar to a given item once the factors are trained?"]),
            card("How do you evaluate a recommender?",
                 "Offline: hold out each user's later interactions and compute precision@k, recall@k or NDCG against them, always next to a popularity baseline. Online: A/B test on the business metric, such as click-through, orders or watch time, because offline data is biased by what the old system showed.",
                 twists=["Offline precision@10 rose from 0.21 to 0.26, but click-through fell in the A/B test. Give two reasons this happens.",
                         "Why is a random split of interactions a weaker offline test than holding out each user's latest ones?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np

                # purchase counts: rows = users, cols = bat, ball, gloves
                R = np.array([[5, 4, 0],
                              [4, 5, 1],
                              [1, 0, 5]])
                bat, ball, gloves = R.T
                cos = lambda u, v: u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
                print(round(float(cos(bat, ball)), 2), round(float(cos(bat, gloves)), 2))
            """, ["0.27 0.96", "40 9", "0.96 0.27", "0.96 0.96"], 2,
                    "Bat and ball were bought by the same users in similar amounts, so their columns point the same way. Gloves were bought mostly by a different user, so cosine is low. Item-item filtering would pair bat with ball."),
            predict(r"""
                recommended = ["kurta", "jeans", "sneakers", "watch", "belt"]
                bought = {"sneakers", "belt", "socks"}
                for k in (3, 5):
                    hits = sum(item in bought for item in recommended[:k])
                    print(k, round(hits / k, 2), round(hits / len(bought), 2))
            """, ["3 0.33 0.33\n5 0.67 0.4", "3 1 1\n5 2 2", "3 0.33 0.33\n5 0.33 0.67", "3 0.33 0.33\n5 0.4 0.67"], 3,
                    "Precision@k divides hits by k; recall@k divides by the number of relevant items. At k = 5 the belt adds a second hit, so precision rises to 2/5 and recall to 2/3."),
            scenario(
                "An e-commerce site's \"people also bought\" strip shows the same three items under almost every product: a phone charger, a USB cable and earphones. It ranks items by how many orders contain both products. What's going on?",
                ["The model has too few features; add product descriptions",
                 "Raw co-purchase counts favour bestsellers; normalise by each item's popularity (cosine or lift) before ranking",
                 "These three items are cold-start items, so the model can't score them",
                 "The strip needs user-user filtering instead of item-item"], 1,
                "Items that appear in many orders co-occur with everything. Dividing by popularity (cosine, lift) asks whether the pair is more common than chance. Cold start is the opposite problem: no history at all."),
            scenario(
                "Your new recommender lifts offline precision@10 on last month's held-out purchases from 0.21 to 0.26. In a two-week A/B test, click-through on the strip drops. What's the most likely explanation?",
                ["The A/B test is broken, because offline metrics are more reliable",
                 "Precision@10 should have been recall@10, which would have predicted the drop",
                 "Offline hits are often things users were buying anyway, and logs only contain what the old system showed; only the online test measures what the new list changes",
                 "Two weeks is too long for an A/B test; the novelty wore off"], 2,
                "Offline evaluation replays biased logs and rewards predicting purchases that would have happened without a recommendation. The online test measures the actual effect, so it wins when they disagree. Switching to recall wouldn't fix that bias."),
            fill(
                "A grocery app shows a popularity baseline but must skip items the user already ordered. Fill the blank so user `u2` gets the top 2 items they don't have.",
                """
                import pandas as pd

                orders = pd.DataFrame({"user": ["u1", "u1", "u2", "u3", "u3", "u4"],
                                       "item": ["tea", "rusk", "tea", "tea", "milk", "milk"]})
                popular = orders["item"].value_counts()
                already = set(orders.loc[orders["user"] == "u2", "item"])
                recs = [i for i in popular.index if i ____ already][:2]
                print(recs)
                """,
                ["in", "not in", "!=", "=="], 1,
                "`popular.index` is sorted by count (tea, milk, rusk). Keeping items `not in` the user's set drops tea. `!=` compares a string with a set, which is always unequal, so it filters nothing.",
                expect="['milk', 'rusk']",
            ),
            order(
                "Arrange the lines to find which item is most similar to item 0 (not counting itself) using cosine similarity, and print its index.",
                ["import numpy as np",
                 "R = np.array([[1, 1, 0], [1, 1, 1], [0, 1, 1]])",
                 "norms = np.linalg.norm(R, axis=0)",
                 "sim = (R.T @ R) / np.outer(norms, norms)",
                 "np.fill_diagonal(sim, 0)",
                 "print(int(sim[0].argmax()))"],
                "Build the matrix, take each item column's length, divide the co-occurrence matrix by the product of lengths, then zero the diagonal so an item can't recommend itself before picking the best match.",
                expect="1",
            ),
            review("An AI wrote this metric for the weekly recommender report. What's wrong?",
                   r"""
                   def precision_at_k(recommended, relevant, k):
                       top = recommended[:k]
                       hits = len(set(top) & set(relevant))
                       return hits / len(relevant)
                   """,
                   ["Line 2: it should take `recommended[-k:]`, the last k items",
                    "Line 3: converting to sets loses order, so hits are miscounted",
                    "Line 4: dividing by the number of relevant items gives recall@k; precision@k divides by k",
                    "Nothing is wrong"], 2,
                   "Precision@k asks what share of the k shown items were relevant, so the denominator is k. Order doesn't matter for counting hits inside the top k, so the sets are fine."),
            concept("A video app has 50 million users and 20,000 videos, and the catalogue changes slowly. Why do teams often precompute item-item similarities rather than user-user?",
                    ["User-user filtering can't use implicit feedback",
                     "Item-item filtering solves the new-user cold start",
                     "User-user similarity requires item features",
                     "Item similarities are fewer and more stable, so they can be computed offline and looked up fast"], 3,
                    "With far fewer items than users, the item-item table is smaller and changes slowly. A new user with no history still has nothing to look up, so item-item doesn't fix user cold start."),
            scenario(
                "A shopping app launches a new phone today. The item-item recommender never shows it under any product, even though it suits many users. Why, and what's the usual fix?",
                ["The phone is too expensive for the model to rank",
                 "New-item cold start: collaborative filtering needs interactions the phone doesn't have yet; use its features (brand, price band, specs) for content-based placement until history builds up",
                 "Item-item filtering only works for explicit ratings",
                 "The similarity matrix needs to be recomputed with more latent factors"], 1,
                "Collaborative filtering learns only from the user-item table, so an item with no rows is invisible. Content features describe it from day one. Many teams also reserve a few slots to show new items and collect clicks.",
            ),
            scenario(
                "You evaluate a recommender by hiding a random 20% of each user's purchases. Offline recall@10 is excellent, but the live strip performs poorly. A teammate notices the model often 'predicts' a phone case for users whose phone purchase came later. What went wrong?",
                ["Recall@10 was the wrong metric; use RMSE",
                 "The random split let the model learn from purchases that happened after the hidden ones; hold out each user's latest interactions instead",
                 "20% is too small a test set",
                 "The model needs implicit feedback instead of purchases"], 1,
                "In real use you only know the past. A random split mixes future purchases into training, so the model looks clever offline. A time-based holdout (train on earlier, test on later) mirrors what happens live.",
            ),
            predict(
                """
                import numpy as np
                u = np.array([2.0, -1.0])                  # one user's taste vector
                V = np.array([[1.0, 0.5], [0.2, 1.0], [0.9, -0.4]])   # three items
                scores = V @ u
                print(np.round(scores, 1).tolist(), np.argsort(-scores).tolist())
                """, ["[1.5, -0.6, 2.2] [2, 0, 1]", "[1.5, -0.6, 2.2] [1, 0, 2]", "[2.5, 1.2, 2.2] [0, 2, 1]", "[1.5, -0.6, 2.2] [0, 1, 2]"], 0,
                "In matrix factorisation, the predicted interest is the dot product of user and item vectors: 2 - 0.5, 0.4 - 1, 1.8 + 0.4. Sorting by the negative score gives the best first: item 2, then 0, then 1.",
            ),
        ],
        hook=hook(
            picture="A good kirana shopkeeper recommends three ways. To a stranger he points at what sells most. To a regular who buys brown bread he says try this multigrain, it's similar. And he says people who buy your brand of tea usually take this rusk too. For a stranger, only the first works: he knows nothing about them yet.",
            remember="Recommend by popularity, by similar items, or by what similar people chose. No history means fall back to popularity or content.",
        ),
        docs="https://developers.google.com/machine-learning/recommendation",
    ),

    # ------------------------------------------------------------------ time series
    topic(
        "ai-special-time-series", "Time series and forecasting", "interview", 2, 5, 25,
        covers=[
            "trend, seasonality and noise",
            "lag and rolling features built only from the past (shift before rolling)",
            "why random splits leak; time-based splits and walk-forward validation",
            "naive, seasonal naive and moving-average baselines",
            "ARIMA at the idea level: AR, differencing, MA; stationarity",
            "tree models with lag features, and why they can't extrapolate a trend",
            "forecast horizon: lags must exist at prediction time; recursive vs direct",
        ],
        brief=md(r"""
            - A series = **trend** (long drift) + **seasonality** (repeats: daily, weekly, yearly) + noise.
            - Turn it into a table with **lag features**: `y.shift(1)`, `y.shift(7)`, `y.shift(1).rolling(7).mean()`. Shift first, so a row never sees its own value.
            - Split by time: train on the past, test on the future. **Walk-forward** validation repeats this with a moving cutoff (`TimeSeriesSplit`).
            - Baselines first: **naive** (tomorrow = today), **seasonal naive** (= same day last week), moving average.
            - **ARIMA**: past values (AR) + differencing to remove trend (I) + past errors (MA).
            - Tree models with lags work well but can't predict beyond the range they saw. Model the change, not the level, when there's a trend.
            - **Horizon**: forecasting 7 days ahead means lag-1 doesn't exist yet. Use lags of at least the horizon, or forecast step by step.
            - **Trap:** a rolling mean without `shift` includes the target itself.
        """),
        deep=md(r"""
            Ordinary ML assumes rows are independent. In a time series, each value depends on the ones before it, and you always predict the future from the past. Everything below follows from that.

            ### What's inside a series
            Daily orders at a restaurant might rise 2% a month (**trend**), spike every Friday and Saturday (**weekly seasonality**), jump at Diwali (**holiday effect**), and wobble randomly (**noise**). Plot it first: the pattern decides your baseline and features.

            ### From series to table
            To use a regular model, make each row "what we knew before this moment" and the target "what happened":
            ```python
            import pandas as pd
            s = pd.Series([120, 135, 150, 128, 140, 160, 175, 150],
                          index=pd.date_range("2026-03-02", periods=8, freq="D"))
            df = pd.DataFrame({"y": s})
            df["lag1"] = df["y"].shift(1)
            df["roll3"] = df["y"].shift(1).rolling(3).mean()
            print(df.tail(3))
            #               y   lag1       roll3
            # 2026-03-07  160  140.0  139.333333
            # 2026-03-08  175  160.0  142.666667
            # 2026-03-09  150  175.0  158.333333
            ```
            `shift(1)` moves values down one row, so each row sees yesterday. Without the shift, `rolling(3).mean()` on 9 March would average in 9 March itself: the answer hides in the feature. Add calendar features too: day of week, month, holiday flags, payday.

            ### Splitting without leaking
            A random split puts Tuesday in test and Monday and Wednesday in training. Interpolating between neighbours is far easier than forecasting, so the score looks great and collapses in production. Always cut by time. **Walk-forward validation** does it several times: train on weeks 1-8, test week 9; train on 1-9, test 10; and so on. scikit-learn's `TimeSeriesSplit` produces these folds. Fit scalers and encoders inside each fold too.

            ### Baselines
            ```python
            import numpy as np
            week1 = np.array([50, 52, 55, 53, 60, 90, 95])   # Mon..Sun
            week2 = np.array([54, 55, 58, 57, 63, 94, 99])   # what really happened
            naive = np.full(7, week1[-1])                    # repeat last Sunday
            print(np.abs(week2 - naive).mean().round(1))     # 27.6
            print(np.abs(week2 - week1).mean().round(1))     # 3.6  seasonal naive
            ```
            With strong weekly seasonality, "same day last week" is hard to beat. Report your model's error next to these numbers; a deep model that loses to seasonal naive isn't ready.

            ### ARIMA in one paragraph
            **AR** (autoregressive): predict from the last `p` values. **I** (integrated): difference the series `d` times (`y[t] - y[t-1]`) to remove trend, aiming for **stationarity**, meaning a stable mean and variance over time. **MA** (moving average): correct using the last `q` forecast errors. ARIMA(1,1,1) uses one lag, one difference, one error term; SARIMA adds seasonal terms. It shines on one smooth series with little extra data; it's weaker with many related series and many external features.

            ### Trees with lag features
            Gradient boosting on lags, rolling stats and calendar features wins many real forecasting tasks, especially across thousands of stores or products at once. One limit: a tree predicts averages of training targets, so it can never forecast above the highest value it saw. For a trending series, predict the **change** (difference or ratio to last week) and add it back, or remove the trend first.

            ### The horizon
            If the forecast is made Sunday night for next Saturday, the freshest value you'll have is Sunday's. A `lag1` feature for Saturday would need Friday's number, which doesn't exist yet. Either use only lags of at least the horizon (lag 7, lag 14), train one model per horizon (**direct**), or feed each prediction back in as the next input (**recursive**), which lets errors pile up.

            **Use it when** the target is ordered in time: demand, sales, traffic, prices, sensor readings. Split by time, beat seasonal naive, and check every feature exists at forecast time.
        """),
        interview=[
            card("Why can't you use a random train/test split for time series, and what do you use instead?",
                 "A random split lets the model train on days after the test days, so it interpolates instead of forecasting and the score is too optimistic. Split by time, and use walk-forward validation (`TimeSeriesSplit`) to get several train-on-past, test-on-next folds.",
                 twists=["Does `KFold(shuffle=False)` fix the problem? Which fold still trains on the future?",
                         "Your model's R² is 0.97 on a shuffled split and 0.55 on a date cutoff. Which number goes in the report?"],
                 trap=True),
            card("What baselines do you build before any forecasting model?",
                 "Naive (next value = last value), seasonal naive (= the value one season ago, like the same weekday last week) and a moving average. They're free, and a real model has to beat them on the same walk-forward folds.",
                 twists=["Your LSTM gets MAE 12 and 'same as last week' gets MAE 11. What do you conclude?"]),
            card("Explain ARIMA in plain words.",
                 "AR predicts from recent values, I differences the series to remove trend so it's stationary, and MA corrects using recent forecast errors. The three numbers (p, d, q) say how many lags, how many differences and how many error terms.",
                 twists=["What does one round of differencing do to a series with a straight-line upward trend?",
                         "What does stationary mean, and why does ARIMA want it?"]),
            card("Can a random forest or gradient boosting model forecast a time series?",
                 "Yes, after turning it into a table of lag, rolling and calendar features, and it's often strong. But trees can't extrapolate: they never predict outside the range of training targets, so for a trending series you predict differences or ratios instead of the raw level.",
                 twists=["Sales grew every month for three years. What does a forest trained on raw monthly sales predict for next month?"],
                 trap=True),
            card("What is the forecast horizon, and how does it affect your features?",
                 "It's how far ahead you predict. Every feature must be known at forecast time, so for a 7-day-ahead forecast you can't use lag 1; use lags of at least 7, train a separate model per horizon (direct), or feed predictions back in step by step (recursive).",
                 twists=["Your day-ahead electricity model uses last hour's demand. Why does it look brilliant in validation and fail live?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd

                y = pd.Series([10, 12, 15, 11, 14])
                print(y.shift(1).tolist())
                print(y.shift(1).rolling(2).mean().tolist())
            """, ["[12.0, 15.0, 11.0, 14.0, nan]\n[13.5, 13.0, 12.5, nan, nan]",
                  "[nan, 10.0, 12.0, 15.0, 11.0]\n[nan, 11.0, 13.5, 13.0, 12.5]",
                  "[nan, 10.0, 12.0, 15.0, 11.0]\n[nan, nan, 11.0, 13.5, 13.0]",
                  "[10, 12, 15, 11, 14]\n[11.0, 13.5, 13.0, 12.5, 14.0]"], 2,
                    "`shift(1)` moves each value down one row. Rolling over the shifted series averages the two days before each row, so row 2 gets (10 + 12) / 2 and never sees its own value."),
            predict(r"""
                import numpy as np

                # daily cups sold at a college canteen, Mon..Sun
                this_week = np.array([300, 310, 305, 320, 290, 80, 60])
                next_week = np.array([305, 315, 300, 330, 295, 85, 70])
                naive = np.full(7, this_week[-1])
                print(np.abs(next_week - naive).mean().round(1), np.abs(next_week - this_week).mean().round(1))
            """, ["6.4 182.9", "182.9 6.4", "245.0 6.4", "182.9 0.0"], 1,
                    "Repeating Sunday's 60 for the whole week misses every weekday by about 240 cups. 'Same day last week' tracks the weekly cycle and misses by about 6 cups on average."),
            scenario(
                "You forecast tomorrow's hourly electricity demand for a city utility, and the forecast is issued at 6 p.m. the day before. Your gradient boosting model's top feature is `demand_lag_1h`, and validation MAE is tiny. In live use it's much worse. What's wrong?",
                ["The model is overfitting; add more trees and lower the learning rate",
                 "At 6 p.m. you don't know demand one hour before tomorrow's hours; use only features known then, like same hour yesterday and last week, weather forecasts and holiday flags",
                 "Electricity demand is random, so no model can beat the average",
                 "MAE is the wrong metric; switch to RMSE and the gap will close"], 1,
                "Validation filled `demand_lag_1h` with real values that won't exist at forecast time, so the model leaned on information it can't have. Features must match the horizon. Changing the metric or tuning doesn't remove a leak."),
            scenario(
                "A random forest trained on three years of monthly sales for a fast-growing D2C skincare brand (target = raw monthly sales) forecasts next quarter as roughly flat at the best month it has seen, while sales keep climbing. What's happening and what's the fix?",
                ["Trees can't predict above the targets they trained on; predict month-on-month change (or growth rate) and add it back, or remove the trend first",
                 "The forest has too few trees; raise `n_estimators` to 2000",
                 "Monthly data is too coarse; resample to daily",
                 "The lag features need standard scaling before a forest can use them"], 0,
                "A tree's prediction is an average of training targets in a leaf, so it is capped by the largest one. Modelling the change keeps targets in a familiar range. Trees don't need scaling, and more trees don't lift the cap."),
            fill(
                "Build a feature that holds yesterday's sales for each day. Fill the blank.",
                """
                import pandas as pd

                sales = pd.Series([200, 220, 250, 240])
                features = pd.DataFrame({"yesterday": sales.____, "target": sales})
                print(features.iloc[2].tolist())
                """,
                ["shift(-1)", "shift(1)", "diff(1)", "rolling(2).mean()"], 1,
                "`shift(1)` puts day 1's 220 next to day 2's target 250. `shift(-1)` pulls tomorrow's value in, a direct leak of the future.",
                expect="[220.0, 250.0]",
            ),
            order(
                "Arrange the lines to run a walk-forward check of the naive forecast: at each step, train only on the past and print the step, the forecast and the actual value.",
                ["y = [10, 12, 13, 15, 16, 18]",
                 "for t in range(3, len(y)):",
                 "    history = y[:t]",
                 "    forecast = history[-1]",
                 "    print(t, forecast, y[t])"],
                "Each step sees only values before `t`, forecasts from them, then compares with what happened at `t`. That moving cutoff is walk-forward validation.",
                expect="3 13 15\n4 15 16\n5 16 18",
            ),
            review("An AI wrote this to train a daily demand model for a cloud kitchen. What's wrong?",
                   r"""
                   df = pd.read_csv("daily_demand.csv", parse_dates=["date"]).sort_values("date")
                   df["lag_1"] = df["demand"].shift(1)
                   df["lag_7"] = df["demand"].shift(7)
                   df = df.dropna()
                   X, y = df[["lag_1", "lag_7", "temp"]], df["demand"]
                   X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
                   model.fit(X_tr, y_tr)
                   print(model.score(X_te, y_te))
                   """,
                   ["Line 3: a 7-day lag reaches into the future",
                    "Line 6: the shuffled split trains on days after the test days; cut by date or use TimeSeriesSplit",
                    "Line 4: dropping the first 7 rows biases the model",
                    "Nothing is wrong"], 1,
                   "The lags themselves are fine: they look backwards after sorting by date. The leak is the split: test days sit between training days, so the score overstates real forecasting skill."),
            concept("In ARIMA(2, 1, 0), what does the 1 mean?",
                    ["One past forecast error is used",
                     "The forecast is one step ahead",
                     "One seasonal cycle is removed",
                     "The series is differenced once before modelling"], 3,
                    "The order is (p, d, q): 2 autoregressive lags, d = 1 difference, and 0 moving-average error terms. Seasonality needs the separate seasonal part of SARIMA."),
            scenario(
                "A grocery demand model was accurate for months. In the week after a big festival sale, its errors tripled, then slowly recovered. The model uses lags and day-of-week only. What's the best fix?",
                ["Retrain daily with a deeper model",
                 "Add event features (festival and sale flags, days to the event) and compare against the same period last year",
                 "Drop the festival weeks from the data and forget them",
                 "Switch to a random train/test split to get more festival rows into training"], 1,
                "Nothing in the features told the model a sale was coming, and lags only echo last week. Calendar and event flags let it learn the spike and the dip after. Dropping those weeks hides the problem, and a random split leaks the future.",
            ),
            scenario(
                "For hourly metro ridership, your LSTM's MAE is 410 riders. 'Same hour last week' (seasonal naive) gets 380. A teammate wants to ship the LSTM because it's more advanced. What do you say?",
                ["Ship it; neural nets improve with time in production",
                 "Don't ship yet. It loses to a one-line baseline, so it adds cost without value",
                 "Average both and ship the blend without checking",
                 "MAE is the wrong metric for neural nets"], 1,
                "Seasonal naive is free and strong when the weekly pattern dominates. A model that can't beat it isn't ready, however fancy. Report every model next to the baselines.",
            ),
            fill(
                "You want cross-validation folds that always train on the past and test on the future. Fill the blank so the check prints True.",
                """
                import numpy as np
                from sklearn.model_selection import KFold, ShuffleSplit, TimeSeriesSplit
                X = np.arange(12).reshape(-1, 1)
                cv = ____(n_splits=3)
                print(all(tr.max() < te.min() for tr, te in cv.split(X)))
                """,
                ["TimeSeriesSplit", "KFold", "ShuffleSplit"], 0,
                "TimeSeriesSplit grows the training window forward and always tests on the rows right after it. KFold without shuffling still trains on rows after its first test fold, and ShuffleSplit mixes everything.",
                expect="True",
            ),
        ],
        hook=hook(
            picture="A milk vendor plans tomorrow's stock. He looks at yesterday's sales, at the same day last week (Sundays are always busier), and at whether the colony has been growing. He never uses next week's sales to plan, because he doesn't have them. A forecast that peeks at the future only works on paper.",
            remember="Use only the past: lag features, time-based splits, and beat 'same as last week' first.",
        ),
        docs="https://scikit-learn.org/stable/modules/cross_validation.html#time-series-split",
    ),

    # ------------------------------------------------------------------ anomaly detection
    topic(
        "ai-special-anomaly", "Anomaly and fraud detection", "interview", 2, 5, 25,
        covers=[
            "z-score and IQR rules, and how big outliers mask themselves in a z-score",
            "isolation forest: anomalies are isolated in fewer random splits",
            "one-class models (One-Class SVM, LOF) trained on normal data",
            "autoencoder idea: high reconstruction error means unusual",
            "extreme class imbalance: accuracy is useless, labels are scarce and late",
            "precision at the alert budget (top-k)",
            "human review loops, feedback labels and adapting fraudsters",
        ],
        brief=md(r"""
            - An anomaly is a point far from normal. With no labels, you model "normal" and flag what doesn't fit.
            - **z-score**: `(x - mean) / std`, flag `|z| > 3`. Extreme values inflate the std and can hide themselves. **IQR** (`> Q3 + 1.5·IQR`) or median-based scores are more robust.
            - **Isolation forest**: random splits isolate rare, odd points in few steps. Fast, no distances, works on many features.
            - **One-class** models (One-Class SVM, LOF with `novelty=True`) learn the shape of normal data.
            - **Autoencoder**: trained on normal rows; a high reconstruction error means unusual.
            - Fraud may be 0.1% of rows: a model that flags nothing is 99.9% accurate. Use **precision at the alert budget**, recall and PR-AUC.
            - Analysts' decisions become labels; fraudsters adapt, so retrain and monitor.
            - **Trap:** oversampling or computing statistics before the train/test split.
        """),
        deep=md(r"""
            Most anomaly problems look the same: millions of normal events, a handful of bad ones, few labels, and a team that can check only so many alerts a day.

            ### Simple statistical rules
            ```python
            import numpy as np
            amounts = np.array([420, 380, 510, 450, 400, 470, 39000, 41000])
            z = (amounts - amounts.mean()) / amounts.std()
            print(z.round(2))   # [-0.58 -0.58 -0.57 -0.58 -0.58 -0.58  1.67  1.79]
            ```
            Both huge payments get `|z| < 3`, so nothing is flagged. The outliers pulled the mean up and blew up the std: this is **masking**. Robust versions use the median and the spread of the middle:
            ```python
            q1, q3 = np.percentile(amounts, [25, 75])   # 415.0, 10132.5
            amounts[amounts > q3 + 1.5 * (q3 - q1)]     # array([39000, 41000])
            med = np.median(amounts)                    # 460.0
            mad = np.median(np.abs(amounts - med))      # 55.0, median absolute deviation
            ```
            A robust score `(x - med) / (1.4826 * mad)` puts the two big payments near 470 and 500. These rules work per feature; real fraud is often normal on every feature alone and odd only in combination (a normal amount, at 3 a.m., from a new device, in a new city).

            ### Isolation forest
            Build trees by picking a random feature and a random split value between its min and max, again and again. A typical point sits in a crowd and needs many splits to be separated; an odd point gets cut off in a few. The average depth at which a point is isolated becomes its score. It's fast, needs no distance calculations, and handles many features. In scikit-learn, `IsolationForest(contamination=0.01)` returns -1 for anomalies from `predict`; `score_samples` gives a continuous score you can rank by.

            ### One-class models
            Train only on normal data and learn its boundary. **One-Class SVM** draws a flexible boundary around normal points (`nu` caps the share of training points left outside). **Local Outlier Factor** compares each point's local density with its neighbours'; use `novelty=True` to score new rows. Both need scaled features and get slow on large data.

            ### Autoencoders
            A neural network squeezes each row through a narrow middle layer and rebuilds it. Trained on normal transactions, it learns to rebuild normal patterns well. A fraud row it never saw comes back badly, so **reconstruction error** is the anomaly score. If the training data contains lots of fraud, it learns to rebuild that too.

            ### When you do have labels
            Supervised models (gradient boosting is common) beat unsupervised ones once you have enough confirmed cases. Many systems combine them: rules for known patterns, a supervised model, and an anomaly score as one more feature for new patterns.

            ### Measuring at the alert budget
            With 0.1% fraud, accuracy is meaningless. The real constraint is review capacity: if analysts can check 300 cases a day, what matters is how many of the top 300 are real.
            ```python
            scores = np.array([0.91, 0.15, 0.78, 0.66, 0.05, 0.88, 0.40, 0.72])
            fraud  = np.array([1,    0,    0,    1,    0,    1,    0,    0])
            top = np.argsort(-scores)[:3]   # the 3 highest scores
            fraud[top].mean()               # 0.667: precision at a budget of 3
            fraud[top].sum() / fraud.sum()  # 0.667: share of all fraud caught
            ```
            Report precision and recall at the budget, plus PR-AUC to compare models overall.

            ### The human loop
            Alerts go to analysts; their decisions and customer disputes become labels for the next model. Two catches. Labels arrive late (a chargeback can take weeks), so recent "clean" rows may not be clean yet. And you only learn the truth about cases you looked at, which biases the next training set. Fraudsters also change tactics, so monitor alert precision weekly and retrain often.

            **Use it when** bad events are rare, costly and partly unknown: payments, logins, insurance claims, server metrics, machine sensors. Start with robust rules and an isolation forest, then move to supervised models as reviewed labels pile up.
        """),
        interview=[
            card("How would you detect anomalies when you have no labels?",
                 "Model what normal looks like and score distance from it: robust statistics (IQR, median and MAD) per feature, then multivariate methods like isolation forest, LOF or One-Class SVM, or an autoencoder's reconstruction error. Have experts review the top-scored cases to create labels.",
                 twists=["Which of these needs no distance computation at all: k-NN distance, LOF, isolation forest?"]),
            card("Fraud is 0.2% of transactions. Why is accuracy a bad metric, and what do you use?",
                 "Flagging nothing scores 99.8% accuracy. Use precision and recall at the number of alerts the team can review, and PR-AUC to compare models, because they focus on the rare class.",
                 twists=["Your model has 99.8% accuracy and 0 recall. What did it learn?",
                         "Why is ROC-AUC often misleadingly high on such data while PR-AUC is not?"],
                 trap=True),
            card("Explain how an isolation forest works.",
                 "It builds random trees by choosing a random feature and a random split value. Rare, unusual points get separated in few splits, so a short average path length means a high anomaly score.",
                 twists=["Why does a point in the middle of a dense cluster need many splits to isolate?"]),
            card("How does an autoencoder detect anomalies?",
                 "Train it to rebuild normal data through a narrow bottleneck. It reconstructs normal rows well and unfamiliar rows badly, so reconstruction error works as an anomaly score with a threshold picked on validation data.",
                 twists=["What happens if 10% of the autoencoder's training data is fraud?"]),
            card("Why can a z-score rule miss obvious outliers?",
                 "Mean and standard deviation are themselves pulled by the outliers, so extreme points inflate the std and end up with modest z-scores (masking). The IQR rule or a median/MAD score resists this.",
                 twists=["Two payments of ₹40,000 among six of about ₹450: roughly what z-score does each get?"],
                 trap=True),
            card("Your fraud model is trained on cases analysts reviewed. What biases does that create?",
                 "Labels exist only for alerted cases, so the model learns the old system's blind spots, and recent unlabelled rows are treated as clean though chargebacks haven't arrived. Keep a small random review sample and wait for labels to mature before training on a period.",
                 twists=["Why might a model retrained every week get gradually worse at catching new fraud patterns?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np

                # API response times in ms; two requests hung
                ms = np.array([120, 135, 128, 140, 131, 125, 9800, 10400])
                z = (ms - ms.mean()) / ms.std()
                print(int((np.abs(z) > 3).sum()))
            """, ["2", "1", "8", "0"], 3,
                    "The two hung requests drag the mean up and inflate the std so much that their own z-scores stay below 3. That's masking; an IQR or median-based rule would catch both."),
            predict(r"""
                import numpy as np

                scores = np.array([0.91, 0.15, 0.78, 0.66, 0.05, 0.88, 0.40, 0.72])
                fraud = np.array([1, 0, 0, 1, 0, 1, 0, 0])
                for budget in (2, 4):
                    top = np.argsort(-scores)[:budget]
                    print(budget, fraud[top].sum() / budget)
            """, ["2 0.5\n4 1.0", "2 1.0\n4 0.5", "2 1.0\n4 0.75", "2 2\n4 2"], 1,
                    "The two highest scores (0.91, 0.88) are both fraud. Widening to four adds 0.78 and 0.72, both genuine, so precision at that budget drops to 2/4."),
            scenario(
                "A bank's fraud model scores every card transaction. The fraud ops team can review 300 alerts a day out of about 2 million transactions. A manager asks you to pick the model with the best accuracy. What do you compare instead?",
                ["F1 score at the default 0.5 threshold",
                 "Accuracy, but on a balanced 50/50 sample of fraud and normal rows",
                 "Precision among each day's top 300 alerts, and the share of all fraud those alerts catch",
                 "Training loss, because it uses every transaction"], 2,
                "The team acts only on the top 300, so the useful question is how many of those are real fraud and how much fraud they cover. A 0.5 threshold might flag 20 or 20,000 cases a day; balanced-sample accuracy hides the real 1-in-1000 base rate."),
            scenario(
                "Card fraud labels arrive when customers dispute charges, often 30-60 days later. A pipeline retrains every month on all transactions up to yesterday, labelling everything without a dispute as legitimate. New-fraud recall keeps slipping. What's the most likely cause?",
                ["The model needs more trees to keep up",
                 "Recent fraud hasn't been disputed yet, so it's trained as legitimate; only train on periods whose labels have matured",
                 "Monthly retraining is too often and causes overfitting",
                 "Disputes are noisy, so labels should be ignored and an unsupervised model used"], 1,
                "The newest rows, which carry the newest fraud patterns, are mislabelled as clean, so the model learns those patterns are fine. Leave a label-maturity gap before the training cutoff."),
            fill(
                "Your fraud team can review 2 alerts this hour. Fill the blank so `alerts` holds the row numbers of the 2 highest-scoring transactions, highest first.",
                """
                import numpy as np

                scores = np.array([0.20, 0.95, 0.40, 0.85, 0.10, 0.60])
                budget = 2
                alerts = ____
                print(alerts.tolist())
                """,
                ["np.argsort(scores)[:budget]", "np.sort(scores)[-budget:]", "np.argsort(-scores)[:budget]", "np.where(scores > 0.5)[0]"], 2,
                "Sorting the negated scores puts the highest first, and `argsort` gives row numbers, not values. `np.sort` returns scores, and the 0.5 threshold ignores the budget and returns three rows.",
                expect="[1, 3]",
            ),
            order(
                "Arrange the lines to flag sensor readings above the IQR upper fence.",
                ["import numpy as np",
                 "x = np.array([12, 14, 13, 15, 14, 60])",
                 "q1, q3 = np.percentile(x, [25, 75])",
                 "iqr = q3 - q1",
                 "upper = q3 + 1.5 * iqr",
                 "print(x[x > upper].tolist())"],
                "Quartiles come from the data, the IQR from the quartiles, and the fence from Q3 and the IQR. The fence is 17.0 here, so only 60 is flagged.",
                expect="[60]",
            ),
            review("An AI wrote this to train a fraud classifier on very imbalanced data. What's wrong?",
                   r"""
                   fraud = df[df["is_fraud"] == 1]
                   df_bal = pd.concat([df] + [fraud] * 50)          # oversample fraud 50x
                   X = df_bal.drop(columns="is_fraud")
                   y = df_bal["is_fraud"]
                   X_tr, X_te, y_tr, y_te = train_test_split(X, y, stratify=y, random_state=0)
                   model.fit(X_tr, y_tr)
                   print("fraud recall:", recall_score(y_te, model.predict(X_te)))
                   """,
                   ["Line 5: `stratify` should not be used on imbalanced data",
                    "Line 2: oversampling before the split puts copies of the same fraud rows in train and test, so recall is inflated",
                    "Line 7: recall is the wrong metric for fraud",
                    "Nothing is wrong"], 1,
                   "The test set now contains exact copies of training frauds and an unrealistic fraud rate. Split first on the original data, then oversample (or use class weights) on the training part only."),
            concept("Why does an isolation forest give unusual points a high anomaly score?",
                    ["It measures their distance to the nearest cluster centre",
                     "It trains a classifier on labelled anomalies",
                     "Random splits separate them from the rest in fewer steps, so their average path length is short",
                     "It rebuilds each point and measures the reconstruction error"], 2,
                    "Isolation forest needs no labels or distances; isolation depth is the score. Distance to centres is a clustering idea, and reconstruction error is the autoencoder approach."),
            scenario(
                "Three months after your fraud model went live, alerts dropped by half but fraud losses rose. Investigators see many small UPI payments just under the old risk limits. What's happening?",
                ["The model has a bug; roll back to last version",
                 "Fraudsters adapted to the model. Feed reviewers' new labels back in, retrain often, and add an unsupervised detector for new patterns",
                 "Fewer alerts means the model is working better",
                 "Increase the alert budget and change nothing else"], 1,
                "Fraud is an adversarial problem: once a pattern is blocked, attackers change it. Fresh feedback labels and frequent retraining keep up, and anomaly scores can catch new patterns that labels haven't covered yet.",
            ),
            scenario(
                "A new payments product has zero fraud labels yet. Risk wants a list of the strangest merchants to review this week. What's a sensible start?",
                ["Wait six months until enough labelled fraud exists",
                 "Train an isolation forest (or LOF) on merchant behaviour features, send the top-scored few to reviewers, and keep their verdicts as labels",
                 "Train a classifier with every merchant labelled 0",
                 "Flag merchants whose transaction count is above the mean"], 1,
                "With no labels, unsupervised scores rank what looks unusual. A small top-k fits the review budget, and the reviewers' answers become the first labels for a supervised model later. Labelling all as 0 teaches nothing.",
            ),
            predict(
                """
                import numpy as np
                from sklearn.decomposition import PCA
                normal = np.array([[i, 2 * i] for i in range(10)], dtype=float)
                pca = PCA(n_components=1).fit(normal)
                new = np.array([[3.0, 6.0], [5.0, -5.0]])
                recon = pca.inverse_transform(pca.transform(new))
                print(np.round(np.linalg.norm(new - recon, axis=1), 1).tolist())
                """, ["[0.0, 6.7]", "[6.7, 0.0]", "[0.0, 0.0]", "[3.0, 5.0]"], 0,
                "This is the autoencoder idea with a straight line as the 'network': learn to compress normal data, then rebuild. A point that follows the normal pattern rebuilds perfectly; one that breaks it rebuilds badly, so its reconstruction error is high.",
            ),
        ],
        hook=hook(
            picture="Your bank texts you when your card pays ₹80,000 at 3 a.m. in a city you've never visited. Nobody wrote a rule for that exact case; the system knows your usual pattern and flags what sits far from it. Some alerts are false, you were just travelling, so a person or you confirms before anything is blocked.",
            remember="Anomaly means far from normal. Judge a detector by how many real cases fill the alerts you can afford to check.",
        ),
        docs="https://scikit-learn.org/stable/modules/outlier_detection.html",
    ),

    # ------------------------------------------------------------------ association rules
    topic(
        "ai-special-association-rules", "Association rules and market-basket analysis", "mastery", 1, 4, 20,
        covers=[
            "transactions as itemsets and rules A → B",
            "support: how often the itemset appears",
            "confidence: P(B | A), and why it is not symmetric",
            "lift: confidence ÷ support(B); above 1, equal to 1, below 1",
            "Apriori: every subset of a frequent itemset is frequent, so prune early",
            "where it's used: shelf layout, bundles, 'frequently bought together', click paths",
            "why exams love it, and its weaknesses (rare items, rule explosion, no causality)",
        ],
        brief=md(r"""
            - Data: a list of baskets (bills). A rule `{bread} → {butter}` says baskets with bread tend to have butter.
            - **Support** of an itemset = share of baskets containing all of it.
            - **Confidence** of `A → B` = `support(A and B) / support(A)`, the chance of B given A. Not symmetric.
            - **Lift** = `confidence / support(B)`. Above 1: A really raises the chance of B. 1: independent. Below 1: they avoid each other. Lift is symmetric.
            - **Apriori**: if an itemset is rare, every bigger set containing it is rarer, so prune it. Count singles, then pairs of frequent singles, and so on.
            - Used for shelf layout, combo offers, "frequently bought together".
            - **Trap:** a high-confidence rule into a very popular item (milk, bread) can have lift below 1.
        """),
        deep=md(r"""
            Market-basket analysis mines bills for items that go together. No labels, no model weights: just counting, which is why it's easy to compute by hand and appears in so many exams.

            ### The three numbers
            Take 10 bills from a college canteen, one row per bill:
            ```python
            import pandas as pd
            bills = pd.DataFrame({
                "samosa": [1, 1, 1, 0, 1, 1, 0, 1, 0, 1],
                "chai":   [1, 1, 0, 1, 1, 1, 1, 1, 1, 1],
                "cold_drink": [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
            })
            s_samosa = bills["samosa"].mean()                    # 0.7
            s_chai = bills["chai"].mean()                        # 0.9
            s_both = (bills["samosa"] & bills["chai"]).mean()    # 0.6
            conf = s_both / s_samosa                             # 0.857  samosa -> chai
            lift = conf / s_chai                                 # 0.952
            ```
            86% of samosa buyers take chai, which sounds like a strong rule. But 90% of all customers take chai anyway, so samosa buyers are slightly *less* likely to: lift 0.95. Confidence alone would have fooled you.

            - **Support** says how common something is. It filters out rules seen in 3 bills out of 50,000.
            - **Confidence** is a conditional probability, `P(B | A)`. Swapping sides changes it: `chai → samosa` is `0.6 / 0.9 = 0.67`.
            - **Lift** compares the pair with what independence would predict: `support(A and B) / (support(A) * support(B))`. It's the same in both directions. Lift 2 means the pair occurs twice as often as chance.

            ### Apriori
            A shop with 5,000 products has about 12.5 million pairs and far more triples; you can't count them all. Apriori uses one fact: if `{chai, samosa}` appears in fewer than the minimum share of bills, any set containing it appears in even fewer. So:
            1. Count single items; keep those with support at least `min_support`.
            2. Build candidate pairs only from kept singles; count; keep frequent pairs.
            3. Build triples only from frequent pairs whose every sub-pair is frequent; repeat until nothing survives.
            4. From the frequent itemsets, generate rules and keep those above a confidence or lift cutoff.

            It needs one pass over the data per level. **FP-Growth** finds the same frequent itemsets by first compressing the transactions into a prefix tree, avoiding candidate generation; it's usually faster on large data. Both are in the `mlxtend` library (`apriori`, `fpgrowth`, `association_rules`).

            ### Where it's used
            Shelf and menu placement, combo deals and bundles, cross-sell strips on small sites, coupon design, website click paths (people who visit pricing then visit docs), and co-occurrence in medical or log data. It's transparent: a store manager can read every rule.

            ### Why it's weak
            - **Rare items** need a low `min_support`, which explodes the number of rules and lets noise through: a lift of 30 from three bills means little.
            - **Thousands of rules** come out; someone has to filter and test them.
            - **No personalisation**: the same rule for every customer. Recommenders do better once you have user history.
            - **Correlation, not cause**: placing items together may not change behaviour. Test with an experiment.
            - It ignores quantities, prices, time and order within a session.

            **Use it when** you need readable "X goes with Y" patterns from transaction data for layout, bundles or a quick cross-sell baseline. For per-user recommendations, use the methods in the recommender topic.
        """),
        interview=[
            card("Define support, confidence and lift for a rule A → B.",
                 "Support is the share of transactions containing both A and B. Confidence is support(A and B) / support(A), the probability of B given A. Lift is confidence / support(B): above 1 means A makes B more likely than usual, 1 means independent, below 1 means less likely.",
                 twists=["A rule has 90% confidence. Can it still be useless? When?",
                         "Which of the three is the same for A → B and B → A?"],
                 trap=True),
            card("What is the Apriori principle and why does it matter?",
                 "Every subset of a frequent itemset must itself be frequent, so if an itemset is infrequent, all its supersets are too. Apriori uses this to prune candidates level by level instead of counting every combination.",
                 twists=["`{milk, bread}` has support 0.02 and `min_support` is 0.05. Do you need to count `{milk, bread, eggs}`?"]),
            card("How does FP-Growth differ from Apriori?",
                 "It builds a compact prefix tree of the transactions in two passes and mines frequent itemsets from it, without generating and counting candidate sets level by level. It finds the same itemsets and is usually faster on large or dense data.",
                 twists=["Do Apriori and FP-Growth return different frequent itemsets for the same min support?"]),
            card("When would you use association rules instead of a recommender system?",
                 "When you want readable, store-wide patterns from transactions without user identity: shelf layout, bundles, menu design, a quick cross-sell baseline. With user histories and a goal of per-user ranking, collaborative filtering or a learned ranker does better.",
                 twists=["What do association rules ignore that a sequence model or recommender would use?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd

                bills = pd.DataFrame({
                    "chips": [1, 1, 0, 1, 1, 0, 1, 0, 1, 1],
                    "cola":  [1, 1, 0, 1, 0, 0, 1, 0, 1, 0],
                })
                both = (bills["chips"] & bills["cola"]).mean()
                confidence = both / bills["chips"].mean()
                lift = confidence / bills["cola"].mean()
                print(both, round(confidence, 2), round(lift, 2))
            """, ["0.5 1.0 2.0", "0.5 0.71 1.0", "0.5 0.71 1.43", "0.7 0.71 1.43"], 2,
                    "Both appear in 5 of 10 bills. Chips are in 7, so `chips → cola` has confidence 5/7. Cola alone is in half the bills, so lift is 0.71 / 0.5: chips buyers take cola about 1.4 times as often as usual."),
            predict(r"""
                n = 1000
                a, b, ab = 200, 400, 120   # bills with A, with B, with both
                print(ab / a, ab / b, ab * n / (a * b))
            """, ["0.3 0.6 1.5", "0.6 0.3 0.75", "0.6 0.6 1.5", "0.6 0.3 1.5"], 3,
                    "Confidence A → B is 120/200 and B → A is 120/400, so confidence depends on direction. Lift is support(AB) / (support(A) · support(B)) = 0.12 / (0.2 · 0.4) = 1.5 either way."),
            scenario(
                "A grocery app's \"frequently bought together\" box ranks rules by confidence. The top rule is `{potato chips} → {milk}` at 62% confidence, and almost every product page now suggests milk. Milk is in 65% of all orders. What's wrong?",
                ["Nothing: 62% is high confidence, so the suggestion is useful",
                 "The rule's lift is about 0.95, so chips buyers are no more likely than anyone to buy milk; rank by lift with a minimum support",
                 "Confidence should be computed as milk → chips instead",
                 "The support is too high, so the rule should be dropped"], 1,
                "Confidence into a very popular item is high almost by default. Lift = 0.62 / 0.65 ≈ 0.95 shows there's no pull. Flipping the direction gives a different number but doesn't fix the ranking problem."),
            scenario(
                "Mining a month of 7,500 orders at a gift shop finds `{saffron, rose water} → {silver leaf}` with lift 18 and support 0.0004. The marketing team wants a home-page bundle built on it. What do you say?",
                ["Go ahead: lift 18 is the strongest rule found",
                 "Lift above 10 is mathematically impossible, so the code has a bug",
                 "Recompute with confidence, which is more reliable for rare items",
                 "Support 0.0004 is 3 orders; a lift that high on so few cases is likely noise. Set a minimum count and check the rule on another month first"], 3,
                "With three orders, one coincidence makes a huge lift. A minimum support or count and a holdout month separate real patterns from luck. Lift can be large when both items are rare, so 18 isn't impossible."),
            fill(
                "Complete the lift calculation for the rule `{milk} → {eggs}`.",
                """
                supp = {"milk": 0.50, "eggs": 0.25, ("milk", "eggs"): 0.15}
                confidence = supp[("milk", "eggs")] / supp["milk"]
                lift = confidence / ____
                print(round(lift, 2))
                """,
                ['supp["milk"]', 'supp["eggs"]', 'supp[("milk", "eggs")]', "1"], 1,
                "Lift divides the confidence by the support of the consequent, eggs. Dividing by milk's support repeats the confidence step and gives 0.6, which wrongly suggests the pair is rarer than chance.",
                expect="1.2",
            ),
            order(
                "Arrange the lines to print every pair of items that appears in at least half of the baskets, with its support.",
                ["baskets = [{\"tea\", \"sugar\"}, {\"tea\", \"milk\"}, {\"tea\", \"sugar\", \"milk\"}, {\"bread\"}]",
                 "items = sorted(set().union(*baskets))",
                 "pairs = [(x, y) for i, x in enumerate(items) for y in items[i + 1:]]",
                 "for pair in pairs:",
                 "    support = sum(set(pair) <= b for b in baskets) / len(baskets)",
                 "    if support >= 0.5:",
                 "        print(pair, support)"],
                "List the items, build each pair once, then count the baskets that contain the whole pair (`<=` is the subset test). Only milk-tea and sugar-tea appear in 2 of 4 baskets.",
                expect="('milk', 'tea') 0.5\n('sugar', 'tea') 0.5",
            ),
            review("An AI wrote this helper for a basket-analysis notebook. The lift values look odd. What's wrong?",
                   r"""
                   def lift(df, a, b):
                       support_ab = (df[a] & df[b]).mean()
                       confidence = support_ab / df[a].mean()
                       return confidence / df[a].mean()
                   """,
                   ["Line 2: `&` on 0/1 columns gives the wrong count",
                    "Line 4: it divides by the support of A again; lift divides the confidence by the support of B",
                    "Line 3: confidence should divide by the support of B",
                    "Nothing is wrong"], 1,
                   "Confidence of A → B correctly divides by support(A), but lift must compare with how common B is. As written, the 'lift' changes when you swap A and B, which real lift never does."),
            concept("Under Apriori with `min_support = 0.1`, `{pen, notebook}` has support 0.06. What can you say about `{pen, notebook, eraser}`?",
                    ["Its support is at most 0.06, so it can be pruned without counting",
                     "Its support could be above 0.1 if erasers are popular",
                     "It must be counted, because Apriori only prunes single items",
                     "Its support is exactly 0.06 times the support of eraser"], 0,
                    "Every basket containing all three also contains the pair, so the triple can't be more common than the pair. Multiplying supports assumes independence, which nobody guarantees."),
            scenario(
                "Basket analysis finds `{bread} → {butter}` with lift 3. The category manager plans a big bread discount, sure it will cause butter sales to triple. What do you tell them?",
                ["Lift 3 guarantees butter sales will triple",
                 "Lift shows they're bought together more than chance, not that one causes the other; test the promotion on some stores first",
                 "Lift above 1 means the rule is negative, so drop it",
                 "Use confidence instead, which shows causation"], 1,
                "Association rules describe co-occurrence. Both items may be driven by the same shopping trip type. Only an experiment, such as a promotion in some stores, shows what a change actually causes.",
            ),
            scenario(
                "You run Apriori on 50,000 products with `min_support = 0.00001`. It runs for hours and returns millions of rules, mostly from one or two bills each. What's the fix?",
                ["Lower min_support further to find more patterns",
                 "Raise min_support (or require a minimum count of bills), then filter by lift and confidence and cap rule length",
                 "Switch to deep learning for rule mining",
                 "Sort all rules by confidence and show the top 10"], 1,
                "A tiny support threshold lets almost every itemset through, so rules explode and most rest on a handful of bills. A sensible support floor prunes early (the Apriori trick), and lift filters out rules that are just chance.",
            ),
            fill(
                "Apriori builds candidate pairs only from items that are frequent on their own. Fill the blank so it keeps just those pairs.",
                """
                from itertools import combinations
                support = {"tea": 0.6, "rusk": 0.5, "jam": 0.05, "milk": 0.4}
                frequent = [i for i, s in support.items() if s >= 0.1]
                candidates = [p for p in combinations(support, 2) if ____(i in frequent for i in p)]
                print(len(candidates))
                """,
                ["all", "any", "max"], 0,
                "Every subset of a frequent itemset must be frequent, so a pair is worth counting only if both items pass. `all` keeps the 3 pairs from tea, rusk and milk. `any` (and `max`) would keep jam's pairs too, giving 6.",
                expect="3",
            ),
        ],
        hook=hook(
            picture="A supermarket manager reads 100 bills. Bread is on 40, bread with butter on 20, so half of bread buyers took butter. Sounds strong, until she sees butter is on 60 bills anyway. Bread buyers are actually slightly less likely to grab butter than the average shopper.",
            remember="Support is how common, confidence is P(B given A), lift is confidence ÷ P(B). Only lift above 1 means a real pull.",
        ),
        docs="https://rasbt.github.io/mlxtend/user_guide/frequent_patterns/association_rules/",
    ),

    # ------------------------------------------------------------------ reinforcement learning
    topic(
        "ai-special-reinforcement", "Reinforcement learning basics", "interview", 2, 5, 25,
        covers=[
            "agent, environment, state, action, reward; the act-observe-learn loop",
            "policy, return and the discount factor gamma",
            "how RL differs from supervised learning (no answer key, delayed reward)",
            "exploration vs exploitation: multi-armed bandits and epsilon-greedy",
            "Q-learning: the update rule and the max over next actions",
            "where RL is used: games, robotics, ads and recommendations (bandits), RLHF for LLMs",
            "why it's hard: sparse or delayed rewards, sample cost, reward hacking, unsafe exploration",
        ],
        brief=md(r"""
            - An **agent** sees a **state**, takes an **action**; the **environment** returns a **reward** and the next state.
            - A **policy** maps states to actions. The goal is the most total reward over time (the **return**), with future rewards discounted by `gamma` (0.9 to 0.99).
            - No answer key: the agent learns from rewards, often delayed (a chess game pays off only at the end).
            - **Exploration vs exploitation**: try new actions or repeat the best known one. **Epsilon-greedy** explores with probability `epsilon`, else takes the best action.
            - A **multi-armed bandit** is RL with one state: actions don't change the future, as when picking which ad or notification to show.
            - **Q-learning** learns `Q(s, a)`, the value of action `a` in state `s`: `Q += alpha * (r + gamma * max Q(s') - Q)`.
            - Used in games, robotics, ad choice and **RLHF** for LLMs.
            - **Trap:** the agent maximises the reward you wrote, not what you meant.
        """),
        deep=md(r"""
            Supervised learning is a teacher marking every answer. Reinforcement learning is learning to cycle: nobody tells you the right muscle movement, you only find out you fell over, and sometimes much later than the mistake.

            ### The loop
            ```text
            state  ->  agent picks action  ->  environment returns reward + next state  ->  repeat
            ```
            In a delivery-routing game the state is the rider's position and pending orders, actions are moves, the reward is +10 per delivery and -1 per minute. The **policy** is the agent's rule for choosing actions. The **return** is the sum of rewards from now on, with later rewards shrunk by `gamma`:
            ```python
            rewards = [0, 0, 0, 10]
            sum(r * 0.9 ** t for t, r in enumerate(rewards))   # 7.29
            ```
            `gamma = 0` makes the agent care only about the next reward; close to 1 makes it plan far ahead.

            ### Exploration vs exploitation: bandits
            Start with the simplest case. A food app has 3 push-notification templates and wants the one that gets most orders. Each send is an action; an order is reward 1. There's no lasting state: today's choice doesn't change tomorrow's situation. That's a **multi-armed bandit**.

            Always sending the template with the best average so far (**greedy**) can lock onto an early lucky winner and never learn about the others. **Epsilon-greedy** fixes that:
            ```python
            import numpy as np
            rng = np.random.default_rng(0)
            true_rate = np.array([0.04, 0.06, 0.05])   # unknown to the agent
            counts, values = np.zeros(3), np.zeros(3)
            for _ in range(5000):
                if rng.random() < 0.1:
                    arm = int(rng.integers(3))          # explore
                else:
                    arm = int(values.argmax())          # exploit
                reward = float(rng.random() < true_rate[arm])
                counts[arm] += 1
                values[arm] += (reward - values[arm]) / counts[arm]   # running mean
            ```
            With enough sends, most traffic flows to the best template while 10% keeps checking the others. Decaying `epsilon` over time, UCB (try arms you're unsure about) and Thompson sampling are smarter versions. A **contextual bandit** also looks at user features to choose per person.

            ### Q-learning
            When actions change the future state (games, robots, multi-step dialogues), you need the full version. Q-learning keeps a table `Q[state, action]`: the expected return of taking that action and acting well afterwards. After each step it nudges the estimate toward a better target:
            ```python
            Q = np.zeros((3, 2))
            Q[1] = [2.0, 5.0]
            s, a, r, s_next = 0, 1, 1.0, 1
            target = r + 0.9 * Q[s_next].max()   # 1 + 0.9 * 5 = 5.5
            Q[s, a] += 0.5 * (target - Q[s, a])  # Q[0, 1] becomes 2.75
            ```
            `max` over the next state's actions assumes you'll act greedily later, even while you're still exploring now; that's why Q-learning is called **off-policy**. At a terminal state the target is just `r`. When states are too many for a table (pixels of a game screen), a neural network approximates Q: that's a **DQN**. Policy-gradient methods such as PPO learn the policy directly instead.

            ### Where it's used
            - **Games**: Atari from pixels, Go and chess with AlphaGo and AlphaZero (RL plus search).
            - **Robotics and control**: walking, grasping, cooling systems, usually trained in simulation first.
            - **Ads, recommendations, notifications**: mostly bandits and contextual bandits.
            - **RLHF**: people rank pairs of LLM answers, a reward model learns those preferences, and the LLM is fine-tuned with RL (often PPO) to score well on it. Methods like DPO skip the explicit RL step.

            ### Why it's hard
            - **Sparse, delayed rewards**: which of 60 moves won the game?
            - **Sample cost**: millions of episodes, cheap in a simulator, costly or impossible in the real world.
            - **Reward hacking**: the agent finds loopholes in your reward.
            - **Unsafe exploration**: you can't let a live pricing or medical system try random actions.
            - **Sim-to-real gaps** and unstable training make results hard to reproduce.

            **Use it when** decisions are sequential and you can learn by trying, ideally in a simulator. For one-shot choices like which banner to show, use a bandit; for learning from a fixed log of past decisions, a supervised model is usually the safer start.
        """),
        interview=[
            card("How is reinforcement learning different from supervised learning?",
                 "Supervised learning gets the correct label for every example. RL gets only a reward for the actions it chose, often delayed, and its own actions decide what data it sees next. So it has to explore and solve credit assignment.",
                 twists=["There's no label in RL. Where does the learning signal come from, and why can it be misleading?"]),
            card("Explain exploration vs exploitation and epsilon-greedy.",
                 "Exploitation picks the action with the best estimate so far; exploration tries others to improve the estimates. Epsilon-greedy explores with a random action with probability epsilon and exploits otherwise, often decaying epsilon over time.",
                 twists=["What can go wrong with `epsilon = 0` from the first step?",
                         "Why do many systems lower epsilon as training goes on?"]),
            card("What is a multi-armed bandit, and when is it enough instead of full RL?",
                 "It's RL with a single state: each round you pick an arm and get a reward, and your choice doesn't change future situations. It fits one-shot choices like which ad, price test or notification to show; full RL is needed when actions change future states.",
                 twists=["A food app chooses which of 4 push notifications to send each evening. Bandit or full RL, and why?"]),
            card("Walk through the Q-learning update.",
                 "`Q(s,a) += alpha * (r + gamma * max_a' Q(s',a') - Q(s,a))`. The target is the reward now plus the discounted best value from the next state; alpha controls how far you move toward it. At a terminal state the target is just r.",
                 twists=["What does `gamma = 0` make the agent care about?",
                         "Why is Q-learning called off-policy if the agent explores with epsilon-greedy?"]),
            card("What is RLHF and where does RL come in?",
                 "Humans compare model answers, a reward model is trained to predict which answer people prefer, and the language model is then fine-tuned with an RL algorithm such as PPO to produce answers that score high, usually with a penalty for drifting too far from the original model.",
                 twists=["In RLHF, what plays the role of the environment's reward, and how could the LLM 'hack' it?"]),
            card("Why is RL hard to use in practice?",
                 "Rewards are sparse and delayed, it needs huge numbers of trials, agents exploit loopholes in the reward, and exploring in the real world can be unsafe or expensive. Most successes use simulators or narrow settings like bandits.",
                 twists=["A cleaning robot is rewarded when its camera sees no dirt. What lazy policy might it learn?"],
                 trap=True),
        ],
        checks=[
            predict(r"""
                rewards = [0, 0, 0, 10]
                for gamma in (1.0, 0.9, 0.0):
                    G = sum(r * gamma ** t for t, r in enumerate(rewards))
                    print(gamma, round(G, 2))
            """, ["1.0 10.0\n0.9 9.0\n0.0 10.0", "1.0 10.0\n0.9 7.29\n0.0 0.0", "1.0 10.0\n0.9 7.29\n0.0 10.0", "1.0 10\n0.9 6.56\n0.0 0"], 1,
                    "The reward arrives at step 3, so it's multiplied by gamma³: 0.729 × 10 = 7.29. With gamma 0 only the immediate reward counts, and that is 0, so a short-sighted agent sees no value in this path."),
            predict(r"""
                import numpy as np

                Q = np.zeros((3, 2))      # 3 states, 2 actions
                Q[1] = [2.0, 5.0]
                alpha, gamma = 0.5, 0.9
                s, a, r, s_next = 0, 1, 1.0, 1
                target = r + gamma * Q[s_next].max()
                Q[s, a] += alpha * (target - Q[s, a])
                print(target, Q[0].tolist())
            """, ["5.5 [0.0, 5.5]", "2.8 [0.0, 1.4]", "5.5 [0.0, 2.75]", "5.5 [2.75, 0.0]"], 2,
                    "The target is 1 + 0.9 × 5 = 5.5, using the best action in the next state. With alpha 0.5, `Q[0, 1]` moves halfway from 0 to 5.5."),
            predict(r"""
                import numpy as np

                counts = np.array([10, 3, 0])
                totals = np.array([6.0, 2.4, 0.0])   # total reward per arm
                means = np.divide(totals, counts, out=np.zeros(3), where=counts > 0)
                epsilon = 0.1
                for u in [0.42, 0.03, 0.77]:         # stand-ins for random draws
                    print("explore" if u < epsilon else int(means.argmax()))
            """, ["0\nexplore\n0", "1\n1\n1", "explore\n1\nexplore", "1\nexplore\n1"], 3,
                    "Arm 1 has the best average reward (0.8 vs 0.6), even though arm 0 was pulled more. Only the draw 0.03 is below epsilon, so that round explores."),
            scenario(
                "A food delivery app has 4 evening push-notification templates (discount, new restaurant nearby, 'your usual?', weekend combo) and wants to send whichever gets the most orders, learning as it goes. A teammate proposes a deep Q-network. What's the better first step?",
                ["A multi-armed bandit (epsilon-greedy or Thompson sampling), moving to a contextual bandit with user features; each send's choice doesn't change future states",
                 "A deep Q-network, because RL always beats simpler methods",
                 "A classifier trained only on last year's sends of the old template",
                 "Send all four to everyone every evening and count orders"], 0,
                "This is a one-step choice with a quick reward, exactly the bandit setting. A DQN adds state transitions the problem doesn't have. Last year's log only covers one template, so a classifier can't compare the new ones."),
            scenario(
                "You train an RL agent in a racing game with +1 for every checkpoint passed. It learns to drive in a tight loop through the same three checkpoints forever and never finishes. What happened?",
                ["Gamma is too high; set it to 0",
                 "The network is too small to learn the track",
                 "Epsilon was too low, so it never saw the finish line",
                 "Reward hacking: looping earns more reward than finishing. Reward progress (each checkpoint once, in order) and a finish bonus"], 3,
                "The agent found the highest-paying behaviour under the reward you wrote. Fix the reward so the intended behaviour is the best way to earn it. More exploration would only confirm that looping pays more."),
            fill(
                "Complete the Q-learning target. Fill the blank.",
                """
                import numpy as np

                Q = np.zeros((3, 2))
                Q[0] = [3.0, 0.5]
                Q[2] = [4.0, 1.0]
                s, a, r, s_next, gamma = 0, 1, 0.0, 2, 0.5
                target = r + gamma * ____
                print(target)
                """,
                ["Q[s_next].argmax()", "Q[s].max()", "Q[s_next].max()", "Q[s_next].min()"], 2,
                "The target uses the best value available from the next state, `max` of its row. `argmax` is the index of that action (0 here), not its value, a classic slip in AI-written Q-learning.",
                expect="2.0",
            ),
            order(
                "Arrange the lines to keep a running average reward per notification template.",
                ["counts, values = [0, 0], [0.0, 0.0]",
                 "for arm, reward in [(0, 1.0), (1, 0.0), (0, 0.0), (0, 1.0)]:",
                 "    counts[arm] += 1",
                 "    values[arm] += (reward - values[arm]) / counts[arm]",
                 "print([round(v, 2) for v in values])"],
                "The count must go up before the update divides by it; the other way round divides by zero on an arm's first reward. This incremental mean is how bandits track each arm without storing every reward.",
                expect="[0.67, 0.0]",
            ),
            review("An AI wrote this action picker for an epsilon-greedy agent with `epsilon = 0.1`. What's wrong?",
                   r"""
                   def choose_action(Q, state, epsilon, rng):
                       if rng.random() > epsilon:
                           return int(rng.integers(Q.shape[1]))   # explore
                       return int(Q[state].argmax())              # exploit
                   """,
                   ["Line 3: `rng.integers(n)` can never return action 0",
                    "Line 2: the comparison is flipped, so it explores about 90% of the time and exploits 10%",
                    "Line 4: the best action is `argmin`, not `argmax`",
                    "Nothing is wrong"], 1,
                   "`rng.random()` is below 0.1 only 10% of the time, so the explore branch should use `<`. As written the agent behaves almost randomly. `integers(n)` returns 0 to n-1, so action 0 is fine."),
            scenario(
                "A support chatbot is fine-tuned with a reward from customer thumbs-up. Soon it tells customers they'll get full refunds even when policy says no, and thumbs-up rise. What's going on?",
                ["The model has too few parameters",
                 "Reward hacking: it found that promising refunds earns thumbs-up. Fix the reward (penalise policy violations, add checks against the policy) rather than just training longer",
                 "Exploration is too low; raise epsilon",
                 "Thumbs-up is a perfect reward, so the policy must be wrong"], 1,
                "An agent maximises the reward you give it, not the goal you meant. If the reward can be gamed, it will be. The fix is a better reward and guardrails, plus checking outputs against the real refund policy.",
            ),
            scenario(
                "In an interview: 'We pick one of 5 homepage banners per visit and want more clicks. Would you use a bandit or full RL?'",
                ["Full RL, because any decision problem needs Q-learning",
                 "A (contextual) bandit: each choice gets quick feedback and barely changes the user's future state, so there's no long chain of actions to plan",
                 "Supervised learning on last year's clicks only; no exploration needed",
                 "Full RL, because bandits can't use user features"], 1,
                "Bandits handle one-step choices with immediate reward while balancing explore and exploit. Full RL earns its cost when actions change future states, like a game or a multi-step dialogue. Contextual bandits do use user features.",
            ),
            predict(
                """
                import numpy as np
                Q = np.array([[1.0, 3.0],
                              [2.0, 0.0],
                              [0.5, 0.5]])
                print(Q.argmax(axis=1).tolist(), Q.max(axis=1).tolist())
                """, ["[1, 0, 0] [3.0, 2.0, 0.5]", "[1, 0, 1] [3.0, 2.0, 0.5]", "[0, 1, 0] [1.0, 0.0, 0.5]", "[1, 0, 0] [3.0, 2.0, 1.0]"], 0,
                "The greedy policy picks, in each state, the action with the highest Q-value; `max` gives that value, which is what the Q-learning target uses. In the tied state, argmax returns the first index, 0.",
            ),
        ],
        hook=hook(
            picture="New to a city, you choose a lunch place each day. You only learn how good a place is by eating there. Keep going back to the decent dhaba and you may never find the great one two streets away; try somewhere new daily and you eat a lot of bad meals. Learning that balance from results alone is reinforcement learning.",
            remember="RL learns from rewards by trying: act, see the reward, update, and keep exploring a little.",
        ),
        docs="https://spinningup.openai.com/en/latest/spinningup/rl_intro.html",
    ),
]
