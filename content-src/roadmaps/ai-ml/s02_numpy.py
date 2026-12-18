from lib import card, concept, md, predict, review, topic

STAGE = {"no": 2, "id": "ai-numpy", "title": "NumPy",
         "goal": "Hold data in arrays, get shapes right, and replace slow loops with fast array maths."}

TOPICS = [
    # ------------------------------------------------------------------ arrays
    topic(
        "ai-np-arrays", "Arrays, dtypes and shape", "core", 3, 4, 20,
        covers=[
            "ndarray vs Python list: one dtype, fixed-size, element-wise maths",
            "creating arrays: np.array, zeros, ones, full, arange, linspace",
            "shape, ndim, size, dtype",
            "dtype inference and upcasting (int + float -> float, mixed with str -> str)",
            "astype() and truncation",
            "integer overflow in fixed-width dtypes (int8, uint8 images)",
            "float64 default vs float32 in deep learning",
            "(n,) vs (n, 1) vs (1, n)",
        ],
        brief=md(r"""
            - An **ndarray** holds items of one **dtype** in one block of memory. Maths applies element-wise: `np.array([1, 2]) * 2` is `[2, 4]`; `[1, 2] * 2` repeats the list.
            - Make arrays with `np.array(list)`, `np.zeros((2, 3))`, `np.ones(n)`, `np.full(shape, v)`, `np.arange(0, 10, 2)`, `np.linspace(0, 1, 5)`.
            - `a.shape` is the size per axis, `a.ndim` the number of axes, `a.size` the total count, `a.dtype` the item type.
            - Mixed inputs **upcast**: `[1, 2.5]` becomes `float64`; adding a string makes everything strings.
            - `a.astype(int)` truncates toward zero: `2.9` becomes `2`.
            - Fixed-width integers wrap silently in array maths: `uint8` 250 + 10 is 4.
            - NumPy defaults to `float64`; PyTorch models usually use `float32`.
            - **Trap:** shape `(n,)` is not `(n, 1)`. Mixing them broadcasts into an `(n, n)` mess.
        """),
        deep=md(r"""
            ### Why not just lists?
            A list holds pointers to separate Python objects, each with its own type. An **ndarray** stores raw numbers of a single type back to back in memory. That lets NumPy run tight compiled loops over them, and it changes what operators mean:
            ```python
            import numpy as np
            [1, 2, 3] * 2             # [1, 2, 3, 1, 2, 3]
            np.array([1, 2, 3]) * 2   # array([2, 4, 6])
            [1, 2] + [3, 4]           # [1, 2, 3, 4]
            np.array([1, 2]) + np.array([3, 4])   # array([4, 6])
            ```

            ### Creating arrays
            ```python
            np.zeros((2, 3))          # 2x3 of 0.0
            np.ones(4, dtype=np.int64)
            np.full((2, 2), 7)
            np.arange(0, 10, 3)       # [0 3 6 9]  stop excluded
            np.linspace(0, 1, 5)      # [0. 0.25 0.5 0.75 1.]  stop included
            ```
            Prefer `linspace` for float ranges. `arange` with a float step can give one more or one fewer element than you expect because of rounding.

            ### Shape, ndim, size, dtype
            ```python
            X = np.zeros((100, 5))
            X.shape    # (100, 5)  100 rows, 5 columns
            X.ndim     # 2
            X.size     # 500
            X.dtype    # float64
            ```
            A batch of 32 RGB images of 64x64 pixels is often `(32, 64, 64, 3)` in NumPy, or `(32, 3, 64, 64)` in PyTorch. Knowing which axis is which is half of debugging.

            ### dtype inference and upcasting
            NumPy picks one dtype that can hold every input:
            ```python
            np.array([1, 2, 3]).dtype       # int64 (on most platforms)
            np.array([1, 2.5]).dtype        # float64
            np.array([1, "a"])              # array(['1', 'a'], dtype='<U21')  all strings now
            (np.array([1, 2]) + 0.5).dtype  # float64
            ```
            A stray string in a numeric column turns the whole array into text, and maths on it then fails.

            `astype` converts explicitly. Float to int **truncates toward zero**, it does not round:
            ```python
            np.array([2.9, -2.9]).astype(int)   # [ 2 -2]
            ```

            ### Integer overflow
            Python ints never overflow. NumPy integers have a fixed width, and array arithmetic wraps around without an error or warning:
            ```python
            a = np.array([100, 120], dtype=np.int8)   # range -128..127
            a + a                                      # [-56 -16]
            img = np.array([250, 10], dtype=np.uint8)  # pixels, range 0..255
            img + 50                                   # [44 60]  250 + 50 wrapped
            ```
            Since NumPy 2, adding a Python int to an array keeps the array's dtype, so `img + 50` stays `uint8`. To brighten an image safely, convert first (`img.astype(np.int16) + 50`), then `np.clip` back to 0..255.

            ### float64 vs float32
            NumPy's default float is 64-bit. Deep learning frameworks default to 32-bit, which halves memory and is plenty precise for weights. Converting a float64 array into a PyTorch tensor keeps float64, which can cause dtype mismatch errors against float32 weights; call `.astype(np.float32)` first.

            ### 1-D vs 2-D
            `np.array([1, 2, 3])` has shape `(3,)`: one axis, neither a row nor a column. `(3, 1)` is a column and `(1, 3)` is a row. scikit-learn wants `X` as 2-D `(n_samples, n_features)` and `y` as 1-D `(n_samples,)`.

            **Use it when** you have numeric data of one type that you will do maths on. Keep mixed-type tables in pandas.
        """),
        interview=[
            card("Why are NumPy arrays faster than Python lists for numeric work?",
                 "An array stores values of one dtype contiguously, so NumPy runs compiled loops over raw numbers. A list stores pointers to separate Python objects, so every step pays for type checks and object handling in the interpreter.",
                 twists=["What does `np.array([1, 2, 3]) * 2` return compared with `[1, 2, 3] * 2`?",
                         "Which is NOT true: (a) an array has one dtype, (b) appending to an array is as cheap as appending to a list, (c) arrays support element-wise maths."]),
            card("What happens when you create an array from mixed types?",
                 "NumPy upcasts to one dtype that can hold everything: ints and floats become float64, and anything mixed with a string becomes a string array.",
                 twists=["A CSV column has one value `'n/a'`. What happens to the array you build from it, and to `.mean()`?"]),
            card("Can NumPy integers overflow?",
                 "Yes. They are fixed-width, so `int8` holds -128 to 127 and `uint8` 0 to 255. Array arithmetic that goes past the range wraps around silently.",
                 twists=["You add 50 to a `uint8` image and some bright pixels turn dark. Why, and how do you fix it?"], trap=True),
            card("What does `astype(int)` do to `2.7` and `-2.7`?",
                 "It truncates toward zero, giving 2 and -2. Use `np.round` first if you want rounding.",
                 twists=["An AI converts predicted probabilities to labels with `probs.astype(int)`. What labels does 0.97 get?"], trap=True),
        ],
        checks=[
            predict(r"""
                import numpy as np
                a = np.array([1, 2.5, 3])
                print(a.dtype, a.shape, a.ndim)
            """, ["float64 (3,) 1", "int64 (3,) 1", "float64 (1, 3) 2", "float64 (3, 1) 2"], 0,
                    "One float forces the whole array to float64. A flat list gives a 1-D array of shape `(3,)`."),
            predict(r"""
                import numpy as np
                img = np.array([250, 10], dtype=np.uint8)
                print((img + 50).tolist(), (img.astype(np.int16) + 50).tolist())
            """, ["[44, 60] [300, 60]", "[300, 60] [300, 60]", "[255, 60] [300, 60]", "Error: OverflowError"], 0,
                    "`uint8` tops out at 255, so 300 wraps to 300 - 256 = 44. `int16` has room for 300."),
            predict(r"""
                import numpy as np
                print([1, 2] * 2, (np.array([1, 2]) * 2).tolist())
            """, ["[1, 2, 1, 2] [2, 4]", "[2, 4] [2, 4]", "[1, 2, 1, 2] [1, 2, 1, 2]", "[2, 4] [1, 2, 1, 2]"], 0,
                    "`*` on a list repeats it. On an array it multiplies each element."),
            review("An AI wrote this to turn predicted probabilities into class labels. What's wrong?",
                   r"""
                   import numpy as np

                   def to_labels(probs):
                       # probs: positive-class probabilities in [0, 1]
                       return probs.astype(int)
                   """,
                   ["Line 5: astype truncates, so every probability below 1.0 becomes 0; use `(probs >= 0.5).astype(int)`",
                    "Line 5: astype rounds 0.5 up, which biases labels",
                    "Line 5: should be `astype(float)`",
                    "Nothing is wrong"], 0,
                   "Truncation toward zero maps 0.97 to 0. Compare with a threshold first, then convert the booleans."),
        ],
        skill="ml-numpy",
        docs="https://numpy.org/doc/stable/user/basics.types.html",
    ),

    # ------------------------------------------------------------------ indexing
    topic(
        "ai-np-indexing", "Indexing, slicing, views and copies", "core", 3, 5, 22,
        covers=[
            "a[i, j] indexing and negative indexes",
            "slicing rows and columns: a[:, 0], a[1:3, :]",
            "a[:, 0] gives 1-D; a[:, [0]] or a[:, 0:1] keeps 2-D",
            "basic slices are views that share memory",
            "fancy (integer array) indexing returns a copy",
            "boolean indexing returns a copy",
            "assignment through fancy or boolean indexes modifies the original",
            ".copy() and np.shares_memory",
        ],
        brief=md(r"""
            - Index 2-D arrays with one bracket: `a[row, col]`. `a[-1, -1]` is the bottom-right item.
            - Slices work per axis: `a[:, 0]` is the first column, `a[1:3, :]` rows 1 and 2.
            - `a[:, 0]` drops an axis (shape `(n,)`); `a[:, [0]]` or `a[:, 0:1]` keeps it (`(n, 1)`).
            - A **slice is a view**: it shares memory, so changing it changes the original.
            - **Fancy indexing** with a list or int array (`a[[0, 2]]`) and **boolean indexing** (`a[a > 0]`) return **copies**.
            - Assignment still writes through: `a[[0, 2]] = 0` and `a[a < 0] = 0` change `a`.
            - Call `.copy()` when you need independent data. `np.shares_memory(a, b)` tells you if they overlap.
            - **Trap:** editing a slice inside a function silently changes the caller's array.
        """),
        deep=md(r"""
            ### Indexing and slicing
            ```python
            import numpy as np
            a = np.arange(12).reshape(3, 4)
            # [[ 0  1  2  3]
            #  [ 4  5  6  7]
            #  [ 8  9 10 11]]
            a[1, 2]       # 6
            a[-1]         # [ 8  9 10 11]  last row
            a[:, 0]       # [0 4 8]        first column
            a[0:2, 1:3]   # [[1 2] [5 6]]
            a[::2]        # rows 0 and 2
            ```
            `a[1][2]` also works but makes an intermediate row first; `a[1, 2]` is the idiomatic form.

            ### Keeping dimensions
            An integer index removes that axis. A slice or a list keeps it:
            ```python
            a[:, 0].shape     # (3,)
            a[:, 0:1].shape   # (3, 1)
            a[:, [0]].shape   # (3, 1)
            ```
            This matters when a function expects 2-D input, such as scikit-learn's `fit(X, y)` where `X` must be `(n_samples, n_features)`.

            ### Views
            **Basic slicing** returns a **view**: a new array object that looks at the same memory. No data is copied, which is why slicing a huge array is instant.
            ```python
            a = np.arange(5)
            b = a[1:3]
            b[0] = 99
            a          # [ 0 99  2  3  4]  a changed too
            np.shares_memory(a, b)   # True
            ```
            `reshape`, `.T` and `ravel` also return views when they can.

            ### Copies
            **Fancy indexing** (an integer list or array) and **boolean indexing** pick arbitrary elements, which can't be described as a regular stride over the same memory, so NumPy copies them:
            ```python
            a = np.arange(5)
            c = a[[1, 2]]
            c[0] = -1
            a          # [0 1 2 3 4]  unchanged
            m = a[a > 2]          # copy as well
            ```
            But fancy and boolean indexes on the **left of `=`** write into the original:
            ```python
            a[[0, 4]] = 0         # a is now [0 1 2 3 0]
            a[a > 2] = 100        # a is now [0 1 2 100 0]
            ```
            One more trap: chained indexing like `a[[0, 1]][0] = 5` changes nothing, because the first index makes a copy and the assignment lands on that temporary copy.

            ### When to copy
            Call `.copy()` when you keep a slice around and plan to change either array, or when a function must not alter its input:
            ```python
            def normalise(X):
                X = X.copy()                 # protect the caller's data
                X -= X.mean(axis=0)
                return X
            ```
            In-place operators like `-=`, `*=` and `/=` modify the array they're called on, so on a view they modify the original. Also, holding a tiny slice of a huge array keeps the whole huge array in memory; `.copy()` the slice if you only need that part.

            **Use it when** you select rows, columns or windows of data, and whenever a value "mysteriously" changed somewhere else.
        """),
        interview=[
            card("What's the difference between a view and a copy in NumPy?",
                 "A view is a new array object that shares the original's memory, so writes through it change the original. A copy has its own memory. Basic slices give views; fancy and boolean indexing give copies.",
                 twists=["After `b = a[2:5]; b *= 2`, has `a` changed?",
                         "Which returns a view: `a[1:4]`, `a[[1, 2, 3]]`, or `a[a > 0]`?"], trap=True),
            card("Why does `a[[0, 1]][0] = 5` not change `a`, while `a[[0, 1]] = 5` does?",
                 "The first is chained: `a[[0, 1]]` makes a copy, and the assignment changes that temporary. The second is a single indexed assignment, which NumPy performs on `a` itself.",
                 twists=["How would you set only the first of the selected positions on `a` directly?"], trap=True),
            card("How do you get the first column of `X` as a 2-D `(n, 1)` array instead of 1-D?",
                 "`X[:, 0:1]` or `X[:, [0]]`, or `X[:, 0].reshape(-1, 1)`. A plain integer index `X[:, 0]` drops the axis.",
                 twists=["scikit-learn complains 'Expected 2D array, got 1D array'. You passed `X[:, 3]`. Fix it."]),
            card("How can you tell whether two arrays share memory?",
                 "`np.shares_memory(a, b)` returns True if they overlap. A view's `.base` attribute also points to the array that owns the data.",
                 twists=["Why can keeping a small slice of a 4 GB array keep all 4 GB in memory?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                a = np.arange(5)
                b = a[1:3]
                b[0] = 99
                c = a[[3, 4]]
                c[0] = -1
                print(a.tolist())
            """, ["[0, 99, 2, 3, 4]", "[0, 1, 2, 3, 4]", "[0, 99, 2, -1, 4]", "[0, 1, 2, -1, 4]"], 0,
                    "The slice `b` is a view, so 99 lands in `a`. Fancy indexing made `c` a copy, so -1 does not."),
            predict(r"""
                import numpy as np
                a = np.arange(12).reshape(3, 4)
                print(a[:, 0].shape, a[:, [0]].shape, a[1, 2])
            """, ["(3,) (3, 1) 6", "(3, 1) (3, 1) 6", "(3,) (1, 3) 6", "(3,) (3, 1) 9"], 0,
                    "An integer index drops the axis; a list keeps it. Row 1, column 2 of 0..11 laid out in rows of 4 is 6."),
            predict(r"""
                import numpy as np
                a = np.array([5, -2, 7, -1])
                a[a < 0] = 0
                print(a.tolist())
            """, ["[5, 0, 7, 0]", "[5, -2, 7, -1]", "[0, 0]", "[5, 7]"], 0,
                    "Boolean indexing on the left of `=` writes into the original array."),
            review("An AI wrote this to scale features without touching the caller's data. What's wrong?",
                   r"""
                   import numpy as np

                   def scaled(X):
                       out = X[:, :]
                       out /= np.abs(out).max(axis=0)
                       return out
                   """,
                   ["Line 4: a full slice is a view, so line 5 also divides the caller's X; use `X.copy()`",
                    "Line 5: axis should be 1",
                    "Line 5: `/=` creates a new array",
                    "Nothing is wrong"], 0,
                   "`X[:, :]` shares memory with `X`, and `/=` writes in place. The caller's array is silently changed."),
        ],
        docs="https://numpy.org/doc/stable/user/basics.copies.html",
    ),

    # ------------------------------------------------------------------ broadcasting
    topic(
        "ai-np-broadcasting", "Broadcasting and axis", "core", 3, 5, 25,
        covers=[
            "broadcasting rules: align shapes from the right; sizes must match or be 1",
            "missing leading axes count as size 1",
            "(n, d) with (d,) works: per-column operations",
            "(n,) with (n, 1) silently gives (n, n)",
            "reshape(-1, 1) and [:, None] to add an axis",
            "axis=0 collapses rows (one result per column); axis=1 collapses columns",
            "keepdims=True to broadcast a reduction back",
            "reading the 'could not be broadcast' error",
        ],
        brief=md(r"""
            - **Broadcasting** lets arrays of different shapes combine without copying data.
            - Line the shapes up from the **right**. Each pair of sizes must be equal, or one of them must be 1. Missing axes count as 1.
            - `(100, 3) - (3,)` works: the row is applied to every row. That's how you subtract per-column means.
            - `(n,)` with `(n, 1)` gives `(n, n)` with no error. A common silent bug in loss code.
            - Add an axis with `x.reshape(-1, 1)` or `x[:, None]`.
            - `axis=0` collapses the rows, giving one result per column. `axis=1` gives one per row.
            - `keepdims=True` keeps the collapsed axis as size 1 so the result broadcasts back: `X - X.mean(axis=1, keepdims=True)`.
            - **Trap:** `X - X.mean(axis=1)` on a `(2, 3)` array raises an error (or broadcasts wrongly when X is square).
        """),
        deep=md(r"""
            ### The rule
            Write the two shapes right-aligned. Compare each pair of sizes from the right:
            - equal: fine;
            - one of them is 1: that one is stretched to match;
            - one shape has no axis there: treat it as 1;
            - otherwise: `ValueError: operands could not be broadcast together`.

            ```
            X        (100, 3)
            mu           (3,)    -> treated as (1, 3) -> result (100, 3)

            a          (3,)      -> (1, 3)
            b        (3, 1)
            result   (3, 3)
            ```
            Nothing is actually copied; NumPy reuses the same values as it loops.

            ### Per-column and per-row operations
            ```python
            import numpy as np
            X = np.array([[1., 2., 3.],
                          [4., 5., 6.]])
            X.mean(axis=0)              # [2.5 3.5 4.5]  one per column
            X.mean(axis=1)              # [2. 5.]        one per row
            X - X.mean(axis=0)          # (2, 3) - (3,): works, centres each column
            X - X.mean(axis=1)          # (2, 3) - (2,): ValueError
            X - X.mean(axis=1, keepdims=True)   # (2, 3) - (2, 1): centres each row
            ```
            Think of `axis=k` as "the axis that disappears". `axis=0` runs down the rows and leaves one value per column. With `keepdims=True` the vanished axis stays as size 1, which is exactly what broadcasting needs. Softmax over rows uses this:
            ```python
            def softmax(z):
                z = z - z.max(axis=1, keepdims=True)   # for numerical stability
                e = np.exp(z)
                return e / e.sum(axis=1, keepdims=True)
            ```

            ### The silent (n, n) bug
            Model outputs are often `(n, 1)` while labels are `(n,)`:
            ```python
            y_true = np.array([1., 2., 3.])          # (3,)
            y_pred = np.array([[1.], [2.], [3.]])    # (3, 1)
            (y_true - y_pred).shape                  # (3, 3)  not (3,)!
            ((y_true - y_pred) ** 2).mean()          # about 1.333, but the right MSE is 0.0
            ```
            No error, just a wrong number. Fix it by matching shapes: `y_pred.ravel()` or `y_pred[:, 0]`, or `y_true.reshape(-1, 1)`. PyTorch broadcasts the same way, and `nn.MSELoss` warns when the two shapes differ.

            ### Adding axes on purpose
            ```python
            x = np.array([1, 2, 3])
            x.reshape(-1, 1).shape   # (3, 1)  -1 means "work this out"
            x[:, None].shape         # (3, 1)  None is np.newaxis
            x[None, :].shape         # (1, 3)
            (x[:, None] - x[None, :]).shape   # (3, 3): all pairwise differences
            ```
            Deliberate outer broadcasts like the last line are how you compute every pairwise distance without a loop. They also allocate an `n × n` (or bigger) result, so watch memory for large n.

            ### Debugging
            When the error appears, print both `.shape` values and right-align them on paper. When there is no error but the number looks off, check whether a result's shape grew unexpectedly; an `assert pred.shape == y.shape` before computing a loss catches most of these.

            **Use it when** you normalise features, add a bias, apply per-row or per-column operations, or compute pairwise scores.
        """),
        interview=[
            card("Explain NumPy's broadcasting rules.",
                 "Align shapes from the right. For each axis, the sizes must be equal or one must be 1 (missing axes count as 1); size-1 axes are stretched. Otherwise NumPy raises a 'could not be broadcast' error.",
                 twists=["Do `(8, 1, 6)` and `(7, 1)` broadcast? To what shape?",
                         "Which pair does NOT broadcast: `(4, 3)` and `(3,)`, `(4, 3)` and `(4,)`, `(4, 3)` and `(4, 1)`?"]),
            card("What does `axis=0` mean in `X.sum(axis=0)`?",
                 "Axis 0 is the one that gets collapsed. For a `(rows, cols)` array, summing over axis 0 adds down the rows and returns one value per column.",
                 twists=["`X` is `(32, 10)`. What shape is `X.mean(axis=1)`, and what does each value represent?"]),
            card("Your MSE is suspiciously large and there's no error. Predictions are `(n, 1)` and labels `(n,)`. What happened?",
                 "Broadcasting turned the difference into an `(n, n)` matrix of every prediction minus every label, so the mean is over the wrong values. Flatten predictions or reshape labels so the shapes match.",
                 twists=["Why didn't NumPy raise an error here?", "What one-line assert would have caught it?"], trap=True),
            card("What does `keepdims=True` do and when do you need it?",
                 "It keeps the reduced axis as size 1, so `(n, d).sum(axis=1, keepdims=True)` is `(n, 1)`. You need it to broadcast the result back, e.g. normalising each row or a row-wise softmax.",
                 twists=["Why does a row-wise softmax subtract `z.max(axis=1, keepdims=True)` first?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                a = np.array([1, 2, 3])
                b = np.array([[10], [20], [30]])
                print((a + b).shape, (a + b)[2].tolist())
            """, ["(3, 3) [31, 32, 33]", "(3,) [33]", "(3, 1) [33]", "Error: ValueError"], 0,
                    "`(3,)` becomes `(1, 3)` and stretches against `(3, 1)`, giving `(3, 3)`. Row 2 is 30 plus each of 1, 2, 3."),
            predict(r"""
                import numpy as np
                X = np.array([[1, 2, 3], [4, 5, 6]])
                print(X - X.mean(axis=1))
            """, ["Error: ValueError", "[[-1. 0. 1.] [-1. 0. 1.]]", "[[-1.5 -1.5 -1.5] [1.5 1.5 1.5]]", "[[-1, 0, 1], [-1, 0, 1]]"], 0,
                    "`X.mean(axis=1)` has shape `(2,)`. Right-aligned against `(2, 3)`, the last sizes are 3 and 2, which don't match."),
            predict(r"""
                import numpy as np
                X = np.array([[1, 2, 3], [4, 5, 6]])
                print((X - X.mean(axis=1, keepdims=True)).tolist())
            """, ["[[-1.0, 0.0, 1.0], [-1.0, 0.0, 1.0]]", "[[-1.5, -1.5, -1.5], [1.5, 1.5, 1.5]]",
                  "[[-1, 0, 1], [-1, 0, 1]]", "Error: ValueError"], 0,
                    "`keepdims=True` gives `(2, 1)`, which broadcasts across each row and centres it."),
            review("An AI wrote this evaluation code. Predictions come out of the model as shape (100, 1). What's wrong?",
                   r"""
                   import numpy as np

                   def mse(y_true, y_pred):
                       # y_true: (100,), y_pred: (100, 1)
                       return float(((y_true - y_pred) ** 2).mean())
                   """,
                   ["Line 5: (100,) - (100, 1) broadcasts to (100, 100), so the mean is over wrong pairs; flatten y_pred",
                    "Line 5: should use `.sum()` instead of `.mean()`",
                    "Line 5: `float()` loses precision",
                    "Nothing is wrong"], 0,
                   "Mismatched `(n,)` and `(n, 1)` silently broadcast to `(n, n)`. Use `y_pred.ravel()` and assert the shapes match."),
        ],
        skill="ml-numpy",
        docs="https://numpy.org/doc/stable/user/basics.broadcasting.html",
    ),

    # ------------------------------------------------------------------ masks
    topic(
        "ai-np-masks", "Boolean masks, np.where and aggregation", "core", 3, 5, 22,
        covers=[
            "comparisons produce boolean arrays",
            "filtering with a[mask]",
            "combining masks with &, |, ~ and parentheses; and/or raise ValueError",
            "counting with mask.sum() and fractions with mask.mean()",
            "np.where(cond, x, y) and np.where(cond) for indices",
            "any() and all(), with axis",
            "sum, mean, min, max, argmin, argmax with axis",
            "NaN propagates; np.isnan, nan != nan, np.nanmean and friends",
        ],
        brief=md(r"""
            - `a > 0` gives a boolean array; `a[a > 0]` keeps the True positions (as a 1-D copy).
            - Combine with `&` (and), `|` (or), `~` (not), and wrap each condition in parentheses: `(a > 0) & (a < 5)`.
            - Python's `and`/`or` on arrays raise `ValueError` ("truth value ... is ambiguous").
            - `mask.sum()` counts Trues; `mask.mean()` is the fraction. `(pred == y).mean()` is accuracy.
            - `np.where(cond, x, y)` picks element-wise; `np.where(cond)` returns the indices where it holds.
            - `any()`/`all()` and every reduction (`sum`, `mean`, `max`, `argmax`) accept `axis=`.
            - **NaN** spreads: `np.mean([1, nan])` is `nan`. Use `np.nanmean`, `np.nansum`, `np.nanmax`.
            - **Trap:** `x == np.nan` is always False. Use `np.isnan(x)`.
        """),
        deep=md(r"""
            ### Masks
            ```python
            import numpy as np
            ages = np.array([15, 22, 37, 9, 64])
            adult = ages >= 18          # [False  True  True False  True]
            ages[adult]                 # [22 37 64]
            adult.sum()                 # 3   True counts as 1
            adult.mean()                # 0.6 fraction of adults
            ages[ages < 18] = 0         # write through a mask: [ 0 22 37  0 64]
            ```
            Filtering a 2-D array with a 2-D mask flattens the result. To filter **rows**, build a 1-D mask over rows: `X[X[:, 0] > 0]` keeps the rows whose first column is positive.

            ### Combining conditions
            ```python
            (ages > 10) & (ages < 40)   # both
            (ages < 10) | (ages > 60)   # either
            ~adult                      # not
            ages > 10 & ages < 40       # wrong: & binds tighter than >, so this is ages > (10 & ages) < 40 and raises
            ages > 10 and ages < 40     # ValueError: truth value of an array ... is ambiguous
            ```
            `and`/`or` ask Python for a single True or False, which an array of many values can't give. pandas follows the same rules.

            ### np.where
            Three arguments: an element-wise if/else.
            ```python
            scores = np.array([0.2, 0.7, 0.9])
            np.where(scores >= 0.5, 1, 0)    # [0 1 1]
            np.where(scores > 0.5, scores, 0.0)
            ```
            One argument: the indices of the True values, returned as a tuple with one array per axis.
            ```python
            np.where(scores > 0.5)           # (array([1, 2]),)
            np.where(scores > 0.5)[0]        # [1 2]
            ```
            `np.flatnonzero(mask)` gives the same 1-D indices directly.

            ### Aggregation with axis
            ```python
            M = np.array([[3, 9, 1],
                          [7, 2, 8]])
            M.max()           # 9
            M.max(axis=0)     # [7 9 8]   best per column
            M.argmax(axis=1)  # [1 2]     column index of each row's max
            (M > 5).any(axis=1)   # [ True  True]
            (M > 0).all()         # True
            ```
            `argmax(axis=1)` over a matrix of class scores is how you turn a model's outputs into predicted labels.

            ### NaN
            Missing values in float arrays are `np.nan`. Any arithmetic with NaN gives NaN, so one missing value ruins a sum or mean:
            ```python
            x = np.array([1.0, np.nan, 3.0])
            x.mean()            # nan
            np.nanmean(x)       # 2.0
            np.isnan(x)         # [False  True False]
            x[~np.isnan(x)]     # [1. 3.]
            np.nan == np.nan    # False: NaN is not equal to anything, even itself
            ```
            The nan-aware versions (`nanmean`, `nansum`, `nanmax`, `nanstd`, ...) skip NaNs. If a whole slice is NaN, `np.nanmean` returns NaN and emits a `RuntimeWarning`. Integer arrays cannot hold NaN at all; putting one in requires a float dtype.

            **Use it when** you filter rows, count conditions, replace values, compute accuracy, or handle missing data before it reaches a model.
        """),
        interview=[
            card("How do you select elements of an array that satisfy two conditions?",
                 "Combine boolean masks with `&` and wrap each comparison in parentheses: `a[(a > 0) & (a < 10)]`. Python's `and` doesn't work element-wise and raises `ValueError`.",
                 twists=["Why does `a > 0 & a < 10` fail even though it uses `&`?",
                         "What error does `if arr > 0:` raise for a multi-element array, and why?"], trap=True),
            card("What are the two ways to use `np.where`?",
                 "`np.where(cond, x, y)` builds an array taking `x` where the condition holds and `y` elsewhere. `np.where(cond)` returns a tuple of index arrays where the condition is True.",
                 twists=["`np.where(p > 0.5)` returned `(array([1, 4]),)`. Why a tuple?"]),
            card("How do you compute a mean that ignores missing values?",
                 "Use `np.nanmean`, which skips NaN. Plain `mean` returns NaN because NaN propagates through arithmetic. Find missing values with `np.isnan`, never with `== np.nan`.",
                 twists=["Why is `x[x == np.nan] = 0` a no-op?", "What does `np.nanmean` return for an all-NaN array?"], trap=True),
            card("How do you get accuracy and predicted labels with NumPy?",
                 "Predicted labels are `scores.argmax(axis=1)` for a `(n, classes)` score matrix. Accuracy is `(pred == y).mean()`, because the mean of a boolean array is the fraction of Trues.",
                 twists=["Your accuracy is 0.95 on a dataset where 95% of labels are 0. What should you check?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                a = np.array([3, -1, 4, -1, 5])
                print(int((a > 0).sum()), a[a > 0].tolist(), np.where(a < 0, 0, a).tolist())
            """, ["3 [3, 4, 5] [3, 0, 4, 0, 5]", "3 [3, 4, 5] [1, 3]", "2 [-1, -1] [3, 0, 4, 0, 5]", "3 [0, 2, 4] [3, 0, 4, 0, 5]"], 0,
                    "Three values are positive. The mask keeps them, and `np.where` swaps negatives for 0 element-wise."),
            predict(r"""
                import numpy as np
                x = np.array([1.0, np.nan, 3.0])
                print(float(x.mean()), float(np.nanmean(x)), bool(x[1] == x[1]))
            """, ["nan 2.0 False", "2.0 2.0 True", "nan 2.0 True", "1.333 2.0 False"], 0,
                    "NaN spreads through `mean`; `nanmean` skips it. NaN never equals anything, itself included."),
            predict(r"""
                import numpy as np
                a = np.array([1, 2, 3])
                print(a[(a > 1) and (a < 3)])
            """, ["Error: ValueError", "[2]", "[2 3]", "Error: TypeError"], 0,
                    "`and` needs a single True or False, and an array of three booleans is ambiguous. Use `&`."),
            review("An AI wrote this to fill missing sensor readings with 0. What's wrong?",
                   r"""
                   import numpy as np

                   def fill_missing(readings):
                       readings = readings.copy()
                       readings[readings == np.nan] = 0.0
                       return readings
                   """,
                   ["Line 5: NaN never equals NaN, so the mask is all False; use `np.isnan(readings)`",
                    "Line 4: `.copy()` is unnecessary and slow",
                    "Line 5: boolean assignment doesn't modify the array",
                    "Nothing is wrong"], 0,
                   "`x == np.nan` is False everywhere, so nothing gets filled. `np.isnan` is the correct test."),
        ],
        skill="ml-numpy",
        docs="https://numpy.org/doc/stable/user/basics.indexing.html",
    ),

    # ------------------------------------------------------------------ vectorisation
    topic(
        "ai-np-vectorisation", "Vectorisation vs Python loops", "interview", 3, 5, 22,
        covers=[
            "what vectorisation means",
            "why it's faster: compiled loops, typed contiguous memory, no per-element Python overhead",
            "ufuncs: element-wise functions, .reduce, .accumulate, out=",
            "turning a loop into array operations (including pairwise distances via broadcasting)",
            "np.vectorize is a convenience, not a speed-up",
            "growing arrays with np.append in a loop is quadratic",
            "memory cost of big broadcast intermediates",
            "when a loop is fine: sequential dependencies, small data, loops over batches or epochs",
        ],
        brief=md(r"""
            - **Vectorisation**: express the work as whole-array operations so NumPy's compiled code does the looping.
            - It's faster because values are typed and contiguous, so each element skips Python's interpreter, type checks and object creation.
            - **ufuncs** (`np.add`, `np.exp`, `np.maximum`, ...) work element-wise and have `.reduce` and `.accumulate`.
            - Replace `for` loops with array maths, masks, reductions with `axis`, and broadcasting.
            - `np.vectorize` wraps a Python function for convenience; it still calls it once per element.
            - `np.append` in a loop copies the whole array each time. Collect in a list, then convert once.
            - Broadcasting can allocate huge temporary arrays. Chunk the data if memory blows up.
            - **Trap:** forcing vectorisation onto a recurrence where each step needs the previous result; a loop (or a library routine) is right there.
        """),
        deep=md(r"""
            ### What changes
            ```python
            import numpy as np
            x = np.random.default_rng(0).normal(size=1_000_000)

            # loop: one Python-level step per element
            total = 0.0
            for v in x:
                total += v * v

            # vectorised: one call, the loop runs in compiled code
            total = (x * x).sum()     # or x @ x
            ```
            On typical machines the vectorised version is one to two orders of magnitude faster. The loop pays, for every element, for fetching a Python float object, checking its type, dispatching `*` and `+`, and allocating a result object. The array version runs a tight compiled loop over raw doubles and can use the CPU's SIMD instructions.

            ### ufuncs
            A **universal function** applies element-wise and broadcasts: `np.add`, `np.multiply`, `np.exp`, `np.log`, `np.sqrt`, `np.maximum`, comparisons and more. Operators like `+` and `>` call them. They also have methods:
            ```python
            np.add.reduce([1, 2, 3, 4])       # 10, same as np.sum
            np.add.accumulate([1, 2, 3, 4])   # [ 1  3  6 10], same as np.cumsum
            np.maximum(x, 0)                  # ReLU
            np.multiply(a, b, out=a)          # write into an existing array, no new allocation
            ```

            ### Rewriting loops
            Most loops in data code map onto a few patterns:
            - per-element maths → arithmetic on the array;
            - `if` inside the loop → a mask or `np.where`;
            - running totals/counts → `sum`, `mean`, `cumsum` with `axis`;
            - a double loop over pairs → broadcasting.

            Pairwise Euclidean distances between `A (m, d)` and `B (n, d)`:
            ```python
            diff = A[:, None, :] - B[None, :, :]       # (m, n, d)
            D = np.sqrt((diff ** 2).sum(axis=-1))      # (m, n)
            ```
            That builds an `(m, n, d)` temporary. For large inputs it can exhaust memory; the expansion `|a|² + |b|² - 2 a·b` uses only `(m, n)` memory, or you process `A` in chunks.

            ### Fake vectorisation
            ```python
            f = np.vectorize(lambda v: v * 2 if v > 0 else 0)
            ```
            This is convenient, but the NumPy docs say it is essentially a for loop. Real vectorisation would be `np.where(x > 0, x * 2, 0)`.

            Growing arrays is another trap:
            ```python
            out = np.array([])
            for row in X:
                out = np.append(out, row.sum())   # copies everything so far, every time
            ```
            That is quadratic in the number of rows. Use `X.sum(axis=1)`, or append to a Python list and call `np.array` once at the end.

            ### When a loop is fine
            - **Sequential dependence**: each step needs the previous result, like a simulation, an exponential moving average or an RNN over time steps. Look for a library routine first (`np.cumsum`, pandas `ewm`), otherwise loop.
            - **Outer loops**: looping over epochs, batches, files or hyperparameter settings is normal; vectorise the work *inside* each iteration.
            - **Small data or one-off scripts**: a 50-element loop costs microseconds. Readability wins.
            - When the loop is genuinely hot and can't be vectorised, tools like Numba can compile it.

            **Use it when** a loop touches every element of numeric data. Measure with `timeit` before and after; don't guess.
        """),
        interview=[
            card("Why is vectorised NumPy code faster than a Python loop?",
                 "The loop runs in compiled code over typed, contiguous memory instead of in the interpreter. That removes per-element costs like type checks, dynamic dispatch and creating Python objects, and lets the CPU use SIMD.",
                 twists=["Is `np.vectorize(f)(x)` fast? Why or why not?",
                         "Which is NOT a reason vectorised code is faster: (a) no per-element interpreter overhead, (b) contiguous typed data, (c) NumPy uses multiple processes for every operation."], trap=True),
            card("How would you compute all pairwise distances between two sets of points without loops?",
                 "Broadcast: `A[:, None, :] - B[None, :, :]` gives `(m, n, d)` differences; square, sum over the last axis and take the square root to get `(m, n)`.",
                 twists=["Your pairwise-distance code runs out of memory on 100k points. What do you change?"]),
            card("When is a Python loop the right choice?",
                 "When each step depends on the previous one (simulations, recurrences), when looping over batches or epochs with vectorised work inside, or when data is small and clarity matters more than microseconds.",
                 twists=["Can an exponential moving average be fully vectorised with basic ufuncs? What would you use instead?"]),
            card("What's wrong with building an array by calling `np.append` in a loop?",
                 "Each call allocates a new array and copies everything so far, so the total cost is quadratic. Collect in a list and convert once, or compute the whole result with one array operation.",
                 twists=["Why is `list.append` cheap when `np.append` isn't?"], trap=True),
        ],
        checks=[
            predict(r"""
                import numpy as np
                print(np.add.accumulate([1, 2, 3, 4]).tolist(), int(np.add.reduce([1, 2, 3, 4])))
            """, ["[1, 3, 6, 10] 10", "[1, 2, 3, 4] 10", "[10] 10", "[1, 3, 6, 10] [1, 3, 6, 10]"], 0,
                    "`accumulate` keeps every running total (like `cumsum`); `reduce` returns only the final one (like `sum`)."),
            predict(r"""
                import numpy as np
                A = np.zeros((5, 3))
                B = np.ones((4, 3))
                D = np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(axis=-1))
                print(D.shape, round(float(D[0, 0]), 3))
            """, ["(5, 4) 1.732", "(5, 4, 3) 1.732", "(4, 5) 3.0", "Error: ValueError"], 0,
                    "The differences are `(5, 4, 3)`; summing the last axis gives one distance per pair. Each is sqrt(1 + 1 + 1) ≈ 1.732."),
            review("An AI wrote this to compute row totals. What's the problem?",
                   r"""
                   import numpy as np

                   def row_totals(X):
                       out = np.array([])
                       for row in X:
                           out = np.append(out, row.sum())
                       return out
                   """,
                   ["Line 6: np.append copies the whole array each call (quadratic); use `X.sum(axis=1)`",
                    "Line 5: iterating a 2-D array gives columns, not rows",
                    "Line 6: row.sum() returns a list",
                    "Nothing is wrong"], 0,
                   "Every `np.append` allocates and copies, so the loop is O(n²). `X.sum(axis=1)` does it in one compiled pass."),
            concept("Which task is a poor fit for plain vectorisation with basic array operations?",
                    ["A recurrence where each value depends on the previous output",
                     "Squaring every element of a feature matrix",
                     "Counting values above a threshold",
                     "Subtracting each column's mean"], 0,
                    "A step-by-step dependency can't be computed in one element-wise pass. Use a library routine if one exists, otherwise a loop."),
        ],
        docs="https://numpy.org/doc/stable/user/basics.ufuncs.html",
    ),

    # ------------------------------------------------------------------ reshape/stack
    topic(
        "ai-np-reshape", "Reshape, stack and concatenate", "core", 2, 4, 18,
        covers=[
            "reshape keeps the total size; -1 infers one dimension",
            "reshape is not transpose",
            "ravel (view when possible) vs flatten (always a copy)",
            "adding and removing axes: None / np.newaxis, expand_dims, squeeze",
            "concatenate joins along an existing axis",
            "stack creates a new axis; inputs must have identical shapes",
            "vstack, hstack, column_stack",
        ],
        brief=md(r"""
            - `a.reshape(r, c)` regroups the same values in row order; the total size must stay the same. `-1` fills in one size: `a.reshape(-1, 1)`.
            - Reshaping `(2, 3)` to `(3, 2)` is not a transpose. Use `.T` to swap axes.
            - `ravel()` flattens and returns a view when it can; `flatten()` always copies.
            - Add an axis with `x[None]`, `x[:, None]` or `np.expand_dims`; drop size-1 axes with `squeeze()`.
            - `np.concatenate([a, b], axis=0)` joins along an **existing** axis, so the count of axes stays the same.
            - `np.stack([a, b])` adds a **new** axis; all inputs must have the same shape.
            - `vstack` stacks rows, `hstack` joins side by side, `column_stack` turns 1-D arrays into columns.
            - **Trap:** concatenating ten `(28, 28)` images gives `(280, 28)`, not a batch. Use `np.stack` for `(10, 28, 28)`.
        """),
        deep=md(r"""
            ### reshape
            `reshape` reads the values in row order (C order: last axis fastest) and lays them into the new shape. The total number of elements must match.
            ```python
            import numpy as np
            a = np.arange(6)            # [0 1 2 3 4 5]
            a.reshape(2, 3)             # [[0 1 2] [3 4 5]]
            a.reshape(3, -1)            # -1 inferred as 2: [[0 1] [2 3] [4 5]]
            a.reshape(4, -1)            # ValueError: 6 doesn't divide into 4 rows
            ```
            It returns a view when possible, so writing through it changes `a`.

            ### reshape is not transpose
            ```python
            m = np.arange(6).reshape(2, 3)   # [[0 1 2] [3 4 5]]
            m.reshape(3, 2)                  # [[0 1] [2 3] [4 5]]   same order, regrouped
            m.T                              # [[0 3] [1 4] [2 5]]   rows become columns
            ```
            Swapping image layouts (channels-last `(H, W, C)` to channels-first `(C, H, W)`) needs `np.transpose(img, (2, 0, 1))` or `np.moveaxis`, never `reshape`. A reshape there runs without error and scrambles the pixels.

            ### Flattening
            ```python
            m.ravel()     # [0 1 2 3 4 5]  view if possible
            m.flatten()   # [0 1 2 3 4 5]  always a new copy
            m.reshape(-1) # same as ravel
            ```

            ### Adding and removing axes
            ```python
            x = np.array([1, 2, 3])        # (3,)
            x[None].shape                  # (1, 3)  a batch of one
            x[:, None].shape               # (3, 1)  a column
            np.expand_dims(x, 0).shape     # (1, 3)
            np.zeros((1, 3, 1)).squeeze().shape   # (3,)
            ```
            Models often need a batch axis even for one sample: `model.predict(x[None])` in NumPy-based code, `x.unsqueeze(0)` in PyTorch.

            ### Joining arrays
            **concatenate** glues along an axis that already exists. All other sizes must match.
            ```python
            a = np.zeros((2, 3)); b = np.ones((4, 3))
            np.concatenate([a, b], axis=0).shape   # (6, 3)  more rows
            np.concatenate([a, a], axis=1).shape   # (2, 6)  more columns
            ```
            **stack** creates a brand-new axis at the given position, so every input must have exactly the same shape:
            ```python
            x = np.array([1, 2, 3]); y = np.array([4, 5, 6])
            np.stack([x, y]).shape            # (2, 3)
            np.stack([x, y], axis=1).shape    # (3, 2)
            np.concatenate([x, y]).shape      # (6,)
            ```
            Shortcuts: `np.vstack` stacks rows (treating 1-D inputs as rows), `np.hstack` joins along columns (or end to end for 1-D), and `np.column_stack([x, y])` makes each 1-D array a column, giving `(3, 2)`. That last one is a quick way to build a feature matrix from separate feature arrays.

            Joining in a loop has the same quadratic cost as `np.append`. Collect the pieces in a list and join once.

            **Use it when** you build feature matrices, batch samples together, add a batch axis, or flatten images for a linear model.
        """),
        interview=[
            card("What's the difference between `np.concatenate` and `np.stack`?",
                 "`concatenate` joins along an existing axis, so the number of dimensions stays the same. `stack` adds a new axis and needs identical shapes. Two `(3,)` arrays give `(6,)` with concatenate and `(2, 3)` with stack.",
                 twists=["You have a list of 64 images, each `(32, 32, 3)`. Which call gives a batch of shape `(64, 32, 32, 3)`?",
                         "What shape does `np.concatenate` give for that same list?"]),
            card("Is `a.reshape(3, 2)` the same as `a.T` for a `(2, 3)` array?",
                 "No. Both have shape `(3, 2)`, but reshape keeps the row-order sequence of values and regroups it, while transpose turns rows into columns. For `[[0,1,2],[3,4,5]]`, reshape gives `[[0,1],[2,3],[4,5]]` and `.T` gives `[[0,3],[1,4],[2,5]]`.",
                 twists=["How do you convert an image from `(H, W, C)` to `(C, H, W)` correctly?"], trap=True),
            card("What does `-1` mean in `reshape`?",
                 "Let NumPy compute that dimension from the total size. Only one `-1` is allowed, and the sizes must divide evenly.",
                 twists=["What does `np.arange(10).reshape(3, -1)` do?"]),
            card("What's the difference between `ravel` and `flatten`?",
                 "Both return a 1-D array. `ravel` returns a view when the memory layout allows (so writes may affect the original); `flatten` always returns a copy.",
                 twists=["You change an element of `m.ravel()` and `m` changes. Why?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                m = np.arange(6).reshape(2, 3)
                print(m.reshape(3, 2).tolist(), m.T.tolist())
            """, ["[[0, 1], [2, 3], [4, 5]] [[0, 3], [1, 4], [2, 5]]",
                  "[[0, 3], [1, 4], [2, 5]] [[0, 3], [1, 4], [2, 5]]",
                  "[[0, 1], [2, 3], [4, 5]] [[0, 1], [2, 3], [4, 5]]",
                  "[[0, 3], [1, 4], [2, 5]] [[0, 1], [2, 3], [4, 5]]"], 0,
                    "Reshape keeps the order 0..5 and regroups it into pairs. Transpose turns each row into a column."),
            predict(r"""
                import numpy as np
                x = np.array([1, 2, 3])
                y = np.array([4, 5, 6])
                print(np.concatenate([x, y]).shape, np.stack([x, y]).shape, np.stack([x, y], axis=1).shape)
            """, ["(6,) (2, 3) (3, 2)", "(2, 3) (2, 3) (3, 2)", "(6,) (3, 2) (2, 3)", "(6,) (6,) (3, 2)"], 0,
                    "`concatenate` joins end to end along the existing axis. `stack` adds a new axis at position 0 or 1."),
            predict(r"""
                import numpy as np
                print(np.arange(10).reshape(3, -1))
            """, ["Error: ValueError", "[[0 1 2] [3 4 5] [6 7 8]]", "[[0 1 2 3] [4 5 6 7] [8 9]]", "Error: TypeError"], 0,
                    "10 elements can't be split into 3 equal rows, so reshape refuses."),
            review("An AI wrote this to batch images for a model that expects (n, 28, 28). What's wrong?",
                   r"""
                   import numpy as np

                   def make_batch(images):
                       # images: list of arrays, each (28, 28)
                       return np.concatenate(images, axis=0)
                   """,
                   ["Line 5: concatenate joins along rows, giving (n*28, 28); use `np.stack(images)`",
                    "Line 5: axis should be 1",
                    "Line 5: concatenate needs a tuple, not a list",
                    "Nothing is wrong"], 0,
                   "`concatenate` glues the images end to end into one tall image. `np.stack` adds the batch axis."),
        ],
        docs="https://numpy.org/doc/stable/reference/routines.array-manipulation.html",
    ),

    # ------------------------------------------------------------------ linalg + random
    topic(
        "ai-np-linalg-random", "Linear algebra and random numbers", "core", 2, 5, 22,
        covers=[
            "@ / np.matmul vs np.dot vs *",
            "1-D @ 1-D is a scalar dot product",
            "np.linalg.norm with axis and ord",
            "np.linalg.solve instead of inv; LinAlgError on singular matrices",
            "np.linalg.lstsq for least squares",
            "np.random.default_rng(seed) Generator: random, normal, integers (high exclusive), choice",
            "permutation vs shuffle; shuffling X and y together",
            "legacy np.random.seed global state vs Generator objects",
        ],
        brief=md(r"""
            - `A @ B` (`np.matmul`) is matrix multiplication; `*` is element-wise. For 1-D arrays, `x @ y` is the dot product.
            - `np.dot` matches `@` for 1-D and 2-D, but differs for 3-D+ and allows scalars. Prefer `@`.
            - `np.linalg.norm(x)` is the L2 length; `axis=1` gives one norm per row; `ord=1` gives L1.
            - Solve `A x = b` with `np.linalg.solve(A, b)`, not `inv(A) @ b`: faster and more accurate. Singular `A` raises `LinAlgError`.
            - `np.linalg.lstsq` gives least-squares fits for non-square systems.
            - Make a seeded generator: `rng = np.random.default_rng(0)`, then `rng.normal`, `rng.random`, `rng.integers`, `rng.choice`.
            - `rng.integers(0, 10)` never returns 10: the high end is excluded.
            - **Trap:** shuffling `X` and `y` with two separate calls breaks the pairing. Index both with one `rng.permutation(len(X))`.
        """),
        deep=md(r"""
            ### Products
            ```python
            import numpy as np
            A = np.array([[1, 2], [3, 4]])
            x = np.array([1, 1])
            A @ x          # [3 7]   matrix-vector
            x @ x          # 2       1-D @ 1-D is a dot product (scalar)
            A @ A          # [[ 7 10] [15 22]]
            A * A          # [[ 1  4] [ 9 16]]  element-wise
            ```
            For batches, `@` treats all but the last two axes as batch axes: `(b, n, d) @ (b, d, k)` gives `(b, n, k)`. `np.dot` does something different for 3-D+ inputs, which is one reason to stick with `@`.

            ### Norms
            ```python
            V = np.array([[3., 4.], [6., 8.]])
            np.linalg.norm(V[0])          # 5.0
            np.linalg.norm(V, axis=1)     # [ 5. 10.]   one per row
            np.linalg.norm(V[0], ord=1)   # 7.0         L1
            V / np.linalg.norm(V, axis=1, keepdims=True)   # normalise each row to length 1
            ```

            ### Solving linear systems
            To solve `2x + y = 5`, `x + 3y = 10`:
            ```python
            A = np.array([[2., 1.], [1., 3.]])
            b = np.array([5., 10.])
            np.linalg.solve(A, b)          # [1. 3.]
            ```
            `np.linalg.inv(A) @ b` gives the same answer here, but computing an explicit inverse does more work and loses more precision. If `A` is singular (no unique solution), `solve` raises `np.linalg.LinAlgError`.

            For more equations than unknowns, like fitting a line to many points, use least squares:
            ```python
            X = np.column_stack([np.ones(4), [0., 1., 2., 3.]])   # bias column + feature
            y = np.array([1., 3., 5., 7.])
            w, *_ = np.linalg.lstsq(X, y)
            w          # about [1. 2.]  ->  y = 1 + 2x
            ```
            This is linear regression's closed-form solution.

            ### Random numbers
            Current NumPy uses **Generator** objects:
            ```python
            rng = np.random.default_rng(42)
            rng.random(3)                  # 3 floats in [0, 1)
            rng.normal(0, 1, size=(2, 3))  # standard normal
            rng.integers(0, 10, size=5)    # ints 0..9, high excluded
            rng.choice(["a", "b", "c"], size=2, replace=False)
            rng.permutation(5)             # a shuffled copy of 0..4
            ```
            The same seed gives the same sequence, which is what makes experiments reproducible. Each call advances the generator, so two calls give different numbers. Pass the generator (or a seed) into functions instead of relying on hidden global state. The older `np.random.seed(...)` plus `np.random.rand(...)` style uses one global state that any library can disturb; it still works but is legacy.

            ### Shuffling data
            `rng.shuffle(a)` shuffles in place along the first axis; `rng.permutation(a)` returns a shuffled copy. To keep features and labels aligned, shuffle indices once:
            ```python
            idx = rng.permutation(len(X))
            X, y = X[idx], y[idx]
            ```
            Two separate `rng.shuffle(X)` and `rng.shuffle(y)` calls use different random draws and scramble which label belongs to which row.

            Full reproducibility in ML also needs seeds for the other libraries in play (`random_state=` in scikit-learn, `torch.manual_seed` in PyTorch).

            **Use it when** you implement models from scratch, normalise embeddings, fit closed-form regressions, or split and shuffle data.
        """),
        interview=[
            card("Why prefer `np.linalg.solve(A, b)` over `np.linalg.inv(A) @ b`?",
                 "`solve` uses a factorisation to solve the system directly, which takes less work and is more numerically accurate than forming the explicit inverse and multiplying.",
                 twists=["What does `np.linalg.solve` do when `A` is singular?"]),
            card("How do you make NumPy randomness reproducible?",
                 "Create a generator with a fixed seed, `rng = np.random.default_rng(seed)`, and draw everything from it (passing it into functions). The same seed always gives the same sequence.",
                 twists=["You call `rng.normal()` twice with the same `rng`. Do you get the same number twice?",
                         "Why is the global `np.random.seed()` style considered legacy?"]),
            card("How do you shuffle features and labels without breaking their pairing?",
                 "Generate one permutation of the row indices, `idx = rng.permutation(len(X))`, and index both: `X[idx]`, `y[idx]`.",
                 twists=["An AI shuffled `X` and `y` with two `rng.shuffle` calls on the same generator. Are they still aligned?"], trap=True),
            card("What's the difference between `@`, `np.dot` and `*`?",
                 "`*` is element-wise. `@` (`np.matmul`) is matrix multiplication, treating leading axes as batch axes. `np.dot` agrees with `@` for 1-D and 2-D inputs but behaves differently for higher dimensions and accepts scalars.",
                 twists=["What does `x @ x` return for a 1-D array `x`?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                A = np.array([[2.0, 1.0], [1.0, 3.0]])
                b = np.array([5.0, 10.0])
                print(np.round(np.linalg.solve(A, b), 6).tolist())
            """, ["[1.0, 3.0]", "[3.0, 1.0]", "[2.5, 3.333]", "Error: LinAlgError"], 0,
                    "x = 1, y = 3 satisfies 2x + y = 5 and x + 3y = 10."),
            predict(r"""
                import numpy as np
                r1 = np.random.default_rng(7).integers(0, 10, size=5)
                r2 = np.random.default_rng(7).integers(0, 10, size=5)
                big = np.random.default_rng(0).integers(0, 3, size=1000)
                print(r1.tolist() == r2.tolist(), int(big.max()))
            """, ["True 2", "True 3", "False 2", "False 3"], 0,
                    "Same seed, same sequence. `integers(0, 3)` draws from 0, 1 and 2: the high end is excluded."),
            predict(r"""
                import numpy as np
                V = np.array([[3.0, 4.0], [6.0, 8.0]])
                print(np.linalg.norm(V, axis=1).tolist(), float(np.linalg.norm(V[0], ord=1)))
            """, ["[5.0, 10.0] 7.0", "[9.0, 12.0] 7.0", "[5.0, 10.0] 5.0", "[7.0, 14.0] 5.0"], 0,
                    "`axis=1` gives each row's L2 length. The L1 norm adds absolute values: 3 + 4 = 7."),
            review("An AI wrote this to shuffle a dataset before splitting. What's wrong?",
                   r"""
                   import numpy as np

                   def shuffled(X, y, seed=0):
                       rng = np.random.default_rng(seed)
                       X = X.copy(); y = y.copy()
                       rng.shuffle(X)
                       rng.shuffle(y)
                       return X, y
                   """,
                   ["Lines 6-7: the two shuffles use different random draws, so rows and labels no longer match",
                    "Line 4: default_rng needs no seed",
                    "Line 5: copying is unnecessary and breaks the shuffle",
                    "Nothing is wrong"], 0,
                   "The generator advances between calls, so `X` and `y` get different orders. Use one `idx = rng.permutation(len(X))` for both."),
        ],
        docs="https://numpy.org/doc/stable/reference/routines.linalg.html",
    ),
]
