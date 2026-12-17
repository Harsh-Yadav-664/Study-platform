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
