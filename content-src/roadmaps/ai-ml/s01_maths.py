from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {"no": 1, "id": "ai-maths", "title": "Maths you actually need",
         "goal": "Read ML code and papers without freezing at a dot product, a gradient or a p(A|B)."}

TOPICS = [
    # ------------------------------------------------------------------ vectors
    topic(
        "ai-math-vectors", "Vectors and the dot product", "core", 3, 4, 20,
        covers=[
            "a vector is an ordered list of numbers (a point or an arrow)",
            "length (L2 norm) of a vector",
            "dot product: multiply matching entries and add",
            "dot product = |a| |b| cos(angle); sign tells same/opposite direction, 0 means perpendicular",
            "cosine similarity and its -1 to 1 range",
            "normalising to unit length; dot equals cosine for unit vectors",
            "what a dot product means for a model: weighted sum, linear score, embeddings, attention",
            "dot vs cosine vs Euclidean distance",
        ],
        brief=md(r"""
            - A **vector** is an ordered list of numbers: one row of features, one embedding, one set of weights.
            - **Length** (L2 norm): `sqrt(sum of squares)`. `[3, 4]` has length 5.
            - **Dot product**: multiply matching entries and add. `[1, 2] · [3, 4] = 1*3 + 2*4 = 11`.
            - Geometrically `a · b = |a| |b| cos(angle)`. Positive: same general direction. Zero: perpendicular. Negative: opposite.
            - **Cosine similarity** = `a · b / (|a| |b|)`, from -1 to 1. It ignores length and compares direction only.
            - **Normalise** (divide by length) and dot product becomes cosine similarity.
            - A linear model's score is a dot product: `w · x + b`. Embedding search and attention scores are dot products too.
            - **Trap:** ranking embeddings by raw dot product without normalising lets long vectors win just for being long.
        """),
        deep=md(r"""
            In ML a vector is just a fixed-length list of numbers where position matters. A house might be `[120, 3, 2]` (square metres, bedrooms, bathrooms). A sentence embedding might be 768 numbers. A model's weights for one output are a vector too.

            ### Length
            The **L2 norm** is the straight-line length from the origin:
            ```python
            import numpy as np
            a = np.array([3.0, 4.0])
            np.linalg.norm(a)        # 5.0  (sqrt(9 + 16))
            np.sqrt((a ** 2).sum())  # same thing
            ```
            The **L1 norm** (sum of absolute values) also shows up, mainly in L1 regularisation.

            ### Dot product, two ways
            Algebra: multiply position by position, then add.
            ```python
            w = np.array([0.5, -2.0, 1.0])
            x = np.array([4.0, 1.0, 3.0])
            w @ x          # 0.5*4 + -2*1 + 1*3 = 3.0
            ```
            Geometry: `a · b = |a| |b| cos(θ)`, where θ is the angle between them. So the sign tells you direction: same way gives a positive result, at right angles gives 0, opposite gives negative. Two vectors with a dot product of 0 are called **orthogonal**.

            ### What it means for a model
            A dot product is a **weighted sum**. Each weight says how much its feature pushes the answer up or down. That is all a linear model is: `score = w · x + b`. Logistic regression squashes that score with a sigmoid. Each neuron in a neural network does the same weighted sum before its activation.

            It is also a **similarity score**. If two embeddings point the same way, their dot product is large. Search, recommendations and RAG retrieval rank items by it. Transformer attention computes `query · key` for every pair of tokens (scaled by `sqrt(d)`) to decide how much each token looks at the others.

            ### Cosine similarity and normalising
            Raw dot product grows with length. A long document's embedding can outscore a short, better match just because it is bigger. **Cosine similarity** divides the length out:
            ```python
            def cosine(a, b):
                return (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))

            cosine(np.array([1.0, 2.0]), np.array([2.0, 4.0]))    # 1.0  (same direction)
            cosine(np.array([1.0, 0.0]), np.array([0.0, 5.0]))    # 0.0  (perpendicular)
            cosine(np.array([1.0, 1.0]), np.array([-1.0, -1.0]))  # -1.0 (opposite)
            ```
            **Normalising** a vector means dividing it by its length so its length becomes 1. For unit vectors, dot product and cosine similarity are the same number, and squared Euclidean distance is `2 - 2 * cosine`. So ranking by any of the three gives the same order. That is why vector databases often store normalised embeddings and then use the cheaper dot product.

            ### Which measure to use
            - **Cosine** when direction carries the meaning and length is noise (text embeddings).
            - **Dot product** when length means something, such as popularity in some recommenders, or when vectors are already normalised.
            - **Euclidean distance** when absolute position matters, as in k-nearest neighbours or k-means on scaled features.

            Edge case: cosine of a zero vector divides by zero. Guard against it or add a tiny epsilon.

            **Use it when** you read `w @ x`, compare embeddings, or see "similarity" in any model.
        """),
        interview=[
            card("What does the dot product of two vectors tell you?",
                 "Algebraically it is the sum of element-wise products, a weighted sum. Geometrically it equals `|a| |b| cos(θ)`, so its sign shows whether the vectors point the same way, at right angles (0) or opposite ways.",
                 twists=["Two non-zero vectors have a dot product of 0. What can you say about the angle between them?",
                         "Why is a linear regression prediction described as a dot product?"]),
            card("Cosine similarity vs Euclidean distance: when would you prefer cosine?",
                 "When direction carries the meaning and magnitude doesn't, as with text embeddings, where a longer document gives a longer vector on the same topic. Cosine ignores length; Euclidean distance does not.",
                 twists=["If all your embeddings are normalised to unit length, does it matter whether you rank by cosine or by Euclidean distance?",
                         "Which is NOT true: (a) cosine ranges -1 to 1, (b) cosine changes if you double one vector, (c) cosine of orthogonal vectors is 0."]),
            card("Why do vector databases often normalise embeddings before storing them?",
                 "After normalising, dot product equals cosine similarity, so they can use the faster dot product and get the same ranking as cosine.",
                 twists=["Follow-up: for unit vectors, how are squared Euclidean distance and cosine related?"]),
            card("Where does the dot product appear inside a transformer?",
                 "In attention: each query is dotted with every key to get scores, which are scaled by `sqrt(d)` and passed through softmax to become attention weights.",
                 twists=["What would happen to attention scores if you made all key vectors twice as long?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                a = np.array([3.0, 4.0])
                b = np.array([4.0, -3.0])
                print(float(np.linalg.norm(a)), float(a @ b))
            """, ["5.0 0.0", "7.0 0.0", "5.0 24.0", "25.0 0.0"], 0,
                    "The length is sqrt(9 + 16) = 5. The dot product is 12 - 12 = 0, so the vectors are perpendicular."),
            predict(r"""
                import numpy as np
                a = np.array([1.0, 2.0])
                b = np.array([3.0, 6.0])
                cos = (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))
                print(float(a @ b), round(float(cos), 3))
            """, ["15.0 1.0", "15.0 0.5", "1.0 1.0", "15.0 3.0"], 0,
                    "The dot product is 3 + 12 = 15, but `b` is just `a` times 3, so they point the same way and cosine is 1."),
            review("An AI wrote this to find the best-matching document embedding for a query. What's wrong?",
                   r"""
                   import numpy as np

                   def best_match(query, doc_vectors):
                       scores = doc_vectors @ query
                       return int(np.argmax(scores))
                   """,
                   ["Line 4: raw dot product favours long vectors; normalise or divide by the norms for cosine",
                    "Line 4: should be `query @ doc_vectors`",
                    "Line 5: argmax returns the smallest score",
                    "Nothing is wrong"], 0,
                   "Unless the embeddings are already unit length, longer vectors score higher regardless of meaning. Divide by the norms (or normalise once when storing) to rank by cosine."),
            concept("Two unit-length vectors have a dot product of 0.8. What is their cosine similarity?",
                    ["0.8", "0.64", "0.4", "It depends on their lengths"], 0,
                    "For unit vectors, both lengths are 1, so cosine similarity equals the dot product."),
        ],
        skill="ml-embeddings",
    ),

    # ------------------------------------------------------------------ matrices
    topic(
        "ai-math-matrices", "Matrices and matrix multiplication", "core", 3, 4, 20,
        covers=[
            "a matrix as a table: rows are samples, columns are features",
            "shape (rows, columns)",
            "matrix multiplication rule: (n, d) @ (d, k) gives (n, k)",
            "each output entry is a dot product of a row and a column",
            "matrix multiplication is not commutative but is associative",
            "transpose swaps rows and columns; (AB)^T = B^T A^T",
            "identity matrix",
            "element-wise * vs matrix @",
            "a dense layer is X @ W + b",
        ],
        brief=md(r"""
            - A **matrix** is a 2-D table of numbers. In ML a data matrix `X` has one row per sample and one column per feature.
            - **Shape** is `(rows, columns)`. 100 samples with 5 features is `(100, 5)`.
            - `(n, d) @ (d, k)` gives `(n, k)`. The inner sizes must match; the outer sizes survive.
            - Each output entry is the dot product of one row of the left matrix with one column of the right.
            - `A @ B` is usually not `B @ A`. Order matters.
            - **Transpose** `A.T` swaps rows and columns: `(2, 3)` becomes `(3, 2)`. `(A @ B).T == B.T @ A.T`.
            - The **identity** `I` has 1s on the diagonal: `A @ I == A`.
            - A dense layer is `X @ W + b`: `(n, d) @ (d, k)` maps d features to k outputs for all n samples at once.
            - **Trap:** `*` is element-wise. Matrix multiplication is `@`.
        """),
        deep=md(r"""
            ### Shapes first
            Almost every ML shape bug comes down to this rule:
            ```
            (n, d) @ (d, k) -> (n, k)
            ```
            The two inner numbers must be equal. They get "used up" by the dot products. The outer two become the result's shape. Read it as: n samples with d features each, times a weight matrix mapping d inputs to k outputs, gives n samples with k outputs each.

            ```python
            import numpy as np
            X = np.ones((32, 10))   # batch of 32 samples, 10 features
            W = np.ones((10, 4))    # 10 inputs -> 4 outputs
            b = np.zeros(4)
            out = X @ W + b
            out.shape               # (32, 4)
            W @ X                   # ValueError: inner sizes 4 and 32 don't match
            ```

            ### What each entry is
            `C = A @ B` means `C[i, j]` is row `i` of `A` dotted with column `j` of `B`:
            ```python
            A = np.array([[1, 2],
                          [3, 4]])
            B = np.array([[5, 6],
                          [7, 8]])
            A @ B   # [[1*5 + 2*7, 1*6 + 2*8],
                    #  [3*5 + 4*7, 3*6 + 4*8]]  = [[19, 22], [43, 50]]
            A * B   # element-wise: [[5, 12], [21, 32]]
            ```
            So a dense layer computes, for every sample, one dot product per output neuron. That is why it is all "just" dot products, and why GPUs, which are built to do huge numbers of multiply-adds in parallel, make it fast.

            ### Order matters
            `A @ B` and `B @ A` are generally different, and one of them may not even be defined when shapes differ. Matrix multiplication is **associative**, though: `(A @ B) @ C == A @ (B @ C)`, so you can group a chain however is cheapest.

            ### Transpose
            `A.T` turns rows into columns. You use it constantly to make shapes line up. Two facts worth knowing:
            ```python
            (A @ B).T == B.T @ A.T   # order reverses
            x @ x                    # for 1-D x: the dot product, a scalar
            ```
            PyTorch's `nn.Linear` stores its weight as `(out_features, in_features)` and computes `x @ W.T + b`. If you copy weights between libraries, check which layout each expects.

            ### Identity and inverse
            The **identity matrix** `I` (square, 1s on the diagonal, 0s elsewhere) changes nothing: `A @ I == A` and `I @ A == A`. A square matrix's **inverse** `A⁻¹` satisfies `A @ A⁻¹ == I`. Not every matrix has one. In code you rarely compute an inverse directly; you solve the system instead (see the NumPy stage).

            ### Vectors as matrices
            A 1-D vector has shape `(d,)`. Sometimes you need it as a column `(d, 1)` or a row `(1, d)`. NumPy's `@` treats a 1-D array sensibly on either side, but mixing `(d,)` and `(d, 1)` is a classic source of surprise shapes.

            **Use it when** you need to apply the same linear map to many samples at once, or to debug a "shapes don't match" error: write down both shapes and check the inner pair.
        """),
        interview=[
            card("What are the rules for multiplying two matrices, and what shape is the result?",
                 "The number of columns of the left matrix must equal the number of rows of the right: `(n, d) @ (d, k)` gives `(n, k)`. Each entry is a row of the left dotted with a column of the right.",
                 twists=["`X` is `(64, 128)` and `W` is `(256, 128)`. How do you get a `(64, 256)` output?",
                         "Which product is NOT defined: `(3, 2) @ (2, 5)`, `(5, 3) @ (3, 2)`, `(3, 2) @ (3, 2)`?"]),
            card("Is matrix multiplication commutative?",
                 "No. `A @ B` usually differs from `B @ A`, and one may not even have valid shapes. It is associative, so `(AB)C = A(BC)`.",
                 twists=["Name one kind of matrix that commutes with every square matrix of its size."], trap=True),
            card("What does a fully connected layer compute, in matrix terms?",
                 "`Y = X @ W + b`: `X` is `(batch, in)`, `W` is `(in, out)`, `b` is `(out,)` and is broadcast across the batch. Each output is a weighted sum (dot product) of the inputs plus a bias.",
                 twists=["How many parameters does a dense layer from 100 inputs to 10 outputs have, including bias?"]),
            card("What is `(A @ B).T` in terms of `A.T` and `B.T`?",
                 "`B.T @ A.T`. Transposing a product reverses the order.",
                 twists=["Why does the order have to reverse? Check it with the shapes `(2, 3)` and `(3, 4)`."]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                A = np.ones((2, 3))
                B = np.ones((3, 4))
                print((A @ B).shape, (B.T @ A.T).shape)
            """, ["(2, 4) (4, 2)", "(2, 4) (2, 4)", "(3, 3) (4, 2)", "Error: ValueError"], 0,
                    "`(2, 3) @ (3, 4)` gives `(2, 4)`. `B.T @ A.T` is `(4, 3) @ (3, 2)`, which gives `(4, 2)`, the transpose."),
            predict(r"""
                import numpy as np
                A = np.array([[1, 2], [3, 4]])
                P = np.array([[0, 1], [1, 0]])
                print((A @ P).tolist(), (A * P).tolist())
            """, ["[[2, 1], [4, 3]] [[0, 2], [3, 0]]", "[[3, 4], [1, 2]] [[0, 2], [3, 0]]",
                  "[[0, 2], [3, 0]] [[2, 1], [4, 3]]", "[[2, 1], [4, 3]] [[2, 1], [4, 3]]"], 0,
                    "`A @ P` swaps the columns of `A`. `A * P` multiplies entry by entry, zeroing the diagonal."),
            review("An AI wrote this forward pass for a dense layer. What's wrong?",
                   r"""
                   import numpy as np
                   rng = np.random.default_rng(0)
                   X = rng.normal(size=(32, 10))   # 32 samples, 10 features
                   W = rng.normal(size=(10, 4))
                   b = np.zeros(4)
                   out = X * W + b
                   """,
                   ["Line 6: `*` is element-wise; shapes (32, 10) and (10, 4) don't broadcast. Use `X @ W`",
                    "Line 4: W should be (4, 10)",
                    "Line 5: b should be (32, 4)",
                    "Nothing is wrong"], 0,
                   "`*` multiplies matching entries and raises a broadcasting error here. `X @ W` gives the intended `(32, 4)`, and `b` broadcasts across the rows."),
            concept("`X` has shape `(500, 20)` and `W` has shape `(20, 3)`. What is the shape of `X @ W`, and what does each row mean?",
                    ["(500, 3): 3 outputs for each of the 500 samples", "(20, 20): feature-by-feature scores",
                     "(500, 20): the inputs, rescaled", "(3, 500): one row per output"], 0,
                    "The inner 20s match and disappear. Each of the 500 rows holds that sample's 3 outputs."),
        ],
    ),

    # ------------------------------------------------------------------ derivatives
    topic(
        "ai-math-derivatives", "Derivatives, gradients and the chain rule", "core", 3, 5, 25,
        covers=[
            "derivative as slope / rate of change",
            "numerical derivative with a small step",
            "a few derivatives worth knowing: x^2, sigmoid, ReLU",
            "partial derivatives: change one input, hold the rest",
            "the gradient is the vector of partials and points uphill",
            "gradient descent steps against the gradient; learning rate",
            "zero gradient: minima, maxima, flat regions",
            "chain rule for composed functions",
            "backprop is the chain rule applied from the loss backwards",
        ],
        brief=md(r"""
            - A **derivative** is the slope: how fast the output changes when you nudge the input. For `f(x) = x²`, `f'(x) = 2x`, so at `x = 3` the slope is 6.
            - You can estimate it numerically: `(f(x + h) - f(x - h)) / (2h)` with a small `h`.
            - A **partial derivative** nudges one input and holds the others fixed.
            - The **gradient** is the vector of all partials. It points in the direction of steepest **increase**.
            - **Gradient descent** steps the other way: `w = w - lr * grad`. The **learning rate** sets the step size.
            - Gradient 0 means a flat spot: a minimum, maximum or saddle.
            - **Chain rule**: for `f(g(x))`, multiply the slopes: `f'(g(x)) * g'(x)`.
            - **Backprop** applies the chain rule from the loss back through each layer.
            - **Trap:** `w += lr * grad` climbs the loss instead of descending it.
        """),
        deep=md(r"""
            Training a model means changing its weights so the loss goes down. Derivatives tell you which way is down.

            ### Slope
            The derivative `f'(x)` is the rate of change of `f` at `x`. If `f'(x) = 6`, nudging `x` up by a tiny amount raises `f` by about 6 times that amount. You can check any derivative numerically:
            ```python
            def f(x):
                return x ** 2

            h = 1e-4
            (f(3 + h) - f(3 - h)) / (2 * h)   # about 6.0, matching f'(x) = 2x
            ```
            This "nudge and measure" trick is how people sanity-check hand-written gradients (**gradient checking**).

            A few derivatives that come up all the time:
            - `x²` → `2x`; `wx` → `w` (with respect to x) and `x` (with respect to w).
            - sigmoid `s(x)` → `s(x) * (1 - s(x))`, which is at most 0.25. Stack many sigmoids and gradients shrink: the **vanishing gradient** problem.
            - ReLU `max(0, x)` → 1 for `x > 0`, 0 for `x < 0`.

            ### Partial derivatives and the gradient
            A loss depends on many weights. A **partial derivative** `∂L/∂w₁` asks how `L` changes if only `w₁` moves. Collect every partial into a vector and you have the **gradient** `∇L`.

            The gradient points in the direction where the function rises fastest. So to reduce the loss, step the opposite way:
            ```python
            x = 4.0
            lr = 0.25
            for _ in range(3):
                grad = 2 * x          # derivative of x**2
                x = x - lr * grad     # 4 -> 2 -> 1 -> 0.5
            ```
            Too large a learning rate overshoots and can diverge; too small crawls. Where the gradient is zero you are at a flat point: a minimum, a maximum, or a saddle (down in one direction, up in another). In high-dimensional neural networks, saddles and flat regions are common.

            ### The chain rule
            Models are functions inside functions: a linear step, then an activation, then another linear step, then a loss. The chain rule says the slope of a composition is the product of the slopes along the way:
            ```
            y = f(g(x))   =>   dy/dx = f'(g(x)) * g'(x)
            ```
            Example: `y = (3x + 1)²`. Inner `g = 3x + 1` has slope 3; outer `g²` has slope `2g`. At `x = 1`, `g = 4`, so `dy/dx = 2 * 4 * 3 = 24`.

            ### Backprop is the chain rule
            For a tiny network `z = w*x + b`, `a = sigmoid(z)`, `L = (a - y)²`:
            ```
            dL/dw = dL/da * da/dz * dz/dw
                  = 2(a - y) * a(1 - a) * x
            ```
            **Backpropagation** computes these products starting at the loss and moving backwards, layer by layer. Each layer receives "how much the loss changes per unit of my output", multiplies by its own local slope, and passes the result back. Shared pieces are computed once and reused, which is why one backward pass costs about as much as a forward pass instead of one pass per weight.

            Frameworks do this for you (**autograd**). In PyTorch, `loss.backward()` fills each parameter's `.grad`, and the optimiser's `step()` applies the update. You still need the idea to debug: exploding or vanishing gradients are products of many slopes getting too big or too small.

            **Use it when** you read a training loop, tune a learning rate, or someone asks how a network learns.
        """),
        interview=[
            card("What is a gradient, and why do we move against it?",
                 "The gradient is the vector of partial derivatives of the loss with respect to each parameter. It points in the direction of steepest increase, so stepping in the opposite direction lowers the loss fastest for a small step.",
                 twists=["What happens if you accidentally write `w = w + lr * grad`?",
                         "The gradient at your current weights is exactly zero. Are you guaranteed to be at the best possible weights?"]),
            card("Explain the chain rule and how backpropagation uses it.",
                 "For a composition `f(g(x))`, the derivative is `f'(g(x)) * g'(x)`. A network is a long composition, so backprop starts at the loss and multiplies local derivatives layer by layer going backwards, reusing intermediate results so all gradients come from one backward pass.",
                 twists=["Why is backprop much cheaper than estimating each weight's gradient numerically?",
                         "Follow-up: how does the chain rule explain vanishing gradients in deep sigmoid networks?"]),
            card("What does the learning rate control, and what goes wrong if it is too high or too low?",
                 "It scales each step: `w -= lr * grad`. Too high and updates overshoot, so the loss oscillates or blows up. Too low and training is very slow or stalls in flat regions.",
                 twists=["Your loss becomes NaN after a few steps. Which hyperparameter do you check first?"]),
            card("How would you check that a hand-written gradient is correct?",
                 "Compare it with a numerical estimate: `(L(w + h) - L(w - h)) / (2h)` for a small `h`, one parameter at a time. They should agree to several decimal places.",
                 twists=["Why use the centred difference instead of `(L(w + h) - L(w)) / h`?"]),
        ],
        checks=[
            predict(r"""
                def f(x):
                    return x ** 2

                h = 1e-4
                print(round((f(3 + h) - f(3 - h)) / (2 * h), 3))
            """, ["6.0", "9.0", "3.0", "0.0"], 0,
                    "The derivative of x² is 2x, which is 6 at x = 3. The centred difference estimates it almost exactly."),
            predict(r"""
                x = 4.0
                lr = 0.25
                for _ in range(3):
                    x = x - lr * 2 * x
                print(x)
            """, ["0.5", "1.0", "-2.0", "2.0"], 0,
                    "Each step multiplies x by `1 - 0.25 * 2 = 0.5`: 4 → 2 → 1 → 0.5, heading toward the minimum at 0."),
            review("An AI wrote this gradient descent loop for linear regression. What's wrong?",
                   r"""
                   import numpy as np

                   def fit(X, y, lr=0.01, steps=1000):
                       w = np.zeros(X.shape[1])
                       for _ in range(steps):
                           grad = 2 * X.T @ (X @ w - y) / len(y)
                           w += lr * grad
                       return w
                   """,
                   ["Line 7: adds the gradient, so it climbs the loss; should be `w -= lr * grad`",
                    "Line 6: the gradient should use `X @ X.T`",
                    "Line 4: weights must start random, not zero",
                    "Nothing is wrong"], 0,
                   "The gradient points uphill. Adding it increases the mean squared error every step. Zeros are a fine start for linear regression."),
            concept("For `y = (3x + 1)²`, what is `dy/dx` at `x = 1`?",
                    ["24", "16", "8", "6"], 0,
                    "Chain rule: outer slope `2(3x + 1)` = 8 at x = 1, times inner slope 3, gives 24."),
        ],
        skill="ml-gradient-descent",
    ),

    # ------------------------------------------------------------------ probability
    topic(
        "ai-math-probability", "Probability and Bayes' rule", "interview", 3, 5, 25,
        covers=[
            "events, probabilities between 0 and 1, complement",
            "AND / OR and the addition rule",
            "conditional probability P(A|B) = P(A and B) / P(B)",
            "independence: P(A and B) = P(A) P(B)",
            "P(A|B) is not P(B|A)",
            "Bayes' rule",
            "worked example: a medical test and the base rate",
            "where it shows up in ML: classifier probabilities, Naive Bayes, priors",
        ],
        brief=md(r"""
            - An **event** has a probability from 0 (never) to 1 (always). `P(not A) = 1 - P(A)`.
            - `P(A or B) = P(A) + P(B) - P(A and B)`; subtract the overlap so it isn't counted twice.
            - **Conditional**: `P(A | B) = P(A and B) / P(B)`, the chance of A once you know B happened.
            - **Independent** events: `P(A and B) = P(A) * P(B)`, equivalently `P(A | B) = P(A)`.
            - `P(A | B)` and `P(B | A)` are different numbers. Mixing them up is the classic error.
            - **Bayes' rule**: `P(A | B) = P(B | A) * P(A) / P(B)`. It flips a conditional using the **prior** `P(A)`.
            - A 99%-sensitive test for a 1-in-100 disease, with a 5% false-positive rate, gives only about a 17% chance of disease after a positive result.
            - **Trap:** ignoring the base rate. Rare conditions stay fairly unlikely even after a good test says yes.
        """),
        deep=md(r"""
            ### The basics
            A probability is a number from 0 to 1. The **complement** of A ("not A") has probability `1 - P(A)`. For "A or B", add both and subtract the overlap:
            ```
            P(A or B) = P(A) + P(B) - P(A and B)
            ```
            For one fair die, P(even) = 1/2, P(greater than 4) = 1/3, P(even and greater than 4) = P(6) = 1/6, so P(even or greater than 4) = 1/2 + 1/3 - 1/6 = 2/3.

            ### Conditional probability
            `P(A | B)` means "the probability of A, given that B happened". You shrink the world to the cases where B is true and ask what fraction of those also have A:
            ```
            P(A | B) = P(A and B) / P(B)
            ```
            Counting makes this concrete:
            ```python
            rolls = [(a, b) for a in range(1, 7) for b in range(1, 7)]
            given = [r for r in rolls if 6 in r]               # 11 outcomes
            hits = [r for r in given if sum(r) >= 10]          # 5 outcomes
            len(hits) / len(given)                             # 5/11, about 0.455
            ```

            ### Independence
            A and B are **independent** if knowing one tells you nothing about the other: `P(A | B) = P(A)`, which is the same as `P(A and B) = P(A) * P(B)`. Two separate coin flips are independent. "Rain today" and "rain tomorrow" are not. Naive Bayes assumes features are independent given the class. That is rarely true, but the classifier often works anyway.

            ### Bayes' rule
            Often you know `P(B | A)` but want `P(A | B)`. Bayes' rule flips it:
            ```
            P(A | B) = P(B | A) * P(A) / P(B)
            ```
            `P(A)` is the **prior** (what you believed before the evidence), `P(B | A)` is the **likelihood**, and `P(A | B)` is the **posterior**. `P(B)` is the total chance of the evidence, summed over every way it can happen.

            ### Worked example: a medical test
            A disease affects 1% of people. The test catches 99% of sick people (sensitivity) and wrongly flags 5% of healthy people (false-positive rate). You test positive. How likely is it that you are sick?

            Picture 10,000 people:
            - 100 are sick; 99 of them test positive.
            - 9,900 are healthy; 5% of them, 495, also test positive.
            - Positives in total: 99 + 495 = 594. Sick among them: 99.

            ```python
            p_sick = 0.01
            p_pos_if_sick = 0.99
            p_pos_if_healthy = 0.05
            p_pos = p_pos_if_sick * p_sick + p_pos_if_healthy * (1 - p_sick)
            p_pos_if_sick * p_sick / p_pos      # about 0.167
            ```
            About 17%. The test is good, but healthy people vastly outnumber sick ones, so most positives are false alarms. Ignoring that is the **base rate fallacy**.

            ### Why ML cares
            - A classifier's "probability 0.9" is an estimate of `P(class | features)`.
            - The same model can look great or poor depending on class balance; precision is exactly the test-positive question above.
            - Naive Bayes is Bayes' rule plus the independence assumption.
            - Priors appear in regularisation and in Bayesian methods.

            **Use it when** you interpret a model's predicted probability, reason about rare classes, or get the classic "test is 99% accurate" interview question.
        """),
        interview=[
            card("A test is 99% sensitive with a 5% false-positive rate, for a disease 1% of people have. You test positive. What is the chance you have it?",
                 "About 17%. Out of 10,000 people, 99 sick people test positive and 495 healthy people do too, so 99 of 594 positives are real. The low base rate drags it down.",
                 twists=["If the disease were 10 times more common, would the answer go up or down, and why?",
                         "Which number in the setup is the prior, and which is the likelihood?"], trap=True),
            card("What does it mean for two events to be independent?",
                 "Knowing one happened doesn't change the probability of the other: `P(A | B) = P(A)`, equivalently `P(A and B) = P(A) * P(B)`.",
                 twists=["Are two mutually exclusive events with non-zero probability independent?",
                         "What independence assumption does Naive Bayes make, and why does it still often work?"], trap=True),
            card("State Bayes' rule and name each part.",
                 "`P(A | B) = P(B | A) * P(A) / P(B)`. `P(A)` is the prior, `P(B | A)` the likelihood, `P(A | B)` the posterior, and `P(B)` the evidence, which normalises the result.",
                 twists=["Why is `P(spam | contains 'free')` not the same as `P(contains 'free' | spam)`?"]),
            card("How do you compute P(A or B)?",
                 "`P(A) + P(B) - P(A and B)`. Subtracting the overlap avoids counting outcomes in both events twice. If A and B can't happen together, the overlap is 0.",
                 twists=["Roll one die. What is P(even or greater than 4)?"]),
        ],
        checks=[
            predict(r"""
                p_sick = 0.01
                p_pos_if_sick = 0.99
                p_pos_if_healthy = 0.05
                p_pos = p_pos_if_sick * p_sick + p_pos_if_healthy * (1 - p_sick)
                print(round(p_pos_if_sick * p_sick / p_pos, 3))
            """, ["0.167", "0.99", "0.95", "0.5"], 0,
                    "Bayes' rule: 0.0099 / 0.0594 ≈ 0.167. False positives from the large healthy group swamp the true positives."),
            predict(r"""
                rolls = [(a, b) for a in range(1, 7) for b in range(1, 7)]
                given = [r for r in rolls if 6 in r]
                hits = [r for r in given if sum(r) >= 10]
                print(len(hits), len(given))
            """, ["5 11", "5 12", "6 11", "3 36"], 0,
                    "11 of the 36 rolls contain a 6 (not 12: (6, 6) is counted once). Of those, (6,4), (4,6), (6,5), (5,6) and (6,6) sum to 10 or more."),
            review("An AI wrote this Bayes helper for a spam filter. What's wrong?",
                   r"""
                   def p_spam_given_word(p_word_given_spam, p_spam, p_word):
                       # Bayes' rule
                       return p_word_given_spam * p_word / p_spam
                   """,
                   ["Line 3: prior and evidence are swapped; it should be `p_word_given_spam * p_spam / p_word`",
                    "Line 3: should add, not multiply",
                    "Line 1: Bayes needs P(spam | word) as an input",
                    "Nothing is wrong"], 0,
                   "The posterior is likelihood times prior, divided by the evidence: `P(word | spam) * P(spam) / P(word)`."),
            concept("A and B are independent, `P(A) = 0.3`, `P(B) = 0.5`. What is `P(A and B)`?",
                    ["0.15", "0.8", "0.65", "0.3"], 0,
                    "For independent events, multiply: 0.3 * 0.5 = 0.15."),
        ],
    ),

    # ------------------------------------------------------------------ statistics
    topic(
        "ai-math-statistics", "Statistics for data", "core", 3, 5, 25,
        covers=[
            "mean vs median, and outliers",
            "variance and standard deviation",
            "population vs sample (ddof=0 vs ddof=1) and library defaults",
            "percentiles, quartiles and IQR",
            "normal distribution and the 68-95-99.7 rule",
            "z-scores and standardisation",
            "fit scaling stats on training data only",
        ],
        brief=md(r"""
            - **Mean** is the average; **median** is the middle value. One huge outlier moves the mean, barely the median.
            - **Variance** is the average squared distance from the mean; **standard deviation** (std) is its square root, in the data's units.
            - **Population** std divides by `n`; **sample** std divides by `n - 1`. `np.std` defaults to `ddof=0`, pandas `.std()` to `ddof=1`.
            - The **p-th percentile** is the value below which p% of the data falls. Median = 50th. **IQR** = 75th - 25th.
            - **Normal distribution**: about 68% within 1 std of the mean, 95% within 2, 99.7% within 3.
            - **z-score**: `(x - mean) / std`, how many stds a value is from the mean.
            - Standardising features to z-scores is a common ML preprocessing step.
            - **Trap:** computing mean and std on the full dataset before the train/test split leaks test information.
        """),
        deep=md(r"""
            ### Centre: mean and median
            ```python
            import statistics
            salaries = [30, 32, 35, 38, 1000]   # in thousands
            statistics.mean(salaries)           # 227
            statistics.median(salaries)         # 35
            ```
            One outlier dragged the mean far above every typical value. Use the **median** for skewed data (income, house prices, response times) and report both when they differ a lot. **Mode** (most common value) is mainly useful for categories.

            ### Spread: variance and standard deviation
            **Variance** is the mean of squared deviations from the mean. **Standard deviation** is its square root, so it is back in the original units.
            ```python
            import numpy as np
            x = np.array([2, 4, 4, 4, 5, 5, 7, 9])
            x.mean()            # 5.0
            np.std(x)           # 2.0    population: divide by n
            np.std(x, ddof=1)   # ~2.138 sample: divide by n - 1
            ```
            ### Sample vs population
            If your data is the whole population, divide by `n`. If it is a sample and you want to estimate the population's spread, divide by `n - 1` (**Bessel's correction**); dividing by `n` would underestimate it slightly on average. `ddof` ("delta degrees of freedom") is what you subtract from `n`.

            Library defaults differ, which causes real confusion:
            - `np.std`, `np.var`: `ddof=0`.
            - pandas `Series.std()`, `DataFrame.std()`: `ddof=1`.
            - `statistics.pstdev` is population, `statistics.stdev` is sample.

            For large `n` the difference is tiny. For small `n` it shows up, and two "identical" calculations disagree.

            ### Percentiles and IQR
            ```python
            data = np.arange(1, 101)          # 1..100
            np.percentile(data, [25, 50, 75]) # [25.75, 50.5, 75.25]  (linear interpolation)
            ```
            The **interquartile range** (75th minus 25th) is the spread of the middle half and ignores outliers. A common outlier rule flags values more than 1.5 IQRs beyond the quartiles. For latency, people report the 95th or 99th percentile because the mean hides the slow tail.

            ### Normal distribution and z-scores
            The **normal** (Gaussian) distribution is the symmetric bell curve set by its mean and std. About 68% of values fall within 1 std of the mean, 95% within 2 and 99.7% within 3. Many measurement errors look roughly normal; incomes and counts usually do not.

            A **z-score** says how many standard deviations a value is from the mean:
            ```python
            z = (x - x.mean()) / x.std()
            # for x above: [-1.5, -0.5, -0.5, -0.5, 0.0, 0.0, 1.0, 2.0]
            ```
            Standardising every feature this way puts them on the same scale, which matters for gradient descent, k-NN, SVMs and regularised models. scikit-learn's `StandardScaler` does exactly this, using population std.

            ### Leakage
            The mean and std you scale with are learned from data. Compute them on the **training set only**, then apply them to validation and test. Fitting them on everything lets test data influence training.

            **Use it when** you summarise a dataset, spot outliers, or scale features.
        """),
        interview=[
            card("When would you report the median instead of the mean?",
                 "When the data is skewed or has outliers, such as income or latency. The median is the middle value and barely moves when one extreme value is added; the mean can be pulled far from any typical value.",
                 twists=["A team's average response time looks fine but users complain. Which summary statistics would you look at instead?"]),
            card("Why does the sample standard deviation divide by n - 1?",
                 "Deviations are measured from the sample mean, which is pulled toward the sample itself, so dividing by n underestimates the population variance on average. Dividing by n - 1 (Bessel's correction) removes that bias.",
                 twists=["NumPy and pandas give different std for the same column. Why?",
                         "Which is NOT true: (a) `np.std` defaults to ddof=0, (b) pandas `.std()` defaults to ddof=1, (c) the two always agree for large data."], trap=True),
            card("What is a z-score and why standardise features?",
                 "`z = (x - mean) / std`: how many stds a value sits from the mean. Standardising puts features on comparable scales so distance-based and gradient-based models aren't dominated by large-unit features.",
                 twists=["Your test set was standardised with its own mean and std. What's wrong with that?"]),
            card("What does the 68-95-99.7 rule say?",
                 "For a normal distribution, about 68% of values lie within 1 std of the mean, 95% within 2 and 99.7% within 3.",
                 twists=["A value has a z-score of 3.5 under a normal model. Roughly how unusual is it?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                x = np.array([2, 4, 4, 4, 5, 5, 7, 9])
                print(float(np.std(x)), round(float(np.std(x, ddof=1)), 3))
            """, ["2.0 2.138", "2.138 2.0", "2.0 2.0", "4.0 4.571"], 0,
                    "Population std divides squared deviations (sum 32) by 8: sqrt(4) = 2. Sample std divides by 7: sqrt(4.571) ≈ 2.138."),
            predict(r"""
                import statistics
                salaries = [30, 32, 35, 38, 1000]
                print(statistics.mean(salaries), statistics.median(salaries))
            """, ["227 35", "35 227", "227 38", "227.0 35.0"], 0,
                    "The one outlier pulls the mean to 227. The median is the middle value, 35."),
            review("An AI wrote this preprocessing. What's wrong?",
                   r"""
                   import numpy as np

                   def prepare(X, y):
                       X = (X - X.mean(axis=0)) / X.std(axis=0)
                       n = int(len(X) * 0.8)
                       return X[:n], X[n:], y[:n], y[n:]
                   """,
                   ["Line 4: mean and std use the test rows too (leakage); split first, then scale with training stats",
                    "Line 4: axis should be 1",
                    "Line 5: 0.8 should be 0.2",
                    "Nothing is wrong"], 0,
                   "The scaling stats include the future test rows, so test information leaks into training. Split, compute mean and std on the training part, then apply them to both."),
            concept("Roughly what fraction of a normal distribution lies more than 2 standard deviations from the mean?",
                    ["About 5%", "About 32%", "About 0.3%", "About 50%"], 0,
                    "About 95% lies within 2 stds, so about 5% lies outside, split between the two tails."),
        ],
    ),

    # ------------------------------------------------------------------ hypothesis tests
    topic(
        "ai-math-hypothesis-testing", "Hypothesis tests, p-values and A/B tests", "interview", 2, 6, 30,
        covers=[
            "sampling: a sample mean wobbles; standard error = std / sqrt(n)",
            "central limit theorem: sample means are roughly normal even when data isn't",
            "confidence intervals: mean ± 1.96 SE and what 95% really means",
            "null and alternative hypotheses; alpha; type I and type II errors; power",
            "what a p-value is, and what it is NOT",
            "t-test (compare means) and chi-square (compare counts) at the idea level; permutation tests",
            "A/B tests done right: sample size up front, randomise users, no peeking, multiple testing",
            "practical vs statistical significance; report the effect with its interval",
        ],
        hook=hook(
            picture="A hypothesis test is a courtroom. Your new feature is presumed to do nothing (the null hypothesis) until the evidence makes that story hard to believe. The p-value is how often a feature that truly does nothing would still leave evidence this strong, just by luck. A 'not guilty' verdict doesn't prove innocence; it means the evidence wasn't strong enough.",
            remember="A p-value is how surprising the data would be if nothing changed. Not the chance the null is true, not the effect size.",
        ),
        brief=md(r"""
            - A **sample** mean wobbles from sample to sample. The **standard error** `SE = std / sqrt(n)` measures that wobble.
            - **Central limit theorem**: means of decent-sized samples are roughly normal, even when the raw data is skewed.
            - A 95% **confidence interval** is about `mean ± 1.96 × SE`.
            - **Null hypothesis H0**: no effect. **Alternative H1**: there is one. Pick **alpha** (usually 0.05) first.
            - **p-value**: if H0 were true, how often you'd see data at least this extreme. Small p means the data is surprising under H0.
            - It is NOT the probability H0 is true, and NOT how big or important the effect is.
            - **t-test** compares means; **chi-square** compares counts across categories.
            - A/B tests: fix the sample size first, don't stop the moment p dips below 0.05, and correct when you test many metrics.
            - **Trap:** "statistically significant" isn't "worth shipping". With millions of users, a tiny lift still gets p < 0.05.
        """),
        deep=md(r"""
            You change the checkout button and conversion goes from 5.0% to 5.6%. Is the new button better, or did you get a lucky week? Hypothesis testing answers one narrow question: **how easily could luck alone produce a gap like this?**

            ### Samples wobble, and the wobble is predictable
            Any sample gives a slightly different mean. The central limit theorem says that if you took many samples of size `n` and plotted their means, you'd get a bell curve centred on the true mean, with spread `std / sqrt(n)`, the **standard error**. This holds even for skewed data:
            ```python
            import numpy as np
            rng = np.random.default_rng(0)
            pop = rng.exponential(scale=20, size=100_000)   # skewed: delivery delays in minutes
            print(pop.mean().round(1), np.median(pop).round(1), pop.std().round(1))   # 19.9 13.7 20.0

            means = np.array([rng.choice(pop, size=50).mean() for _ in range(2000)])
            print(means.mean().round(1), means.std().round(1))   # 19.9 2.8
            print((pop.std() / np.sqrt(50)).round(1))            # 2.8   the formula agrees
            ```
            The raw delays are lopsided (median well below the mean), yet the 2,000 sample means form a neat bell with spread 2.8. The CLT is about **means**, not raw data: your data doesn't become normal with more rows.

            ### Confidence intervals
            From one sample you can say where the true mean probably is:
            ```python
            s = rng.choice(pop, size=50)
            se = s.std(ddof=1) / np.sqrt(len(s))
            print(s.mean().round(1), (s.mean() - 1.96 * se).round(1), (s.mean() + 1.96 * se).round(1))
            # 21.4 15.9 26.9
            ```
            "95%" describes the method: build intervals this way again and again, and about 95% of them contain the true mean (19.9 here, and this one does). For small samples, use a t-value slightly bigger than 1.96.

            ### The test itself
            1. **H0**: no difference. **H1**: there is one.
            2. Pick **alpha** (0.05) before seeing data.
            3. Compute a test statistic: roughly, `observed gap / standard error`.
            4. The **p-value** is the chance of a gap at least this big if H0 were true. If `p < alpha`, reject H0.

            Two ways to be wrong: a **type I error** (false alarm, rate alpha) and a **type II error** (missing a real effect). **Power** = 1 - type II rate, usually targeted at 80%.

            Back to the button, 10,000 users per side:
            ```python
            import math
            conv_a, n_a = 500, 10_000      # 5.0%
            conv_b, n_b = 560, 10_000      # 5.6%
            p_pool = (conv_a + conv_b) / (n_a + n_b)
            se = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
            z = (conv_b / n_b - conv_a / n_a) / se
            p_value = math.erfc(abs(z) / math.sqrt(2))    # two-sided
            print(round(z, 2), round(p_value, 3))         # 1.89 0.058
            ```
            A 12% relative lift, and still p = 0.058: luck could easily do this. That is "not enough evidence", not "no effect". The 95% interval for the lift is about -0.02 to +1.22 percentage points, so the truth could be zero or quite good.

            ### What a p-value is not
            - Not the probability that H0 is true. p = 0.03 does not mean "3% chance the button does nothing".
            - Not the size of the effect. Huge samples make tiny effects significant.
            - p > 0.05 doesn't prove the two versions are the same.

            ### Which test
            - **t-test**: compares two means (load time, order value). Welch's version doesn't assume equal spreads: `scipy.stats.ttest_ind(a, b, equal_var=False)`.
            - **Chi-square test**: compares counts in categories (clicked or not, across 3 button colours): `scipy.stats.chi2_contingency(table)`.
            - **Permutation test**: shuffle the A/B labels thousands of times and count how often the shuffled gap beats the real one. That fraction is the p-value, with no formula needed.

            ### A/B tests done right
            - **Size it first.** For 80% power at alpha 0.05, a rule of thumb is `n per group ≈ 16 × p(1 - p) / δ²`. To detect 5.0% → 5.6% (δ = 0.006) you need about 21,000 users per group. The test above had 10,000, so a miss was likely.
            - **Randomise users**, not page views, so one person doesn't land in both groups.
            - **Don't peek and stop.** Checking daily and stopping at the first p < 0.05 pushes the false-alarm rate far above 5%. Run to the planned size, or use a sequential method built for early stopping.
            - **Multiple testing.** Test 20 metrics at 0.05 and expect about one false win. Name one primary metric up front, or tighten alpha (Bonferroni: 0.05 / 20).
            - **Practical significance.** Report the effect with its interval and ask whether the change is worth its cost.

            **Use it when** you compare two versions of anything, read "significant" in a report, or get asked "how would you run an A/B test?"
        """),
        interview=[
            card("What is a p-value?",
                 "Assuming the null hypothesis is true, the p-value is the probability of seeing data at least as extreme as what you observed. A small p-value means the data would be surprising if nothing had changed.",
                 twists=["p = 0.03. Does that mean there's a 3% chance the null hypothesis is true?",
                         "Which is NOT true: (a) p depends on sample size, (b) p measures how large the effect is, (c) p is computed assuming H0."], trap=True),
            card("What does the central limit theorem say, and why does it matter?",
                 "The means of reasonably large samples are approximately normally distributed around the true mean, with spread `std / sqrt(n)`, even if the data itself isn't normal. That's what lets us build confidence intervals and run z- and t-tests on skewed data like revenue or wait times.",
                 twists=["Does the CLT mean your raw data becomes normal if you collect more of it?",
                         "You quadruple the sample size. What happens to the standard error?"], trap=True),
            card("How would you design an A/B test for a new checkout page?",
                 "Pick one primary metric and the smallest lift worth detecting, compute the sample size for about 80% power, randomise at the user level, run for the full planned size (whole weeks, to cover weekday patterns), then report the lift with a confidence interval, not just the p-value.",
                 twists=["Your PM wants to stop on day 3 because p just hit 0.04. What do you say?",
                         "Follow-up: if the business needs early stopping, what kind of method allows it safely?"]),
            card("What's the difference between statistical and practical significance?",
                 "Statistical significance says the effect is unlikely to be pure luck. Practical significance asks whether it's big enough to matter. With millions of users, a 0.02% lift can have p < 0.001 and still not be worth the cost of shipping and maintaining.",
                 twists=["Two tests: one shows a 4% lift with p = 0.09 on 2,000 users, the other a 0.1% lift with p = 0.001 on 5 million. Which is more promising, and what would you do next?"]),
            card("When would you use a t-test and when a chi-square test?",
                 "A t-test compares the means of a numeric measure between two groups, such as average order value. A chi-square test compares counts across categories, such as how many users clicked or not under three button colours.",
                 twists=["Comparing the share of users who clicked across 3 colours: which test, and why not three separate t-tests?"]),
            card("What are type I and type II errors, and what is power?",
                 "A type I error is a false alarm: rejecting H0 when nothing changed (rate alpha). A type II error is missing a real effect. Power is the chance of detecting an effect of a given size; more data or a bigger effect raises it.",
                 twists=["You lower alpha from 0.05 to 0.01 but keep the same sample size. What happens to power?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                rng = np.random.default_rng(42)
                waits = rng.exponential(scale=10, size=(5000, 25))   # 5000 samples of 25 wait times
                means = waits.mean(axis=1)
                print(round(float(waits.std()), 1), round(float(means.std()), 1))
            """, ["10.1 10.1", "10.1 0.4", "10.1 2.0", "2.0 10.1"], 2,
                    "Averages of 25 values wobble far less than single values: about `std / sqrt(25)`, so 10 / 5 = 2. Dividing by 25 instead of its square root gives the tempting 0.4."),
            concept("An A/B test of a new pricing page gives p = 0.03 for 'more sign-ups'. Which statement is correct?",
                    ["There's a 3% chance the new page has no effect",
                     "There's a 97% chance the new page is better",
                     "If the page truly had no effect, a gap at least this big would appear about 3% of the time",
                     "The new page increases sign-ups by 3%"], 2,
                    "A p-value is computed assuming no effect, so it can't be the probability that 'no effect' is true. It also says nothing about how big the lift is."),
            scenario(
                "A product manager planned a 14-day A/B test, but checks the dashboard every morning. On day 4, p = 0.03, so they stop the test and announce the new onboarding flow as the winner. What's the problem?",
                ["None; p < 0.05 is significant whenever you look",
                 "Day-4 data is fresher, so it's more reliable than day 14",
                 "They should have waited for p < 0.01 on any day",
                 "Checking repeatedly and stopping at the first p < 0.05 inflates the false-alarm rate well above 5%; run to the planned size or use a sequential test designed for peeking"], 3,
                "Each look is another chance for noise to cross the line, so 'stop when significant' finds false winners far more than 5% of the time. A stricter threshold on any day still has the same multiple-looks problem, only smaller.",
            ),
            scenario(
                "A team ships a new homepage to 2 million users split 50/50 and tracks 20 metrics. Nineteen show nothing; 'profile photo uploads' shows a lift with p = 0.04. The team wants to announce that the homepage drives photo uploads. What do you advise?",
                ["Announce it; p = 0.04 is below 0.05",
                 "With 20 metrics at 0.05, about one false win is expected by luck; treat it as a lead, confirm with a new test where it's the primary metric, or correct alpha (for example 0.05 / 20)",
                 "Rerun the same analysis with a t-test instead",
                 "Drop the 19 flat metrics from the report so the result is cleaner"], 1,
                "Testing many metrics gives noise many chances to look real. Under Bonferroni the bar would be 0.0025, and 0.04 doesn't clear it. Hiding the flat metrics makes the problem worse, not better.",
            ),
            fill(
                "Build a rough 95% confidence interval for the mean delivery time of 100 orders. Fill in the standard error.",
                """
                import numpy as np
                rng = np.random.default_rng(3)
                mins = rng.normal(32, 5, size=100).round()
                se = mins.std(ddof=1) / ____
                print(round(float(mins.mean() - 1.96 * se), 1), round(float(mins.mean() + 1.96 * se), 1))
                """,
                ["len(mins)", "np.sqrt(len(mins))", "1", "mins.std()"], 1,
                "The standard error of a mean is `std / sqrt(n)`. Dividing by `n` makes the interval ten times too narrow here, and leaving `std` alone describes single orders, not the mean.",
                expect="30.7 32.8",
            ),
            order(
                "Arrange a permutation test on seconds spent on a page: shuffle the old/new labels 5,000 times and count how often a shuffled gap is at least the real one. The first 6 times are the old page, the last 6 the new one.",
                ["import numpy as np",
                 "times = np.array([31, 28, 35, 30, 27, 33, 36, 34, 39, 31, 38, 35])",
                 "shuffled = np.random.default_rng(0).permuted(np.tile(times, (5000, 1)), axis=1)",
                 "fake_gaps = shuffled[:, 6:].mean(axis=1) - shuffled[:, :6].mean(axis=1)",
                 "p = (fake_gaps >= times[6:].mean() - times[:6].mean()).mean()",
                 "print(round(float(p), 3))"],
                "If the page made no difference, the labels are arbitrary, so shuffling them shows what luck produces. Only about 1.3% of shuffles beat the real 4.8-second gap, so p is about 0.013.",
                expect="0.013",
            ),
            review(
                "An AI wrote this to report A/B test results to the product team. `a` and `b` hold each user's order value. What's the most serious problem?",
                """
                from scipy import stats

                def ab_verdict(a, b):
                    t, p = stats.ttest_ind(a, b, equal_var=False)
                    if p < 0.05:
                        return "B is better"
                    return "No significant difference detected"
                """,
                ["Line 4: `equal_var=False` makes the test invalid",
                 "Line 6: a small p only says the groups differ; B could be the worse one, so check the sign of the difference first",
                 "Line 5: should be `p > 0.05`",
                 "Nothing is wrong"], 1,
                "A two-sided test flags a difference in either direction. If B's mean is lower, this code still announces B as the winner. `equal_var=False` is Welch's t-test, the safer default, and the final message is worded correctly.",
            ),
        ],
        docs="https://docs.scipy.org/doc/scipy/reference/stats.html",
    ),

    # ------------------------------------------------------------------ correlation
    topic(
        "ai-math-correlation", "Correlation and covariance", "interview", 2, 4, 20,
        covers=[
            "covariance: sign shows direction, size depends on units",
            "Pearson r = cov / (std_x * std_y), range -1 to 1",
            "r measures linear relationship only",
            "r near 0 does not mean no relationship",
            "outliers can create or hide correlation",
            "correlation is not causation; confounders",
            "Spearman rank correlation for monotonic relationships",
            "correlation matrices and correlated features in ML",
        ],
        brief=md(r"""
            - **Covariance**: positive when two variables rise together, negative when one rises as the other falls. Its size depends on units, so it's hard to read.
            - **Pearson r** = `cov(x, y) / (std_x * std_y)`. Unitless, from -1 to 1.
            - r measures **linear** association only. `y = x²` on symmetric x gives r = 0 even though y is fully determined by x.
            - A single outlier can create or hide a strong r. Plot the data.
            - **Correlation is not causation.** A hidden third factor (a **confounder**) can drive both.
            - **Spearman** correlation uses ranks and catches any monotonic trend.
            - `np.corrcoef(x, y)` and `df.corr()` give correlation matrices.
            - **Trap:** dropping features because their r with the target is near 0. They may matter non-linearly.
        """),
        deep=md(r"""
            ### Covariance
            Covariance averages the product of the two variables' deviations from their means:
            ```
            cov(x, y) = mean((x - mean(x)) * (y - mean(y)))
            ```
            When both are above or both below their means at the same time, the products are positive. When one is high while the other is low, they are negative. The sign tells you direction. The size does not mean much on its own: measure height in centimetres instead of metres and the covariance grows 100 times.

            ### Pearson correlation
            Divide out both standard deviations and you get **Pearson's r**, which is unitless and always between -1 and 1:
            ```python
            import numpy as np
            x = np.array([1, 2, 3, 4, 5])
            y = 100 * x + 5
            np.corrcoef(x, y)[0, 1]   # 1.0: a perfect increasing line
            np.cov(x, y)[0, 1]        # 250.0: changes if you rescale either variable
            ```
            `np.corrcoef` returns a matrix: entry `[i, j]` is the correlation between variable i and variable j, and the diagonal is all 1s. pandas `df.corr()` does the same for every numeric column pair. r is unchanged by positive rescaling or shifting; a negative scale flips its sign.

            ### r only sees straight lines
            ```python
            x = np.arange(-3, 4)
            y = x ** 2
            np.corrcoef(x, y)[0, 1]   # 0.0
            ```
            y is completely determined by x, but the relationship is a U shape, and the rising and falling halves cancel. So **r near 0 means "no linear relationship"**, not "no relationship". Always look at a scatter plot. Mutual information and tree-based feature importances can detect non-linear dependence.

            Outliers matter too. One extreme point far from the rest can produce a large r in otherwise unrelated data, or wipe out a real trend.

            ### Spearman
            **Spearman's rank correlation** is Pearson's r computed on the ranks of the values. It is 1 for any relationship that always increases, even a curved one like `y = exp(x)`, and is less sensitive to outliers. In pandas: `df.corr(method="spearman")`.

            ### Correlation is not causation
            Umbrella sales and car accidents rise on the same days. Umbrellas don't cause crashes; rain drives both. That hidden driver is a **confounder**. Correlation can also run the opposite way from what you assume, or be pure coincidence when you test many pairs. To claim causation you need an experiment (such as an A/B test) or careful causal methods.

            ### In ML
            - Features very highly correlated with each other (**multicollinearity**) make linear model coefficients unstable and hard to interpret, though predictions may be fine.
            - A feature that correlates almost perfectly with the target is a reason to check for **leakage**, for example a column filled in after the outcome was known.
            - Low correlation with the target is not a good enough reason to drop a feature.

            **Use it when** you explore a dataset, pick features, or someone claims X causes Y from a chart.
        """),
        interview=[
            card("What is the difference between covariance and correlation?",
                 "Both measure how two variables move together. Covariance depends on the variables' units, so its size is hard to interpret. Correlation divides by both standard deviations, giving a unitless value from -1 to 1.",
                 twists=["You convert one column from metres to centimetres. What happens to the covariance, and to the correlation?"]),
            card("Two variables have a Pearson correlation of 0. Are they independent?",
                 "Not necessarily. r = 0 only rules out a linear relationship. `y = x²` with x symmetric around 0 has r = 0 but y depends entirely on x. Independence does imply zero correlation, not the other way round.",
                 twists=["Give an example where y is a deterministic function of x but r is 0.",
                         "Which is NOT true: (a) independent variables have r = 0, (b) r = 0 implies independence, (c) r is unchanged by adding a constant to x."], trap=True),
            card("Why is correlation not causation?",
                 "A confounder can drive both variables, the causal arrow can point the other way, or the correlation can be chance. Showing causation needs an experiment or causal analysis.",
                 twists=["Ice cream sales and sunburn cases are strongly correlated. What's the likely confounder?"]),
            card("When would you use Spearman instead of Pearson correlation?",
                 "When the relationship is monotonic but not linear, or when outliers distort Pearson. Spearman ranks the data first, so any steadily increasing relationship scores 1.",
                 twists=["Your feature has a few extreme outliers. Which correlation is more trustworthy?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                x = np.arange(-3, 4)
                y = x ** 2
                print(abs(round(float(np.corrcoef(x, y)[0, 1]), 3)))
            """, ["0.0", "1.0", "0.5", "-1.0"], 0,
                    "The U shape is symmetric, so the linear trends on each side cancel. r is 0 even though y depends entirely on x."),
            predict(r"""
                import numpy as np
                x = np.array([1, 2, 3, 4, 5])
                y = 100 * x + 5
                print(round(float(np.corrcoef(x, y)[0, 1]), 3), float(np.cov(x, y)[0, 1]))
            """, ["1.0 250.0", "1.0 2.5", "100.0 250.0", "0.5 250.0"], 0,
                    "Correlation ignores scale, so a perfect line gives 1. Covariance grows with the scale: var(x) is 2.5 (ddof=1), times 100 is 250."),
            review("An AI wrote this feature selection step. What's the main problem?",
                   r"""
                   import pandas as pd

                   def select_features(df, target):
                       r = df.corr()[target].drop(target)
                       keep = r[r.abs() >= 0.1].index
                       return df[list(keep) + [target]]
                   """,
                   ["Line 5: Pearson r only sees linear trends, so useful non-linear features get dropped",
                    "Line 4: `corr()` should be `cov()`",
                    "Line 5: should keep features with `r.abs() < 0.1`",
                    "Nothing is wrong"], 0,
                   "A feature with a U-shaped or other non-linear link to the target can have r near 0 and still be very predictive. Use plots, mutual information or model-based importance before dropping it."),
            concept("Cities with more fire stations report more fires. What's the best explanation?",
                    ["A confounder: bigger cities have both more stations and more fires",
                     "Fire stations cause fires",
                     "The correlation must be a calculation error",
                     "Fires cause cities to grow"], 0,
                    "City size drives both counts. Correlation alone can't tell you which way, if any, causation runs."),
        ],
    ),
]
