from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ai-np-arrays": {
        "hook": hook(
            picture="A Python list is a cupboard of boxes, and each box can hold anything: a number, a word, another list. A NumPy array is an egg tray: every slot is the same size and holds the same kind of thing, packed edge to edge. A machine can process the whole tray in one pass, but no slot can hold a bigger egg than it was made for.",
            remember="One dtype, one block of memory. Check shape and dtype before you do maths.",
        ),
        "checks": [
            scenario(
                "In a free Colab notebook (about 12 GB RAM) you build a distance matrix for 60,000 images with `np.zeros((60000, 60000))`, and the session crashes. What's the best explanation and fix?",
                ["NumPy can't make arrays with more than 2^31 elements",
                 "60,000 x 60,000 float64 values need about 29 GB; use float32 (about 14 GB) and work in chunks, or avoid the full matrix",
                 "`np.zeros` is slow; `np.empty` would fit in memory",
                 "Colab limits arrays to two dimensions"], 1,
                "Memory is `size * itemsize`: 3.6 billion values at 8 bytes each is about 29 GB. Halving the dtype helps but still won't fit, so process blocks of rows or use a nearest-neighbour index. `np.empty` skips filling the memory but still has to allocate all of it.",
            ),
            fill(
                "A health app stores heights in cm as floats and needs whole centimetres, rounded to the nearest. Fill the blank.",
                """
                import numpy as np
                cm = np.array([152.4, 160.9, 171.6])
                print(cm.____.tolist())
                """,
                ["astype(int)", "round().astype(int)", "round(1)", "astype(float)"], 1,
                "`astype(int)` truncates, turning 160.9 into 160. Round first, then convert: 152, 161, 172.",
                expect="[152, 161, 172]",
            ),
            predict(
                """
                import numpy as np
                scores = np.zeros(3, dtype=int)
                scores[0] = 9.7
                scores[1:] = [4.2, -1.9]
                print(scores.tolist(), scores.dtype)
                """,
                ["[9.7, 4.2, -1.9] float64", "[10, 4, -2] int64", "[9, 4, -1] int64", "[9, 4, -2] int64"], 2,
                "An array never changes its dtype to fit what you put in it. Floats written into an int array are truncated toward zero, so -1.9 becomes -1, not -2.",
            ),
        ],
    },
    "ai-np-indexing": {
        "hook": hook(
            picture="A slice is a window cut into a wall: look through it and you see the same room, and if you paint what you see, the room itself gets painted. Fancy or boolean indexing is a photocopier: you get your own pages, and scribbling on them changes nothing in the original.",
            remember="Slices are views that share memory. Fancy and boolean picks are copies, except on the left of =.",
        ),
        "checks": [
            scenario(
                "A forecasting script cuts a daily sales array into 7-day windows with `windows.append(sales[i:i + 7])`. Later in the same script, someone adds `sales -= sales.mean()` to centre the data before plotting. Now every stored window comes out centred too, and the model trained on the windows gets worse. Why?",
                ["`append` stores a copy, so this can't be the cause",
                 "Each window is a slice, a view into `sales`, and `-=` changes `sales` in place, so every view sees the new values",
                 "`sales.mean()` changes every time it's called",
                 "Python lists can't hold NumPy arrays safely"], 1,
                "Basic slices share memory with the original, and in-place operators write into that memory. Store `sales[i:i + 7].copy()`, or write `sales = sales - sales.mean()` to make a new array instead of changing the shared one.",
            ),
            fill(
                "From a `(3, 4)` attendance grid, take the last two rows and columns 1 and 2 as a 2x2 block. Fill the index.",
                """
                import numpy as np
                m = np.arange(12).reshape(3, 4)
                print(m[____].tolist())
                """,
                ["[1, 2], [1, 2]", "1:3, 1:2", "1:, 1:3", "-2:, 2:3"], 2,
                "Slices on both axes cut out a rectangle. Two lists don't: `m[[1, 2], [1, 2]]` pairs them up and returns just `m[1, 1]` and `m[2, 2]`, which is `[5, 10]`.",
                expect="[[5, 6], [9, 10]]",
            ),
            predict(
                """
                import numpy as np
                a = np.arange(6)
                b = a[::2]
                b += 10
                c = a[a > 10]
                c[:] = 0
                print(a.tolist(), np.shares_memory(a, b))
                """,
                ["[10, 1, 12, 3, 14, 5] True", "[0, 1, 2, 3, 4, 5] False", "[10, 1, 0, 3, 0, 5] True",
                 "[10, 1, 12, 3, 14, 5] False"], 0,
                "A slice with a step is still a view, so `b += 10` changes every second item of `a`. The boolean pick `c` is a copy, so zeroing it changes nothing in `a`.",
            ),
        ],
    },
    "ai-np-broadcasting": {
        "hook": hook(
            picture="A teacher writes one row of correct answers on the board, and every student checks their own paper against it. Nobody copies the row 60 times; the same row just lines up with each paper. It only works if the board row has as many answers as each paper, or a single answer that applies to every question.",
            remember="Line shapes up from the right; each pair must match or be 1. Then check the result's shape.",
        ),
        "checks": [
            scenario(
                "You normalise a batch of images stored PyTorch-style as `(32, 3, 224, 224)` with per-channel means `mean = np.array([0.485, 0.456, 0.406])`. `batch - mean` raises `operands could not be broadcast together`. What's the fix?",
                ["Transpose the batch to `(224, 224, 3, 32)` first",
                 "Use `mean.reshape(3, 1, 1)` (or `mean[:, None, None]`) so it lines up with the channel axis",
                 "Use `np.tile(mean, 32)` to make the mean as long as the batch",
                 "Broadcasting only works on 2-D arrays, so loop over the images"], 1,
                "Right-aligned, `(3,)` meets the width axis of 224, which fails. As `(3, 1, 1)` it lines up as channel, 1, 1 and stretches over height and width. Tiling makes a `(96,)` array that still meets the width axis.",
            ),
            order(
                "Arrange the lines for a row-wise softmax that doesn't overflow on large scores.",
                ["import numpy as np",
                 "z = np.array([[1.0, 2.0, 3.0], [1000.0, 1000.0, 1000.0]])",
                 "z = z - z.max(axis=1, keepdims=True)",
                 "e = np.exp(z)",
                 "p = e / e.sum(axis=1, keepdims=True)",
                 "print(p.round(3).tolist())"],
                "Subtracting each row's max keeps `exp` from overflowing on 1000 and doesn't change the result. `keepdims=True` keeps a `(2, 1)` shape so each row is divided by its own total.",
                expect="[[0.09, 0.245, 0.665], [0.333, 0.333, 0.333]]",
            ),
            review(
                "An AI wrote this to standardise features before training a model. `X` is `(n_samples, n_features)`. No error is raised. What's wrong?",
                """
                import numpy as np

                def standardise(X):
                    mu = X.mean(axis=1, keepdims=True)
                    sd = X.std(axis=1, keepdims=True)
                    return (X - mu) / sd
                """,
                ["Lines 4-5: `axis=1` centres each sample across its own features; features need `axis=0` (one mean per column)",
                 "Line 6: dividing by `sd` should come before subtracting `mu`",
                 "Lines 4-5: `keepdims=True` makes the shapes fail to broadcast",
                 "Nothing is wrong"], 0,
                "`axis=1` gives one mean per row, so salary and age get mixed into one average per person. Feature scaling needs one mean and std per column: `axis=0`. The shapes broadcast fine either way, which is why there is no error.",
            ),
        ],
    },
    "ai-np-masks": {
        "hook": hook(
            picture="A boolean mask is a stencil laid over your data: holes where the condition is True, solid card where it's False. Spray paint through it and only the holes get coloured. Lift it and count the holes, and you know how many values matched.",
            remember="Comparisons make masks. Combine them with & | ~ inside brackets; mask.sum() counts, mask.mean() gives the fraction.",
        ),
        "checks": [
            scenario(
                "A factory's temperature log is loaded as an `int64` array. To mark impossible readings as missing, you write `log[log > 500] = np.nan`, and it crashes with `ValueError: cannot convert float NaN to integer`. What's the fix?",
                ["Use `log[log > 500] = None` instead",
                 "Convert first with `log = log.astype(float)`; only float arrays can hold NaN",
                 "Use `&` instead of `>` in the mask",
                 "Write `np.where(log > 500, np.nan)` with two arguments"], 1,
                "NaN is a float value, and an int array can't store it. `None` fails the same way on an int array, and `np.where` needs both a 'yes' and a 'no' value to build a result.",
            ),
            fill(
                "Grade marks: 80 and above is A, 40 to 79 is B, below 40 is F. Fill the blank.",
                """
                import numpy as np
                marks = np.array([35, 72, 90, 48])
                grade = np.where(marks >= 80, "A", ____)
                print(grade.tolist())
                """,
                ["np.where(marks >= 40, \"B\", \"F\")", "\"B\" if marks >= 40 else \"F\"", "np.where(marks < 40, \"B\", \"F\")", "\"B\""], 0,
                "Nesting `np.where` gives a second test for everything that wasn't an A. A Python `if ... else` needs one True or False, so it raises `ValueError` on a whole array.",
                expect="['F', 'B', 'A', 'B']",
            ),
            predict(
                """
                import numpy as np
                scores = np.array([[3, 9, 2], [7, 7, 1]])
                print(scores.argmax(axis=1).tolist(), scores.argmax(), (scores > 5).any(axis=0).tolist())
                """,
                ["[1, 1] 1 [True, True, False]", "[1, 0] 1 [True, True, False]",
                 "[1, 0] (0, 1) [True, True, False]", "[1, 0] 1 [False, True, False]"], 1,
                "On a tie (7, 7) `argmax` returns the first position. Without `axis` it works on the flattened array, so 9 is at index 1, not `(0, 1)`. `any(axis=0)` asks, per column, whether any row is above 5.",
            ),
        ],
    },
    "ai-np-vectorisation": {
        "hook": hook(
            picture="A Python loop over an array is a cashier scanning a 500-item cart one item at a time, and for every item calling the manager to ask what kind of thing it is. Vectorised NumPy is the warehouse conveyor: everything on the belt is known to be the same type, so the whole belt runs in one go at machine speed.",
            remember="Push loops into NumPy: whole-array maths, masks, axis reductions. Loop only when each step needs the last result.",
        ),
        "checks": [
            scenario(
                "You compute a 7-day moving average over 50 million sensor readings with a Python loop that averages `x[i:i + 7]` at each step. It takes minutes. Which change gives the same numbers far faster?",
                ["`np.convolve(x, np.ones(7) / 7, mode=\"valid\")`, one compiled pass",
                 "Wrap the window function in `np.vectorize`",
                 "Keep the loop but convert `x` to a Python list first",
                 "Run the loop on 4 processes with multiprocessing"], 0,
                "A moving average is a convolution with seven weights of 1/7, which NumPy runs in compiled code. `np.vectorize` still calls Python once per window, and processes only divide a slow loop by the core count.",
            ),
            fill(
                "A weather station writes -999 for a missing reading. Replace the loop with one expression that averages only the real readings.",
                """
                import numpy as np
                temps = np.array([31.5, -999.0, 29.0, 33.5, -999.0])
                avg = ____
                print(round(float(avg), 2))
                """,
                ["temps.mean()", "np.where(temps == -999.0, 0, temps).mean()",
                 "temps[temps != -999.0].mean()", "np.mean(temps > -999.0)"], 2,
                "The mask keeps the three real readings, whose mean is 31.33. Swapping -999 for 0 still counts the missing days, dragging the average down to 18.8, and `np.mean` of a mask gives a fraction, not a temperature.",
                expect="31.33",
            ),
            review(
                "An AI wrote this fast, loop-free pairwise distance function for a clustering job. Once in a while the output has `nan` where two points are identical. Why?",
                """
                import numpy as np

                def pairwise_dist(A, B):
                    sq = (A ** 2).sum(axis=1)[:, None] + (B ** 2).sum(axis=1)[None, :]
                    d2 = sq - 2 * A @ B.T
                    return np.sqrt(d2)
                """,
                ["Line 5: should be `+ 2 * A @ B.T`",
                 "Line 4: the `[:, None]` and `[None, :]` broadcast to the wrong shape",
                 "Line 5: rounding error can leave tiny negative values like -1e-13 for identical points, and their square root is nan; clip with `np.maximum(d2, 0)` first",
                 "Nothing is wrong"], 2,
                "`|a - b|² = |a|² + |b|² - 2 a·b` is the right identity, and the shapes give `(n, m)`. But subtracting nearly equal large numbers in floating point can dip just below zero. Clip before the square root.",
            ),
        ],
    },
    "ai-np-reshape": {
        "hook": hook(
            picture="Reshape is re-stacking the same 12 chairs into a different number of rows. You can turn 3 rows of 4 into 2 rows of 6, but never into 5 rows, and the chairs are always read off in order, row by row. Transpose is different: you turn the whole hall so the rows become columns.",
            remember="Reshape regroups in order and keeps the size. Transpose swaps axes. Stack adds an axis; concatenate doesn't.",
        ),
        "checks": [
            scenario(
                "A phone's accelerometer stream arrives as one flat array interleaved as x, y, z, x, y, z, ... with 18,000 values. You need one row per reading with columns x, y, z. Which call is right?",
                ["`stream.reshape(3, -1)`", "`stream.reshape(3, -1).T`",
                 "`np.stack(np.split(stream, 3), axis=1)`", "`stream.reshape(-1, 3)`"], 3,
                "Reshape reads values in order, so groups of 3 consecutive values become rows: exactly one reading per row. `reshape(3, -1)` and `np.split(stream, 3)` both cut the stream into three long blocks of mixed x, y and z, and transposing that doesn't undo the mixing.",
            ),
            order(
                "Arrange the lines to batch three `(2, 2)` grayscale images, add a channel axis, then flatten each image into one row for a classic model.",
                ["import numpy as np",
                 "imgs = [np.full((2, 2), i) for i in range(3)]",
                 "batch = np.stack(imgs)",
                 "batch = batch[..., None]",
                 "flat = batch.reshape(len(batch), -1)",
                 "print(batch.shape, flat.shape)"],
                "`np.stack` adds the batch axis `(3, 2, 2)`, `[..., None]` adds a channel axis at the end, and `reshape(len(batch), -1)` keeps one row per image with 4 values each.",
                expect="(3, 2, 2, 1) (3, 4)",
            ),
            predict(
                """
                import numpy as np
                preds = np.array([[0.8]])      # 1 sample, 1 output
                print(preds.squeeze().shape, preds.squeeze(axis=1).shape, preds.ravel()[None].shape)
                """,
                ["(1,) (1,) (1, 1)", "() (1,) (1, 1)", "() () (1,)", "(1, 1) (1,) (1, 1)"], 1,
                "A bare `squeeze()` drops every size-1 axis, so with a batch of one it removes the batch axis too and leaves a scalar shape `()`. Name the axis to keep the batch. `[None]` adds a leading axis back.",
            ),
        ],
    },
    "ai-np-linalg-random": {
        "hook": hook(
            picture="A seeded generator is a pack of cards that comes out of the box in the same order every time, for the same seed number. Each draw moves you further into the deck, so two draws from one pack differ. Open a new pack with the same seed and you replay exactly the same draws.",
            remember="Same seed, same sequence. Every draw moves the generator on. One permutation for X and y together.",
        ),
        "checks": [
            scenario(
                "Your experiment seeds `rng = np.random.default_rng(42)` and then splits the data with `rng.permutation`. A teammate adds one line before the split that uses `rng.normal(...)` to jitter the features. Now your test-set scores can't be compared with last week's runs. Why?",
                ["The seed only lasts for the first call",
                 "`rng.normal` resets the seed to a random value",
                 "The extra draw moved the generator on, so the permutation, and the train/test split, changed; give the split its own generator or do it first",
                 "Jittering features always changes the test set"], 2,
                "A generator is one stream of numbers. Any extra draw before the split shifts everything after it. Separate generators for separate jobs (for example via `rng.spawn`, or a split seeded on its own) keep the split stable.",
            ),
            fill(
                "Fit `y = slope * x + intercept` by least squares. Fill the design matrix so the result is `[slope, intercept]`.",
                """
                import numpy as np
                x = np.array([0.0, 1.0, 2.0, 3.0])
                y = np.array([1.0, 3.0, 5.0, 7.0])
                A = ____
                coef = np.linalg.lstsq(A, y, rcond=None)[0]
                print(np.round(coef, 6).tolist())
                """,
                ["np.column_stack([np.ones_like(x), x])", "np.stack([x, np.ones_like(x)])",
                 "np.column_stack([x, np.ones_like(x)])", "x.reshape(-1, 1)"], 2,
                "Each row must be `[x, 1]` so that `A @ [slope, intercept]` reproduces `y`. Swapping the columns returns `[intercept, slope]`, and `np.stack` puts x and 1 in rows, which doesn't match `y`'s length.",
                expect="[2.0, 1.0]",
            ),
            review(
                "An AI wrote this to split a dataset 80/20 at random. What's wrong?",
                """
                import numpy as np

                def split(X, y, seed=0):
                    rng = np.random.default_rng(seed)
                    idx = rng.integers(0, len(X), size=len(X))
                    cut = int(0.8 * len(X))
                    tr, te = idx[:cut], idx[cut:]
                    return X[tr], X[te], y[tr], y[te]
                """,
                ["Line 5: `integers` can never pick index `len(X) - 1`",
                 "Line 5: `integers` samples with replacement, so rows repeat, some never appear, and the same row can land in both train and test; use `rng.permutation(len(X))`",
                 "Line 4: a fixed seed makes the split not random",
                 "Nothing is wrong"], 1,
                "A permutation uses each index exactly once. Random integers repeat, so test rows leak into training and scores look better than they are. The high end is excluded, so `integers(0, len(X))` does reach `len(X) - 1`.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids ("<topic>#c<n>") never move.

_MORE_CHECKS = {
    "ai-np-arrays": [
        predict(
            """
            import numpy as np
            a = np.array([1, 2, "3"])
            print(a.dtype.kind, a.tolist())
            """,
            ["U ['1', '2', '3']", "i [1, 2, 3]", "O [1, 2, '3']", "Error: TypeError"], 0,
            "An array holds one dtype, so mixing numbers with a string upcasts everything to text (kind 'U'). The numbers silently become '1' and '2'. This is what happens when one bad cell like 'n/a' sneaks into a numeric column."),
        scenario("You load 20 million rows x 50 features as float64 and use 8 GB of RAM. The PyTorch model you'll feed expects float32 anyway. What's the sensible move?",
                 ["Convert with `.astype(np.float32)`: half the memory and the dtype the model wants",
                  "Convert to int8 to save even more",
                  "Keep float64 because it's always more accurate for training",
                  "Convert to a Python list, which is smaller"], 0,
                 "float32 uses 4 bytes per value instead of 8 and is what deep learning normally uses, with plenty of precision for features. int8 would wreck decimal values, and Python lists use far more memory than arrays."),
        scenario("You pass the single feature `area` with shape `(500,)` to scikit-learn's `fit` and get 'Expected 2D array, got 1D array'. What fixes it?",
                 ["`area.reshape(1, -1)`", "`area.reshape(-1, 1)`", "`area.flatten()`", "`area.T`"], 1,
                 "scikit-learn wants `(n_samples, n_features)`, so one feature means `(500, 1)`. `reshape(1, -1)` makes one sample with 500 features, which fits without error but is completely wrong, and `.T` does nothing to a 1-D array."),
        fill("You want five evenly spaced probability thresholds from 0 to 1, both ends included, for a threshold sweep. Fill the blank.",
             r"""
             import numpy as np
             thresholds = ____
             print(thresholds.tolist())
             """,
             ["np.linspace(0, 1, 5)", "np.arange(0, 1, 0.25)", "np.linspace(0, 1, 4)", "np.arange(0, 1.25, 5)"], 0,
             "`linspace(start, stop, num)` gives exactly `num` points and includes the end. `arange` uses a step and stops before the end, so it misses 1.0.",
             expect="[0.0, 0.25, 0.5, 0.75, 1.0]"),
    ],
    "ai-np-indexing": [
        predict(
            """
            import numpy as np
            a = np.arange(10, 70, 10).reshape(2, 3)
            print(a[-1, -1], a[0, -2], a[-1].tolist())
            """,
            ["60 20 [40, 50, 60]", "60 30 [40, 50, 60]", "30 20 [10, 20, 30]", "60 20 [30, 60]"], 0,
            "The array is [[10, 20, 30], [40, 50, 60]]. -1 means the last row or column, -2 the second from last, so `a[0, -2]` is 20. `a[-1]` with one index takes the whole last row."),
        scenario("You count product views with `counts[viewed_ids] += 1`, where `viewed_ids = np.array([3, 3, 7])`. Product 3 ends up with 1 view, not 2. Why, and what's the fix?",
                 ["Fancy indexing returns a copy, so nothing is saved; use a loop",
                  "With repeated indices, `+=` reads each position once and writes once, so duplicates count once. Use `np.add.at(counts, viewed_ids, 1)` or `np.bincount`",
                  "Integer overflow; switch to int64",
                  "NumPy sorts the indices first; sort them yourself"], 1,
                 "Assignment through a fancy index does change the original, but `a[idx] += 1` is read, add, write in one go, so repeated positions don't stack. `np.add.at` applies each repeat separately."),
        scenario("To zero the discount column (index 1) for orders above ₹100, you write `X[X[:, 0] > 100][:, 1] = 0`. No error, but `X` is unchanged. What's going on?",
                 ["Boolean indexing makes a copy, and the second index changes only that copy. Write `X[X[:, 0] > 100, 1] = 0`",
                  "The mask is wrong; it should use `and`",
                  "Integer arrays can't be set to 0",
                  "You must call `X.copy()` first"], 0,
                 "`X[mask]` builds a new array, so the `[:, 1] = 0` that follows edits a temporary copy that is thrown away. Putting the mask and the column in one index assigns straight into `X`."),
        fill("From an exam score table, pick the rows for students 0 and 3. Fill the index.",
             r"""
             import numpy as np
             scores = np.array([[90, 80], [40, 55], [70, 65], [30, 20]])
             picked = scores[____]
             print(picked.tolist())
             """,
             ["[0, 3]", "0, 3", "[[0], [3]]", "1:3"], 0,
             "A list of row numbers is fancy indexing and returns those rows. `0, 3` means row 0, column 3, which doesn't exist, and `[[0], [3]]` adds an extra axis to the result.",
             expect="[[90, 80], [30, 20]]"),
    ],
    "ai-np-broadcasting": [
        predict(
            """
            import numpy as np
            a = np.ones((3, 4))
            print((a + np.ones(4)).shape, (a + np.ones((3, 1))).shape, (np.ones((2, 1, 4)) + a).shape)
            """,
            ["(3, 4) (3, 4) (2, 3, 4)", "(3, 4) (3, 4) (2, 1, 4)", "(3, 4) (3, 1) (2, 3, 4)", "Error: ValueError"], 0,
            "Line shapes up from the right: `(4,)` matches the last axis, `(3, 1)` stretches its 1, and `(3, 4)` is treated as `(1, 3, 4)` next to `(2, 1, 4)`, giving `(2, 3, 4)`. Every pair is either equal or 1, so nothing fails."),
        scenario("To centre each user's ratings you write `R - R.mean(axis=1)`. On a 500 users x 500 movies test matrix it runs with no error, but the results are wrong. Why?",
                 ["axis=1 is the wrong axis for users",
                  "The `(500,)` row means line up with the columns, not the rows, and because the matrix is square no error warns you. Use `keepdims=True`",
                  "Ratings must be floats first",
                  "Broadcasting doesn't work on square matrices"], 1,
                 "A `(500,)` array is matched against the last axis, so movie j gets user j's mean subtracted. On a non-square matrix you'd get an error; on a square one it silently does the wrong thing. `keepdims=True` gives `(500, 1)`, which subtracts per row."),
        scenario("A sales matrix has shape `(50 stores, 365 days)`. The manager wants each store's total for the year. What do you write?",
                 ["`sales.sum(axis=0)`", "`sales.sum(axis=1)`", "`sales.sum()`", "`sales.sum(axis=-2)`"], 1,
                 "The axis you pass is the one that disappears. Collapsing the days (axis 1) leaves one total per store, shape `(50,)`. `axis=0` adds across stores and gives one number per day."),
        fill("Build a table of price differences between every pair of products: row i, column j holds `prices[i] - prices[j]`. Fill the blank.",
             r"""
             import numpy as np
             prices = np.array([100, 150, 120])
             diff = prices____ - prices
             print(diff.shape, diff[1].tolist())
             """,
             ["[:, None]", "[None, :]", "[:, None, None]"], 0,
             "`prices[:, None]` is a column `(3, 1)`; subtracting the row `(3,)` stretches both into `(3, 3)`. Row 1 is 150 minus each price: [50, 0, 30]. `[None, :]` keeps a single row, so there is no row 1.",
             expect="(3, 3) [50, 0, 30]"),
    ],
    "ai-np-masks": [
        predict(
            """
            import numpy as np
            late = np.array([True, False, True, True, False])
            print(late.mean(), int((~late).sum()), np.where(late)[0].tolist())
            """,
            ["0.6 2 [0, 2, 3]", "3 2 [0, 2, 3]", "0.6 3 [1, 4]", "0.6 2 [True, True, True]"], 0,
            "True counts as 1, so the mean of a mask is the share of Trues (3 of 5). `~` flips the mask, leaving 2 on-time orders. `np.where(mask)` with one argument gives the positions of the Trues."),
        predict(
            """
            import numpy as np
            att = np.array([[1, 1, 0], [1, 1, 1]])   # 2 students x 3 days
            print(att.all(axis=1).tolist(), att.any(axis=0).tolist(), bool(att.all()))
            """,
            ["[False, True] [True, True, True] False",
             "[True, True, False] [True, True] False",
             "[False, True] [True, True, True] True",
             "[False, True] [True, True, False] False"], 0,
            "`all(axis=1)` asks per student: present every day? Only student 2. `any(axis=0)` asks per day: was anyone present? Yes each day. Without an axis, `all()` checks every value, and one 0 makes it False."),
        scenario("You filter sensor readings with `r[r > 20 & r < 40]` and get 'The truth value of an array is ambiguous', even though you used `&`. Why?",
                 ["`&` doesn't work on arrays; use `and`",
                  "`&` binds tighter than `>`, so Python reads `r > (20 & r) < 40`. Wrap each condition: `r[(r > 20) & (r < 40)]`",
                  "The array has NaN values",
                  "You need `np.where` for two conditions"], 1,
                 "Operator precedence: `&` is applied before comparisons, which turns the line into a chained comparison on arrays. Brackets around each condition fix it; `and` would fail for a different reason."),
        scenario("You need the share of orders above ₹1,000 in an array of 1 crore order amounts. Which expression gives it?",
                 ["`a[a > 1000].mean()`", "`(a > 1000).mean()`", "`len(a > 1000) / len(a)`", "`(a > 1000).sum()`"], 1,
                 "The mean of a True/False mask is the fraction of Trues. `a[a > 1000].mean()` is the average amount of the big orders, a different question, and `len(a > 1000)` is just the array length."),
        fill("Get the positions (day numbers) of days hotter than 40 °C. Fill the blank.",
             r"""
             import numpy as np
             temps = np.array([31, 45, 29, 47, 30])
             hot_days = ____
             print(hot_days.tolist())
             """,
             ["np.where(temps > 40)[0]", "np.where(temps > 40, temps, 0)", "temps[temps > 40]", "np.argmax(temps > 40)"], 0,
             "`np.where(cond)` with one argument returns index arrays, one per axis, so `[0]` gives the day numbers. Masking returns the temperatures themselves, and `argmax` stops at the first hot day.",
             expect="[1, 3]"),
    ],
    "ai-np-vectorisation": [
        predict(
            """
            import numpy as np
            prices = np.array([100, 98, 105, 103, 110])
            print(np.maximum.accumulate(prices).tolist(), int(np.maximum.reduce(prices)))
            """,
            ["[100, 100, 105, 105, 110] 110",
             "[100, 98, 105, 103, 110] 110",
             "[100, 198, 303, 406, 516] 516",
             "[110, 110, 110, 110, 110] 110"], 0,
            "Every ufunc has `.accumulate` (running result) and `.reduce` (final result). For `maximum` that's the running high so far, the kind of 'peak price till today' feature you'd otherwise loop for."),
        scenario("A teammate wraps a Python scoring function with `np.vectorize` and expects C-like speed on 1 crore rows. It's barely faster than their loop. Why?",
                 ["`np.vectorize` still calls the Python function once per element; rewrite it with array operations like `np.where`",
                  "They forgot to set `dtype=float32`",
                  "`np.vectorize` only works on 2-D arrays",
                  "Vectorised code is only faster on GPUs"], 0,
                 "`np.vectorize` is a convenience that gives loop code an array interface, nothing more. Speed comes from whole-array operations that run in compiled code."),
        scenario("You compute distances between 1 lakh users and 1 lakh items with 64-dim embeddings using `A[:, None, :] - B[None, :, :]`. The notebook dies instantly. What's the problem and a fix?",
                 ["Broadcasting doesn't work with 64 dimensions",
                  "The intermediate array is 1 lakh x 1 lakh x 64 floats, about 5 TB. Process users in chunks, or use the dot-product form of the distance",
                  "The arrays must be float16",
                  "You should loop in Python instead"], 1,
                 "Broadcasting builds the full difference array before summing. That's fine for small data and impossible here. Chunking keeps each piece small, and |a|² + |b|² - 2a·b never builds the 3-D array."),
        fill("Replace the loop `total = 0; for p, q in zip(price, qty): total += p * q` with one vectorised expression. Fill the blank.",
             r"""
             import numpy as np
             price = np.array([200.0, 50.0, 120.0])
             qty = np.array([1, 4, 2])
             total = ____
             print(float(total))
             """,
             ["(price * qty).sum()", "price.sum() * qty.sum()", "(price + qty).sum()", "price.max() * qty.max()"], 0,
             "Multiply matching items, then add: 200 + 200 + 240 = 640. `price @ qty` gives the same. Summing each array first multiplies every price by every quantity, which isn't the bill.",
             expect="640.0"),
    ],
    "ai-np-reshape": [
        predict(
            """
            import numpy as np
            m = np.arange(4).reshape(2, 2)
            r = m.ravel()
            f = m.flatten()
            r[0] = 99
            f[1] = -1
            print(m.tolist())
            """,
            ["[[99, 1], [2, 3]]", "[[99, -1], [2, 3]]", "[[0, -1], [2, 3]]", "[[0, 1], [2, 3]]"], 0,
            "`ravel` returns a view when it can, so writing to it changes `m`. `flatten` always copies, so changing it leaves `m` alone."),
        predict(
            """
            import numpy as np
            x = np.zeros((28, 28))
            print(x[None].shape, np.expand_dims(x, -1).shape, x[:, None, :].shape)
            """,
            ["(1, 28, 28) (28, 28, 1) (28, 1, 28)",
             "(28, 28, 1) (1, 28, 28) (28, 1, 28)",
             "(1, 28, 28) (28, 28, 1) (1, 28, 28)",
             "(28, 28) (28, 28) (28, 28)"], 0,
            "`None` adds a size-1 axis exactly where you put it: in front gives a batch of one, `expand_dims(x, -1)` adds a channel at the end, and in the middle it splits the rows from the columns."),
        scenario("Your image batch is channels-last `(32, 224, 224, 3)`, but the PyTorch model wants `(32, 3, 224, 224)`. A teammate uses `.reshape(32, 3, 224, 224)`. It runs, and accuracy collapses. Why?",
                 ["Reshape is fine; the model needs retraining",
                  "Reshape keeps the memory order and just regroups the numbers, scrambling pixels across channels. Use `.transpose(0, 3, 1, 2)`",
                  "The values must be divided by 255 first",
                  "Reshape changes the total number of values"], 1,
                 "Reshape doesn't move data, it only changes how the same sequence is cut up, so R, G and B values get mixed into wrong places. Transpose reorders the axes and keeps each pixel's values together."),
        scenario("You have three 1-D arrays of 500 values each: `age`, `income`, `tenure`. You need a feature matrix `X` of shape `(500, 3)`. What do you use?",
                 ["`np.vstack([age, income, tenure])`",
                  "`np.column_stack([age, income, tenure])`",
                  "`np.concatenate([age, income, tenure])`",
                  "`np.hstack([age, income, tenure])`"], 1,
                 "`column_stack` (or `np.stack(..., axis=1)`) puts each array in its own column. `vstack` gives `(3, 500)`, one row per feature, and `concatenate` or `hstack` on 1-D arrays makes one long `(1500,)` array."),
        fill("Join a `(2, 3)` block of numeric features and a `(2, 2)` block of one-hot columns side by side. Fill the axis.",
             r"""
             import numpy as np
             a = np.ones((2, 3))
             b = np.zeros((2, 2))
             X = np.concatenate([a, b], axis=____)
             print(X.shape)
             """,
             ["1", "0", "2"], 0,
             "Side by side means along the columns, axis 1, giving `(2, 5)`. Axis 0 would stack rows and needs the same number of columns, so it fails, and there's no axis 2 in 2-D arrays.",
             expect="(2, 5)"),
    ],
    "ai-np-linalg-random": [
        predict(
            """
            import numpy as np
            rng = np.random.default_rng(0)
            dice = rng.integers(1, 7, size=1000)
            picks = rng.choice(10, size=10, replace=False)
            print(int(dice.min()), int(dice.max()), len(set(picks.tolist())))
            """,
            ["1 6 10", "1 7 10", "0 6 10", "1 6 8"], 0,
            "`integers(low, high)` excludes `high`, so `(1, 7)` is a fair die. `choice` without replacement never repeats, so 10 picks from 10 values are all different."),
        predict(
            """
            import numpy as np
            A = np.array([[1.0, 2.0], [2.0, 4.0]])
            print(np.linalg.solve(A, np.array([3.0, 6.0])))
            """,
            ["Error: LinAlgError", "[1. 1.]", "[3. 0.]", "Error: ZeroDivisionError"], 0,
            "The second row is twice the first, so the matrix is singular: no unique answer exists, and `solve` raises `LinAlgError`. In ML this happens when one feature is an exact multiple of another; `lstsq` still returns a least-squares answer."),
        scenario("A notebook fits linear regression with `w = np.linalg.inv(X.T @ X) @ X.T @ y`. With two nearly identical features, the weights jump wildly between runs. What's better?",
                 ["Round X to fewer decimals",
                  "Use `np.linalg.lstsq(X, y)` (or `solve`) instead of building the inverse",
                  "Use float16 to speed it up",
                  "Call `inv` twice for accuracy"], 1,
                 "Computing an explicit inverse amplifies rounding errors when the matrix is nearly singular. `lstsq` and `solve` are designed for this and are more accurate and faster."),
        scenario("Your training script uses `np.random.rand` everywhere. After you import a helper library, two experiments with different settings give suspiciously identical random splits. The library calls `np.random.seed(0)` inside. What's the robust fix?",
                 ["Call `np.random.seed` again after every import",
                  "Create your own `rng = np.random.default_rng(seed)` and pass it around, so no other code can reset your random stream",
                  "Stop using random splits",
                  "Seed with the current time"], 1,
                 "The legacy functions share one global state that any code can reset. A Generator object is yours alone, so results depend only on the seed you chose."),
        fill("Shuffle features and labels together so each row keeps its own label. Fill the blank.",
             r"""
             import numpy as np
             rng = np.random.default_rng(0)
             X = np.array([[1], [2], [3], [4]])
             y = np.array([10, 20, 30, 40])
             idx = rng.permutation(len(X))
             Xs, ys = X[idx], ____
             print(bool((ys == Xs[:, 0] * 10).all()), sorted(ys.tolist()))
             """,
             ["y[idx]", "rng.permutation(y)", "y", "y[rng.permutation(len(y))]"], 0,
             "Indexing both arrays with the same shuffled positions keeps every pair together. A second, separate shuffle of `y` gives labels that no longer match their rows, which quietly ruins training.",
             expect="True [10, 20, 30, 40]"),
    ],
}

for _tid, _checks in _MORE_CHECKS.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)
