from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-pd-dataframes": {
        "hook": hook(
            picture="A DataFrame is a school register. Roll numbers run down the margin (the index), and each column is one subject's marks, all written in one kind of ink (the dtype). When the clerk adds two registers together, the clerk matches roll numbers, not line positions. A roll number missing from one register gets a blank.",
            remember="Rows are matched by index label, never by position. A label missing on one side gives NaN.",
        ),
        "checks": [
            scenario(
                "A retail dashboard computes growth per store as `this_month - last_month`, where both are Series indexed by `store_id`. A new store opened this month. Its growth shows as NaN, and the chain-wide `growth.sum()` quietly leaves it out. What's the right fix?",
                ["Subtract the raw arrays: `this_month.values - last_month.values`",
                 "Call `reset_index()` on both Series before subtracting",
                 "Use `this_month.sub(last_month, fill_value=0)` so a store missing last month counts as 0",
                 "Convert both Series to float first so NaN can't appear"], 2,
                "Subtraction aligns on `store_id`, and the new store has no label in `last_month`, so it gets NaN. `sub(..., fill_value=0)` keeps the alignment and treats the missing side as 0. Subtracting `.values` drops the alignment and pairs stores by position, which is wrong as soon as the order or the store list differs.",
            ),
            fill(
                "A college sends marks as a CSV where roll numbers have leading zeros. Fill the `read_csv` argument so the roll numbers survive as `007` and `012`.",
                """
                import io
                import pandas as pd
                csv = io.StringIO("roll,name,marks\\n007,Asha,81\\n012,Ravi,74\\n")
                df = pd.read_csv(csv, ____)
                print(df["roll"].tolist())
                """,
                ['dtype={"roll": int}', 'usecols=["roll", "marks"]', 'dtype={"roll": str}', 'index_col="roll"'], 2,
                "CSV is untyped text, so pandas guesses `007` is the integer 7. Declaring the column as `str` stops the guess. `usecols` only picks columns, and `index_col` moves `roll` into the index, so `df[\"roll\"]` raises `KeyError`.",
                expect="['007', '012']",
            ),
            predict(
                """
                import pandas as pd
                df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "orders": [5, 2, 7]})
                s = df.set_index("city")["orders"]
                print(s["Pune"].tolist(), s.index.is_unique)
                """,
                ["Error: KeyError", "5 False", "[5, 7] True", "[5, 7] False"], 3,
                "An index doesn't have to be unique. A label that appears twice returns every matching row as a Series, not one value. Code that expects a single number from `s[label]` breaks the day a duplicate key arrives.",
            ),
        ],
    },
    "ai-pd-selecting": {
        "hook": hook(
            picture="Think of a train coach. `loc` asks for the passenger by the name on their ticket; `iloc` asks for whoever is sitting in the third seat right now. After people swap seats (sort or filter), the ticket name still finds the same person, but the third seat holds someone new. And 'from Asha to Chen' includes Chen, because you named that ticket.",
            remember="loc means labels, end included. iloc means positions, end excluded. In pandas 3, s[0] means the label 0.",
        ),
        "checks": [
            scenario(
                "A cricket stats notebook does `top = df.sort_values(\"runs\", ascending=False)` and then shows `top[\"player\"][0]` as the season's top scorer. The name shown is the player in the first row of the original file, not the top scorer. Why?",
                ["`[0]` looks up the label 0, which still belongs to the original first row; use `.iloc[0]` for the first position",
                 "`sort_values` doesn't sort unless you pass `inplace=True`",
                 "`ascending=False` sorts by player name instead of runs",
                 "Strings can't be selected with `[]`; use `.loc`"], 0,
                "Sorting moves rows but keeps their labels. In pandas 3, an integer in `[]` is always a label, so `[0]` finds the row labelled 0 wherever it now sits. The sort did work, because its result was assigned to `top`.",
            ),
            order(
                "Arrange the lines to set negative stock to 0 and then list the items that are out of stock. It should print `['bag', 'cap']`.",
                ["import pandas as pd",
                 "df = pd.DataFrame({\"item\": [\"pen\", \"bag\", \"cap\"], \"stock\": [5, -2, 0]})",
                 "df.loc[df[\"stock\"] < 0, \"stock\"] = 0",
                 "empty = df.loc[df[\"stock\"] == 0, \"item\"].tolist()",
                 "print(empty)"],
                "The fix must run before the lookup, or `bag` (still at -2) is missed and you get `['cap']`. One `loc` call with a mask and a column name writes to `df` itself, so there's no chained-assignment problem.",
                expect="['bag', 'cap']",
            ),
            review(
                "An AI wrote this helper to convert heights from centimetres to metres before training. Heights are still in centimetres afterwards. Why?",
                """
                def to_metres(df):
                    body = df[["height", "weight"]]
                    body["height"] = body["height"] / 100
                    return df
                """,
                ["Line 3: dividing a column by 100 needs `.div(100)`",
                 "Line 2: `body` behaves as a copy under copy-on-write, and line 4 returns the untouched `df`",
                 "Line 2: double brackets return a Series, so line 3 fails",
                 "Nothing is wrong"], 1,
                "In pandas 3 every selection acts as its own copy, so editing `body` never reaches `df`, and the function returns `df` anyway. Write to the original instead: `df[\"height\"] = df[\"height\"] / 100`.",
            ),
        ],
    },
    "ai-pd-filtering": {
        "hook": hook(
            picture="A boolean mask is a stencil laid over the attendance sheet: holes over the rows you want, card over the rest. Each rule cuts its own stencil. Stack two with `&` and light gets through only where both have a hole; with `|`, where either does. A blank cell never lines up with a hole for `>`, `<` or `==`.",
            remember="Combine masks with & | ~ and brackets. NaN fails every comparison except !=, so decide what missing means.",
        ),
        "checks": [
            scenario(
                "A delivery dashboard filters `df[df[\"pincode\"].isin([110001, 400001])]` to show Delhi and Mumbai orders. It returns 0 rows, yet `df.head()` clearly shows orders from 110001. `df.dtypes` says `pincode` is `str`. What's going on?",
                ["`isin` only works on numeric columns",
                 "The mask needs brackets: `df[(df[\"pincode\"].isin(...))]`",
                 "`isin` returns positions, so it needs `.iloc`",
                 "`isin` compares exact values, and the integer 110001 never equals the string \"110001\"; pass strings"], 3,
                "The column holds text, the list holds ints, and no int equals a string, so every row is False. Use `isin([\"110001\", \"400001\"])`. Keeping postal codes as text is right anyway: they're labels, not numbers you do maths on.",
            ),
            fill(
                "Students scoring 40 or more but below 60 go to a grace review. Fill `inclusive` so the filter is exactly right.",
                """
                import pandas as pd
                marks = pd.Series([35, 40, 55, 60, 72])
                grace = marks[marks.between(40, 60, inclusive=____)]
                print(grace.tolist())
                """,
                ['"both"', '"right"', '"neither"', '"left"'], 3,
                "\"40 or more\" keeps the left end and \"below 60\" drops the right end, so `inclusive=\"left\"`. The default `\"both\"` would also send the student with exactly 60 for review.",
                expect="[40, 55]",
            ),
            predict(
                """
                import pandas as pd
                df = pd.DataFrame({"city": ["Pune", None, "Goa", "Delhi"], "amt": [50, 80, 20, 90]})
                a = df[~df["city"].isin(["Pune", "Goa"])]["amt"].tolist()
                b = df.query("amt > 40 and city != 'Pune'")["amt"].tolist()
                print(a, b)
                """,
                ["[90] [90]", "[80, 90] [80, 90]", "[80, 90] [90]", "[90] [80, 90]"], 1,
                "The missing city isn't in the list, so `~isin` keeps it. And `!=` is the one comparison that is True for NaN, so the query keeps it too. Both filters quietly include the row with no city; add `notna()` if that's not what you want.",
            ),
        ],
    },
    "ai-pd-groupby": {
        "hook": hook(
            picture="Board exam papers arrive in one big pile. You split them into one stack per school, an examiner totals each stack, and the totals go on a summary sheet with one line per school: that's `agg`. With `transform`, the school's total is written back onto every paper in its stack, so each paper keeps its place in the original pile.",
            remember="agg gives one row per group. transform gives one value per original row, ready to assign as a column.",
        ),
        "checks": [
            scenario(
                "Each row of a hospital queue log is one visit, with `dept` and `wait_minutes`. The manager wants to flag visits that waited more than twice their own department's median wait. Which line does it?",
                ["`df[\"flag\"] = df[\"wait_minutes\"] > 2 * df.groupby(\"dept\")[\"wait_minutes\"].median()`",
                 "`df[\"flag\"] = df[\"wait_minutes\"] > 2 * df.groupby(\"dept\")[\"wait_minutes\"].transform(\"median\")`",
                 "`df[\"flag\"] = df.groupby(\"dept\").filter(lambda g: g[\"wait_minutes\"].median() > 2)`",
                 "`df[\"flag\"] = df[\"wait_minutes\"] > 2 * df[\"wait_minutes\"].median()`"], 1,
                "`transform` puts each department's median on every visit row, so the comparison lines up row by row. The plain `.median()` is indexed by department name, so it doesn't line up with the visit rows. The last option uses one hospital-wide median, which is unfair to slow departments.",
            ),
            order(
                "Arrange the lines to build a per-store summary with the store as a column, sorted by revenue. It should print `['B', 'A'] [300.0, 180.0] [2, 3]`.",
                ["import pandas as pd",
                 "sales = pd.DataFrame({\"store\": [\"A\", \"B\", \"A\", \"B\", \"A\"], \"amt\": [100, 300, 60, None, 20]})",
                 "summary = sales.groupby(\"store\", as_index=False).agg(revenue=(\"amt\", \"sum\"), bills=(\"amt\", \"size\"))",
                 "summary = summary.sort_values(\"revenue\", ascending=False)",
                 "print(summary[\"store\"].tolist(), summary[\"revenue\"].tolist(), summary[\"bills\"].tolist())"],
                "Named aggregation gives flat columns, `as_index=False` keeps `store` as a column, and sorting needs the summary to exist first. `size` counts B's bill with no amount, so B has 2 bills; the NaN also makes revenue a float.",
                expect="['B', 'A'] [300.0, 180.0] [2, 3]",
            ),
            predict(
                """
                import pandas as pd
                df = pd.DataFrame({"coupon": ["SAVE10", None, "SAVE10", None, "FEST"],
                                   "amt": [100, 50, 80, 70, 30]})
                print(df.groupby("coupon")["amt"].sum().to_dict(), int(df["amt"].sum()))
                """,
                ["{'FEST': 30, 'SAVE10': 180, nan: 120} 330", "{'SAVE10': 180, 'FEST': 30} 330",
                 "{'FEST': 30, 'SAVE10': 180} 330", "{'FEST': 30, 'SAVE10': 180} 210"], 2,
                "`groupby` drops rows whose key is missing (`dropna=True` by default), so the 120 from orders without a coupon vanishes from the summary while the overall total still has it. Pass `dropna=False` to keep a NaN group. Keys come out sorted, so FEST is first.",
            ),
        ],
    },
    "ai-pd-merge": {
        "hook": hook(
            picture="A merge is the school office matching fee receipts to the student list by roll number. Inner keeps only students who have a receipt; left keeps every receipt, even one with an unknown roll number. If the student list has the same roll number twice, each matching receipt gets photocopied once per copy, and the pile grows.",
            remember="Check the row count before and after every merge. More rows than you started with means duplicate keys.",
        ),
        "checks": [
            scenario(
                "You stack 12 monthly sales exports with `pd.concat(frames, ignore_index=True)`. The result has both an `amount` and an `Amount` column, each about half NaN, and the yearly total looks half as big as it should. What happened?",
                ["`ignore_index=True` shuffled values between columns",
                 "Some months' exports spell the column differently, and concat matches columns by exact name; standardise names before stacking",
                 "concat needs `axis=1` to stack months",
                 "The months have duplicate order ids, so concat split the column"], 1,
                "`concat` lines up columns by name, so `amount` and `Amount` are two different columns, and each month fills only one of them. Rename first, e.g. `f.columns = f.columns.str.strip().str.lower()`. `axis=1` would put the months side by side instead of stacking them.",
            ),
            fill(
                "Find orders whose pincode isn't in the delivery-zone table. Fill the extra `merge` argument.",
                """
                import pandas as pd
                orders = pd.DataFrame({"oid": [1, 2, 3], "pin": ["110001", "560001", "999999"]})
                zones = pd.DataFrame({"pin": ["110001", "560001"], "zone": ["North", "South"]})
                m = orders.merge(zones, on="pin", how="left", ____)
                print(m.loc[m["_merge"] == "left_only", "oid"].tolist())
                """,
                ['validate="many_to_one"', "indicator=True", "sort=True", 'suffixes=("", "_merge")'], 1,
                "`indicator=True` adds a `_merge` column saying `both`, `left_only` or `right_only` for each row. `validate` only checks key uniqueness, and `suffixes` applies only to clashing column names, so neither creates `_merge`.",
                expect="[3]",
            ),
            predict(
                """
                import pandas as pd
                old = pd.DataFrame({"sku": [1, 2], "price": [100, 250]})
                new = pd.DataFrame({"sku": [2, 1], "price": [240, 100]})
                m = old.merge(new, on="sku", suffixes=("_old", "_new"))
                print(m.columns.tolist(), m.loc[m.price_old != m.price_new, "sku"].tolist())
                """,
                ["['sku', 'price_old', 'price_new'] [2]", "['sku', 'price_old', 'price_new'] [1, 2]",
                 "['sku', 'price_x', 'price_y'] [2]", "Error: KeyError"], 0,
                "`suffixes` renames the clashing `price` columns. Merge pairs rows by `sku`, not by position, so the reversed order in `new` doesn't matter: only sku 2 changed price.",
            ),
        ],
    },
    "ai-pd-missing": {
        "hook": hook(
            picture="NaN is a blank answer on a survey form. Two blanks aren't 'the same answer', so `NaN == NaN` is False; you have to ask 'is this blank?' with `isna`. When you average the answers, pandas just skips the blanks. That's fine unless the people who left it blank would have answered very differently.",
            remember="Find gaps with isna, never ==. Skipped blanks can bias averages, and fill values are learned from training data only.",
        ),
        "checks": [
            scenario(
                "A cold-storage warehouse logs temperature every minute. Wi-Fi drops leave gaps of 1-3 minutes, and once a 2-hour power cut left a long gap. The alert system needs a clean minute-by-minute series. What's the best fill?",
                ["`fillna(df[\"temp\"].mean())` for every gap",
                 "`dropna()`, since gaps are rare",
                 "`ffill(limit=3)` for short drops, leaving the long outage missing and flagged",
                 "`fillna(0)`, so missing readings are obvious"], 2,
                "Temperature barely changes in a few minutes, so carrying the last reading forward is a fair guess for short gaps. Over two hours it would hide exactly the warming you want to catch. The overall mean invents a normal reading, dropping rows breaks the one-per-minute timeline, and 0 degrees is a believable reading in cold storage, not an obvious marker.",
            ),
            order(
                "Arrange the lines to keep a missing-age flag and then fill the gaps with the median. It should print `[25.0, 32.5, 40.0, 32.5] [0, 1, 0, 1]`.",
                ["import pandas as pd",
                 "df = pd.DataFrame({\"age\": [25.0, None, 40.0, None]})",
                 "df[\"age_missing\"] = df[\"age\"].isna().astype(int)",
                 "df[\"age\"] = df[\"age\"].fillna(df[\"age\"].median())",
                 "print(df[\"age\"].tolist(), df[\"age_missing\"].tolist())"],
                "The flag has to be made before filling; afterwards nothing is missing and the flag would be all zeros. The median skips NaN, so it is the middle of 25 and 40: 32.5.",
                expect="[25.0, 32.5, 40.0, 32.5] [0, 1, 0, 1]",
            ),
            predict(
                """
                import pandas as pd
                s = pd.Series([3, None, 5], dtype="Int64")
                print(s.tolist(), s.sum(), s.mean())
                """,
                ["[3.0, nan, 5.0] 8.0 4.0", "[3, <NA>, 5] <NA> <NA>", "[3, None, 5] 8 2.67", "[3, <NA>, 5] 8 4.0"], 3,
                "The nullable `Int64` dtype keeps whole numbers and marks the gap as `<NA>` instead of turning everything into floats. Reductions still skip missing values, so the sum is 8 and the mean is 8 / 2.",
            ),
        ],
    },
    "ai-pd-dtypes": {
        "hook": hook(
            picture="`apply(axis=1)` is a cashier who picks up each item in your trolley and types its price by hand. Vectorised column maths is the scanner belt that rings up the whole trolley in one pass. Same bill at the end, but one queue moves far faster.",
            remember="If you can say it as column maths, np.where, .str, .dt or .map, don't loop rows with apply.",
        ),
        "checks": [
            scenario(
                "Your app's web form sends order dates as `03/04/2026` (month first, US-style library), while a partner's CSV sends `04/03/2026` (day first). Both mean 4 March. What's the safe way to build one date column?",
                ["`pd.to_datetime(all_dates, dayfirst=True)` on the combined column",
                 "Parse each source with its own explicit `format=` (\"%m/%d/%Y\" and \"%d/%m/%Y\"), then concatenate",
                 "`pd.to_datetime(all_dates, errors=\"coerce\")` and drop the NaT rows",
                 "`pd.to_datetime(all_dates, format=\"mixed\")` so pandas works out each one"], 1,
                "The same string means different dates depending on its source, so no single rule can be right for both, and `format=\"mixed\"` still guesses each ambiguous string one way. Parse while you still know the source. `errors=\"coerce\"` only hides failures; ambiguous dates parse \"successfully\" into the wrong day.",
            ),
            fill(
                "A delivery app adds a surcharge on weekend orders. Fill the `.dt` attribute so Saturday and Sunday orders come out True.",
                """
                import pandas as pd
                d = pd.to_datetime(pd.Series(["2026-12-19", "2026-12-21", "2026-12-25"]))
                weekend = d.dt.____ >= 5
                print(weekend.tolist())
                """,
                ["day", "dayofweek", "month", "quarter"], 1,
                "`dayofweek` runs from Monday = 0 to Sunday = 6, so `>= 5` means Saturday or Sunday. 19 December 2026 is a Saturday. `day` is the day of the month (19, 21, 25), which is always 5 or more here.",
                expect="[True, False, False]",
            ),
            review(
                "An AI wrote this to clean signup emails. It crashes on the full dataset with `AttributeError: 'float' object has no attribute 'strip'`. Why?",
                """
                df["email"] = df["email"].apply(lambda e: e.strip().lower())
                users = df.drop_duplicates(subset=["email"])
                """,
                ["Line 1: missing emails are NaN, a float, so `.strip()` fails; `df[\"email\"].str.strip().str.lower()` skips them and is vectorised",
                 "Line 1: `lower()` must be called before `strip()`",
                 "Line 1: `apply` needs `axis=1` on a Series",
                 "Line 2: `drop_duplicates` can't take `subset` with one column"], 0,
                "`apply` hands each raw value to your lambda, including NaN, which has no string methods. The `.str` accessor passes missing values through as missing and runs without a Python loop.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids ("<topic>#c<n>") never move.

_MORE_CHECKS = {
    "ai-pd-dataframes": [
        predict(
            """
            import io
            import pandas as pd
            csv = io.StringIO("date,store,sales\\n2026-01-01,A,10\\n2026-01-01,B,12\\n2026-01-02,A,9\\n")
            df = pd.read_csv(csv, parse_dates=["date"], usecols=["date", "sales"])
            print(df.shape, df["date"].dt.day.tolist())
            """,
            ["(3, 2) [1, 1, 2]", "(3, 3) [1, 1, 2]", "(3, 2) ['01', '01', '02']", "Error: AttributeError"], 0,
            "`usecols` reads only the columns you name, so the shape is `(3, 2)`. `parse_dates` turns the text into real dates, which is why the `.dt` accessor works."),
        scenario("Your team reloads a 5 GB CSV of 80 columns in every notebook, but each model uses only 6 columns. Loading takes four minutes and dtypes come back wrong. What do you change?",
                 ["Split the CSV into 80 smaller CSVs",
                  "Save it once as Parquet and read only the needed columns with `pd.read_parquet(path, columns=[...])`",
                  "Read it with `nrows=1000` to save time",
                  "Convert it to Excel"], 1,
                 "Parquet stores each column separately with its dtype, so reading 6 of 80 columns skips most of the file, and types survive. `nrows` just loads a sample, which isn't the real data."),
        scenario("After `delhi = df[df['city'] == 'Delhi']`, the code `delhi.loc[0, 'amount']` raises `KeyError: 0`, though `delhi` has 3,000 rows. Why?",
                 ["Filtering deleted the index",
                  "The rows keep their original index labels, and label 0 wasn't a Delhi row. Use `.iloc[0]` or `reset_index(drop=True)`",
                  "`.loc` only works on columns",
                  "The column name must be in double quotes"], 1,
                 "Filtering keeps each row's label from the original table, so the labels might start at 17. `.loc` asks for a label; `.iloc` asks for a position."),
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"city": ["Pune", "Goa"], "n": [1, 2]})
            print(df["city"].dtype, df["n"].dtype)
            """,
            ["str int64", "object int64", "string int32", "category int64"], 0,
            "pandas 3 stores text in its own `str` dtype by default instead of the generic `object`. Older tutorials and Stack Overflow answers still show `object`, so expect that difference."),
        fill("A groupby gives a Series of orders indexed by city. Fill the method so the city becomes a normal column again.",
             r"""
             import pandas as pd
             s = pd.Series([5, 3], index=pd.Index(["Pune", "Goa"], name="city"), name="orders")
             df = s.____()
             print(df.columns.tolist())
             """,
             ["reset_index", "to_frame", "set_index", "sort_index"], 0,
             "`reset_index` moves the index into a column and gives a fresh 0, 1, 2 index. `to_frame` makes a DataFrame but leaves the city in the index, so only 'orders' shows as a column.",
             expect="['city', 'orders']"),
    ],
    "ai-pd-selecting": [
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6], "c": [7, 8, 9]}, index=["x", "y", "z"])
            print(df[1:3]["a"].tolist(), df[["c", "a"]].columns.tolist(), df.loc["y", "b"])
            """,
            ["[2, 3] ['c', 'a'] 5", "[1, 2, 3] ['c', 'a'] 5", "[2, 3] ['a', 'c'] 5", "[2, 3] ['c', 'a'] 2"], 0,
            "A slice inside `[]` picks rows by position, a list picks columns in the order you give, and `.loc[row, col]` picks one cell by labels."),
        fill("Cap any price above 500 at 500, changing `df` itself. Fill the row selector.",
             r"""
             import pandas as pd
             df = pd.DataFrame({"item": ["pen", "bag", "cap"], "price": [10, 900, 250]})
             df.loc[____, "price"] = 500
             print(df["price"].tolist())
             """,
             ['df["price"] > 500', 'df["price"] < 500', 'df["item"] == "cap"'], 0,
             "`.loc[mask, column] = value` assigns straight into the original in one step. The mask picks rows where the price is over 500, which is only the bag.",
             expect="[10, 500, 250]"),
        scenario("Daily sales are indexed by date, but some days are missing (shop closed). You want all of January. A teammate writes `df.iloc[0:31]`. What's the problem?",
                 ["Nothing; January has 31 days",
                  "`iloc` counts rows, not dates; with missing days it runs into February. Use `df.loc['2026-01-01':'2026-01-31']`, which includes the end label",
                  "`iloc` can't slice dates",
                  "It should be `iloc[1:32]`"], 1,
                 "Position and label only match when every day is present. A label slice with `loc` takes exactly the January dates and, unlike `iloc`, includes the end."),
        scenario("You write `X = df['age', 'income']` to pick two feature columns and get `KeyError: ('age', 'income')`. What's the fix?",
                 ["`df.loc['age', 'income']`",
                  "`df[['age', 'income']]`: a list of column names inside the brackets",
                  "`df['age'] + df['income']`",
                  "`df.iloc['age', 'income']`"], 1,
                 "Two names without inner brackets become one tuple key, which no column has. A list gives a DataFrame with both columns. `loc['age', 'income']` would look for a row called 'age'."),
    ],
    "ai-pd-filtering": [
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "amt": [500, 1200, 900]})
            limit = 800
            print(df.query("city == 'Pune' and amt > @limit").index.tolist())
            """,
            ["[2]", "[1, 2]", "[0, 2]", "Error: NameError"], 0,
            "Inside `query`, `and` is fine and `@limit` pulls in the Python variable. Only row 2 is a Pune order above 800."),
        scenario("You filter support tickets with `df[df['text'].str.contains('refund')]` and get 'Cannot mask with non-boolean array containing NA / NaN values'. What's going on?",
                 ["`contains` only works on numbers",
                  "Some tickets have no text, so the mask has missing values. Use `str.contains('refund', na=False)`",
                  "The word must be in capitals",
                  "You need `isin` instead"], 1,
                 "A missing text can't say True or False, so the mask holds NA and pandas refuses to guess. `na=False` treats missing text as 'doesn't contain it'."),
        scenario("To 'clean' a churn dataset, an analyst keeps only customers who stayed at least 12 months. The training churn rate drops to 2%, while the real rate is 20%, and the model misses most churners in production. What went wrong?",
                 ["Nothing; cleaner data is always better",
                  "The filter removed early leavers, who are most of the churners, so the model never saw the cases it must catch",
                  "The model needs more epochs",
                  "The filter should have used `between`"], 1,
                 "A filter linked to the label changes what the model learns. Filter for data errors, not for rows that make the problem look easier."),
        fill("Find pro-plan users who are no longer active. Fill the second condition.",
             r"""
             import pandas as pd
             df = pd.DataFrame({"plan": ["free", "pro", "free", "pro"], "active": [True, True, False, False]})
             at_risk = df[(df["plan"] == "pro") & ____]
             print(at_risk.index.tolist())
             """,
             ["~df['active']", "not df['active']", "df['active']"], 0,
             "`~` flips a boolean Series element by element. Python's `not` tries to turn the whole Series into one True or False and raises an error.",
             expect="[3]"),
    ],
    "ai-pd-groupby": [
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "amt": [100, 50, 300]})
            out = df.groupby("city").agg(total=("amt", "sum"), orders=("amt", "size"))
            print(out.index.tolist(), out["total"].tolist(), out["orders"].tolist())
            """,
            ["['Goa', 'Pune'] [50, 400] [1, 2]",
             "['Pune', 'Goa'] [400, 50] [2, 1]",
             "['Goa', 'Pune'] [50, 400] [2, 1]",
             "['Goa', 'Pune'] [50, 200] [1, 2]"], 0,
            "Named aggregation gives each result column a clear name. Group keys become the index and are sorted by default, so Goa comes first."),
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"user": ["a", "a", "b", "c", "c", "c"], "x": range(6)})
            kept = df.groupby("user").filter(lambda g: len(g) >= 2)
            print(kept["user"].unique().tolist(), len(kept))
            """,
            ["['a', 'c'] 5", "['a', 'c'] 2", "['c'] 3", "['a', 'b', 'c'] 6"], 0,
            "`filter` keeps or drops whole groups and returns the original rows, not one row per group. Users with at least two rows survive: all of a's and c's rows."),
        scenario("You run `summary = df.groupby('store').sum()` and then `summary['store']`, which raises `KeyError`. Why?",
                 ["`sum` deletes text columns",
                  "The group key became the index; use `summary.index`, or `reset_index()`, or `groupby('store', as_index=False)`",
                  "The groupby failed silently",
                  "Column names are lowercased"], 1,
                 "By default the keys move into the index, so 'store' is no longer a column. `as_index=False` or `reset_index()` keeps it as a normal column for merging or plotting."),
        scenario("Each row is a telecom customer with `plan` and a 0/1 `churned` column. You want the churn rate for each plan. Which line?",
                 ["`df.groupby('plan')['churned'].sum()`",
                  "`df.groupby('plan')['churned'].mean()`",
                  "`df.groupby('plan')['churned'].count()`",
                  "`df.groupby('plan').size()`"], 1,
                 "The mean of a 0/1 column is the share of 1s, which is the rate. `sum` gives the number of churners, which looks biggest for whichever plan has most customers."),
        fill("Count visits per department, including visits whose wait time wasn't recorded. Fill the method.",
             r"""
             import pandas as pd
             df = pd.DataFrame({"dept": ["ER", "ER", "OPD"], "wait": [30, None, 10]})
             print(df.groupby("dept")["wait"].____().tolist())
             """,
             ["size", "count", "sum", "mean"], 0,
             "`size` counts rows, missing values included. `count` skips NaN, so it would report 1 ER visit and hide the unrecorded one.",
             expect="[2, 1]"),
    ],
    "ai-pd-merge": [
        predict(
            """
            import pandas as pd
            a = pd.DataFrame({"pin": [110001, 400001], "x": [1, 2]})
            b = pd.DataFrame({"pin": ["110001", "400001"], "zone": ["N", "W"]})
            print(len(a.merge(b, on="pin")))
            """,
            ["Error: ValueError", "2", "0", "Error: KeyError"], 0,
            "One table has pincodes as numbers and the other as text. pandas refuses to merge int with str keys instead of silently matching nothing. Convert one side with `astype` first."),
        predict(
            """
            import pandas as pd
            mrp = pd.DataFrame({"id": [1], "price": [100]})
            sale = pd.DataFrame({"id": [1], "price": [90]})
            print(mrp.merge(sale, on="id", suffixes=("_mrp", "_sale")).columns.tolist())
            """,
            ["['id', 'price_mrp', 'price_sale']", "['id', 'price_x', 'price_y']", "['id', 'price']", "['id_mrp', 'id_sale', 'price']"], 0,
            "When both tables have a non-key column with the same name, pandas adds suffixes. The default is `_x` and `_y`; naming them yourself keeps the meaning clear."),
        scenario("After merging 10 lakh orders with the product table on `product_id`, you have 13 lakh rows. What happened, and how do you catch it next time?",
                 ["Some orders were duplicated in the CSV; drop duplicates afterwards",
                  "The product table has repeated product ids, so matching orders were multiplied. Add `validate='many_to_one'` so the merge fails loudly",
                  "Left merges always add rows",
                  "The merge used the wrong `how`"], 1,
                 "Each order matches every product row with its id, so duplicate keys multiply rows. `validate` checks your assumption about the keys and raises an error instead of quietly inflating the data."),
        scenario("For a loan default model, you join loans to credit-bureau scores with an inner merge. 15% of loans vanish: all from new-to-credit customers with no bureau record. Why does this matter?",
                 ["It doesn't; fewer rows train faster",
                  "The model never sees new-to-credit customers, yet it will score them in production. Use a left merge and handle missing scores, perhaps with a flag",
                  "Inner merges shuffle the rows",
                  "Bureau scores are leakage"], 1,
                 "An inner merge silently drops whole groups that have no match. Keep them with a left merge so the model learns how to handle 'no score', which is itself useful information."),
        fill("Keep every student, even those with no marks yet. Fill `how`.",
             r"""
             import pandas as pd
             students = pd.DataFrame({"roll": [1, 2, 3]})
             marks = pd.DataFrame({"roll": [1, 3], "score": [80, 65]})
             m = students.merge(marks, on="roll", how=____)
             print(len(m), int(m["score"].isna().sum()))
             """,
             ['"left"', '"inner"', '"right"'], 0,
             "A left merge keeps every row of the left table and fills missing matches with NaN, so all 3 students stay and one has no score. Inner and right both drop roll 2.",
             expect="3 1"),
    ],
    "ai-pd-missing": [
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"age": [25, None, 40, None], "city": ["A", "B", None, "D"]})
            print(df.isna().mean().tolist(), int(df.isna().sum().sum()))
            """,
            ["[0.5, 0.25] 3", "[2, 1] 3", "[0.5, 0.25] 2", "[0.25, 0.5] 3"], 0,
            "`isna().mean()` gives the share missing per column, the number you check first in EDA. Summing twice counts every missing cell in the table."),
        predict(
            """
            import numpy as np
            import pandas as pd
            s = pd.Series([2.0, np.nan, 4.0])
            print(s.mean(), np.mean(s.to_numpy()))
            """,
            ["3.0 nan", "3.0 3.0", "2.0 nan", "nan nan"], 0,
            "pandas reductions skip NaN by default. A raw NumPy array doesn't, so one NaN makes the whole mean NaN. Use `np.nanmean` if you work on arrays."),
        predict(
            """
            import pandas as pd
            s = pd.Series([1, 2, 3])
            t = s.reindex([0, 1, 5])
            print(s.dtype, t.dtype, t.tolist())
            """,
            ["int64 float64 [1.0, 2.0, nan]", "int64 int64 [1, 2, None]", "int64 float64 [1.0, 2.0, 3.0]", "Error: KeyError"], 0,
            "Label 5 doesn't exist, so it becomes NaN, and a plain int column can't hold NaN, so the whole column turns float. That's why ids sometimes come out as 101.0 after a merge."),
        scenario("A survey table has 5,000 rows. The free-text `comments` column is 90% empty. After `df.dropna()` only 480 rows remain. What should you have done?",
                 ["Nothing; dropna is always safe",
                  "Drop the mostly-empty column, or use `dropna(subset=[...])` on the columns the model needs",
                  "Fill comments with the mean",
                  "Use `dropna(how='any')` instead"], 1,
                 "`dropna()` drops a row if any column is missing, so one sparse column wipes out most of the data. Decide per column, and remember the rows that are left may not represent everyone."),
        scenario("A log holds readings from 30 sensors, sorted by time and mixed together. You run `df['temp'].ffill()` to fill gaps. A cold-room sensor now shows a boiler's 90 °C. What went wrong?",
                 ["ffill should be bfill",
                  "It filled from the previous row, which was often another sensor. Fill within each sensor: `df.groupby('sensor')['temp'].ffill()`",
                  "Temperatures can't be forward filled",
                  "The column needs to be float32 first"], 1,
                 "Forward fill copies the last value it saw in the column, whoever it came from. Grouping first keeps each sensor's values to itself."),
        fill("Keep only rows that have at least 2 non-missing values. Fill the argument.",
             r"""
             import pandas as pd
             df = pd.DataFrame({"a": [1, None, None], "b": [2, 5, None], "c": [3, 6, None]})
             print(len(df.dropna(____)))
             """,
             ["thresh=2", "how='any'", "thresh=3", "axis=1"], 0,
             "`thresh=n` keeps rows with at least n real values: rows 0 and 1. `how='any'` drops row 1 too, since it has one gap, and `axis=1` drops columns instead of rows.",
             expect="2"),
    ],
    "ai-pd-dtypes": [
        predict(
            """
            import pandas as pd
            s = pd.Series(["Pune", "Goa", "Pune", "Delhi"]).astype("category")
            print(s.cat.categories.tolist(), s.cat.codes.tolist())
            """,
            ["['Delhi', 'Goa', 'Pune'] [2, 1, 2, 0]",
             "['Pune', 'Goa', 'Delhi'] [0, 1, 0, 2]",
             "['Delhi', 'Goa', 'Pune'] [0, 1, 0, 2]",
             "['Delhi', 'Goa', 'Pune'] [1, 2, 1, 3]"], 0,
            "A category column stores each distinct value once, sorted, and keeps a small integer code per row. That saves memory, but the codes have no meaning as numbers unless the categories are ordered."),
        predict(
            """
            import pandas as pd
            delivered = pd.to_datetime(pd.Series(["2026-03-01", "2026-03-15"]))
            promised = pd.to_datetime(pd.Series(["2026-02-27", "2026-03-20"]))
            print((delivered - promised).dt.days.tolist(), delivered.dt.day_name().tolist())
            """,
            ["[2, -5] ['Sunday', 'Sunday']", "[2, 5] ['Sunday', 'Sunday']", "[3, -5] ['Sunday', 'Sunday']", "[2, -5] ['Saturday', 'Sunday']"], 0,
            "Subtracting dates gives time differences, and `.dt.days` turns them into whole days: 2 days late, 5 days early (2026 is not a leap year). `.dt.day_name()` reads the weekday."),
        scenario("A signup-date column has entries like 'unknown' and '31/02/2026'. `pd.to_datetime(df['signup'], dayfirst=True)` crashes. What's the clean approach?",
                 ["Delete the column",
                  "`pd.to_datetime(..., dayfirst=True, errors='coerce')`, then count and inspect the NaT rows",
                  "Convert the column to int first",
                  "Replace bad values with today's date"], 1,
                 "`errors='coerce'` turns anything that isn't a real date into NaT instead of crashing. Then check how many there are and why, before deciding to fill or drop."),
        scenario("Orders have a DatetimeIndex with one row per day. The manager wants monthly totals, labelled by the first day of each month. Which line?",
                 ["`df.resample('MS').sum()`",
                  "`df.groupby(df.index.day).sum()`",
                  "`df.resample('D').sum()`",
                  "`df.rolling(30).sum()`"], 0,
                 "`resample('MS')` buckets by calendar month and labels each bucket with its month start ('ME' would label month end). Grouping by `index.day` mixes the 1st of every month together, and a 30-day rolling window isn't a calendar month."),
        fill("Clean messy city names with vectorised string methods. Fill the blank.",
             r"""
             import pandas as pd
             s = pd.Series([" Pune", "goa ", "DELHI"])
             print(s.str.____().str.title().tolist())
             """,
             ["strip", "lower", "upper", "len"], 0,
             "`.str.strip()` removes the stray spaces, then `.str.title()` fixes the capitals. Without stripping, ' Pune' and 'Pune' would count as two different cities.",
             expect="['Pune', 'Goa', 'Delhi']"),
    ],
}

for _tid, _checks in _MORE_CHECKS.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)
