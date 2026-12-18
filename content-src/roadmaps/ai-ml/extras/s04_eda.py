from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-eda-first-look": {
        "hook": hook(
            picture="In a dry city, a weather app that always says 'no rain' is right on most days and still useless. Your model's accuracy only means something next to that lazy guess. So before training, look at the data the way a new shopkeeper counts stock: how much there is, what kinds, what's missing, and what got counted twice.",
            remember="Before any model: shape, types, gaps, duplicates, and the score of always guessing the most common class.",
        ),
        "checks": [
            scenario(
                "In a churn dataset of 50,000 customers, `df.nunique()` shows `customer_ref` has 50,000 distinct values, and it turns out to be the model's top feature. The export was sorted by churn status, and refs were handed out in export order. What should you do?",
                ["Keep it, since a top feature is what you want",
                 "Scale it with StandardScaler so it stops dominating",
                 "Turn it into a categorical feature with one-hot encoding",
                 "Drop it: a per-row ID can't generalise, and here it encodes the sort order, which tracks the label"], 3,
                "An ID unique per row tells the model nothing about new customers. Here it's worse: low refs are mostly one class because of how the file was sorted, so it leaks the label. Scaling keeps the same order and the same leak, and one-hot on 50,000 unique values just memorises rows.",
            ),
            order(
                "Arrange the lines to drop exact duplicate rows and then compute the majority-class baseline. It should print `4 0.75`.",
                ["import pandas as pd",
                 "df = pd.DataFrame({\"user\": [1, 2, 2, 3, 4], \"plan\": [\"free\", \"pro\", \"pro\", \"free\", \"free\"], \"left\": [0, 1, 1, 0, 0]})",
                 "df = df.drop_duplicates()",
                 "baseline = df[\"left\"].value_counts(normalize=True).max()",
                 "print(len(df), baseline)"],
                "User 2's row appears twice; removing it leaves 4 rows, 3 of which stayed, so always guessing 'stayed' scores 0.75. Computing the baseline before dropping the copy gives 0.6, a baseline skewed by the duplicate.",
                expect="4 0.75",
            ),
            predict(
                """
                import pandas as pd
                y = pd.Series(["no", "no", None, "yes", None, "no"])
                print(y.value_counts(normalize=True).round(2).to_dict(), y.value_counts(dropna=False).size)
                """,
                ["{'no': 0.5, 'yes': 0.17} 3", "{'no': 0.75, 'yes': 0.25} 2",
                 "{'no': 0.75, 'yes': 0.25} 3", "{'no': 0.5, 'yes': 0.17, nan: 0.33} 3"], 2,
                "`value_counts` drops missing values by default, so the shares are out of 4 labelled rows, not 6. With `dropna=False` the NaN group appears, giving 3 groups. A third of these labels are missing, which the default output never shows.",
            ),
        ],
    },
    "ai-eda-plots": {
        "hook": hook(
            picture="A histogram is a railway station seen from above: how many people stand at each counter, where each counter is a price band. One long queue with a thin trail stretching off to the right is right skew. Two long queues far apart mean two kinds of travellers mixed into one column.",
            remember="Pick the plot from the question: one number, a number across groups, two numbers, or categories.",
        ),
        "checks": [
            scenario(
                "You plot a histogram of app session lengths in minutes. It shows one tall bar at the far left and an almost empty axis stretching out to 540 minutes. What's the best next step?",
                ["Replot with a log-scaled x-axis, and look separately at the very long sessions, which may be apps left open",
                 "Drop every session over 60 minutes as an outlier and replot",
                 "Use 5 bins so the chart looks less empty",
                 "Switch to a pie chart of session lengths"], 0,
                "Durations are usually right-skewed, so a linear axis squashes almost everyone into one bar. A log scale spreads them out. The 9-hour tail deserves a look of its own before you decide anything: it may be real heavy use or a logging bug. Deleting it blindly or using fewer bins just hides it.",
            ),
            fill(
                "A clinic's wait times (minutes) fall into two groups. Fill `bins` so the histogram counts show the empty gap between them.",
                """
                import numpy as np
                waits = np.array([4, 5, 5, 6, 30, 31, 33])
                counts, edges = np.histogram(waits, bins=____)
                print(counts.tolist())
                """,
                ["1", "2", "3", "4"], 2,
                "Three equal bins from 4 to 33 put four waits in the first, none in the middle and three in the last. With 2 bins the gap vanishes into `[4, 3]`, and with 1 there's no shape at all. The bin count changes what story a histogram tells.",
                expect="[4, 0, 3]",
            ),
            review(
                "An AI made this plot for a loan dataset where 5% of loans defaulted, then wrote a conclusion. What's wrong?",
                """
                sns.histplot(data=loans, x="income", hue="defaulted", bins=40)
                plt.show()
                # Conclusion: defaulters are a thin sliver at every income,
                # so income doesn't separate them.
                """,
                ["Line 1: `hue` only works with numeric columns",
                 "Line 1: 40 bins is too many for income; use 5",
                 "Line 1: with 5% defaulters, raw counts make their bars tiny everywhere; compare shapes with `stat=\"density\", common_norm=False`",
                 "Nothing is wrong"], 2,
                "Counts mostly show that defaulters are rare, which you already knew. Normalising each class separately puts both on the same scale, so you can see whether defaulters bunch at lower incomes. The conclusion comes from the plotting choice, not from the data.",
            ),
        ],
    },
    "ai-eda-correlation": {
        "hook": hook(
            picture="Every July in Mumbai, umbrella sales and traffic jams climb together. Umbrellas don't cause jams; the monsoon causes both. A correlation tells you two things travel together. It doesn't tell you which one is driving, or whether someone else is.",
            remember="Correlation means two things move together. It doesn't say which causes which, or whether a third thing drives both.",
        ),
        "checks": [
            scenario(
                "A friend tests 500 technical indicators against 40 days of a stock's returns and finds 3 with correlation above 0.4. They want to trade on those three. What's your first concern?",
                ["Pearson can't be used on financial data",
                 "With 500 tries on only 40 days, a few strong correlations appear by pure chance; check them on a later period they weren't chosen on",
                 "0.4 is too weak, so they should look for features above 0.9",
                 "They should switch to Spearman, which would confirm the effect"], 1,
                "Test enough pairs on little data and some will line up by luck. The honest check is data the features weren't picked on, such as the next few months. Switching coefficient or chasing higher numbers on the same 40 days doesn't fix the problem of having searched so many.",
            ),
            order(
                "Arrange the lines to compare Spearman correlations of marks with study hours and with hours squared. It should print `[1.0, 1.0]`.",
                ["import pandas as pd",
                 "df = pd.DataFrame({\"hours\": [1, 2, 3, 4, 5], \"marks\": [35, 50, 55, 70, 90]})",
                 "df[\"hours_sq\"] = df[\"hours\"] ** 2",
                 "corr = df.corr(method=\"spearman\")",
                 "print(corr.loc[\"marks\", [\"hours\", \"hours_sq\"]].round(2).tolist())"],
                "The squared column must exist before the correlation table is built. Marks rise every time hours rise, so the ranks match perfectly. Squaring positive hours keeps the order, and Spearman only looks at order, so both are 1.0.",
                expect="[1.0, 1.0]",
            ),
            predict(
                """
                import pandas as pd
                temp_c = pd.Series([20, 25, 30, 35])
                temp_f = temp_c * 9 / 5 + 32
                print(round(float(temp_c.corr(temp_f)), 2), round(float(temp_c.corr(-temp_c)), 2),
                      temp_c.corr(pd.Series([7, 7, 7, 7])))
                """,
                ["1.0 -1.0 0.0", "0.56 -1.0 0.0", "1.0 1.0 nan", "1.0 -1.0 nan"], 3,
                "Changing units is a straight-line rescale, so r stays 1, and flipping the sign gives -1. A constant column has zero spread, so r divides by zero and is NaN, not 0. That's why constant columns show up as blank cells in a heatmap.",
            ),
        ],
    },
    "ai-eda-outliers": {
        "hook": hook(
            picture="Ten people sit at a tea stall. A billionaire walks in, and the average wealth jumps to crores, while the median customer is the same chai drinker as before. Rules built on the mean and standard deviation get dragged by the very outlier they're hunting. Rules built on medians and quartiles barely notice it.",
            remember="Find outliers with quartiles or median and MAD. Fix errors, keep real extremes, and learn thresholds on training data.",
        ),
        "checks": [
            scenario(
                "In a hospital dataset, `age` is 0 for 4% of rows, a handful of rows show 130 or more, and the IQR rule also flags every patient aged 85 to 95. What do you do?",
                ["Drop every flagged row, since the IQR rule is the standard",
                 "Cap all ages at the 95th percentile",
                 "Treat 0 and 130+ as entry errors (set to NaN), and keep the 85-95 year-olds, who are real patients",
                 "Replace all flagged ages with the mean age"], 2,
                "Age 0 in an adult ward and 130+ are placeholders or typos, so they become missing values. Elderly patients are rare but real, and often the ones the model matters most for. Dropping or capping them throws away true cases because a rule of thumb flagged them.",
            ),
            fill(
                "Cap test-set order amounts at the 75th percentile learned from the training set. Fill the `upper` value.",
                """
                import pandas as pd
                train = pd.Series([200, 250, 300, 280, 5000])
                test = pd.Series([260, 9000])
                cap = train.quantile(0.75)
                print(test.clip(upper=____).tolist())
                """,
                ["test.quantile(0.75)", "cap", "train.max()", "test.max()"], 1,
                "The threshold is a learned parameter, so it comes from training data and is reused as-is on test. Computing it from the test set leaks test information and moves the cap with every new batch; the maximums cap nothing useful.",
                expect="[260, 300]",
            ),
            review(
                "An AI wrote this to tame a long-tailed `amount` column in a food-order dataset. Training crashes with an error about infinite values. Why?",
                """
                import numpy as np
                df["log_amount"] = np.log(df["amount"])
                model.fit(df[["log_amount", "items"]], df["late"])
                """,
                ["Line 2: free orders have amount 0, and `log(0)` is -inf; use `np.log1p` (after checking there are no negatives)",
                 "Line 2: `np.log` only works on Python lists",
                 "Line 3: log-transformed features can't be mixed with counts",
                 "Nothing is wrong"], 0,
                "`np.log(0)` is minus infinity (and a negative amount, like a refund, gives NaN), which most models refuse. `np.log1p(x)` is `log(1 + x)`, so 0 maps to 0 and the long tail is still compressed.",
            ),
        ],
    },
    "ai-eda-bias-leakage": {
        "hook": hook(
            picture="Leakage is a student who saw the answer key before the mock test: a brilliant mock score, then a normal one in the real exam. Bias is preparing only from one coaching centre's question bank and expecting it to match the national paper. Both make practice scores lie about the real day.",
            remember="For every feature, ask: would I know this at the moment of prediction? If not, it leaks.",
        ),
        "checks": [
            scenario(
                "A city trains a model on past traffic challans to predict which areas have the most violations, then sends more officers to the predicted hotspots. Officers have always patrolled mostly main roads. What's the core problem?",
                ["Challan data is too small to train on",
                 "The labels record where officers looked, not where violations happen, and acting on the model sends officers back to the same roads, reinforcing it",
                 "The model should be a regression instead of a classifier",
                 "Random splitting will leak future challans into training"], 1,
                "That's label bias: a lane with no patrol has no challans, however many violations it has. Using the predictions to decide where to patrol creates a feedback loop, so the gap never closes. More of the same data repeats the same blind spot.",
            ),
            order(
                "Arrange the lines to split by day first and then fill missing temperatures using the training mean only. It should print `33.0 [33.0, 40.0]`.",
                ["import pandas as pd",
                 "df = pd.DataFrame({\"day\": [1, 2, 3, 4, 5, 6], \"temp\": [30.0, None, 33.0, 36.0, None, 40.0]})",
                 "train, test = df[df[\"day\"] <= 4], df[df[\"day\"] > 4]",
                 "fill = train[\"temp\"].mean()",
                 "test = test.assign(temp=test[\"temp\"].fillna(fill))",
                 "print(fill, test[\"temp\"].tolist())"],
                "Split first, learn the fill value from training rows (30, 33, 36 average to 33), then apply it to test. Taking the mean over all rows would pull day 6's 40 degrees into the training feature.",
                expect="33.0 [33.0, 40.0]",
            ),
            review(
                "An AI wrote this to pick a tree depth for a loan-approval model and report its accuracy. What's wrong?",
                """
                best = None
                for depth in [3, 5, 8, 12]:
                    m = DecisionTreeClassifier(max_depth=depth).fit(X_train, y_train)
                    score = m.score(X_test, y_test)
                    if best is None or score > best[0]:
                        best = (score, depth)
                print(f"Test accuracy: {best[0]:.3f} at depth {best[1]}")
                """,
                ["Line 2: depth should be searched on a log scale",
                 "Line 5: the `best is None` check skips the first depth",
                 "Line 3: the tree must be refit on all data inside the loop",
                 "Line 4: depth is chosen by test score and that same score is reported, so it's optimistic; tune on a validation split or CV and touch test once"], 3,
                "Choosing the setting that does best on the test set makes the test set part of training. The reported number is the luckiest of four tries, not an honest estimate. Use cross-validation on the training data to pick the depth, then score the test set once at the end.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids ("<topic>#c<n>") never move.

_MORE_CHECKS = {
    "ai-eda-first-look": [
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"order_id": [1, 2, 2, 3], "amt": [100, 50, 60, 70]})
            print(int(df.duplicated().sum()), int(df.duplicated(subset="order_id").sum()))
            """,
            ["0 1", "1 1", "0 0", "1 0"], 0,
            "No two rows are identical, so exact duplicates are 0. But order 2 appears twice with different amounts, which `subset='order_id'` catches. Key-level duplicates like this need a decision: which row is right?"),
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"price": ["1,200", "850", "2,000"]})
            print(df["price"].dtype, pd.to_numeric(df["price"].str.replace(",", "")).sum())
            """,
            ["str 4050", "int64 4050", "str 1,2008502,000", "Error: ValueError"], 0,
            "The commas made pandas read prices as text, so any maths would fail or join strings. Checking dtypes early catches this; remove the commas, then convert."),
        scenario("`df.nunique()` on a 1 lakh-row customer table shows: `country` 1, `signup_source` 4, `user_id` 1,00,000, `pincode` 18,000. Which columns can you drop straight away as features?",
                 ["`country` and `user_id`: one never changes, the other is a unique id",
                  "`pincode` and `signup_source`",
                  "Only `pincode`, because it has too many values",
                  "None; every column helps"], 0,
                 "A constant column carries no information, and a unique id only lets the model memorise rows. `pincode` has many values but can still be useful, perhaps grouped or encoded."),
        scenario("You get a hospital readmission dataset and have ten minutes before a meeting. What do you look at first?",
                 ["Train XGBoost and report the score",
                  "Shape, dtypes, missing values per column, how the readmitted label is balanced, and a few sample rows",
                  "Tune hyperparameters on a small sample",
                  "Make a 3-D chart of three random columns"], 1,
                 "A first look tells you what you're dealing with: size, broken types, gaps, and how rare the positive class is (which sets your baseline). Modelling before that is guessing."),
        fill("Show the share of missing values in each column. Fill the method.",
             r"""
             import pandas as pd
             df = pd.DataFrame({"a": [1, None, 3, None], "b": [1, 2, 3, 4], "c": [None, None, None, 1]})
             print(df.____().mean().to_dict())
             """,
             ["isna", "notna", "count", "nunique"], 0,
             "`isna()` marks missing cells as True, and the mean of True/False is the share missing. `notna` gives the share present, the opposite of what you want.",
             expect="{'a': 0.5, 'b': 0.0, 'c': 0.75}"),
    ],
    "ai-eda-plots": [
        scenario("You want to see how delivery time changes with distance, and whether rain changes that pattern. Which plot?",
                 ["A pie chart of delivery times",
                  "A histogram of delivery times",
                  "A scatter plot of distance vs time, coloured (hue) by rain",
                  "A bar chart of the average time per distance"], 2,
                 "Two numbers against each other is a scatter plot, and colour adds the third variable. A histogram shows only one variable, and averaging hides the spread."),
        scenario("You need to show which payment methods customers use most: UPI, card, cash on delivery, wallet. A teammate encodes them as 0-3 and plots a histogram. What's better?",
                 ["The histogram is fine",
                  "A bar (count) plot of the categories, sorted by count",
                  "A scatter plot of code vs count",
                  "A line plot from UPI to wallet"], 1,
                 "Categories have no order or distance, so a histogram of made-up codes suggests a scale that doesn't exist. A sorted bar plot answers 'which is most used' at a glance."),
        scenario("Before modelling, you want to spot groups of features that move together among 60 numeric columns. What's the quickest view?",
                 ["60 separate histograms",
                  "A correlation heatmap",
                  "A box plot of all columns together",
                  "A pie chart of feature means"], 1,
                 "A heatmap of the correlation matrix shows every pair at once, so blocks of related features stand out. Histograms look at one column at a time."),
        predict(
            """
            import numpy as np
            x = np.array([10, 100, 1000, 10000])
            print(np.log10(x).tolist(), np.diff(np.log10(x)).tolist())
            """,
            ["[1.0, 2.0, 3.0, 4.0] [1.0, 1.0, 1.0]",
             "[1.0, 2.0, 3.0, 4.0] [90.0, 900.0, 9000.0]",
             "[10.0, 100.0, 1000.0, 10000.0] [1.0, 1.0, 1.0]",
             "[1.0, 10.0, 100.0, 1000.0] [9.0, 90.0, 900.0]"], 0,
            "On a log scale every tenfold step takes the same space, so values from 10 to 10,000 spread out evenly. That's why a log axis rescues histograms of incomes or order values."),
        fill("A quick skew check: in a right-skewed column, a few big values pull the mean above the median. Fill the comparison.",
             r"""
             import pandas as pd
             s = pd.Series([1, 2, 2, 3, 3, 3, 40])
             print("right-skewed" if s.mean() ____ s.median() else "not right-skewed")
             """,
             [">", "<", "=="], 0,
             "The mean (about 7.7) is dragged up by the 40, while the median stays at 3. A mean well above the median is the classic sign of a long right tail.",
             expect="right-skewed"),
    ],
    "ai-eda-correlation": [
        scenario("Across 200 shops, the number of security guards correlates positively with theft reports. A manager concludes guards encourage theft. What's the most likely story?",
                 ["Guards cause theft",
                  "Reverse causation: shops with more theft hired more guards",
                  "The correlation must be a calculation error",
                  "Theft and guards are independent"], 1,
                 "The arrow can point the other way: high theft leads to more guards. Correlation alone can't say which came first."),
        scenario("Students who used a new tutoring app have a lower overall pass rate than those who didn't. But within each year of study, app users pass more often. What's happening?",
                 ["The app hurts results",
                  "Simpson's paradox: app users are concentrated in the harder year, which drags their overall rate down. Compare within groups",
                  "The data must be wrong",
                  "Pass rates can't be compared"], 1,
                 "When groups differ in size and difficulty, the overall average can flip the direction seen inside every group. Always ask what else differs between the two sets."),
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"a": [1, 2, 3, 4], "b": [2, 4, 6, 8], "c": [4, 3, 2, 1]})
            m = df.corr()
            print(round(float(m.loc["a", "b"]), 3), round(float(m.loc["a", "c"]), 3), m.shape)
            """,
            ["1.0 -1.0 (3, 3)", "1.0 1.0 (3, 3)", "2.0 -1.0 (3, 3)", "1.0 -1.0 (4, 4)"], 0,
            "`b` is `a` doubled, a perfect straight line, so r = 1; `c` falls as `a` rises, so r = -1. The matrix has one row and column per numeric column."),
        fill("Overall, app users pass less often. Fill the grouping so you see pass rates for users vs non-users within each year.",
             r"""
             import pandas as pd
             d = pd.DataFrame({"year": [1, 1, 2, 2], "app": [0, 1, 0, 1],
                               "n": [20, 80, 80, 20], "passed": [8, 40, 64, 18]})
             by = d.groupby(____)[["passed", "n"]].sum()
             print((by["passed"] / by["n"]).round(2).tolist())
             """,
             ['["year", "app"]', '"app"', '"year"'], 0,
             "Within year 1 users pass 0.5 vs 0.4, and in year 2 0.9 vs 0.8, so the app helps in both. Grouping by `app` alone mixes the years and shows the opposite: non-users 0.72, users 0.58, because most users are in the harder year 1.",
             expect="[0.4, 0.5, 0.8, 0.9]"),
    ],
    "ai-eda-outliers": [
        predict(
            """
            import numpy as np
            x = np.array([10, 10, 10, 10, 1000.0])
            z = (x - x.mean()) / x.std()
            print(round(float(z.max()), 2))
            """,
            ["2.0", "3.0", "4.0", "1.79"], 0,
            "With 5 values the biggest possible z-score is sqrt(4) = 2, however extreme the point. A 'flag if |z| > 3' rule can never fire on a small sample, and the outlier inflates the std that's meant to catch it."),
        predict(
            """
            import pandas as pd
            s = pd.Series([50, 52, 49, 51, 500])
            med = s.median()
            mad = (s - med).abs().median()
            print(med, mad, round(float((s.iloc[-1] - med) / mad), 1))
            """,
            ["51.0 1.0 449.0", "140.4 1.0 359.6", "51.0 2.0 224.5", "51.0 1.0 2.0"], 0,
            "The median and the median absolute deviation (MAD) ignore the 500, so the typical spread stays 1 and the outlier stands out clearly. A mean and std would be dragged by it."),
        scenario("A fraud dataset has a few UPI transfers of ₹9,99,999 that are genuine business payments, and some amounts of ₹-500, which the app can't produce. What do you do?",
                 ["Drop both kinds with the IQR rule",
                  "Treat the negatives as data errors (fix or drop them) and keep the real big payments, perhaps log-transforming the amount",
                  "Keep everything as is",
                  "Cap all amounts at ₹5,000"], 1,
                 "An impossible value is an error; a rare but real value is information, and in fraud work the extremes may matter most. Decide case by case, not by one blanket rule."),
        scenario("A linear regression for delivery time is pulled around by 0.5% of orders that took more than 6 hours (lost parcels found later). Predictions for normal orders suffer. What's a sound option?",
                 ["Delete all orders above the mean",
                  "Decide whether lost parcels belong in this model; if they do, cap the target or use a robust loss (like Huber) or a tree model",
                  "Standardise the target; that removes outliers",
                  "Add more features until the outliers fit"], 1,
                 "Squared error lets a few huge errors dominate the fit. Either exclude cases outside the model's purpose, or limit their pull by capping or using a model that's less sensitive."),
        fill("Cap (winsorise) test amounts at the 5th and 95th percentiles learned from training data. Fill the method.",
             r"""
             import pandas as pd
             train = pd.Series([100, 120, 130, 110, 4000])
             lo, hi = train.quantile([0.05, 0.95])
             test = pd.Series([90, 5000])
             print(test.____(lower=lo, upper=hi).round(1).tolist())
             """,
             ["clip", "between", "where", "fillna"], 0,
             "`clip` pulls anything below `lo` up to it and anything above `hi` down to it, without dropping rows. The limits come from training data, so the test set can't influence them.",
             expect="[102.0, 3226.0]"),
    ],
    "ai-eda-bias-leakage": [
        scenario("A model predicting which startups succeed is trained on a 2026 database of active startups. It says nearly every startup does well. What's the flaw?",
                 ["Too few features",
                  "Survivorship bias: startups that shut down aren't in the database, so failure is barely represented",
                  "The model overfits",
                  "Startups are random, so ML can't help"], 1,
                 "If the data only includes survivors, the model learns what survivors look like and never sees failure. Find data that includes the ones that died."),
        scenario("A loan default model is trained only on loans the bank approved, then used to score every new applicant. Why can that mislead?",
                 ["Approved loans are too few",
                  "Selection bias: rejected applicants were never observed, so the model has no idea how people like them would have repaid",
                  "Default is too rare to model",
                  "The model should use accuracy"], 1,
                 "Past decisions decided who appears in the data. The model is weakest exactly on the kind of people the old rules turned away, which are often the ones it's now asked about."),
        scenario("A card fraud model gets 0.99 AUC with a random split, but in production on newly issued cards it does much worse. The same card numbers appear in both train and test. What's going on?",
                 ["Production data is noisier",
                  "The model learned each card's habits and recognised them in test. Split by card, so no card is on both sides",
                  "AUC is the wrong metric",
                  "It needs more trees"], 1,
                 "Rows from the same entity are related, so a random split lets the model peek. Grouping the split by card measures how it does on cards it has never seen, which is the real job."),
        fill("Keep only features that are known before the prediction is made. Fill the comparison.",
             r"""
             when_known = {"age": "signup", "plan": "signup",
                           "refund_issued": "after_churn", "calls_last_30d": "before_prediction"}
             usable = [f for f, when in when_known.items() if when ____ "after_churn"]
             print(usable)
             """,
             ["!=", "==", "in"], 0,
             "A refund issued after the customer churned only exists once the answer is known, so it leaks the label. Asking 'would I have this value at prediction time?' for every feature is the simplest leak check.",
             expect="['age', 'plan', 'calls_last_30d']"),
    ],
}

for _tid, _checks in _MORE_CHECKS.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)
