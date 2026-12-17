from lib import card, concept, md, predict, review, topic

STAGE = {"no": 3, "id": "ai-pandas", "title": "pandas", "goal": "Load, select, filter, group, join and clean tabular data with pandas without silent bugs."}

TOPICS = [
    # ------------------------------------------------------------------ Series, DataFrame, reading
    topic(
        "ai-pd-dataframes", "Series, DataFrames and reading data", "core", 3, 4, 20,
        covers=[
            "Series = 1-D values + index; DataFrame = columns of Series sharing one index",
            "read_csv (usecols, dtype, parse_dates, index_col) and read_parquet",
            "why Parquet beats CSV for ML data",
            "head, tail, shape, info, describe, dtypes",
            "the index: labels, set_index, reset_index",
            "index alignment in arithmetic produces NaN",
            "pandas 3 stores text as the str dtype",
        ],
        brief=md(r"""
            - A **Series** is a 1-D array of values plus an **index** of labels. A **DataFrame** is a table of Series (columns) that share one index.
            - `pd.read_csv("x.csv", usecols=[...], parse_dates=["date"])` loads text; `pd.read_parquet("x.parquet")` loads a typed, compressed, columnar file (needs `pyarrow`).
            - First look: `df.head()`, `df.shape`, `df.info()` (dtypes, non-null counts, memory), `df.describe()` (count, mean, std, quartiles).
            - The index is labels, not positions. `set_index("id")` promotes a column; `reset_index()` turns it back into a column and restores 0..n-1.
            - Arithmetic **aligns on labels**: adding two Series with different indexes gives `NaN` where a label is missing on one side.
            - pandas 3 stores text columns as the `str` dtype, not `object`.
            - **Trap:** `df["a"]` is a Series, `df[["a"]]` is a one-column DataFrame. Shapes `(n,)` vs `(n, 1)` break code that expects the other.
        """),
        deep=md(r"""
            A DataFrame is a dict of columns, each a Series, all lined up on the same **index**. Each column has one dtype, which is why column-wise maths is fast and row-wise loops are slow.

            ```python
            import pandas as pd

            df = pd.DataFrame({"city": ["Pune", "Delhi"], "temp": [31.5, 38.0]})
            df.shape          # (2, 2)
            df["temp"]        # Series, shape (2,)
            df[["temp"]]      # DataFrame, shape (2, 1)
            df.columns.tolist()  # ['city', 'temp']
            ```

            ### Reading files
            ```python
            df = pd.read_csv(
                "sales.csv",
                usecols=["order_id", "date", "amount", "region"],
                parse_dates=["date"],
                dtype={"region": "category"},
            )
            df = pd.read_parquet("sales.parquet")
            ```
            CSV is plain text, so pandas guesses every dtype on each load. Dates arrive as strings unless you pass `parse_dates`, and an ID like `00123` becomes the integer `123` unless you set its dtype to `str`. **Parquet** stores the schema, compresses each column and lets you read only the columns you need, so it loads faster and the dtypes survive the round trip. For anything you reload often, save it as Parquet once.

            ### The first five calls
            ```python
            df.head(3)        # first rows (tail() for the last)
            df.shape          # (rows, cols)
            df.info()         # dtype and non-null count per column, memory use
            df.describe()     # numeric summary: count, mean, std, min, quartiles, max
            df.dtypes         # one dtype per column
            ```
            `describe()`'s `count` excludes missing values, so comparing it with `len(df)` shows gaps fast. Use `describe(include="all")` to add text columns (unique values, most common value).

            ### The index
            The index labels rows. It is what `.loc` looks up, what `groupby` results are keyed by, and what arithmetic aligns on.
            ```python
            a = pd.Series([1, 2], index=["x", "y"])
            b = pd.Series([10, 20], index=["y", "z"])
            (a + b).tolist()   # [nan, 12.0, nan]  labels x, y, z
            ```
            Only `y` exists on both sides; the others become `NaN` (and the result turns float). This protects you from adding mismatched rows by position, but surprises people who expected `[11, 22]`. Use `a.values + b.values` only when you are sure the order matches.

            ```python
            df = df.set_index("order_id")   # labels are now order ids
            df = df.reset_index()           # back to a column; index is 0..n-1 again
            ```
            After filtering or sorting, the index keeps the old labels, with gaps or out of order. Call `reset_index(drop=True)` before code that assumes positions 0..n-1.

            ### Text dtype in pandas 3
            pandas 3 infers text columns as the dedicated `str` dtype instead of the generic `object`. Missing text is still `NaN`, and `.str` methods work as before. Code that checks `dtype == object` to find text columns needs updating; `df.select_dtypes(include="str")` is the clear way to pick them.

            **Use it when** starting any tabular ML work: load, check shape and dtypes, then look at a few rows before you touch a model.
        """),
        interview=[
            card("What is the difference between a Series and a DataFrame?",
                 "A Series is a one-dimensional array of values with an index. A DataFrame is a two-dimensional table whose columns are Series sharing one index; each column has its own dtype.",
                 twists=["What are the shapes of `df['a']` and `df[['a']]`, and why does it matter for scikit-learn?"]),
            card("Why would you store a training dataset as Parquet instead of CSV?",
                 "Parquet keeps the schema (dtypes, dates, categories), compresses by column and lets you read a subset of columns, so loads are smaller and faster and nothing gets re-guessed. CSV is plain text: every load re-parses types, and leading zeros or date formats can change silently.",
                 twists=["An ID column `00042` comes back as `42` after reloading a CSV. Why, and how do you stop it?"]),
            card("What does index alignment mean in pandas?",
                 "Operations between Series or DataFrames match rows by index label, not by position. Labels present on only one side produce `NaN`.",
                 twists=["`s1 + s2` returns more rows than either input and half are NaN. What happened?",
                         "When is aligning by label exactly what you want, and when is it a bug?"], trap=True),
            card("What do `info()` and `describe()` each tell you?",
                 "`info()` shows each column's dtype, non-null count and memory use: good for spotting missing values and wrong types. `describe()` gives summary statistics (count, mean, std, min, quartiles, max) for numeric columns by default.",
                 twists=["`describe()` shows `count` 9,400 for a column in a 10,000-row frame. What does that tell you?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                a = pd.Series([1, 2], index=["x", "y"])
                b = pd.Series([10, 20], index=["y", "z"])
                print((a + b).tolist())
            """, ["[nan, 12.0, nan]", "[11, 22]", "[11.0, 22.0]", "[1, 12, 20]"], 0,
                    "Arithmetic aligns on labels. Only `y` is on both sides; `x` and `z` get `NaN`, which also makes the result float."),
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
                print(df["a"].shape, df[["a"]].shape)
            """, ["(3,) (3, 1)", "(3, 1) (3, 1)", "(3,) (3,)", "(1, 3) (3, 1)"], 0,
                    "A single label gives a Series; a list of labels gives a DataFrame, even with one column."),
            concept("Why do dtypes usually survive a save-and-reload with Parquet but not with CSV?",
                    ["Parquet stores the schema with the data; CSV is untyped text that is re-parsed on load",
                     "CSV files are compressed, which loses type information",
                     "pandas refuses to infer dtypes from CSV",
                     "Parquet converts every column to strings"], 0,
                    "CSV has no type information, so pandas guesses on every read. Parquet writes the dtypes into the file."),
        ],
        skill="ml-pandas",
        docs="https://pandas.pydata.org/docs/user_guide/10min.html",
    ),

    # ------------------------------------------------------------------ selecting
    topic(
        "ai-pd-selecting", "Selecting with [], loc and iloc", "core", 3, 5, 22,
        covers=[
            "[] for columns, a list of columns, or a row slice",
            "loc is label-based, iloc is position-based",
            "loc slices include the end label; iloc slices exclude the end",
            "loc with a boolean mask and a column to assign",
            "pandas 3: s[0] on a non-integer index raises KeyError (no positional fallback)",
            "copy-on-write: every selection behaves as a copy",
            "chained assignment never updates the original in pandas 3",
        ],
        brief=md(r"""
            - `df["col"]` picks a column; `df[["a", "b"]]` picks several; `df[0:3]` slices rows by position.
            - `df.loc[rows, cols]` uses **labels**; `df.iloc[rows, cols]` uses **positions**.
            - `loc` slices **include** the end label: `s.loc["a":"c"]` has `c`. `iloc` slices exclude the end, like Python.
            - In pandas 3, `s[0]` is always a label lookup. On a string index it raises `KeyError`; use `s.iloc[0]`.
            - Assign with one `loc` call: `df.loc[df["age"] < 0, "age"] = 0`.
            - pandas 3 uses **copy-on-write**: any selection behaves as a copy, so changing it never changes `df`.
            - **Trap:** chained assignment like `df[df.age < 0]["age"] = 0` does nothing to `df` (pandas warns with `ChainedAssignmentError`).
        """),
        deep=md(r"""
            ### Three ways in
            ```python
            import pandas as pd
            df = pd.DataFrame({"name": ["Asha", "Ben", "Chen"], "age": [25, 31, 42]},
                              index=["u1", "u2", "u3"])

            df["age"]              # one column -> Series
            df[["name", "age"]]    # several columns -> DataFrame
            df[0:2]                # rows by position (u1, u2)

            df.loc["u2", "age"]    # 31     label row, label column
            df.loc["u1":"u2"]      # u1 AND u2: loc slices include the end
            df.iloc[0, 1]          # 25     first row, second column
            df.iloc[0:2]           # positions 0 and 1 (end excluded)
            df.iloc[-1]            # last row
            ```
            `[]` is overloaded: a string means a column, a slice means rows, a boolean Series means filter rows. When the meaning matters, say it with `loc` or `iloc`.

            ### Why loc includes the end
            Labels are not numbers you can add 1 to. "Every row from `u1` to `u2`" only makes sense if `u2` is in. The catch is that a label slice follows the **current order** of the index, not sorted order:
            ```python
            s = pd.Series([3, 1, 2]).sort_values()  # index is now [1, 2, 0]
            s.loc[0:1].tolist()    # []   label 0 comes after label 1 here
            s.iloc[0:1].tolist()   # [1]  the first position
            ```

            ### No more positional fallback
            In pandas 3, `Series[...]` with an integer is always a label lookup. `pd.Series([1, 2], index=["a", "b"])[0]` raises `KeyError`. On a default 0..n-1 index labels and positions coincide, which hides the bug until the data is filtered or sorted. Use `.iloc` whenever you mean position.

            ### Copy-on-write (pandas 3)
            Copy-on-write is the only mode in pandas 3. Every object you get from indexing behaves as an independent copy: modifying it never touches the parent, and the parent's changes never leak in. pandas only copies the data when one side is actually written to, so selection stays cheap.
            ```python
            col = df["age"]
            col.iloc[0] = 99       # changes col only; df["age"] is unchanged
            ```
            The old `SettingWithCopyWarning` is gone because the ambiguity it warned about no longer exists.

            ### The chained-assignment trap
            ```python
            df[df["age"] > 30]["age"] = 0        # filter makes a new object, then you edit that
            df["age"].fillna(0, inplace=True)    # same problem, via an inplace method
            ```
            Neither line changes `df`; pandas 3 emits a `ChainedAssignmentError` warning. Do it in one step on the original:
            ```python
            df.loc[df["age"] > 30, "age"] = 0
            df["age"] = df["age"].fillna(0)
            ```
            If you want a separate filtered table to edit, take it explicitly: `adults = df[df["age"] >= 18].copy()`. Under copy-on-write the `.copy()` is not required for correctness, but it states intent.

            **Use it when** you need specific rows or cells: `loc` when you know labels or have a mask, `iloc` when you mean "first", "last" or "rows 10-20".
        """),
        interview=[
            card("What's the difference between `loc` and `iloc`?",
                 "`loc` selects by index label and column name, and its slices include the end label. `iloc` selects by integer position and its slices exclude the end, like Python lists.",
                 twists=["On a DataFrame with the default RangeIndex, `df.loc[0:2]` and `df.iloc[0:2]` return different numbers of rows. How many each?",
                         "After `df = df.sort_values('price')`, does `df.loc[0]` still return the first row?"], trap=True),
            card("What is chained assignment and why doesn't it work?",
                 "It's assigning through two indexing steps, like `df[mask]['col'] = v`. The first step returns a new object, so the assignment edits that and the original is untouched. In pandas 3 this never works and pandas warns with `ChainedAssignmentError`. Use `df.loc[mask, 'col'] = v`.",
                 twists=["Why doesn't `df['col'].fillna(0, inplace=True)` change `df` in pandas 3?"], trap=True),
            card("What did copy-on-write change in pandas 3?",
                 "Every result of indexing now behaves as a copy: editing it never changes the parent and vice versa. Data is physically copied only when one side is written, so reads stay cheap. Views that silently propagated edits, and the `SettingWithCopyWarning`, are gone.",
                 twists=["Which is NOT true under copy-on-write: (a) `sub = df[['a']]; sub.loc[0, 'a'] = 9` leaves `df` unchanged; (b) selecting a column copies the whole array immediately; (c) chained assignment never updates `df`."]),
            card("What does `s[0]` do on a Series in pandas 3?",
                 "It looks up the label `0`. If the index has no such label (say, strings or a filtered index), it raises `KeyError`. There is no fallback to position anymore; use `s.iloc[0]` for the first element.",
                 twists=["Code that used `s[0]` worked on the full data but fails after filtering. Why?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                s = pd.Series([10, 20, 30, 40], index=["a", "b", "c", "d"])
                print(s.loc["a":"c"].tolist(), s.iloc[0:2].tolist())
            """, ["[10, 20, 30] [10, 20]", "[10, 20] [10, 20]", "[10, 20, 30] [10, 20, 30]", "[10, 20] [10, 20, 30]"], 0,
                    "`loc` slices include the end label; `iloc` slices stop before the end position."),
            predict(r"""
                import pandas as pd
                s = pd.Series([3, 1, 2]).sort_values()
                print(s.index.tolist(), s.loc[0:1].tolist(), s.iloc[0:1].tolist())
            """, ["[1, 2, 0] [] [1]", "[1, 2, 0] [1] [1]", "[0, 1, 2] [1, 2] [1]", "[1, 2, 0] [3, 1] [1]"], 0,
                    "Sorting keeps the labels. `loc[0:1]` runs from label 0 to label 1 in the current order, but label 0 is now last, so the slice is empty."),
            review("An AI wrote this to cap ages at 100. What's wrong?",
                   r"""
                   df = pd.read_parquet("users.parquet")
                   df[df["age"] > 100]["age"] = 100
                   train(df)
                   """,
                   ["Line 2: chained assignment edits a temporary copy, so `df` keeps the bad ages",
                    "Line 2: `>` should be `>=`",
                    "Line 1: read_parquet returns a read-only view",
                    "Nothing is wrong"], 0,
                   "The filter returns a new object and the assignment changes that. Use `df.loc[df['age'] > 100, 'age'] = 100` or `df['age'] = df['age'].clip(upper=100)`."),
            concept("`s = pd.Series([5, 6], index=['x', 'y'])`. What does `s[0]` do in pandas 3?",
                    ["Raises KeyError", "Returns 5", "Returns 6", "Returns a FutureWarning and 5"], 0,
                    "Integer keys in `[]` are labels in pandas 3. There's no label 0, so it raises; `s.iloc[0]` returns 5."),
        ],
        skill="ml-pandas",
        docs="https://pandas.pydata.org/docs/user_guide/indexing.html",
    ),

    # ------------------------------------------------------------------ filtering
    topic(
        "ai-pd-filtering", "Filtering rows", "core", 3, 4, 18,
        covers=[
            "boolean masks and df[mask]",
            "& | ~ instead of and/or/not, with brackets around each condition",
            "isin for membership",
            "between (inclusive by default)",
            "query strings and @variables",
            "comparisons with NaN are False",
        ],
        brief=md(r"""
            - A comparison on a column gives a **boolean mask**: `df["age"] > 30`. `df[mask]` keeps the True rows.
            - Combine masks with `&` (and), `|` (or), `~` (not). Put **brackets** around each condition: `df[(df.a > 1) & (df.b < 5)]`.
            - `and`/`or`/`not` raise `ValueError` ("truth value of a Series is ambiguous").
            - `df["city"].isin(["Pune", "Delhi"])` tests membership; `~` in front excludes them.
            - `df["x"].between(10, 20)` includes both ends by default.
            - `df.query("a > 1 and b < 5")` reads cleanly; refer to Python variables with `@limit`.
            - **Trap:** any comparison with `NaN` is False, so `~(df.x > 5)` keeps the missing rows while `df.x <= 5` drops them.
        """),
        deep=md(r"""
            ### Masks
            ```python
            import pandas as pd
            df = pd.DataFrame({"city": ["Pune", "Delhi", "Goa", "Pune"],
                               "price": [120, 300, 80, 210],
                               "rating": [4.1, 3.8, 4.6, 4.9]})

            mask = df["price"] > 100     # Series of True/False, same index as df
            df[mask]                     # rows 0, 1, 3
            int(mask.sum())              # 3   True counts as 1
            mask.mean()                  # 0.75  share of rows that match
            ```
            Summing or averaging a mask is the fastest way to count matches.

            ### Combining conditions
            ```python
            df[(df["price"] > 100) & (df["rating"] >= 4)]    # rows 0, 3
            df[(df["city"] == "Goa") | (df["price"] > 250)]  # rows 1, 2
            df[~(df["city"] == "Pune")]                      # rows 1, 2
            ```
            Python's `and`/`or` ask a whole Series for one True/False, which pandas refuses with `ValueError`. The brackets matter because `&` and `|` bind tighter than `>` and `==`. Without them, `df.price > 100 & df.rating >= 4` is read as `df.price > (100 & df.rating) >= 4`, a chained comparison that also ends in `ValueError`.

            ### isin, between, string methods
            ```python
            df[df["city"].isin(["Pune", "Goa"])]       # rows 0, 2, 3
            df[~df["city"].isin(["Pune", "Goa"])]      # row 1
            df[df["price"].between(80, 120)]           # rows 0, 2 (both ends included)
            df[df["price"].between(80, 120, inclusive="left")]  # row 2 only
            df[df["city"].str.startswith("P")]         # rows 0, 3
            ```

            ### query
            ```python
            limit = 100
            df.query("price > @limit and rating >= 4")
            df.query("city in ['Pune', 'Goa']")
            ```
            Inside `query`, `and`/`or`/`not` are allowed and `@name` pulls in a local variable. Column names with spaces need backticks: `` df.query("`unit price` > 5") ``. It is easy to read in notebooks; plain masks are easier to build programmatically.

            ### NaN in conditions
            Comparisons with `NaN` are always False. So `df[df.x > 5]` and `df[df.x <= 5]` together miss the rows where `x` is missing, and `~(df.x > 5)` quietly includes them. Decide what missing should mean and say it: `df[(df.x <= 5) | df.x.isna()]`.

            ### Filtering does not renumber
            The result keeps the original index labels (here 0 and 3, not 0 and 1). Use `.reset_index(drop=True)` if later code assumes positions, and `.iloc` for "first row of the result".

            **Use it when** you need a subset of rows: a cohort, a date window, rows to fix, or a quick count of how many rows meet a rule.
        """),
        interview=[
            card("Why does `df[(df.a > 1) and (df.b < 5)]` raise an error?",
                 "`and` needs a single True/False, but each side is a whole Series, so pandas raises `ValueError` about an ambiguous truth value. Use element-wise `&` instead.",
                 twists=["`df[df.a > 1 & df.b < 5]` also fails even with `&`. Why?"], trap=True),
            card("How do you keep rows whose `country` is one of a list, and how do you exclude them?",
                 "`df[df['country'].isin(lst)]` keeps them; `df[~df['country'].isin(lst)]` excludes them. It is much faster and clearer than chaining `==` with `|`.",
                 twists=["What does `~` do to a mask, and why not use `not`?"]),
            card("How do missing values behave in a filter?",
                 "Any comparison with NaN returns False, so NaN rows fail both `x > 5` and `x <= 5`. Negating a mask with `~` then flips them to True. Handle them explicitly with `isna()` or `notna()`.",
                 twists=["`len(df[df.x > 5]) + len(df[df.x <= 5])` is less than `len(df)`. Why?"], trap=True),
            card("What is `df.query` and when would you use it?",
                 "It filters with a string expression such as `\"price > @limit and city == 'Pune'\"`. It reads well and allows `and`/`or`; `@` refers to Python variables. Plain boolean masks are better when conditions are built in code.",
                 twists=["How do you reference a column called `unit price` inside `query`?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"a": [1, 2, 3, 4], "b": [9, 3, 8, 2]})
                print(df[(df.a > 1) & (df.b > 2)].index.tolist(), int((df.b > 2).sum()))
            """, ["[1, 2] 3", "[2] 3", "[1, 2, 3] 2", "[1, 2] 2"], 0,
                    "Rows 1 and 2 pass both tests. Summing a mask counts the True values: b > 2 holds for 9, 3 and 8."),
            predict(r"""
                import pandas as pd
                import numpy as np
                s = pd.Series([2.0, np.nan, 8.0])
                print((s > 5).tolist(), (~(s > 5)).tolist())
            """, ["[False, False, True] [True, True, False]", "[False, nan, True] [True, nan, False]",
                  "[False, False, True] [True, False, False]", "Error: TypeError"], 0,
                    "Comparing NaN gives False, and `~` flips it to True, so the negated mask includes the missing row."),
            predict(r"""
                import pandas as pd
                s = pd.Series([10, 15, 20, 25])
                print(s.between(10, 20).tolist())
            """, ["[True, True, True, False]", "[False, True, False, False]", "[True, True, False, False]", "[False, True, True, False]"], 0,
                    "`between` includes both ends by default (`inclusive='both'`)."),
            review("An AI wrote this to keep active users from India or Nepal. What's wrong?",
                   r"""
                   keep = df["active"] & df["country"] == "IN" | df["country"] == "NP"
                   users = df[keep]
                   """,
                   ["Line 1: no brackets, so `&` and `|` run before `==` and the mask is wrong or raises",
                    "Line 1: should use `and` and `or`",
                    "Line 2: needs `.loc[keep]`",
                    "Nothing is wrong"], 0,
                   "`&` and `|` bind tighter than `==`. Write `df['active'] & df['country'].isin(['IN', 'NP'])`."),
        ],
        skill="ml-pandas",
        docs="https://pandas.pydata.org/docs/user_guide/indexing.html",
    ),

    # ------------------------------------------------------------------ groupby
    topic(
        "ai-pd-groupby", "groupby: split-apply-combine", "core", 3, 5, 24,
        covers=[
            "split-apply-combine",
            "single aggregations and the group keys becoming the index",
            "several aggregations: agg lists and named aggregation",
            "as_index=False / reset_index",
            "agg reduces, transform returns one value per original row",
            "size counts rows, count skips NaN",
            "filter to keep whole groups",
        ],
        brief=md(r"""
            - `groupby` **splits** rows by key, **applies** a function per group, and **combines** the results.
            - `df.groupby("team")["pts"].mean()` gives one row per team; the keys become the index (`as_index=False` or `.reset_index()` to keep them as a column).
            - Several stats at once: `.agg(["mean", "max"])`, or named: `.agg(total=("pts", "sum"), games=("pts", "size"))`.
            - `agg` shrinks to one row per group. `transform` returns a value for **every original row**, aligned to `df`, e.g. `df["pts"] / df.groupby("team")["pts"].transform("sum")`.
            - `size()` counts rows; `count()` counts non-missing values.
            - `.filter(lambda g: len(g) > 10)` keeps or drops whole groups.
            - **Trap:** using `agg` output as a new column misaligns; use `transform` for per-row features.
        """),
        deep=md(r"""
            ### Split, apply, combine
            ```python
            import pandas as pd
            df = pd.DataFrame({"team": ["a", "a", "b", "b", "b"],
                               "pts":  [10, 20, 5, None, 15]})

            g = df.groupby("team")["pts"]
            g.sum()      # a 30.0, b 20.0    (NaN skipped)
            g.mean()     # a 15.0, b 10.0
            g.size()     # a 2, b 3          (rows)
            g.count()    # a 2, b 2          (non-missing pts)
            ```
            `groupby` on its own aggregates nothing; the method you call next does the work. Built-in names like `"sum"`, `"mean"` and `"size"` run in optimised code; a Python `lambda` runs once per group and is much slower.

            ### Several aggregations
            ```python
            df.groupby("team")["pts"].agg(["min", "max"])        # columns: min, max

            summary = df.groupby("team").agg(
                total=("pts", "sum"),
                games=("pts", "size"),
                best=("pts", "max"),
            )                                                    # columns: total, games, best
            ```
            **Named aggregation** (`new_name=(column, func)`) gives flat, readable column names, which you want before merging or saving.

            By default the group keys become the index. `df.groupby("team", as_index=False)["pts"].sum()` or `.reset_index()` keeps `team` as a normal column. Group by several keys with a list, `groupby(["team", "season"])`, which gives a MultiIndex unless you use `as_index=False`.

            ### transform vs agg
            `agg` returns one row per group. `transform` returns a result with the **same index as the input**, so you can assign it straight back as a column:
            ```python
            df["team_total"] = df.groupby("team")["pts"].transform("sum")
            df["share"] = df["pts"] / df["team_total"]
            # team_total: [30, 30, 20, 20, 20]
            ```
            This is how group-level features are built for ML: a customer's average spend, the deviation from a store's mean, a rank within a category. It is also how group-wise filling works: `df["pts"].fillna(df.groupby("team")["pts"].transform("mean"))`.

            Assigning `agg` output directly (`df["t"] = df.groupby("team")["pts"].sum()`) aligns the team labels against `df`'s row labels, which don't match, so you get NaN.

            ### size vs count
            `size()` counts rows including NaN. `count()` counts non-missing values per column. If they differ for a group, that group has missing data.

            ### Keeping whole groups
            ```python
            df.groupby("team").filter(lambda t: len(t) > 2)   # only team b's rows
            ```

            ### Grouping and leakage
            A group statistic computed over the full dataset, then used as a feature, includes the test rows. Compute it on training data only and map it onto test.

            **Use it when** you need per-category summaries, or per-row features that depend on a row's group.
        """),
        interview=[
            card("Explain split-apply-combine.",
                 "Split the rows into groups by key, apply a function to each group independently, then combine the results into one object. `df.groupby('k')['v'].mean()` splits by `k`, takes each group's mean, and combines them into a Series indexed by `k`.",
                 twists=["Why is `groupby(...).apply(lambda g: g['v'].mean())` slower than `groupby(...)['v'].mean()`?"]),
            card("What's the difference between `agg` and `transform` in a groupby?",
                 "`agg` reduces each group to one row, so the result has one row per group. `transform` returns a value for every original row, aligned to the input index, so it can be assigned back as a column.",
                 twists=["You want each order's amount as a fraction of its customer's total. Which one, and what's the code?",
                         "What goes wrong with `df['avg'] = df.groupby('city')['price'].mean()`?"], trap=True),
            card("What's the difference between `size()` and `count()` on a groupby?",
                 "`size()` counts rows in each group, including missing values. `count()` counts non-missing values, per column.",
                 twists=["For one group `size` is 50 and `count` on `income` is 38. What does that tell you?"], trap=True),
            card("How do you compute several aggregations with clear column names?",
                 "Use named aggregation: `df.groupby('k').agg(total=('v', 'sum'), n=('v', 'size'))`. Each keyword becomes a flat column name.",
                 twists=["How do you keep the group key as a column instead of the index?"]),
            card("How can a groupby feature leak information in an ML pipeline?",
                 "If you compute a group statistic (like mean target per category) over all rows before splitting, the feature includes test rows and, for target means, the row's own label. Fit group stats on the training fold and map them onto validation and test.",
                 twists=["Your model's best feature is `city_mean_price` and test accuracy collapses in production. What's the first thing you check?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"k": ["a", "a", "b", "b", "b"], "v": [1, None, 3, 4, None]})
                g = df.groupby("k")["v"]
                print(g.size().tolist(), g.count().tolist())
            """, ["[2, 3] [1, 2]", "[1, 2] [2, 3]", "[2, 3] [2, 3]", "[1, 2] [1, 2]"], 0,
                    "`size` counts rows; `count` skips missing values."),
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"k": ["a", "a", "b"], "v": [1, 3, 10]})
                print(df.groupby("k")["v"].transform("mean").tolist(), df.groupby("k")["v"].mean().tolist())
            """, ["[2.0, 2.0, 10.0] [2.0, 10.0]", "[2.0, 10.0] [2.0, 10.0]", "[2.0, 2.0, 10.0] [2.0, 2.0, 10.0]", "[1.0, 3.0, 10.0] [2.0, 10.0]"], 0,
                    "`transform` returns one value per original row; the aggregation returns one per group."),
            review("An AI wrote this to add each user's average spend as a feature. What's wrong?",
                   r"""
                   df["user_avg"] = df.groupby("user_id")["spend"].mean()
                   X_train, X_test = split(df)
                   """,
                   ["Line 1: `mean()` is indexed by user_id, so assigning it aligns on the wrong labels; use transform and compute it on training rows only",
                    "Line 1: groupby needs `as_index=False` to work",
                    "Line 2: split must happen before reading the file",
                    "Nothing is wrong"], 0,
                   "The aggregated Series is keyed by user id, not row index, so values land on the wrong rows or become NaN. `transform('mean')` fixes the shape, and fitting it on training rows only avoids leaking test data."),
        ],
        skill="ml-pandas",
        docs="https://pandas.pydata.org/docs/user_guide/groupby.html",
    ),

    # ------------------------------------------------------------------ merge
    topic(
        "ai-pd-merge", "merge, join and concat", "core", 3, 5, 24,
        covers=[
            "merge on key columns: how=inner/left/right/outer",
            "key mismatch: unmatched rows dropped or NaN, int columns turn float",
            "key dtype mismatch (int vs str) raises",
            "duplicate keys multiply rows",
            "validate= and indicator=",
            "suffixes for clashing column names",
            "join for index-on-index; concat to stack rows or columns, ignore_index",
        ],
        brief=md(r"""
            - `left.merge(right, on="id", how=...)` joins like SQL. `inner` keeps matching keys; `left` keeps all left rows; `outer` keeps everything.
            - Unmatched rows get `NaN`, so an int column on the other side turns float.
            - Duplicate keys **multiply**: 2 matching rows on each side give 4 rows. Always compare `len` before and after.
            - `validate="many_to_one"` raises `MergeError` if the right keys aren't unique. `indicator=True` adds a `_merge` column showing where each row came from.
            - Clashing non-key columns get `_x` and `_y` suffixes (change with `suffixes=`).
            - `join` merges on the index. `pd.concat([a, b])` stacks rows; add `ignore_index=True` to renumber.
            - **Trap:** a left join that returns **more** rows than the left table means duplicate keys on the right.
        """),
        deep=md(r"""
            ### merge
            ```python
            import pandas as pd
            orders = pd.DataFrame({"order": [1, 2, 3], "cust": ["c1", "c2", "c9"]})
            custs  = pd.DataFrame({"cust": ["c1", "c2", "c3"], "tier": ["gold", "free", "free"]})

            orders.merge(custs, on="cust")                 # inner: orders 1, 2
            orders.merge(custs, on="cust", how="left")     # 1, 2, 3 (tier NaN for c9)
            orders.merge(custs, on="cust", how="outer")    # 1, 2, 3 and a c3 row with no order
            ```
            Use `left_on=` / `right_on=` when the key columns have different names. `how="right"` mirrors `left`.

            ### Key mismatches
            Keys must match exactly. `"C1"` vs `"c1"`, trailing spaces, or `1` vs `"1"` won't join. Merging an int key with a string key raises `ValueError`; mismatched case or whitespace simply fails to match, silently. Clean keys first (`.str.strip().str.lower()`, `astype`).

            Rows that don't match get `NaN` in the other table's columns. Because NumPy integers can't hold NaN, an int column becomes float (`7` becomes `7.0`).

            ### Duplicate keys explode rows
            ```python
            left  = pd.DataFrame({"id": [1, 1, 2], "x": ["p", "q", "r"]})
            right = pd.DataFrame({"id": [1, 1, 3], "y": [7, 8, 9]})
            left.merge(right, on="id").shape   # (4, 3): each of the 2 left rows meets 2 right rows
            ```
            In a lookup table you assumed was unique (one row per customer), a few duplicates quietly copy your training rows. Labels get duplicated, metrics get inflated, and duplicated rows may end up on both sides of a split.

            Two guards:
            ```python
            m = orders.merge(custs, on="cust", how="left", validate="many_to_one")
            # raises MergeError if custs has a repeated cust
            assert len(m) == len(orders)

            orders.merge(custs, on="cust", how="outer", indicator=True)["_merge"]
            # 'both', 'left_only' or 'right_only' per row
            ```
            `validate` accepts `"one_to_one"`, `"one_to_many"`, `"many_to_one"` and `"many_to_many"`. `indicator=True` is the quickest way to count unmatched keys.

            ### Clashing column names
            If both tables have a non-key column `v`, the result has `v_x` and `v_y`. Pass `suffixes=("_order", "_cust")` so you know which is which.

            ### join and concat
            `a.join(b)` is a left merge on the index: handy when both are keyed by the same index (for example after `groupby`).

            `pd.concat` glues frames together without matching keys:
            ```python
            pd.concat([jan, feb])                     # stack rows; columns matched by name
            pd.concat([jan, feb], ignore_index=True)  # renumber 0..n-1
            pd.concat([X, extra_cols], axis=1)        # side by side, aligned on index
            ```
            Without `ignore_index`, the stacked index has repeated labels (`0, 1, 0, 1`), so `loc[0]` returns two rows. Columns present in only one frame are filled with NaN. With `axis=1`, rows are matched by index label, so reset both indexes first if they came from different filters.

            **Use it when** your features live in several tables: merge the lookups onto the main table, check row counts, and validate key uniqueness every time.
        """),
        interview=[
            card("Explain inner, left, right and outer merges.",
                 "Inner keeps only keys found in both tables. Left keeps every row of the left table and fills unmatched right columns with NaN; right is the mirror. Outer keeps all keys from both sides.",
                 twists=["After a left merge, an integer column from the right table is now float. Why?"]),
            card("A left join returned more rows than the left table. What happened?",
                 "The right table has duplicate keys. Each left row is repeated once per matching right row. Check with `right['key'].duplicated().sum()` and guard with `validate='many_to_one'`.",
                 twists=["How many rows does an inner merge give if key `1` appears 3 times on the left and 4 times on the right?",
                         "Why is a row-exploding merge especially dangerous before a train/test split?"], trap=True),
            card("What does `validate=` do in `merge`?",
                 "It checks key uniqueness before merging and raises `MergeError` if the relationship isn't what you declared, e.g. `'many_to_one'` requires unique keys on the right.",
                 twists=["Which `validate` value would you use to join orders to a customer table?"]),
            card("What's the difference between `merge`, `join` and `concat`?",
                 "`merge` matches rows by key columns (SQL-style). `join` does the same on the index, left by default. `concat` stacks objects along an axis without matching keys, aligning only by column names or index.",
                 twists=["After `pd.concat([a, b])`, `df.loc[0]` returns two rows. Why, and what's the fix?"]),
            card("Why might a merge silently match far fewer rows than expected?",
                 "The keys differ in form: case, whitespace, leading zeros, or one side was parsed as a number and the other as text. Normalise keys before merging and check unmatched counts with `indicator=True`.",
                 twists=["Merging an int `id` with a string `id`: does pandas coerce them, return zero matches, or raise?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                left = pd.DataFrame({"id": [1, 1, 2], "x": ["p", "q", "r"]})
                right = pd.DataFrame({"id": [1, 1, 3], "y": [7, 8, 9]})
                print(len(left.merge(right, on="id")), len(left.merge(right, on="id", how="left")))
            """, ["4 5", "2 3", "4 3", "2 5"], 0,
                    "Two left rows with id 1 each meet two right rows: 4. The left join adds id 2 with NaN: 5, more than the 3 left rows."),
            predict(r"""
                import pandas as pd
                a = pd.DataFrame({"id": [1, 2], "v": [10, 20]})
                b = pd.DataFrame({"id": [1, 3], "w": [7, 9]})
                m = a.merge(b, on="id", how="left")
                print(m["w"].tolist(), list(m.columns))
            """, ["[7.0, nan] ['id', 'v', 'w']", "[7, nan] ['id', 'v', 'w']", "[7, 9] ['id', 'v', 'w']", "[7.0, 9.0] ['id', 'v', 'w']"], 0,
                    "id 2 has no match, so `w` gets NaN and the int column becomes float."),
            predict(r"""
                import pandas as pd
                orders = pd.DataFrame({"cust": ["c1", "c1", "c2"]})
                custs = pd.DataFrame({"cust": ["c1", "c1", "c2"], "tier": ["gold", "free", "free"]})
                m = orders.merge(custs, on="cust", how="left", validate="many_to_one")
                print(len(m))
            """, ["Error: MergeError", "5", "3", "Error: ValueError"], 0,
                    "`many_to_one` requires unique keys on the right; `c1` appears twice, so pandas raises before merging."),
            review("An AI wrote this to attach each customer's segment before training. What's the risk?",
                   r"""
                   df = transactions.merge(segments, on="customer_id", how="left")
                   X_train, X_test, y_train, y_test = train_test_split(
                       df[features], df["fraud"], random_state=0)
                   """,
                   ["Line 1: if `segments` repeats a customer_id, rows are duplicated and copies can land in both train and test",
                    "Line 1: `how='left'` drops transactions with no segment",
                    "Line 2: random_state makes the split leak",
                    "Nothing is wrong"], 0,
                   "A non-unique lookup multiplies rows. Duplicates split across train and test inflate the score. Add `validate='many_to_one'` and check `len(df) == len(transactions)`."),
        ],
        skill="ml-pandas",
        docs="https://pandas.pydata.org/docs/user_guide/merging.html",
    ),

    # ------------------------------------------------------------------ missing data
    topic(
        "ai-pd-missing", "Missing data", "core", 3, 5, 22,
        covers=[
            "NaN, None and NaT; isna/notna",
            "NaN != NaN, so == can't find missing values",
            "counting missing: isna().sum() and isna().mean()",
            "reductions skip NaN (mean, sum); np.mean on raw arrays does not",
            "fillna (constant, mean/median, ffill) and dropna (how, subset, thresh, axis)",
            "int columns become float when NaN appears; nullable Int64",
            "fill statistics from training data only",
        ],
        brief=md(r"""
            - pandas marks missing numbers as `NaN`, missing datetimes as `NaT`; `None` becomes `NaN` in numeric columns.
            - `NaN != NaN`, so `s == np.nan` is always False. Use `s.isna()` / `s.notna()`.
            - Count gaps: `df.isna().sum()`; share of gaps: `df.isna().mean()`.
            - pandas reductions **skip** NaN: `pd.Series([1, None, 3]).mean()` is `2.0`, `sum()` treats NaN as 0. `np.mean` on a raw array with NaN gives `nan`.
            - `fillna(0)`, `fillna(s.median())`, `ffill()`; `dropna()` (any NaN), `how="all"`, `subset=[...]`, `thresh=n`.
            - One NaN turns an int column into float. The nullable `"Int64"` dtype keeps integers with `<NA>`.
            - **Trap:** filling with the mean of the full dataset leaks test data; fit the fill value on training rows.
        """),
        deep=md(r"""
            ### Finding missing values
            ```python
            import pandas as pd
            import numpy as np
            s = pd.Series([1.0, np.nan, 3.0])

            np.nan == np.nan       # False: NaN is not equal to anything, even itself
            (s == np.nan).sum()    # 0     so this never finds anything
            s.isna().tolist()      # [False, True, False]
            ```
            `isna` treats `NaN`, `None`, `NaT` and `pd.NA` as missing. For a DataFrame:
            ```python
            df.isna().sum()                  # missing count per column
            df.isna().mean().sort_values()   # missing share per column
            df[df["income"].isna()]          # the rows themselves
            ```
            Real files also hide gaps as `""`, `"NA"`, `"?"` or `-999`. `read_csv` converts common ones such as `NA` and empty fields; pass `na_values=["?", -999]` for the rest.

            ### How statistics treat NaN
            pandas reductions skip missing values by default:
            ```python
            s.mean()               # 2.0  (sum 4 / count 2)
            s.sum()                # 4.0
            s.count(), len(s)      # 2, 3
            s.mean(skipna=False)   # nan
            np.mean(s.to_numpy())  # nan  raw NumPy does not skip; np.nanmean does
            ```
            "Mean ignores NaN" is convenient but can mislead: if 40% of incomes are missing and the missing ones are mostly low, the mean you see is biased upward.

            ### Filling
            ```python
            s.fillna(0)              # [1.0, 0.0, 3.0]
            s.fillna(s.median())     # [1.0, 2.0, 3.0]
            s.ffill()                # [1.0, 1.0, 3.0]  carry last value forward (time series)
            df.fillna({"age": df["age"].median(), "city": "unknown"})   # per column
            ```
            Group-wise filling uses `transform`: `df["age"].fillna(df.groupby("job")["age"].transform("median"))`. When missingness itself may carry signal, add a flag before filling: `df["income_missing"] = df["income"].isna()`.

            ### Dropping
            ```python
            df.dropna()                  # drop rows with any NaN
            df.dropna(how="all")         # only rows that are entirely NaN
            df.dropna(subset=["label"])  # only where the label is missing
            df.dropna(thresh=3)          # keep rows with at least 3 non-NaN values
            df.dropna(axis=1)            # drop columns instead
            ```
            Dropping is fine for a handful of rows. Dropping 30% of rows shrinks the data and can bias it if the gaps aren't random.

            ### Dtypes change
            NumPy integers can't hold NaN, so `pd.Series([1, None])` is float64 `[1.0, nan]`. If you need integers with gaps, use the nullable dtype: `pd.Series([1, None], dtype="Int64")` holds `[1, <NA>]`.

            ### No leakage
            Any fill value computed from data (mean, median, mode) is a learned parameter. Compute it on the training split and reuse it on validation and test. scikit-learn's `SimpleImputer` inside a `Pipeline` does this for you.

            **Use it when** you first load data (count gaps per column) and before training (decide fill, flag or drop per column).
        """),
        interview=[
            card("How do you find missing values in pandas, and why doesn't `df[df.x == np.nan]` work?",
                 "Use `isna()`/`notna()`, e.g. `df.isna().sum()` per column. `==` fails because by the IEEE float standard NaN is not equal to anything, including itself, so the comparison is always False.",
                 twists=["What does `np.nan == np.nan` return, and what does `np.nan is np.nan` return?"], trap=True),
            card("How do `mean()` and `sum()` treat NaN in pandas?",
                 "They skip missing values by default (`skipna=True`). `mean` divides by the count of non-missing values; `sum` of an all-NaN Series is 0. Raw `np.mean` on an array with NaN returns NaN.",
                 twists=["`pd.Series([np.nan]).sum()` vs `pd.Series([np.nan]).mean()`: what does each return?"], trap=True),
            card("How do you choose between dropping and imputing missing values?",
                 "Drop when few rows are affected and the gaps look random, or when the label itself is missing. Impute (median for skewed numbers, mode or an 'unknown' category for text) when dropping would lose a lot of data. Add a missing-indicator column when the gap may carry signal.",
                 twists=["Why can mean imputation shrink a feature's variance and weaken its correlations?"]),
            card("Why can imputing before the train/test split be a problem?",
                 "The fill value (say the mean) is computed using test rows, so test information leaks into training. Fit the imputer on training data only and apply it to test, ideally inside a Pipeline.",
                 twists=["Which is NOT leakage: (a) median fill fitted on all rows, (b) a constant fill of 0, (c) target-mean fill using test labels?"]),
            card("Why does an integer column become float after a merge or reindex?",
                 "Unmatched rows get NaN, and NumPy integer dtypes can't represent NaN, so pandas upcasts to float64. Use the nullable `Int64` dtype if you need integers with missing values.",
                 twists=["How would you keep an integer user id column intact when some rows are missing it?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                import numpy as np
                s = pd.Series([1.0, np.nan, 5.0])
                print(s.mean(), s.sum(), s.count(), int((s == np.nan).sum()))
            """, ["3.0 6.0 2 0", "2.0 6.0 3 1", "nan nan 3 1", "3.0 6.0 3 0"], 0,
                    "pandas skips NaN in `mean` and `sum`, `count` counts non-missing values, and `== np.nan` never matches."),
            predict(r"""
                import pandas as pd
                df = pd.DataFrame({"a": [1, None, None], "b": [1, 2, None]})
                print(df.dropna().shape, df.dropna(how="all").shape, df.dropna(subset=["b"]).shape)
            """, ["(1, 2) (2, 2) (2, 2)", "(1, 2) (3, 2) (2, 2)", "(0, 2) (2, 2) (2, 2)", "(1, 2) (2, 2) (1, 2)"], 0,
                    "Only row 0 has no NaN. Only row 2 is all NaN. Rows 0 and 1 have `b`."),
            review("An AI wrote this preprocessing step. What's wrong?",
                   r"""
                   df["income"] = df["income"].fillna(df["income"].mean())
                   X_train, X_test, y_train, y_test = train_test_split(
                       df[features], df["y"], test_size=0.2, random_state=0)
                   """,
                   ["Line 1: the mean is computed on all rows, so test data leaks into the training features",
                    "Line 1: `fillna` can't take a float",
                    "Line 2: `test_size=0.2` is too small",
                    "Nothing is wrong"], 0,
                   "The fill value is learned from the whole dataset. Split first, then fill using the training mean (or use `SimpleImputer` in a Pipeline)."),
        ],
        skill="ml-pandas",
        docs="https://pandas.pydata.org/docs/user_guide/missing_data.html",
    ),

    # ------------------------------------------------------------------ dtypes, apply, categoricals, dates
    topic(
        "ai-pd-dtypes", "apply vs vectorised ops, dtypes, categoricals and dates", "core", 2, 5, 24,
        covers=[
            "vectorised column maths vs apply (row loops)",
            "np.where, clip, .str methods as vectorised alternatives",
            "checking and converting dtypes: astype, to_numeric(errors='coerce')",
            "category dtype: memory, codes, ordered categories",
            "to_datetime (format, dayfirst, errors='coerce')",
            ".dt accessor: year, month, dayofweek, day_name, differences",
            "resample basics on a DatetimeIndex ('ME' month end, 'MS' month start)",
        ],
        brief=md(r"""
            - Column maths (`df.a * 2`, `df.a + df.b`) runs in compiled code. `df.apply(f, axis=1)` calls Python once per row, which is far slower.
            - Vectorised replacements: `np.where(cond, a, b)`, `.clip()`, `.str.lower()`, `.map(dict)`.
            - Check types with `df.dtypes`. `astype(int)` fails on bad values; `pd.to_numeric(s, errors="coerce")` turns them into NaN.
            - `astype("category")` stores each distinct value once plus small integer **codes**. Ordered categories (`low < mid < high`) sort and compare in that order.
            - `pd.to_datetime(s, format="%Y-%m-%d")` parses dates; `errors="coerce"` turns bad ones into `NaT`.
            - `.dt.month`, `.dt.dayofweek` (Monday = 0), `.dt.day_name()`; subtracting dates gives a Timedelta.
            - `s.resample("ME").sum()` totals by month end on a DatetimeIndex.
            - **Trap:** `"03/04/2026"` parses month-first (March) unless you pass `dayfirst=True` or an explicit `format`.
        """),
        deep=md(r"""
            ### Vectorise first
            ```python
            import numpy as np
            import pandas as pd
            df = pd.DataFrame({"price": [120, -5, 300], "qty": [2, 1, 3]})

            df["total"] = df["price"] * df["qty"]                   # vectorised
            df["total"] = df.apply(lambda r: r.price * r.qty, axis=1)  # same result, row by row
            df["band"] = np.where(df["price"] > 200, "high", "normal")
            df["price"] = df["price"].clip(lower=0)                 # [120, 0, 300]
            ```
            `apply(axis=1)` builds a Series for every row and calls your function in Python, so its cost grows with rows times Python overhead. Reach for it only when the logic truly can't be expressed with column operations, `np.where`/`np.select`, `.map`, or `.str`/`.dt` methods.

            ### Dtypes
            `df.dtypes` lists one dtype per column: `int64`, `float64`, `bool`, `datetime64[ns]`, `category`, and in pandas 3 `str` for text. A numeric column showing up as text is the classic sign of junk values:
            ```python
            s = pd.Series(["1", "2", "x"])
            s.astype(int)                          # ValueError
            pd.to_numeric(s, errors="coerce")      # [1.0, 2.0, nan]
            ```
            Coerce, then count how many became NaN, so you know what you threw away.

            ### Categoricals
            A `category` column stores the distinct values once and an integer code per row. With few distinct values (country, plan, status) it saves memory and speeds up `groupby`.
            ```python
            sizes = pd.CategoricalDtype(["S", "M", "L"], ordered=True)
            s = pd.Series(["M", "S", "L", "M"]).astype(sizes)
            s.cat.codes.tolist()     # [1, 0, 2, 1]
            s.sort_values().tolist() # ['S', 'M', 'M', 'L']  category order, not alphabetical
            (s > "S").tolist()       # [True, False, True, True]
            ```
            The codes are an implementation detail, not a model encoding: feeding them to a linear model invents an order and spacing. Use one-hot or another proper encoder unless the order is real. When you group by a categorical, pandas 3 shows only categories that occur (`observed=True` is now the default); pass `observed=False` to list empty ones too.

            ### Dates
            ```python
            d = pd.to_datetime(pd.Series(["2026-01-05", "2026-01-20", "2026-02-03"]), format="%Y-%m-%d")
            d.dt.month.tolist()        # [1, 1, 2]
            d.dt.dayofweek.tolist()    # [0, 1, 1]   Monday is 0
            d.dt.day_name().tolist()   # ['Monday', 'Tuesday', 'Tuesday']
            (d.iloc[1] - d.iloc[0]).days   # 15
            ```
            Ambiguous strings like `"03/04/2026"` are read month-first unless you pass `dayfirst=True` or a `format`; with mixed sources, always pass `format`. `errors="coerce"` turns unparseable values into `NaT`.

            Useful ML features from a date: year, month, day of week, hour, "days since signup". Raw timestamps rarely help a model directly.

            ### resample
            With a `DatetimeIndex`, `resample` is a groupby over time buckets:
            ```python
            sales = pd.Series([1, 2, 3], index=d)
            sales.resample("ME").sum().tolist()   # [3, 3]  January, February (labelled at month end)
            sales.resample("W").mean()            # weekly
            sales.resample("D").sum()             # daily; empty days become 0
            ```
            In pandas 3 month end is spelled `"ME"` and month start `"MS"`; the old `"M"` alias raises an error.

            **Use it when** cleaning a raw table: fix dtypes first, vectorise transforms, and turn dates into features before modelling.
        """),
        interview=[
            card("Why is `df.apply(f, axis=1)` slow, and what do you use instead?",
                 "It calls a Python function once per row and builds a Series for each, so it runs at Python speed. Column-wise operations, `np.where`/`np.select`, `.map`, and `.str`/`.dt` methods run in compiled code and are usually orders of magnitude faster.",
                 twists=["Rewrite `df.apply(lambda r: 'adult' if r.age >= 18 else 'minor', axis=1)` without apply."]),
            card("A numeric column loads with a text dtype. What do you do?",
                 "It contains non-numeric junk (like `'?'` or `'1,200'`). Inspect the bad values, clean what's fixable, then use `pd.to_numeric(s, errors='coerce')` and count how many became NaN.",
                 twists=["What's the difference between `astype(float)` and `to_numeric(errors='coerce')` on `['1', 'x']`?"]),
            card("What is the `category` dtype and when should you use it?",
                 "It stores each distinct value once with an integer code per row. Use it for low-cardinality text columns to save memory and speed up grouping, and use an ordered categorical when the values have a real order.",
                 twists=["Why shouldn't you feed `s.cat.codes` straight into a linear regression for a `city` column?"], trap=True),
            card("How do you parse dates safely and extract features?",
                 "Use `pd.to_datetime` with an explicit `format` (or `dayfirst=True`), and `errors='coerce'` to turn bad values into `NaT`. Then use the `.dt` accessor for month, day of week, hour, and subtract dates for durations.",
                 twists=["`'03/04/2026'` comes out as March 4 but your data is Indian (day first). How do you fix it?"], trap=True),
            card("What does `resample` do?",
                 "It groups a time-indexed Series or DataFrame into regular time buckets (day, week, month) and aggregates each, like a groupby on time. `s.resample('ME').sum()` gives monthly totals.",
                 twists=["How is `resample('D').sum()` different from `groupby(s.index.date).sum()` when some days have no data?"]),
        ],
        checks=[
            predict(r"""
                import pandas as pd
                s = pd.Series(["10", "7", "n/a"])
                print(pd.to_numeric(s, errors="coerce").tolist())
            """, ["[10.0, 7.0, nan]", "[10, 7, None]", "Error: ValueError", "[10, 7]"], 0,
                    "`errors='coerce'` turns unparseable values into NaN, and NaN forces a float result."),
            predict(r"""
                import pandas as pd
                t = pd.CategoricalDtype(["low", "mid", "high"], ordered=True)
                s = pd.Series(["mid", "low", "high"]).astype(t)
                print(s.cat.codes.tolist(), s.max(), s.sort_values().tolist())
            """, ["[1, 0, 2] high ['low', 'mid', 'high']", "[0, 1, 2] mid ['high', 'low', 'mid']",
                  "[2, 1, 0] mid ['high', 'low', 'mid']", "[1, 0, 2] mid ['low', 'mid', 'high']"], 0,
                    "Codes follow the declared category order, and an ordered categorical sorts and compares by that order, not alphabetically."),
            predict(r"""
                import pandas as pd
                d = pd.to_datetime(pd.Series(["2026-01-05", "2026-01-20", "2026-02-03"]), format="%Y-%m-%d")
                s = pd.Series([1, 2, 3], index=d)
                print(d.dt.dayofweek.tolist(), s.resample("ME").sum().tolist())
            """, ["[0, 1, 1] [3, 3]", "[1, 2, 2] [3, 3]", "[0, 1, 1] [1, 2, 3]", "[0, 1, 1] [6]"], 0,
                    "5 January 2026 is a Monday (0). Monthly buckets: January holds 1 + 2, February holds 3."),
            review("An AI wrote this to flag large orders. What's the problem?",
                   r"""
                   df["big"] = df.apply(
                       lambda row: 1 if row["amount"] > 1000 else 0, axis=1)
                   """,
                   ["Line 1: it works but loops in Python per row; `(df['amount'] > 1000).astype(int)` is vectorised and far faster",
                    "Line 2: `axis=1` applies per column",
                    "Line 2: the lambda returns None for small orders",
                    "Nothing is wrong"], 0,
                   "The result is correct, but on millions of rows `apply(axis=1)` is very slow. A comparison on the whole column does the same work in compiled code."),
        ],
        skill="ml-pandas",
        docs="https://pandas.pydata.org/docs/user_guide/categorical.html",
    ),
]
