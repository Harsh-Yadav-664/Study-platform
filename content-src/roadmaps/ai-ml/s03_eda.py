from lib import card, concept, md, predict, review, topic

STAGE = {"no": 3, "id": "ai-eda", "title": "Exploring data", "goal": "Size up a new dataset, read its distributions and relationships, and catch outliers, bias and leakage before training."}

TOPICS = [
    # ------------------------------------------------------------------ first look
    topic(
        "ai-eda-first-look", "First look at a dataset", "core", 3, 4, 20,
        covers=[
            "shape, columns, a sample of rows",
            "dtypes and wrongly typed columns",
            "missingness per column",
            "target balance and the majority-class baseline",
            "exact and key-level duplicates",
            "cardinality with nunique (IDs, constants)",
            "write down questions before modelling",
        ],
        brief=md(r"""
            - Start with `df.shape`, `df.sample(5, random_state=0)` and `df.info()`: how big, what it looks like, which types.
            - Wrong types are clues: a numeric column read as text has junk values; dates read as text need `to_datetime`.
            - `df.isna().mean()` gives the missing share per column.
            - `y.value_counts(normalize=True)` shows **class balance**. The largest share is the accuracy of always guessing that class: your baseline to beat.
            - `df.duplicated().sum()` counts exact duplicate rows; `df.duplicated(subset=["id"])` finds repeated keys.
            - `df.nunique()` spots ID-like columns (unique per row) and constants (one value): both are usually useless features.
            - **Trap:** 95% accuracy on a 95/5 dataset is the same as predicting the majority class every time.
        """),
        deep=md(r"""
            The first ten minutes with a dataset decide whether later numbers can be trusted. Run the same short checklist every time and write down what surprised you.

            ### Size, sample, types
            ```python
            import pandas as pd
            df = pd.read_parquet("churn.parquet")

            df.shape                       # (rows, columns)
            df.sample(5, random_state=0)   # random rows beat head(): files are often sorted
            df.info()                      # dtype + non-null count per column
            df.describe(include="all").T   # one line per column
            ```
            Look for columns whose type doesn't match their meaning: `price` as text (stray `"$"` or `"?"`), `signup_date` as text, a zip code as an integer (leading zeros lost), a 0/1 flag stored as float because of missing values.

            ### Missingness
            ```python
            df.isna().mean().sort_values(ascending=False).head(10)
            ```
            Note which columns are mostly empty and whether missingness clusters (the same rows missing several fields often means a different data source or a broken pipeline step).

            ### Target balance
            ```python
            y = df["churned"]
            y.value_counts()                 # counts
            y.value_counts(normalize=True)   # shares, e.g. 0: 0.95, 1: 0.05
            ```
            The majority share is the **baseline accuracy**: a model that always predicts "no churn" scores 0.95 here. Imbalance changes how you split (stratify), which metric you report (precision, recall, PR-AUC instead of accuracy) and whether you need class weights. For regression targets, `y.describe()` and a histogram show skew and impossible values.

            ### Duplicates
            ```python
            df.duplicated().sum()                    # rows identical in every column
            df.duplicated(subset=["customer_id"]).sum()   # repeated keys
            df[df.duplicated(subset=["customer_id"], keep=False)].sort_values("customer_id")
            ```
            Exact duplicates often come from a bad join or a re-run export. Repeated keys may be legitimate (one customer, many months) but then rows aren't independent, which matters when you split: the same customer in train and test inflates the score.

            ### Cardinality
            ```python
            df.nunique().sort_values()
            ```
            A column with one distinct value carries no information. A column unique per row (IDs, emails, timestamps) can't generalise and may leak row order. Text columns with thousands of values need a different encoding than columns with five.

            ### Questions, not answers
            End the first look with a short list: which columns can be features, what each missing pattern means, what the baseline is, how rows relate to people or time. Those answers drive the split and the metric.

            **Use it when** you get any new dataset, and again whenever the data source changes.
        """),
        interview=[
            card("You get a new tabular dataset. What do you check first?",
                 "Shape and a random sample; dtypes and columns whose type looks wrong; missing share per column; the target's distribution or class balance; duplicate rows and repeated keys; and cardinality per column. Then decide the split and the metric.",
                 twists=["Name three things that `df.info()` alone would NOT tell you about a dataset."]),
            card("Your classifier gets 97% accuracy. Why might that be meaningless?",
                 "If 97% of rows are one class, always predicting that class also scores 97%. Compare with the majority-class baseline and use metrics that look at the minority class, such as precision, recall, F1 or PR-AUC.",
                 twists=["What baseline accuracy does a 90/10 dataset have, and what metric would you report instead?"], trap=True),
            card("Why do duplicates matter before training?",
                 "Duplicate rows overweight some examples and, if copies fall in both train and test, the model is tested on rows it has already seen, which inflates the score. Repeated keys (the same user many times) need a group-aware split.",
                 twists=["Should you drop duplicates before or after the train/test split, and why does it matter?"]),
            card("How does `nunique()` help you choose features?",
                 "It flags constant columns (one value, no information) and ID-like columns (unique per row, which memorise rather than generalise), and shows which categorical columns have high cardinality that needs special encoding.",
                 twists=["A column has as many distinct values as there are rows. Give two reasons not to use it as a feature."]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                y = pd.Series([0] * 19 + [1])
                share = y.value_counts(normalize=True)
                print(share.tolist(), round(float(share.max()), 2))
            """, ["[0.95, 0.05] 0.95", "[19, 1] 19", "[0.05, 0.95] 0.95", "[0.95, 0.05] 0.05"], 0,
                    "`value_counts` sorts by frequency and `normalize=True` gives shares. Always predicting 0 would be right 95% of the time."),
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"id": [1, 2, 2, 3], "age": [30, None, None, 41],
                                   "city": ["Pune", "Goa", "Goa", None]})
                print(int(df.duplicated().sum()), df.isna().sum().tolist(), df.nunique().tolist())
            """, ["1 [0, 2, 1] [3, 2, 2]", "2 [0, 2, 1] [3, 2, 2]", "1 [0, 2, 1] [3, 3, 3]", "0 [0, 1, 1] [4, 2, 2]"], 0,
                    "Rows 1 and 2 are identical (NaN counts as equal for `duplicated`), so one is a duplicate. `nunique` ignores missing values."),
            review("An AI wrote this evaluation for a fraud model (2% fraud). What's wrong?",
                   r"""
                   model.fit(X_train, y_train)
                   acc = (model.predict(X_test) == y_test).mean()
                   print(f"Accuracy: {acc:.1%}")   # Accuracy: 98.1%
                   """,
                   ["Line 2: accuracy on 2% fraud is barely above the 98% you'd get predicting 'not fraud' always; report recall/precision or PR-AUC",
                    "Line 2: `.mean()` on booleans raises an error",
                    "Line 3: the f-string rounds wrongly",
                    "Nothing is wrong"], 0,
                   "With 98% of rows legitimate, a model that never flags fraud scores 98%. The number says almost nothing about catching fraud."),
        ],
        skill="ml-pandas",
    ),

    # ------------------------------------------------------------------ distributions and plots
    topic(
        "ai-eda-plots", "Distributions and which plot when", "core", 2, 5, 22,
        covers=[
            "histogram for one numeric variable; bins and log scale",
            "skew: mean vs median",
            "box plot for comparing a number across groups",
            "scatter plot for two numeric variables; hue for a third",
            "bar/count plot for categories",
            "correlation heatmap",
            "matplotlib/seaborn code",
        ],
        brief=md(r"""
            - One number column: **histogram**. Try a few bin counts; use a log scale for money, counts and durations.
            - Right skew (a long tail of big values) pulls the **mean above the median**. Report the median for skewed data.
            - A number across groups: **box plot** (median, quartiles, whiskers, outlier dots).
            - Two numbers: **scatter plot**; colour by a third variable with `hue`. Use transparency or sampling for large data.
            - Categories: **bar or count plot**, sorted by count.
            - Many numeric columns at once: a **correlation heatmap**.
            - **Trap:** a histogram with too few bins hides gaps and second peaks; check more than one setting.
        """),
        deep=md(r"""
            Plots answer one question each. Pick the plot from the question, not the other way round.

            - How is one number distributed? **Histogram** (or KDE).
            - How does a number differ across groups? **Box plot** (or violin).
            - How do two numbers relate? **Scatter plot**.
            - How common is each category? **Bar / count plot**.
            - Which numeric columns move together? **Correlation heatmap**.

            ### Histograms and skew
            ```python
            import matplotlib.pyplot as plt
            import seaborn as sns

            sns.histplot(data=df, x="income", bins=40)
            plt.show()
            sns.histplot(data=df, x="income", bins=40, log_scale=True)   # log x-axis
            plt.show()
            ```
            Money, counts and durations are usually **right-skewed**: most values are small, a few are huge. The big values drag the mean up, while the median stays put:
            ```python
            incomes = pd.Series([20, 22, 25, 30, 200])
            incomes.mean(), incomes.median()   # 59.4, 25.0
            ```
            For skewed features, models that assume roughly symmetric inputs (linear models, k-NN, neural nets) often do better on `np.log1p(x)`. Tree models don't care about monotonic transforms.

            Bins change the story. Too few merge two peaks into one hump; too many turn noise into spikes. A second peak (bimodality) usually means two populations mixed together, such as two device types or two pricing plans.

            ### Box plots
            ```python
            sns.boxplot(data=df, x="plan", y="monthly_spend")
            plt.show()
            ```
            The box spans the 25th to 75th percentile with a line at the median. By default the whiskers reach the furthest points within 1.5 IQR of the box, and points beyond are drawn as dots. Box plots compare groups compactly but hide shape: two peaks inside a box are invisible. Add `sns.stripplot` on top for small data.

            ### Scatter plots
            ```python
            sns.scatterplot(data=df, x="tenure_months", y="monthly_spend", hue="churned", alpha=0.3)
            plt.show()
            ```
            Look for direction, curvature, clusters, funnels (spread growing with x) and points far from the rest. With hundreds of thousands of rows, use `alpha`, `df.sample(5000, random_state=0)`, or `sns.histplot(x=..., y=...)` for a 2-D histogram.

            ### Categories
            ```python
            sns.countplot(data=df, y="city", order=df["city"].value_counts().index)
            plt.show()
            ```
            Sort bars by count and put long labels on the y-axis. For many rare categories, plot the top 15 and group the rest as "other".

            ### Correlation heatmap
            ```python
            corr = df.corr(numeric_only=True)
            sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1)
            plt.show()
            ```
            `numeric_only=True` skips text columns, which would otherwise raise. Fix `vmin`/`vmax` at -1 and 1 so colours mean the same thing on every chart. The heatmap only shows linear (Pearson) relationships; see the correlation topic.

            ### Plot the target against features
            For classification, overlay feature histograms per class (`hue="churned"`, `stat="density", common_norm=False`) to see which features separate the classes. For regression, scatter each top feature against the target.

            **Use it when** exploring: one histogram per important numeric feature, a count plot per categorical feature, and plots of each feature against the target.
        """),
        interview=[
            card("Which plot would you use to compare a numeric variable across several groups?",
                 "A box plot (or violin plot): it shows each group's median, spread and outliers side by side. For small data, overlay the raw points.",
                 twists=["What can a box plot hide that a histogram would show?"]),
            card("Mean or median for a right-skewed feature like income, and why?",
                 "Median. A few very large values pull the mean up, so it no longer describes a typical row; the median depends only on the middle value.",
                 twists=["A feature's mean is far above its median. What does that tell you about its shape?",
                         "Which models benefit from a log transform of a skewed feature, and which don't care?"]),
            card("How do you visualise the relationship between two numeric variables with a million rows?",
                 "A scatter plot with low alpha, a random sample, or a 2-D histogram/hexbin so dense regions don't become a solid blob.",
                 twists=["Why can an overplotted scatter suggest no relationship when there is one?"]),
            card("What does a bimodal histogram usually suggest?",
                 "Two different populations are mixed in one column, such as two customer types or two devices. Find the variable that separates them; it may be a useful feature or a reason to model groups separately.",
                 twists=["Why might a histogram with 5 bins look unimodal when the data has two peaks?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                incomes = pd.Series([20, 22, 25, 30, 200])
                print(float(incomes.mean()), float(incomes.median()))
            """, ["59.4 25.0", "25.0 59.4", "59.4 59.4", "29.25 25.0"], 0,
                    "One large value drags the mean up; the median is the middle value of the sorted list."),
            predict(r"""
                import numpy as np
                x = np.array([1, 2, 2, 3, 3, 3, 10])
                counts, edges = np.histogram(x, bins=3)
                print(counts.tolist(), edges.tolist())
            """, ["[6, 0, 1] [1.0, 4.0, 7.0, 10.0]", "[1, 2, 4] [1.0, 4.0, 7.0, 10.0]", "[3, 3, 1] [1.0, 4.0, 7.0, 10.0]", "[6, 1] [1.0, 5.5, 10.0]"], 0,
                    "Three equal bins span 1 to 10. Six values fall in the first bin, none in the middle, one in the last: a long right tail."),
            concept("You want to see whether `delivery_minutes` differs between five courier companies. Which plot?",
                    ["Box plot of delivery_minutes per company", "Scatter plot of company vs delivery_minutes",
                     "Pie chart of companies", "Correlation heatmap"], 0,
                    "A number across groups is the box plot's job: medians, spread and outliers side by side."),
        ],
    ),

    # ------------------------------------------------------------------ correlation
    topic(
        "ai-eda-correlation", "Correlation, causation and Simpson's paradox", "interview", 3, 5, 24,
        covers=[
            "Pearson correlation measures linear association, -1 to 1",
            "zero correlation does not mean no relationship",
            "Spearman for monotonic relationships and robustness to outliers",
            "correlation is not causation: confounders, reverse causation, chance",
            "Simpson's paradox with a worked example",
            "what correlation means for feature selection",
        ],
        brief=md(r"""
            - **Pearson** correlation (`df.corr()`) runs from -1 to 1 and measures how well a **straight line** fits two variables.
            - 0 doesn't mean unrelated: `y = x**2` on symmetric `x` has correlation 0 and a perfect relationship.
            - **Spearman** (`method="spearman"`) correlates ranks: it catches any monotonic trend and resists outliers.
            - Correlation is not causation. A **confounder** can drive both variables, the arrow can point backwards, or it can be chance.
            - **Simpson's paradox**: a trend in every subgroup can flip when the groups are pooled, because group sizes differ.
            - For ML, correlation suggests useful features; it doesn't say what happens if you change them.
            - **Trap:** a single outlier can create or destroy a Pearson correlation. Always plot it.
        """),
        deep=md(r"""
            ### What Pearson measures
            Pearson's r is the covariance of two variables divided by the product of their standard deviations. It is +1 for a perfect rising line, -1 for a perfect falling line, and near 0 when no straight line fits. It says nothing about slope: `y = 0.01x` and `y = 100x` both give r = 1.

            ```python
            import pandas as pd
            x = pd.Series([-2, -1, 0, 1, 2])
            x.corr(x ** 2)          # 0.0  perfect U-shape, zero linear correlation

            a = pd.Series([1, 2, 3, 4, 100])
            b = pd.Series([2, 4, 6, 8, 10])
            a.corr(b)                       # about 0.72  dragged by one outlier
            a.corr(b, method="spearman")    # 1.0   ranks agree perfectly
            ```
            **Spearman** replaces values by their ranks, so it measures whether y tends to rise when x rises, in any shape, and one extreme value moves only one rank.

            For a whole table: `df.corr(numeric_only=True)`. For the target: `df.corr(numeric_only=True)["target"].sort_values()`.

            ### Why correlation is not causation
            Ice-cream sales and drowning deaths rise together because hot weather drives both. Weather is a **confounder**: a third variable that causes both. Other explanations:
            - **Reverse causation**: fitness-app users are fitter, but partly because fit people are the ones who install fitness apps.
            - **Chance**: test enough column pairs and some correlate strongly by luck.
            - **Selection**: if you only study admitted students, test score and interview score can look negatively related even if they aren't in the population.

            Causal claims need an experiment (A/B test) or careful causal methods. A predictive model can use correlated features legitimately; it just can't tell you what happens when you intervene.

            ### Simpson's paradox: a worked example
            Two hospitals, survival by patient severity:
            ```python
            d = pd.DataFrame({
                "hosp": ["A", "A", "B", "B"],
                "sev":  ["mild", "severe", "mild", "severe"],
                "n":    [100, 400, 400, 100],
                "surv": [95, 240, 360, 50],
            })
            (d["surv"] / d["n"]).tolist()           # [0.95, 0.6, 0.9, 0.5]
            tot = d.groupby("hosp")[["surv", "n"]].sum()
            (tot["surv"] / tot["n"]).tolist()       # [0.67, 0.82]
            ```
            A is better for mild patients (95% vs 90%) and for severe patients (60% vs 50%). Pooled, A looks worse (67% vs 82%). The reason: 80% of A's patients are severe, against 20% of B's. Severity drives both which hospital and who survives, so the pooled comparison mostly measures case mix.

            The lesson for EDA: before trusting an overall rate or correlation, break it down by the obvious grouping variables (segment, region, time period, device) and check that the story holds in each.

            ### Correlation and features
            - High correlation with the target suggests a useful feature, or a leak if it is suspiciously high.
            - Two features correlated near ±1 carry mostly the same information. That inflates the variance of linear-model coefficients (multicollinearity); regularisation or dropping one helps. Trees mostly don't mind, though importance gets split between the pair.
            - Low correlation with the target doesn't mean useless: the relationship may be non-linear or only matter in interaction with another feature.

            **Use it when** screening features and before any claim of the form "X increases Y".
        """),
        interview=[
            card("What does a Pearson correlation of 0 tell you?",
                 "Only that there is no linear relationship. The variables can still be strongly related in a non-linear way, like `y = x²` over a symmetric range.",
                 twists=["Which is NOT true: (a) r = 0 means independent, (b) r = 1 means y is a perfect linear function of x, (c) r doesn't depend on the slope's size."], trap=True),
            card("When would you use Spearman instead of Pearson?",
                 "When the relationship may be monotonic but not linear, or when outliers could distort Pearson. Spearman correlates the ranks, so only order matters.",
                 twists=["One extreme point turns r = 0.1 into r = 0.8. Which coefficient would have stayed near the truth?"]),
            card("Explain why correlation doesn't imply causation, with an example.",
                 "A confounder can drive both variables: hot weather raises both ice-cream sales and drownings. The causal arrow can also run backwards, or the correlation can be chance or a product of how the data was selected.",
                 twists=["Users who enable notifications churn less. Should the product force notifications on? What would you check?"], trap=True),
            card("What is Simpson's paradox?",
                 "A trend that holds within every subgroup reverses or disappears when the groups are combined, because the groups differ in size and in a variable that affects the outcome. Example: one hospital has better survival for both mild and severe cases but worse overall because it treats mostly severe cases.",
                 twists=["Your new model beats the old one on every region separately but loses overall. How is that possible?",
                         "How do you protect an A/B test analysis from Simpson's paradox?"]),
            card("Two features have correlation 0.98. Does it matter?",
                 "For linear models, yes: near-duplicate features make coefficients unstable and hard to interpret (multicollinearity). Regularisation or dropping one helps. Tree models predict fine, but importance is split between them.",
                 twists=["Why might dropping one of two highly correlated features not change a random forest's accuracy?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                x = pd.Series([-2, -1, 0, 1, 2])
                print(round(float(x.corr(x ** 2)), 3), round(float(x.corr(x * 3)), 3))
            """, ["0.0 1.0", "1.0 1.0", "0.0 3.0", "-1.0 1.0"], 0,
                    "A symmetric U-shape has zero linear correlation. Scaling by 3 is still a perfect line, and r ignores slope size."),
            predict(r"""
                import pandas as pd
                a = pd.Series([1, 2, 3, 4, 100])
                b = pd.Series([2, 4, 6, 8, 10])
                print(round(float(a.corr(b)), 2), round(float(a.corr(b, method="spearman")), 2))
            """, ["0.72 1.0", "1.0 1.0", "0.72 0.72", "1.0 0.72"], 0,
                    "The ranks agree perfectly, so Spearman is 1. Pearson is pulled down by the single extreme value."),
            predict(r"""
                import pandas as pd
                d = pd.DataFrame({"hosp": ["A", "A", "B", "B"], "n": [100, 400, 400, 100],
                                  "surv": [95, 240, 360, 50]})
                tot = d.groupby("hosp")[["surv", "n"]].sum()
                print((d["surv"] / d["n"]).round(2).tolist(), (tot["surv"] / tot["n"]).round(2).tolist())
            """, ["[0.95, 0.6, 0.9, 0.5] [0.67, 0.82]", "[0.95, 0.6, 0.9, 0.5] [0.78, 0.7]",
                  "[0.95, 0.6, 0.9, 0.5] [0.82, 0.67]", "[0.95, 0.9, 0.6, 0.5] [0.67, 0.82]"], 0,
                    "A wins in both rows of each group (mild, then severe), yet loses pooled: 335/500 vs 410/500, because most of A's patients are in the low-survival group."),
            concept("Customers who use the mobile app spend 40% more. What can you conclude?",
                    ["App users spend more on average; the app may or may not cause it",
                     "Pushing everyone to the app will raise spend by 40%",
                     "The correlation must be causal because it is large",
                     "Nothing, because correlation is meaningless"], 0,
                    "Heavy spenders may be the ones who install the app (reverse causation or a confounder like loyalty). Only an experiment shows the effect of the app itself."),
        ],
    ),

    # ------------------------------------------------------------------ outliers
    topic(
        "ai-eda-outliers", "Outliers: finding them and deciding what to do", "core", 2, 4, 20,
        covers=[
            "IQR rule (Tukey fences at 1.5 IQR)",
            "z-score rule and why outliers mask themselves",
            "small samples can't reach |z| > 3",
            "robust alternatives: median and MAD",
            "errors vs real extremes: when to keep them",
            "options: fix, drop, cap (winsorise), log-transform, robust models",
            "fit thresholds on training data only",
        ],
        brief=md(r"""
            - **IQR rule:** IQR = Q3 - Q1; flag values below `Q1 - 1.5*IQR` or above `Q3 + 1.5*IQR`. Robust because quartiles barely move when extremes change.
            - **z-score rule:** flag `|x - mean| / std > 3`. Outliers inflate the mean and std they're measured with, so they can hide themselves.
            - With n points, the largest possible |z| (sample std) is `(n-1)/√n`: with 10 or fewer points, nothing can exceed 3.
            - First ask **error or real?** Impossible values (age 250, negative price) are errors: fix or set to NaN. Real extremes (a big order, fraud) are often the signal.
            - Options: cap at training percentiles, `log1p` transform, robust models (trees, Huber loss).
            - **Trap:** deleting "outliers" in a fraud or anomaly problem deletes the cases you need to catch.
        """),
        deep=md(r"""
            An outlier is a value far from the rest. The useful question is not "is it far?" but "is it wrong, or rare and real?"

            ### IQR rule
            ```python
            import pandas as pd
            s = pd.Series([10, 12, 11, 13, 12, 95])

            q1, q3 = s.quantile([0.25, 0.75])     # 11.25, 12.75
            iqr = q3 - q1                          # 1.5
            low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            s[(s < low) | (s > high)].tolist()     # [95]
            ```
            These are the same fences a box plot uses for its whiskers by default. Quartiles depend on the middle half of the data, so one huge value doesn't move them. On a skewed feature like income the rule flags many legitimate high earners; apply it to `log1p(income)` instead, or simply look at the tail.

            ### z-score rule
            ```python
            z = (s - s.mean()) / s.std()
            z.round(2).tolist()   # [-0.46, -0.4, -0.43, -0.37, -0.4, 2.04]
            ```
            95 is obviously odd, yet its z-score is only about 2, so a `|z| > 3` rule misses it. The outlier pulled the mean up to 25.5 and inflated the std, which shrank its own z-score. This is called **masking**. There is also a hard limit: with n points and the sample std, no z-score can exceed `(n - 1) / √n`. That is about 1.79 for n = 5 and 2.85 for n = 10, so on small samples the 3-sigma rule can never fire.

            A robust version replaces mean and std with the **median** and **MAD** (median absolute deviation), which extremes barely affect:
            ```python
            med = s.median()                    # 12.0
            mad = (s - med).abs().median()      # 1.0
            robust_z = (s - med) / (1.4826 * mad)
            ```
            The 1.4826 factor makes MAD comparable to a standard deviation for normally distributed data. Here 95 scores around 56.

            ### Error or real?
            - **Errors**: impossible or placeholder values (age 0 or 250, `-999`, a timestamp in 1970, a price in paise mixed with rupees). Fix them if you can, else set to NaN and treat as missing.
            - **Real extremes**: a corporate order, a viral post, a fraudulent transaction. They are part of the world the model will see. Dropping them makes validation look better and production worse.

            ### What to do with real extremes
            - **Cap (winsorise)** at percentiles learned on training data: `upper = X_train["spend"].quantile(0.99)`, then `.clip(upper=upper)` on train and test.
            - **Transform**: `np.log1p` compresses a long right tail.
            - **Choose a robust model or loss**: tree ensembles split on order, so extreme values affect them far less than linear models; Huber or absolute-error loss down-weights big residuals in regression.
            - **Keep and flag**: add an `is_extreme` feature.

            Thresholds are learned parameters. Computing percentiles or means on all data before splitting leaks test information.

            ### Outliers in the target
            A few huge target values dominate squared-error loss. Consider predicting `log1p(y)`, using a robust loss, or reporting MAE alongside RMSE.

            **Use it when** a histogram or box plot shows a long tail, or `describe()` shows a max far from the 75th percentile.
        """),
        interview=[
            card("How do you detect outliers in one numeric feature?",
                 "Plot it (histogram, box plot), then use a rule: the IQR rule flags values beyond 1.5 IQR from the quartiles; a z-score rule flags |z| > 3. For skewed or small data prefer the IQR rule or a median/MAD robust z-score.",
                 twists=["Why is the IQR rule more robust than the z-score rule?"]),
            card("Why can the z-score method miss an obvious outlier?",
                 "The outlier inflates the mean and standard deviation used to compute its own z-score, shrinking it (masking). In small samples, |z| is bounded by (n-1)/√n, so with 10 points nothing can pass 3.",
                 twists=["In a sample of 6 values, one is 8x the others. Its z-score is 2.04. What's going on?"], trap=True),
            card("Should you remove outliers?",
                 "Only if they're errors. Impossible or placeholder values should be fixed or set to missing. Real extremes are part of the data the model will face; keep them and cap, transform, or use a robust model instead. In fraud or anomaly detection, the outliers are the target.",
                 twists=["Removing outliers improved validation RMSE by 20%. Why might production error get worse?"], trap=True),
            card("How would you handle a long right tail in a feature for a linear model?",
                 "Apply a log transform (`log1p` if zeros exist), or cap at a training-set percentile. Both reduce the leverage of extreme values on the fitted line.",
                 twists=["Why doesn't a log transform change a decision tree's predictions much?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                s = pd.Series([10, 12, 11, 13, 12, 95])
                q1, q3 = s.quantile([0.25, 0.75]).tolist()
                iqr = q3 - q1
                print(q1, q3, s[(s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)].tolist())
            """, ["11.25 12.75 [95]", "11.0 13.0 [95]", "11.25 12.75 []", "11.25 12.75 [10, 95]"], 0,
                    "pandas interpolates quartiles linearly: 11.25 and 12.75. The upper fence is 15, so only 95 is flagged."),
            predict(r"""
                import pandas as pd
                s = pd.Series([10, 12, 11, 13, 12, 95])
                z = (s - s.mean()) / s.std()
                print(round(float(z.max()), 2), int((z.abs() > 3).sum()))
            """, ["2.04 0", "7.95 1", "3.5 1", "2.04 1"], 0,
                    "The outlier inflates the mean and std, so its own z-score is only about 2 and the 3-sigma rule flags nothing (masking)."),
            review("An AI wrote this to clean a transaction dataset for a fraud model. What's wrong?",
                   r"""
                   q1, q3 = df["amount"].quantile([0.25, 0.75])
                   iqr = q3 - q1
                   df = df[df["amount"].between(q1 - 1.5 * iqr, q3 + 1.5 * iqr)]
                   X_train, X_test, y_train, y_test = train_test_split(X(df), df["is_fraud"])
                   """,
                   ["Line 3: drops the unusual amounts, which are often the fraud cases, and fits the fences on all data before splitting",
                    "Line 1: quantile needs a sorted Series",
                    "Line 3: `between` excludes both ends",
                    "Nothing is wrong"], 0,
                   "In fraud detection the extremes are signal, and the test set will no longer contain the hard cases. Thresholds should also be learned on the training split only."),
        ],
    ),

    # ------------------------------------------------------------------ bias and leakage
    topic(
        "ai-eda-bias-leakage", "Bias in data and spotting leakage early", "interview", 3, 5, 24,
        covers=[
            "sampling/selection bias: data that doesn't represent where the model will run",
            "survivorship bias",
            "label bias and historical bias",
            "target leakage: features that encode the label or come from the future",
            "train-test contamination: preprocessing on all data, duplicates, same entity in both splits",
            "warning signs: near-perfect scores, one dominant feature",
            "the 'known at prediction time?' test and how to fix leaks",
        ],
        brief=md(r"""
            - **Sampling bias**: training data doesn't match where the model will run (only urban users, only weekdays, only one hospital).
            - **Survivorship bias**: only records that "survived" a filter remain: approved loans, companies still trading, users who didn't uninstall.
            - **Label bias**: labels reflect past human decisions (who got audited, who got hired), so a model learns those decisions.
            - **Target leakage**: a feature contains the answer or comes from after the prediction moment, like `refund_issued` for predicting fraud.
            - **Contamination**: test rows influence training via scaling or imputing on all data, duplicates, or the same customer in both splits.
            - Warning signs: accuracy near 100%, one feature dominating importance, a feature that is missing for exactly one class.
            - **Trap:** a random split on time-ordered data lets the model learn from the future; split by time.
        """),
        deep=md(r"""
            Bias and leakage both make offline numbers lie. Bias means the data doesn't represent the real world; leakage means the evaluation sees information it won't have in production. EDA is the cheapest place to catch both.

            ### Bias in how data was collected
            - **Sampling (selection) bias**: a symptom checker trained on hospital admissions sees only people sick enough to be admitted; a churn model trained on one country is deployed in five. Compare feature distributions between training data and the population you'll serve.
            - **Survivorship bias**: a credit model trained only on approved loans has never seen how rejected applicants would have repaid. A "what makes startups succeed" dataset built from companies still operating omits those that failed.
            - **Label (historical) bias**: if past fraud labels exist only for transactions someone chose to investigate, the model learns the investigators' choices. Hiring or lending labels can encode past discrimination.
            - **Measurement bias**: the same quantity recorded differently by source (two sensor models, a form field that changed in March).

            In EDA, slice key metrics by source, region, time period and demographic groups, and ask who is missing from the data entirely.

            ### Target leakage
            A feature leaks when it would not be available, in that form, at the moment the prediction is made.
            - `cancellation_reason` for predicting churn: it is only filled in after someone churns.
            - `days_in_hospital` for predicting admission.
            - `last_login` taken from a snapshot made after the label date.
            - An aggregate like "customer's average order value" computed over a period that includes the future.

            Quick screen: check how each feature relates to the target, and how its missingness does.
            ```python
            import pandas as pd
            churn = pd.DataFrame({"churned": [0, 0, 1, 1],
                                  "cancel_reason": [None, None, "price", "moved"]})
            churn["cancel_reason"].notna().groupby(churn["churned"]).mean().tolist()
            # [0.0, 1.0]  filled in for exactly the churners
            ```
            A feature that separates the classes perfectly, or a validation AUC around 0.99 on a hard business problem, should be treated as a leak until proven otherwise.

            ### Train-test contamination
            - **Preprocessing on all data**: fitting a scaler, imputer, encoder, PCA or feature selector before the split.
            - **Duplicates** across train and test.
            - **Same entity in both splits**: several rows per patient or customer split randomly lets the model recognise the person. Use `GroupKFold` or split by ID.
            - **Time**: a random split of time-ordered data trains on the future. Train on earlier periods, test on later ones (`TimeSeriesSplit`).
            - **Tuning on the test set**: choosing hyperparameters by test score turns the test set into a training set. Use a validation split or cross-validation.

            ### The fix
            - For every feature, write down when it becomes known. Drop anything known only after the prediction time.
            - Split first (by time or group if relevant), then explore and engineer features on the training part.
            - Put all fitted preprocessing in a scikit-learn `Pipeline` so cross-validation refits it per fold.
            ```python
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import cross_val_score

            pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            scores = cross_val_score(pipe, X_train, y_train, cv=5)
            ```

            **Use it when** you design the split and before you believe any score that looks too good.
        """),
        interview=[
            card("What is data leakage? Give examples.",
                 "Information available during training or evaluation that won't be available at prediction time, making scores too optimistic. Examples: a feature filled only after the outcome (cancellation reason for churn), scaling or imputing on all data before splitting, duplicates or the same customer in train and test, and a random split on time-ordered data.",
                 twists=["Which is NOT leakage: (a) StandardScaler fitted on train and applied to test, (b) target-mean encoding computed on all rows, (c) using next month's balance as a feature?"]),
            card("Your model gets 0.99 AUC on its first try. What do you do?",
                 "Assume leakage until proven otherwise. Check feature importances for one dominant feature, ask when each top feature becomes known, check whether its missingness tracks the label, look for duplicates or shared IDs across splits, and confirm preprocessing was fitted on training data only.",
                 twists=["The top feature is `account_closed_date`, and it is NaN for every non-churner. What happened?"], trap=True),
            card("What is survivorship bias? Give an ML example.",
                 "Data contains only cases that passed some filter, so the failures are invisible. A credit model trained only on approved loans never sees how rejected applicants would have repaid; a dataset of current users omits those who already left.",
                 twists=["Why can't you fix survivorship bias just by collecting more of the same data?"]),
            card("How should you split data with several rows per patient?",
                 "By patient, so all of a patient's rows are in one split (e.g. `GroupKFold` or a split on unique IDs). A random row split lets the model recognise patients it already saw, inflating the score.",
                 twists=["Your image model scores far lower in a new hospital than in validation. Name two data reasons."]),
            card("What is sampling bias and how would you spot it in EDA?",
                 "The training data doesn't represent the population where the model will run, such as one region or one device type. Compare feature and label distributions between the training data and production or target-population data, and slice metrics by segment.",
                 twists=["A loan model trained on applicants from a mobile app is rolled out to branch customers. What could go wrong?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                churn = pd.DataFrame({"churned": [0, 0, 1, 1, 0],
                                      "cancel_reason": [None, None, "price", "moved", None]})
                print(churn["cancel_reason"].notna().groupby(churn["churned"]).mean().tolist())
            """, ["[0.0, 1.0]", "[1.0, 0.0]", "[0.4, 0.6]", "[0.0, 0.5]"], 0,
                    "The feature is present only for churners: its mere presence gives away the label. That's target leakage."),
            review("An AI wrote this to train a churn model. What's wrong?",
                   r"""
                   X = StandardScaler().fit_transform(df[features])
                   X_train, X_test, y_train, y_test = train_test_split(
                       X, df["churned"], test_size=0.2, random_state=0)
                   model = LogisticRegression().fit(X_train, y_train)
                   """,
                   ["Line 1: the scaler is fitted on all rows, so test statistics leak into training; split first or use a Pipeline",
                    "Line 2: `random_state=0` leaks the test set",
                    "Line 4: LogisticRegression needs unscaled data",
                    "Nothing is wrong"], 0,
                   "The scaler learns means and stds from the test rows too. Fit it on `X_train` only, or put it in a Pipeline so cross-validation refits it per fold."),
            review("An AI wrote this split for a model that forecasts next week's demand. What's wrong?",
                   r"""
                   X_train, X_test, y_train, y_test = train_test_split(
                       df[features], df["demand_next_week"],
                       test_size=0.2, shuffle=True, random_state=0)
                   """,
                   ["Line 3: a shuffled split mixes future weeks into training; split by time so test is later than train",
                    "Line 3: test_size should be 0.3",
                    "Line 2: the target column name is too long",
                    "Nothing is wrong"], 0,
                   "With shuffling, the model trains on weeks after the ones it's tested on, which never happens in production. Train on earlier dates and test on later ones."),
            concept("Which feature is most likely to leak the target when predicting hospital readmission within 30 days?",
                    ["Number of follow-up visits in the 30 days after discharge", "Age at admission",
                     "Number of prior admissions", "Diagnosis code at discharge"], 0,
                    "Follow-up visits after discharge happen during the period being predicted, so they aren't known when the prediction is made."),
        ],
        docs="https://scikit-learn.org/stable/common_pitfalls.html",
    ),
]
