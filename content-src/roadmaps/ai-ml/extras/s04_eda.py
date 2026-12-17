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
