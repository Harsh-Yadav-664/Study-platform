from lib import card, concept, md, predict, review, topic

STAGE = {"no": 7, "id": "ai-deep", "title": "Deep learning",
         "goal": "Build, train and debug a neural network in PyTorch, and explain every step of the loop in an interview."}

TOPICS = [
    # ------------------------------------------------------------------ neurons and activations
    topic(
        "ai-dl-neurons", "Neurons, layers and activation functions", "core", 3, 4, 20,
        covers=[
            "a neuron: weighted sum plus bias, then an activation",
            "a dense (fully connected) layer as a matrix multiply; parameter count",
            "ReLU, its gradient and dying ReLU; Leaky ReLU and GELU in passing",
            "sigmoid: range, max gradient 0.25, use for binary outputs",
            "tanh: range, zero-centred, relation to sigmoid",
            "why non-linearity matters: stacked linear layers collapse into one",
        ],
        brief=md(r"""
            - A **neuron** computes `z = w · x + b`, then an **activation** `a = f(z)`.
            - A **dense layer** does this for many neurons at once: `y = x @ W.T + b`. `nn.Linear(in, out)` has `in * out + out` parameters.
            - **ReLU** `max(0, z)` is the default for hidden layers: cheap, gradient 1 for `z > 0`, 0 otherwise.
            - **Sigmoid** squashes to (0, 1); its gradient is at most 0.25. Use it for a binary output, not hidden layers.
            - **tanh** squashes to (-1, 1) and is zero-centred; it is a rescaled sigmoid.
            - Without activations, any stack of linear layers equals **one** linear layer, so depth buys nothing.
            - **Trap:** a ReLU neuron whose input is always negative gets zero gradient forever ("dead ReLU").
        """),
        deep=md(r"""
            ### One neuron, one layer
            A neuron takes a vector `x`, multiplies by weights `w`, adds a bias `b`, and passes the result through a function `f`:
            ```python
            import numpy as np
            x = np.array([1.0, 2.0])
            w = np.array([0.5, -1.0])
            b = 0.25
            z = w @ x + b          # -1.25  (the pre-activation)
            a = max(0.0, z)        # 0.0    (ReLU output)
            ```
            A **layer** is many neurons sharing the same input. Stack their weight vectors as rows of a matrix `W` of shape `(out, in)` and the whole layer is one matrix multiply. For a batch `X` of shape `(batch, in)`, the output is `X @ W.T + b`, shape `(batch, out)`. That is exactly what `torch.nn.Linear(in_features, out_features)` stores and computes, and why it has `in * out + out` parameters.

            ### The common activations
            - **ReLU** `max(0, z)`: range [0, inf), gradient 1 if `z > 0`, else 0.
            - **sigmoid** `1 / (1 + e^-z)`: range (0, 1), gradient `s(1 - s)`, at most 0.25.
            - **tanh** `(e^z - e^-z) / (e^z + e^-z)`: range (-1, 1), gradient `1 - tanh(z)^2`, at most 1.

            **ReLU** is the default for hidden layers. It is cheap, it does not saturate for positive inputs, and its gradient is exactly 1 there, so signals pass back through many layers. Its weakness is the **dead ReLU**: if a neuron's input is negative for every example (often after a too-large update), its gradient is 0 and it never recovers. **Leaky ReLU** (`max(0.01z, z)`) keeps a small slope for negatives. **GELU**, a smooth ReLU-like curve, is the usual choice inside transformers.

            **Sigmoid** turns any number into a probability-like value, which makes it the right final activation for a binary output. In hidden layers it hurts: large positive or negative inputs flatten the curve, the gradient goes to near zero, and the outputs are never negative.

            **tanh** is a shifted, stretched sigmoid (`tanh(z) = 2 * sigmoid(2z) - 1`). Being centred on zero makes it a better hidden activation than sigmoid, and it is the activation inside classic RNN cells. It still saturates at both ends.

            ### Why non-linearity matters
            Two linear layers in a row are one linear layer in disguise:
            ```python
            # W2 (W1 x + b1) + b2  ==  (W2 W1) x + (W2 b1 + b2)
            ```
            So a 50-layer network with no activations can only draw straight decision boundaries, the same as logistic regression. It cannot even learn XOR. Putting a non-linear function between layers is what lets each layer bend the space, and what lets a wide enough network approximate very complicated functions.

            ### Choosing the output activation
            The last layer's activation follows from the task, not taste:
            - regression: none (raw output)
            - binary classification: sigmoid (or none, if the loss takes logits)
            - multi-class: softmax (or none, if the loss takes logits, which is the PyTorch norm)

            **Use it when** designing any network: ReLU (or GELU) between hidden layers, task-driven activation at the output.
        """),
        interview=[
            card("Why do neural networks need non-linear activation functions?",
                 "Composing linear maps gives another linear map, so without activations any depth of linear layers collapses into a single layer and can only learn linear decision boundaries. Non-linear activations between layers let the network represent curved boundaries and complex functions.",
                 twists=["A colleague removed every ReLU to speed up training. What can the 10-layer model now represent?",
                         "Can a deep network with no activations solve XOR? Why not?"], trap=True),
            card("Why is ReLU preferred over sigmoid in hidden layers?",
                 "ReLU's gradient is 1 for positive inputs, so it does not shrink the signal on the way back, and it is cheap. Sigmoid saturates for large |z| and its gradient is at most 0.25, so stacking many sigmoid layers makes gradients vanish. Sigmoid outputs are also never negative.",
                 twists=["What is the largest gradient a sigmoid can pass back, and why does that matter at depth 20?"]),
            card("What is a dying ReLU and how do you deal with it?",
                 "A ReLU neuron whose pre-activation is negative for every input outputs 0 and gets 0 gradient, so its weights never update again. Causes include a too-high learning rate or a big negative bias. Fixes: lower learning rate, Leaky ReLU or GELU, sensible initialisation.",
                 twists=["Which is NOT a fix for dead ReLUs: Leaky ReLU, lower learning rate, adding more ReLU layers?"]),
            card("How many parameters does `nn.Linear(256, 64)` have?",
                 "`256 * 64` weights plus `64` biases, so 16,448. Each of the 64 output neurons has one weight per input and one bias.",
                 twists=["Does the parameter count of a Linear layer depend on the batch size?"]),
            card("Sigmoid vs tanh: when would you pick each?",
                 "Sigmoid outputs (0, 1), so it fits a binary probability at the output. tanh outputs (-1, 1) and is zero-centred, which makes it the better hidden activation of the two and the standard one inside RNN cells. In modern hidden layers both usually lose to ReLU or GELU.",
                 twists=["Write tanh in terms of sigmoid."]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                z = np.array([-2.0, 0.0, 3.0])
                print(np.maximum(0, z).tolist())
            """, ["[0.0, 0.0, 3.0]", "[-2.0, 0.0, 3.0]", "[2.0, 0.0, 3.0]", "[0, 0, 3]"], 0,
                    "ReLU clips negatives to zero element-wise. The array is float, so the values print as floats."),
            predict(r"""
                import numpy as np
                W1 = np.array([[1.0, 2.0], [0.0, 1.0]])
                W2 = np.array([[3.0, 0.0], [1.0, 1.0]])
                x = np.array([1.0, 1.0])
                two_layers = W2 @ (W1 @ x)
                one_layer = (W2 @ W1) @ x
                print(np.allclose(two_layers, one_layer), two_layers.tolist())
            """, ["True [9.0, 4.0]", "False [9.0, 4.0]", "True [3.0, 1.0]", "False [3.0, 4.0]"], 0,
                    "Two linear layers with no activation equal one layer with weight `W2 @ W1`. Depth without non-linearity adds nothing."),
            predict(r"""
                layers = [(784, 128), (128, 10)]
                print(sum(i * o + o for i, o in layers))
            """, ["101770", "101632", "100480", "101760"], 0,
                    "`784*128 + 128 = 100,480` and `128*10 + 10 = 1,290`. Every output neuron has its own bias."),
            review("An AI wrote this regression model. What's wrong?",
                   r"""
                   model = nn.Sequential(
                       nn.Linear(10, 64),
                       nn.Linear(64, 64),
                       nn.Linear(64, 1),
                   )
                   """,
                   ["No activations between layers: the stack is just one linear model",
                    "The output layer needs a sigmoid for regression",
                    "nn.Linear(64, 1) should be nn.Linear(1, 64)",
                    "Nothing is wrong"], 0,
                   "Without `nn.ReLU()` between the Linear layers the model can only fit a linear function. A regression output correctly has no activation."),
        ],
        docs="https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html",
        skill="ml-neural-nets",
    ),

    # ------------------------------------------------------------------ forward pass, softmax, losses
    topic(
        "ai-dl-loss", "Forward pass, softmax and loss functions", "core", 3, 5, 25,
        covers=[
            "forward pass: input through layers to logits",
            "logits vs probabilities",
            "softmax and its shift invariance",
            "numerical stability: subtract the max, log-softmax, logsumexp",
            "MSE for regression",
            "cross-entropy for classification; ln(K) as the starting loss",
            "binary case: sigmoid + BCE, BCEWithLogitsLoss",
            "PyTorch CrossEntropyLoss takes raw logits and class indices",
        ],
        brief=md(r"""
            - The **forward pass** runs inputs through every layer to produce **logits**: raw, unbounded scores, one per class.
            - **Softmax** turns logits into probabilities: `exp(z_i) / sum(exp(z))`. Adding a constant to every logit changes nothing.
            - Compute it as `exp(z - max(z))` to avoid overflow; for losses use **log-softmax** (`z - logsumexp(z)`), which is stable.
            - **MSE** (mean squared error) for regression.
            - **Cross-entropy** for classification: `-log(p of the true class)`. A random 10-class model starts near `ln(10) ≈ 2.30`.
            - Binary: one logit, sigmoid, binary cross-entropy. `nn.BCEWithLogitsLoss` fuses them safely.
            - `nn.CrossEntropyLoss` expects **raw logits** and integer class labels; it applies log-softmax itself.
            - **Trap:** applying softmax before `CrossEntropyLoss` double-softmaxes and quietly hurts training.
        """),
        deep=md(r"""
            ### Logits and softmax
            The last layer of a classifier outputs one number per class. These **logits** can be any real numbers. **Softmax** maps them to a probability distribution:
            ```python
            import numpy as np
            def softmax(z):
                e = np.exp(z - z.max())   # shift for stability
                return e / e.sum()

            softmax(np.array([1.0, 2.0, 3.0]))   # ~[0.090, 0.245, 0.665]
            ```
            Softmax only cares about differences between logits: `softmax(z + c) == softmax(z)`. That is why subtracting the max is allowed, and it matters: `np.exp(1000.0)` overflows to `inf`, while after the shift the largest exponent is `exp(0) = 1`.

            ### Log-softmax and logsumexp
            Losses need `log(p)`, not `p`. Taking `log(softmax(z))` in two steps can produce `log(0) = -inf` when a probability underflows. Instead compute it directly:
            ```
            log_softmax(z)_i = z_i - logsumexp(z)
            logsumexp(z) = max(z) + log(sum(exp(z - max(z))))
            ```
            Libraries do this for you (`torch.log_softmax`, `scipy.special.logsumexp`), which is why loss functions prefer to receive logits.

            ### Mean squared error
            For regression, `MSE = mean((y_pred - y_true) ** 2)`. Squaring punishes big errors heavily, so a few outliers can dominate. **MAE** (mean absolute error) is more robust; Huber loss sits between them.

            ### Cross-entropy
            For one example with true class `c`, cross-entropy is `-log(p_c)`. Only the probability on the right answer matters:
            - `p_c = 0.9` gives loss 0.105
            - `p_c = 0.1` gives loss 2.303
            - `p_c` near 0 gives a huge loss, so confident wrong answers are punished hard.

            A useful sanity check: an untrained K-class model predicts roughly uniform probabilities, so its loss should start near `ln(K)`. For 10 classes that is about 2.30. A first-batch loss far above that usually means a bug in labels, scaling or initialisation.

            ### In PyTorch
            ```python
            import torch
            import torch.nn as nn

            logits = model(x)                     # (batch, num_classes), no softmax
            loss = nn.CrossEntropyLoss()(logits, y)   # y: (batch,) int64 class indices
            probs = torch.softmax(logits, dim=1)  # only for reporting or prediction
            ```
            `nn.CrossEntropyLoss` = `log_softmax` + negative log-likelihood, in one stable step. Feeding it probabilities is not an error; it just trains badly, because softmax gets applied twice and the gradients shrink.

            For binary or multi-label tasks, output one logit per label and use `nn.BCEWithLogitsLoss`, which combines sigmoid and binary cross-entropy stably. Plain `nn.BCELoss` expects probabilities and is easier to break numerically.

            For **prediction**, you do not need softmax at all: `logits.argmax(dim=1)` gives the same class as `probs.argmax(dim=1)`, because softmax preserves order.

            ### Why not MSE for classification?
            With sigmoid or softmax outputs, MSE gives tiny gradients when the model is confidently wrong (the curve is flat there). Cross-entropy's log cancels that flatness: the gradient with respect to the logits is simply `p - y`, large when the prediction is far off.

            **Use it when** choosing a loss: MSE/MAE for numbers, cross-entropy on logits for classes, BCE-with-logits for yes/no or multi-label.
        """),
        interview=[
            card("What are logits, and why do PyTorch classification losses take them instead of probabilities?",
                 "Logits are the raw scores from the last layer, before softmax. Losses take logits so they can compute log-softmax in one numerically stable step (via logsumexp) instead of exponentiating, normalising and then taking a log, which can underflow to log(0).",
                 twists=["Someone passes `softmax(logits)` into `nn.CrossEntropyLoss`. Does it crash? What happens?"], trap=True),
            card("Why subtract the max before computing softmax?",
                 "Softmax is unchanged when you add the same constant to every logit, so subtracting the max is free. It keeps every exponent at or below 0, so `exp` cannot overflow to infinity.",
                 twists=["Prove `softmax(z + c) == softmax(z)` in one line.",
                         "What does a naive softmax return for logits `[1000, 1001]`?"]),
            card("Your 10-class classifier's loss on the first batch is 2.3. Is that good or bad?",
                 "It is what you expect from an untrained model: uniform predictions give `-ln(1/10) = ln(10) ≈ 2.30`. It means the setup is sane. A first loss of, say, 40 would point to a bug.",
                 twists=["What starting loss would you expect for a 1000-class ImageNet model?"]),
            card("Why use cross-entropy instead of MSE for classification?",
                 "Cross-entropy punishes confident wrong answers heavily, and combined with softmax its gradient with respect to the logits is `p - y`, which stays large when the model is wrong. MSE on top of softmax or sigmoid gives small gradients in exactly that case, so learning is slow.",
                 twists=["What is the gradient of softmax plus cross-entropy with respect to the logits?"]),
            card("When do you use `BCEWithLogitsLoss` instead of `CrossEntropyLoss`?",
                 "`BCEWithLogitsLoss` treats each output as an independent yes/no, so it fits binary and multi-label problems (an image can be both 'cat' and 'outdoor'). `CrossEntropyLoss` assumes exactly one correct class per example.",
                 twists=["A photo can have several tags. Which loss, and does the model's last layer need softmax?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                def softmax(z):
                    e = np.exp(z - np.max(z))
                    return e / e.sum()
                a = softmax(np.array([1.0, 2.0, 3.0]))
                b = softmax(np.array([1001.0, 1002.0, 1003.0]))
                print(np.round(a, 3).tolist(), np.allclose(a, b))
            """, ["[0.09, 0.245, 0.665] True", "[0.167, 0.333, 0.5] True", "[0.09, 0.245, 0.665] False", "[0.333, 0.333, 0.333] True"], 0,
                    "Softmax depends only on differences between logits, so shifting all of them by 1000 changes nothing. It is not `z / sum(z)`."),
            predict(r"""
                import math
                p = [0.7, 0.2, 0.1]
                print(round(-math.log(p[0]), 3), round(-math.log(p[2]), 3))
            """, ["0.357 2.303", "0.3 0.9", "0.155 1.0", "-0.357 -2.303"], 0,
                    "Cross-entropy is `-log` of the probability on the true class. Low probability on the right class gives a big loss."),
            concept("A 4-class model is untrained and outputs equal logits. Roughly what is its cross-entropy loss?",
                    ["ln(4), about 1.386", "0.25", "0", "4"], 0,
                    "Equal logits give probability 1/4 per class, and `-ln(1/4) = ln(4)`."),
            review("An AI wrote this training step for a 5-class classifier. What's wrong?",
                   r"""
                   criterion = nn.CrossEntropyLoss()
                   logits = model(x)
                   probs = torch.softmax(logits, dim=1)
                   loss = criterion(probs, y)
                   loss.backward()
                   """,
                   ["Line 4: CrossEntropyLoss expects raw logits; softmax is applied twice",
                    "Line 3: softmax should use dim=0",
                    "Line 4: y must be one-hot encoded",
                    "Nothing is wrong"], 0,
                   "`CrossEntropyLoss` applies log-softmax internally. Passing probabilities squashes the inputs into [0, 1], shrinks gradients and slows learning, without any error. Pass `logits` directly."),
        ],
        docs="https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html",
    ),

    # ------------------------------------------------------------------ backprop
    topic(
        "ai-dl-backprop", "Backpropagation and gradient flow", "interview", 3, 5, 25,
        covers=[
            "the chain rule as the core of backprop",
            "a worked example through a tiny network",
            "forward pass caches values, backward pass reuses them",
            "sigmoid derivative s(1 - s)",
            "vanishing gradients: why, symptoms, fixes",
            "exploding gradients: why, symptoms, gradient clipping",
            "fixes: ReLU, good init, normalisation, residual connections",
            "checking gradients numerically",
        ],
        brief=md(r"""
            - **Backpropagation** applies the **chain rule** from the loss back to every weight: `dL/dw = dL/dy * dy/dw`.
            - The forward pass stores intermediate values; the backward pass reuses them, so all gradients cost about as much as a couple of forward passes.
            - The gradient reaching an early layer is a **product** of many local derivatives.
            - **Vanishing:** factors below 1 (sigmoid's max is 0.25) shrink it toward 0, so early layers stop learning.
            - **Exploding:** factors above 1 blow it up; loss turns into `nan`.
            - Fixes: ReLU, He/Xavier init, batch/layer norm, residual connections, and **gradient clipping** for explosions.
            - **Trap:** backprop computes gradients; the optimiser is what updates the weights.
        """),
        deep=md(r"""
            ### The chain rule, by hand
            Take one weight, one input and a squared-error loss:
            ```
            y = w * x
            L = (y - t) ** 2
            ```
            With `x = 2`, `w = 3`, `t = 10`: the forward pass gives `y = 6`, `L = 16`. Going backwards:
            ```
            dL/dy = 2 * (y - t) = -8
            dy/dw = x           = 2
            dL/dw = dL/dy * dy/dw = -16
            ```
            The gradient is negative, so increasing `w` lowers the loss. That is all backprop is: multiply local derivatives along the path from the loss to each parameter, starting at the loss.

            ### A two-layer path
            Add a sigmoid: `h = sigmoid(w1 * x)`, `y = w2 * h`, `L = (y - t)^2`.
            ```
            dL/dw2 = 2(y - t) * h
            dL/dw1 = 2(y - t) * w2 * h(1 - h) * x
            ```
            `h(1 - h)` is the sigmoid's derivative written with its own output, which the forward pass already computed. That is the reuse that makes backprop efficient: each node stores what it needs on the way forward, then passes `upstream gradient * local derivative` back. When a value feeds several later nodes, the gradients from each path are **added**.

            Frameworks build this graph automatically (PyTorch's autograd records operations as they run), so you never write these formulas in practice. You do need to understand them to debug training.

            ### Vanishing gradients
            The gradient at layer 1 of a deep network contains one factor per layer above it. If each factor is below 1, the product collapses:
            ```python
            0.25 ** 10    # ~9.5e-07: ten sigmoid layers at their best case
            ```
            Early layers then barely move while later ones train. Symptoms: loss plateaus early, first-layer gradient norms are orders of magnitude smaller than last-layer ones. The same problem made plain RNNs forget long-range information.

            Fixes:
            - **ReLU-family activations**, whose gradient is 1 on the active side.
            - **Good initialisation**: He init for ReLU, Xavier/Glorot for tanh, so activations keep a stable scale across layers.
            - **Normalisation layers** (batch norm, layer norm).
            - **Residual connections** (`out = x + f(x)`), which give the gradient a direct path around each block. This is what made very deep networks trainable.

            ### Exploding gradients
            If factors are above 1 the product grows instead. Weights jump, the loss spikes, then becomes `inf` or `nan`. Common in RNNs and with too-high learning rates. The standard guard is **gradient clipping**, applied between `backward()` and `step()`:
            ```python
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            ```
            This rescales the whole gradient vector when its norm exceeds `max_norm`, keeping its direction.

            ### Checking a gradient
            When you write a gradient by hand, compare it with a finite difference:
            ```python
            f = lambda w: (w * 2 - 10) ** 2
            h = 1e-4
            (f(3 + h) - f(3 - h)) / (2 * h)   # ~ -16.0, matches dL/dw above
            ```

            ### The softmax + cross-entropy shortcut
            For softmax followed by cross-entropy, the gradient with respect to the logits is `p - y` (predicted probabilities minus the one-hot target). It is a favourite interview question because it is short and it explains why cross-entropy trains well.

            **Use it when** a model will not train: inspect per-layer gradient norms before changing the architecture.
        """),
        interview=[
            card("Explain backpropagation in two or three sentences.",
                 "Backprop computes the gradient of the loss with respect to every parameter by applying the chain rule from the loss backwards through the network. Each operation multiplies the incoming gradient by its local derivative, reusing values cached during the forward pass. The optimiser then uses those gradients to update the weights.",
                 twists=["Is backpropagation an optimisation algorithm? What is the difference between backprop and gradient descent?"], trap=True),
            card("What causes vanishing gradients and how do you fix them?",
                 "The gradient reaching early layers is a product of per-layer derivatives; with saturating activations like sigmoid (max derivative 0.25) or small weights, that product shrinks toward zero and early layers stop learning. Fixes: ReLU-family activations, He/Xavier initialisation, batch or layer normalisation, and residual connections.",
                 twists=["Why did residual connections make 100+ layer networks trainable?",
                         "Which is NOT a fix for vanishing gradients: residual connections, sigmoid everywhere, He init?"]),
            card("Your loss suddenly becomes `nan` after a few hundred steps. What do you check?",
                 "Exploding gradients or a numerical problem. Lower the learning rate, add gradient clipping (`clip_grad_norm_`), check inputs for `nan`/`inf` and bad scaling, and make sure the loss uses logits (log-softmax) rather than `log` of a probability that can hit 0.",
                 twists=["Where exactly in the training loop does gradient clipping go?"]),
            card("What is the gradient of softmax followed by cross-entropy with respect to the logits?",
                 "`p - y`: the predicted probabilities minus the one-hot target. It is large when the model is confidently wrong and zero when it is perfectly right.",
                 twists=["Model predicts `[0.7, 0.2, 0.1]`, true class is 0. What is the gradient on the logits?"]),
        ],
        checks=[
            predict(r"""
                x, w, t = 2.0, 3.0, 10.0
                y = w * x
                L = (y - t) ** 2
                dL_dy = 2 * (y - t)
                dL_dw = dL_dy * x
                print(L, dL_dw)
            """, ["16.0 -16.0", "16.0 -8.0", "4.0 -16.0", "16.0 16.0"], 0,
                    "Chain rule: `dL/dw = dL/dy * dy/dw = 2(y - t) * x = -8 * 2`."),
            predict(r"""
                print(f"{0.25 ** 10:.1e}")
            """, ["9.5e-07", "2.5e+00", "2.5e-01", "1.0e-10"], 0,
                    "Ten sigmoid layers, each passing back at most 0.25, shrink a gradient by about a million. That is vanishing gradients."),
            predict(r"""
                f = lambda w: (w * 2 - 10) ** 2
                h = 1e-4
                print(round((f(3 + h) - f(3 - h)) / (2 * h), 3))
            """, ["-16.0", "16.0", "-8.0", "4.0"], 0,
                    "A central finite difference approximates the derivative and matches the hand-computed backprop result."),
            review("An AI added gradient clipping to fix exploding gradients. What's wrong?",
                   r"""
                   for x, y in loader:
                       optimizer.zero_grad()
                       loss = criterion(model(x), y)
                       loss.backward()
                       optimizer.step()
                       torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                   """,
                   ["Line 6: clipping after step() has no effect on the update just made",
                    "Line 2: zero_grad() must come after backward()",
                    "Line 6: max_norm must be below 1.0",
                    "Nothing is wrong"], 0,
                   "Clipping must happen between `backward()` and `step()`, so the step uses the clipped gradients. Here the next `zero_grad()` throws the clipped values away."),
        ],
        skill="ml-neural-nets",
    ),

    # ------------------------------------------------------------------ optimisers
    topic(
        "ai-dl-optimisers", "Optimisers and the learning rate", "core", 3, 5, 25,
        covers=[
            "gradient descent update rule; epoch, batch, iteration",
            "SGD and mini-batches",
            "momentum",
            "Adam: moving averages, bias correction, default hyperparameters",
            "AdamW and decoupled weight decay",
            "learning rate too high vs too low",
            "schedules: step decay, cosine, warmup; scheduler.step() order",
            "batch size effects on noise, memory, and learning rate",
        ],
        brief=md(r"""
            - Update rule: `w = w - lr * grad`. The **learning rate** is the most important hyperparameter.
            - Too high: loss bounces or goes to `nan`. Too low: painfully slow, may stall.
            - **Mini-batch SGD** estimates the gradient from a batch. One pass over the data is an **epoch**; one update is an **iteration**.
            - **Momentum** keeps a running velocity of past gradients, smoothing noise and speeding up along consistent directions.
            - **Adam** adapts a step size per parameter from running averages of the gradient and its square. Defaults: `lr=1e-3`, `betas=(0.9, 0.999)`.
            - Prefer **AdamW** when you want weight decay with Adam.
            - **Schedules** (warmup, step decay, cosine) change `lr` during training. Call `scheduler.step()` after `optimizer.step()`.
            - **Trap:** bigger batches give smoother gradients but usually need a larger learning rate to keep pace.
        """),
        deep=md(r"""
            ### Plain gradient descent
            Minimise `f(w) = w^2` (gradient `2w`) from `w = 1`:
            ```python
            w, lr = 1.0, 0.1
            for _ in range(3):
                w -= lr * 2 * w
            print(round(w, 3))   # 0.512
            ```
            Each step multiplies `w` by `1 - 2 * lr`. With `lr = 0.1` that is 0.8, so `w` shrinks toward 0. With `lr = 1.1` it is -1.2: `w` flips sign and grows every step. That is divergence in one line, and it is what a too-high learning rate does to a real network.

            ### SGD and mini-batches
            Computing the gradient on the full dataset per step is slow. **Stochastic gradient descent** uses a mini-batch (say 32-512 examples) instead. The estimate is noisy, but you get many more updates per epoch, and the noise can help escape poor regions.

            Vocabulary: one **iteration** is one batch and one update; one **epoch** is one pass over the training set, so an epoch has `ceil(N / batch_size)` iterations.

            ### Momentum
            ```
            v = mu * v + grad
            w = w - lr * v
            ```
            With `mu = 0.9`, a gradient that keeps pointing the same way builds up speed (the velocity approaches `grad / (1 - mu)`, ten times larger), while gradients that flip back and forth cancel out. In PyTorch: `torch.optim.SGD(params, lr=0.01, momentum=0.9)`.

            ### Adam
            Adam keeps two running averages per parameter: `m`, of the gradient (like momentum), and `v`, of the squared gradient. Both start at 0, so early values are biased toward 0; Adam divides by `1 - beta^t` to correct this. The update is roughly `lr * m_hat / (sqrt(v_hat) + eps)`. Parameters with consistently large gradients get smaller effective steps, rare or small-gradient parameters get larger ones. Defaults (`lr=1e-3`, `betas=(0.9, 0.999)`, `eps=1e-8`) work well across many problems, which is why Adam is the usual starting point.

            **AdamW** applies weight decay directly to the weights instead of adding an L2 term to the gradient. With Adam those two are not equivalent, because the L2 term gets rescaled by the adaptive denominator. AdamW is the standard choice for transformers.

            Well-tuned SGD with momentum is still common for image models and can generalise slightly better; Adam is easier to get working.

            ### Learning-rate schedules
            A fixed learning rate is rarely best. Common patterns:
            - **Step decay**: multiply by 0.1 every N epochs (`StepLR`).
            - **Cosine annealing**: glide smoothly from the start value toward a minimum (`CosineAnnealingLR`).
            - **Warmup**: start tiny and ramp up over the first steps, which stabilises Adam and large-batch training; standard for transformers.
            - **Reduce on plateau**: cut the rate when validation loss stops improving (`ReduceLROnPlateau`).

            ```python
            optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)
            scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=num_epochs)
            for epoch in range(num_epochs):
                train_one_epoch(model, loader, optimizer)   # calls optimizer.step() per batch
                scheduler.step()                            # once per epoch, after the optimizer steps
            ```
            `T_max` counts calls to `scheduler.step()`, so it must match how often you call it.

            ### Batch size
            - Larger batches: less noisy gradients, better hardware use, more memory, fewer updates per epoch.
            - A common heuristic when you scale the batch by k is to scale the learning rate by about k too, with warmup. It is a starting point, not a law.
            - If memory limits the batch, **gradient accumulation** (several backward passes before one `step()`) simulates a larger one.

            **Use it when** training anything: start with AdamW at `3e-4` or `1e-3`, plot the loss, and adjust the learning rate before anything else.
        """),
        interview=[
            card("How does Adam differ from SGD with momentum?",
                 "Both use a running average of gradients (momentum). Adam also tracks a running average of squared gradients and divides by its square root, giving each parameter its own adaptive step size, plus bias correction for the zero-initialised averages. SGD+momentum uses one global step size.",
                 twists=["Why does Adam need bias correction in the first few steps?",
                         "What is the difference between Adam with L2 regularisation and AdamW?"]),
            card("Your training loss oscillates wildly and then becomes `nan`. What is the first thing you change?",
                 "Lower the learning rate, typically by a factor of 3-10. Too large a step overshoots the minimum and diverges. If it persists, check for exploding gradients (add clipping) and bad input scaling.",
                 twists=["Loss decreases, but extremely slowly and smoothly. What does that suggest?"]),
            card("What is the effect of batch size on training?",
                 "Larger batches give a more accurate gradient estimate and better GPU throughput but use more memory and give fewer updates per epoch, so they often need a higher learning rate and warmup. Smaller batches are noisier, which costs stability but can act as a mild regulariser.",
                 twists=["You double the batch size and keep the learning rate. What usually happens to progress per epoch?",
                         "Your GPU only fits batch 8 but you want batch 64. How?"]),
            card("Why use a learning-rate schedule or warmup?",
                 "High learning rates make fast early progress but cannot settle into a minimum; decaying the rate later lets the model fine-tune. Warmup avoids huge, unstable updates at the start, when Adam's statistics are unreliable and weights are random.",
                 twists=["In PyTorch, does `scheduler.step()` go before or after `optimizer.step()`?"]),
            card("Define epoch, batch and iteration.",
                 "A batch is the group of examples used for one gradient estimate. An iteration is one update, i.e. one batch. An epoch is one full pass over the training set, so it has `ceil(N / batch_size)` iterations.",
                 twists=["50,000 examples, batch size 100, 10 epochs: how many optimiser steps?"]),
        ],
        checks=[
            predict(r"""
                for lr in (0.1, 1.1):
                    w = 1.0
                    for _ in range(3):
                        w -= lr * 2 * w   # gradient of w**2
                    print(lr, round(w, 3))
            """, ["0.1 0.512\n1.1 -1.728", "0.1 0.729\n1.1 -1.331", "0.1 0.512\n1.1 0.0", "0.1 0.7\n1.1 -2.3"], 0,
                    "Each step multiplies `w` by `1 - 2*lr`: 0.8 converges, -1.2 overshoots and grows. A too-high learning rate diverges."),
            predict(r"""
                v, mu = 0.0, 0.9
                for grad in [1.0, 1.0, 1.0]:
                    v = mu * v + grad
                print(round(v, 2))
            """, ["2.71", "3.0", "1.0", "2.7"], 0,
                    "1, then 0.9 + 1 = 1.9, then 1.71 + 1 = 2.71. Consistent gradients build up velocity."),
            concept("You switch from Adam with `weight_decay` to AdamW. What changes?",
                    ["Weight decay is applied to the weights directly instead of being folded into the adaptive gradient",
                     "AdamW stops using squared-gradient averages",
                     "AdamW has no learning rate",
                     "Nothing; they are aliases"], 0,
                    "In Adam, an L2 term is scaled by the adaptive denominator, so decay is uneven. AdamW decouples it from the gradient update."),
            review("An AI set up a cosine schedule for 30 epochs. What's wrong?",
                   r"""
                   scheduler = CosineAnnealingLR(optimizer, T_max=30)
                   for epoch in range(30):
                       for x, y in loader:
                           optimizer.zero_grad()
                           criterion(model(x), y).backward()
                           optimizer.step()
                           scheduler.step()
                   """,
                   ["Line 7: stepping per batch makes the cosine finish after 30 batches, not 30 epochs",
                    "Line 7: scheduler.step() must come before optimizer.step()",
                    "Line 1: T_max must be the batch size",
                    "Nothing is wrong"], 0,
                   "`T_max` counts `scheduler.step()` calls. Called per batch, the rate hits its minimum after 30 batches and then rises again. Step once per epoch or set `T_max` to the total number of batches."),
        ],
        docs="https://docs.pytorch.org/docs/stable/optim.html",
        skill="ml-gradient-descent",
    ),

    # ------------------------------------------------------------------ PyTorch loop
    topic(
        "ai-dl-pytorch-loop", "The PyTorch training loop", "core", 3, 6, 30,
        covers=[
            "tensors: shape, dtype, device",
            "autograd: requires_grad, backward(), .grad accumulates",
            "nn.Module: __init__ and forward, call model(x) not model.forward(x)",
            "Dataset and DataLoader: __len__, __getitem__, batch_size, shuffle",
            "the loop: zero_grad, forward, loss, backward, step",
            "train() vs eval(): dropout and batch norm",
            "torch.no_grad() and inference_mode for evaluation",
            "device placement: model and batches on the same device",
            "loss.item() for logging",
        ],
        brief=md(r"""
            - A **tensor** is an n-d array with a `dtype` and a `device` (`cpu`, `cuda`, `mps`).
            - **Autograd** records operations; `loss.backward()` fills `.grad` on every parameter. Gradients **accumulate**, so clear them each step.
            - Subclass `nn.Module`: define layers in `__init__`, the computation in `forward`, then call `model(x)`.
            - `DataLoader(dataset, batch_size=64, shuffle=True)` batches a `Dataset` (needs `__len__` and `__getitem__`).
            - Loop: `zero_grad()` → forward → loss → `backward()` → `step()`.
            - `model.train()` before training, `model.eval()` before evaluating: it switches dropout and batch norm.
            - Wrap evaluation in `torch.no_grad()` to skip graph building.
            - Model and every batch must be on the same device.
            - **Trap:** `eval()` does not turn off gradients, and `no_grad()` does not switch dropout off. You need both.
        """),
        deep=md(r"""
            ### Tensors and autograd
            ```python
            import torch
            w = torch.tensor([2.0, -1.0], requires_grad=True)
            x = torch.tensor([3.0, 4.0])
            loss = ((w * x).sum() - 1) ** 2
            loss.backward()
            print(w.grad)   # tensor([6., 8.])
            ```
            Every operation on a tensor with `requires_grad=True` is recorded. `backward()` walks that graph and **adds** into `.grad`. Run it twice without clearing and the gradients double, which is why every step starts with `optimizer.zero_grad()` (which sets grads to `None` by default in PyTorch 2.x).

            ### A model
            ```python
            import torch.nn as nn

            class MLP(nn.Module):
                def __init__(self, n_in, n_hidden, n_out):
                    super().__init__()
                    self.net = nn.Sequential(
                        nn.Linear(n_in, n_hidden), nn.ReLU(), nn.Dropout(0.2),
                        nn.Linear(n_hidden, n_out),
                    )

                def forward(self, x):
                    return self.net(x)
            ```
            Layers assigned as attributes are registered automatically, so `model.parameters()` finds them. Call `model(x)`, not `model.forward(x)`: `__call__` also runs any registered hooks.

            ### Data
            ```python
            from torch.utils.data import DataLoader, TensorDataset
            train_ds = TensorDataset(X_train, y_train)          # or your own Dataset
            train_loader = DataLoader(train_ds, batch_size=64, shuffle=True)
            val_loader = DataLoader(val_ds, batch_size=256)     # no need to shuffle
            ```
            A custom `Dataset` only needs `__len__` and `__getitem__(i)` returning one example. The loader does batching, shuffling each epoch, and parallel loading with `num_workers`.

            ### The loop
            ```python
            device = "cuda" if torch.cuda.is_available() else "cpu"
            model = MLP(20, 64, 3).to(device)
            optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
            criterion = nn.CrossEntropyLoss()

            for epoch in range(10):
                model.train()
                for xb, yb in train_loader:
                    xb, yb = xb.to(device), yb.to(device)
                    optimizer.zero_grad()
                    loss = criterion(model(xb), yb)
                    loss.backward()
                    optimizer.step()

                model.eval()
                correct, total = 0, 0
                with torch.no_grad():
                    for xb, yb in val_loader:
                        xb, yb = xb.to(device), yb.to(device)
                        preds = model(xb).argmax(dim=1)
                        correct += (preds == yb).sum().item()
                        total += yb.size(0)
                print(epoch, loss.item(), correct / total)
            ```

            ### The switches people mix up
            - `model.train()` / `model.eval()` change layer behaviour. In eval mode dropout is off and batch norm uses its stored running statistics instead of the current batch. They do nothing to gradients.
            - `torch.no_grad()` stops autograd recording, which saves memory and time. It does nothing to dropout or batch norm. `torch.inference_mode()` is a stricter, slightly faster version for pure inference.
            - Forget `eval()`: validation scores are noisy and lower than they should be. Forget `no_grad()`: evaluation is slower and can run out of GPU memory.

            ### Other common bugs
            - Logging with `total += loss` keeps every batch's graph alive. Use `loss.item()` to get a plain Python float.
            - Labels for `CrossEntropyLoss` must be `int64` (`torch.long`) class indices, not floats or one-hot.
            - "Expected all tensors to be on the same device" means a batch was not moved with `.to(device)`.
            - Inputs default to `float32` for training; NumPy arrays converted with `torch.from_numpy` keep `float64`, which then mismatches the model's weights. Cast with `.float()`.

            **Use it when** training anything custom; libraries like Lightning or the Hugging Face `Trainer` wrap exactly this loop.
        """),
        interview=[
            card("Why do you call `optimizer.zero_grad()` every iteration?",
                 "`backward()` adds to each parameter's `.grad` rather than overwriting it. Without clearing, each step uses the sum of all previous gradients, so updates grow and training goes wrong. The accumulation is deliberate: it enables gradient accumulation over several batches.",
                 twists=["What happens to training if you delete `zero_grad()`? Does it crash?",
                         "How would you use the accumulation on purpose to simulate a 4x larger batch?"], trap=True),
            card("What is the difference between `model.eval()` and `torch.no_grad()`?",
                 "`eval()` switches layer behaviour: dropout off, batch norm uses running statistics. `no_grad()` stops autograd from recording operations, saving memory and compute. They are independent, and evaluation should use both.",
                 twists=["Which is NOT changed by `model.eval()`: dropout, batch norm, gradient tracking?",
                         "You wrapped validation in `no_grad()` but your validation accuracy changes run to run on the same data. Why?"], trap=True),
            card("Walk through the five lines of a PyTorch training step.",
                 "`optimizer.zero_grad()` clears old gradients; `out = model(x)` runs the forward pass; `loss = criterion(out, y)` computes the loss; `loss.backward()` fills `.grad` for every parameter; `optimizer.step()` updates the parameters using those gradients.",
                 twists=["What breaks if `optimizer.step()` comes before `loss.backward()`?"]),
            card("Why should you log `loss.item()` instead of `loss`?",
                 "`loss` is a tensor attached to the computation graph. Summing tensors keeps every batch's graph in memory, which leaks GPU memory over an epoch. `.item()` returns a detached Python float.",
                 twists=["Memory grows every batch even though you call `zero_grad()`. What is a likely cause in your logging code?"]),
            card("What does a `Dataset` need to implement, and what does `DataLoader` add?",
                 "A map-style `Dataset` implements `__len__` and `__getitem__(i)`. `DataLoader` adds batching, optional shuffling each epoch, collation into tensors and parallel loading with worker processes.",
                 twists=["Should you shuffle the validation loader?"]),
        ],
        checks=[
            predict(r"""
                import math
                n, batch_size = 1000, 64
                print(math.ceil(n / batch_size), n // batch_size)
            """, ["16 15", "15 15", "16 16", "15 16"], 0,
                    "A DataLoader yields `ceil(N / batch)` batches by default (the last one smaller); with `drop_last=True` the partial batch is dropped."),
            predict(r"""
                grad = 0.0
                for step in range(3):
                    # backward() ADDS into .grad; zero_grad() was forgotten
                    grad += 0.5
                print(grad)
            """, ["1.5", "0.5", "0.0", "Error: RuntimeError"], 0,
                    "Gradients accumulate across `backward()` calls. Without `zero_grad()`, the third step uses three steps' worth of gradient."),
            review("An AI wrote this validation function. What's wrong?",
                   r"""
                   def evaluate(model, loader):
                       correct = 0
                       with torch.no_grad():
                           for x, y in loader:
                               preds = model(x).argmax(dim=1)
                               correct += (preds == y).sum().item()
                       return correct / len(loader.dataset)
                   """,
                   ["Missing model.eval(): dropout and batch norm still act in training mode",
                    "Line 3: no_grad() makes argmax fail",
                    "Line 7: should divide by len(loader)",
                    "Nothing is wrong"], 0,
                   "`no_grad()` stops gradient tracking but leaves dropout active and batch norm using batch statistics (and updating its running stats). Call `model.eval()` first, and `model.train()` again before training."),
            review("An AI wrote this training loop. What's wrong?",
                   r"""
                   total_loss = 0
                   for x, y in loader:
                       out = model(x)
                       loss = criterion(out, y)
                       loss.backward()
                       optimizer.step()
                       total_loss += loss.item()
                   """,
                   ["No optimizer.zero_grad(): gradients pile up across batches",
                    "Line 7: .item() detaches the loss and breaks training",
                    "Line 5: backward() must come after step()",
                    "Nothing is wrong"], 0,
                   "Each `backward()` adds to the existing `.grad`, so every step applies the sum of all earlier gradients. Add `optimizer.zero_grad()` at the start of each iteration. `.item()` for logging is correct."),
        ],
        docs="https://docs.pytorch.org/docs/stable/data.html",
    ),

    # ------------------------------------------------------------------ CNNs
    topic(
        "ai-dl-cnn", "Convolutional neural networks", "interview", 2, 5, 25,
        covers=[
            "filters (kernels) sliding over the input; feature maps",
            "local connectivity and weight sharing; parameter count",
            "stride and padding; output size formula",
            "'same' padding",
            "max and average pooling",
            "channels and the (N, C, H, W) layout",
            "receptive field grows with depth",
            "why CNNs suit images vs dense layers",
            "deep learning 'convolution' is cross-correlation",
        ],
        brief=md(r"""
            - A **filter** (kernel), e.g. 3x3, slides over the image; at each position it takes a weighted sum, producing a **feature map**.
            - **Weight sharing**: the same filter is reused everywhere, so `Conv2d(3, 16, 3)` has only `16*3*3*3 + 16 = 448` parameters.
            - Output size: `(n + 2p - k) // s + 1` for input `n`, kernel `k`, padding `p`, stride `s`.
            - `k = 3, p = 1, s = 1` keeps the size ("same"); stride 2 roughly halves it.
            - **Pooling** (2x2 max, stride 2) halves height and width with no parameters.
            - PyTorch images are `(N, C, H, W)`.
            - Stacked layers see a growing **receptive field**: edges, then textures, then parts.
            - **Trap:** the `nn.Linear` after the conv layers needs the exact flattened size; get it wrong and you get a shape error.
        """),
        deep=md(r"""
            ### Why not a dense layer?
            A 224x224 RGB image has 150,528 numbers. A dense layer with 1,000 units on top of that needs over 150 million weights, ignores that neighbouring pixels are related, and has to learn "cat ear" separately at every location. Convolution fixes all three:
            - **Local connectivity**: each output looks only at a small patch.
            - **Weight sharing**: the same small filter is applied at every position.
            - As a result, a pattern is detected wherever it appears (**translation equivariance**).

            ### How a filter works
            ```python
            import numpy as np
            x = np.array([1, 2, 3, 4])
            k = np.array([1, 0, -1])
            [int(x[i:i+3] @ k) for i in range(len(x) - 2)]   # [-2, -2]
            ```
            Slide the kernel, multiply element-wise, sum. In 2D the kernel is `k x k` and spans **all input channels**: one filter on an RGB image has `3 * k * k` weights plus a bias and produces one output channel. A layer with 16 filters produces 16 feature maps.

            Strictly, this is **cross-correlation**: true convolution flips the kernel first (which is what `np.convolve` does). Deep learning frameworks skip the flip and still call it convolution. Since the kernel is learned, it makes no difference to the model.

            ### Parameters
            `nn.Conv2d(in_channels, out_channels, kernel_size)` has `out * in * k * k + out` parameters, independent of image size. `Conv2d(3, 16, 3)` has 448; `Conv2d(16, 32, 3)` has 4,640.

            ### Stride, padding and output size
            For input size `n`, kernel `k`, padding `p`, stride `s`:
            ```
            out = floor((n + 2p - k) / s) + 1
            ```
            - 32x32 input, `k=3, p=1, s=1`: 32 (size kept, "same" padding).
            - 32x32 input, `k=3, p=1, s=2`: 16.
            - 32x32 input, `k=5, p=0`: 28.

            For odd `k` and stride 1, `p = (k - 1) // 2` keeps the size. PyTorch also accepts `padding="same"`, but only with stride 1. (With dilation the formula gains a dilation term; the PyTorch docs give the full version.)

            ### Pooling
            **Max pooling** with a 2x2 window and stride 2 keeps the largest value in each block, halving height and width. It has no parameters, adds a little tolerance to small shifts, and cuts compute for later layers. **Global average pooling** at the end averages each feature map to one number, so the classifier head does not depend on input size. Many modern designs use strided convolutions instead of max pooling.

            ### A small CNN
            ```python
            import torch.nn as nn

            model = nn.Sequential(
                nn.Conv2d(3, 16, kernel_size=3, padding=1), nn.ReLU(),
                nn.MaxPool2d(2),                                   # 32 -> 16
                nn.Conv2d(16, 32, kernel_size=3, padding=1), nn.ReLU(),
                nn.MaxPool2d(2),                                   # 16 -> 8
                nn.Flatten(),
                nn.Linear(32 * 8 * 8, 10),
            )
            # input: (N, 3, 32, 32)  output: (N, 10)
            ```
            The `Linear` input size must equal channels x height x width after the last pooling. Track the shape layer by layer, or use `nn.AdaptiveAvgPool2d(1)` before flattening so the head only depends on the channel count.

            ### Receptive field
            Each 3x3 layer lets an output see one more pixel in every direction of the original image; pooling multiplies the growth. Early layers learn edges and colour blobs, middle layers textures and parts, deep layers whole objects.

            **Use it when** inputs have a grid structure with local patterns: images, spectrograms, some time series. For large image datasets, vision transformers now compete, but CNNs remain strong, efficient and common.
        """),
        interview=[
            card("Why use convolutional layers for images instead of fully connected layers?",
                 "Convolutions connect each output to a small local patch and share the same filter weights across all positions. That cuts parameters enormously, exploits the fact that nearby pixels are related, and detects a pattern wherever it appears in the image.",
                 twists=["What would break if you trained a dense network on 224x224 images instead?",
                         "Does the number of parameters in a conv layer depend on the image size?"]),
            card("Give the formula for a conv layer's output size and use it on a 64x64 input, kernel 3, stride 2, padding 1.",
                 "`out = floor((n + 2p - k) / s) + 1`. Here `(64 + 2 - 3) // 2 + 1 = 32`.",
                 twists=["What padding keeps a 7x7 kernel's output the same size at stride 1?"]),
            card("How many parameters does `nn.Conv2d(64, 128, kernel_size=3)` have?",
                 "`128 * 64 * 3 * 3 + 128 = 73,856`. Each of the 128 filters spans all 64 input channels with a 3x3 kernel, plus one bias per filter.",
                 twists=["A common wrong answer is `128 * 3 * 3 + 128`. What does it forget?"], trap=True),
            card("What does pooling do, and does it have learnable parameters?",
                 "Pooling summarises each small window (max or average), reducing height and width, adding some tolerance to small shifts and saving compute. Max and average pooling have no learnable parameters.",
                 twists=["Why do many modern CNNs use global average pooling before the classifier?"]),
            card("Is the 'convolution' in CNNs a real convolution?",
                 "Not strictly. Frameworks compute cross-correlation, sliding the kernel without flipping it. Because the weights are learned, the network just learns the flipped kernel, so the difference does not matter for training.",
                 twists=["`np.convolve` and a CNN layer give different results with the same kernel. Why?"]),
        ],
        checks=[
            predict(r"""
                def out_size(n, k, s=1, p=0):
                    return (n + 2 * p - k) // s + 1
                print(out_size(32, 3, 1, 1), out_size(32, 3, 2, 1), out_size(32, 5))
            """, ["32 16 28", "32 15 27", "30 16 28", "32 16 32"], 0,
                    "`(32+2-3)//1+1 = 32`, `(32+2-3)//2+1 = 16`, `(32-5)//1+1 = 28`."),
            predict(r"""
                def conv_params(c_in, c_out, k):
                    return c_out * c_in * k * k + c_out
                print(conv_params(3, 16, 3), conv_params(16, 32, 3))
            """, ["448 4640", "160 320", "432 4608", "448 4608"], 0,
                    "Each filter spans every input channel (`c_in * k * k` weights) and has one bias."),
            predict(r"""
                import numpy as np
                x = np.array([1, 2, 3, 4])
                k = np.array([1, 0, -1])
                cnn_style = [int(x[i:i + 3] @ k) for i in range(len(x) - 2)]
                print(cnn_style, np.convolve(x, k, mode="valid").tolist())
            """, ["[-2, -2] [2, 2]", "[-2, -2] [-2, -2]", "[2, 2] [2, 2]", "[-2, -2, -2] [2, 2, 2]"], 0,
                    "CNN layers slide the kernel as-is (cross-correlation). `np.convolve` flips it first, so the sign changes here."),
            review("An AI wrote this CNN for 32x32 RGB images. What's wrong?",
                   r"""
                   model = nn.Sequential(
                       nn.Conv2d(3, 16, kernel_size=3, padding=1), nn.ReLU(),
                       nn.MaxPool2d(2),
                       nn.Flatten(),
                       nn.Linear(16 * 32 * 32, 10),
                   )
                   """,
                   ["Line 5: after pooling the maps are 16x16, so in_features should be 16 x 16 x 16",
                    "Line 2: padding=1 shrinks the image to 30x30",
                    "Line 3: MaxPool2d needs learnable weights",
                    "Nothing is wrong"], 0,
                   "Padding 1 with a 3x3 kernel keeps 32x32, then 2x2 pooling halves it to 16x16. Flatten gives `16 * 16 * 16 = 4096` features, so the Linear layer raises a shape mismatch error."),
        ],
        docs="https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html",
    ),

    # ------------------------------------------------------------------ sequence models
    topic(
        "ai-dl-sequences", "Sequence models: RNN, LSTM, GRU", "interview", 2, 5, 22,
        covers=[
            "RNN recurrence: hidden state updated each step with shared weights",
            "backpropagation through time and its vanishing/exploding gradients",
            "LSTM: cell state and forget/input/output gates",
            "GRU: update and reset gates, fewer parameters",
            "PyTorch nn.LSTM shapes and batch_first",
            "why transformers replaced RNNs: parallelism and long-range paths",
            "what RNNs still offer: constant memory per step",
        ],
        brief=md(r"""
            - An **RNN** reads a sequence one step at a time: `h_t = tanh(W_x x_t + W_h h_(t-1) + b)`. The **same weights** are used at every step.
            - Training unrolls the loop and backprops through all steps (**BPTT**), so gradients are multiplied many times: they vanish or explode over long sequences.
            - **LSTM** adds a separate **cell state** and gates (forget, input, output) that decide what to keep, add and expose, letting information survive many steps.
            - **GRU** merges this into two gates (update, reset): fewer parameters, often similar accuracy.
            - **Transformers** replaced them: attention links any two positions directly and trains all positions in parallel.
            - **Trap:** `nn.LSTM` defaults to `batch_first=False`, expecting `(seq_len, batch, features)`.
        """),
        deep=md(r"""
            ### The plain RNN
            ```python
            import math
            h = 0.0
            for x in [1.0, 0.0, 0.0]:
                h = math.tanh(0.5 * h + x)
            # h: 0.762 -> 0.363 -> 0.18
            ```
            A hidden state `h` carries a summary of everything seen so far. Each step mixes the new input with the old state using weights that are **shared across time**, so the model handles any sequence length with a fixed number of parameters. The example also shows the core weakness: the first input's influence fades quickly.

            ### Backpropagation through time
            To train, the loop is unrolled into one long network with one copy per time step, and backprop runs through all of it. The gradient from step 100 back to step 1 is multiplied by roughly the same recurrent factor 100 times. Below 1 it **vanishes** (the model cannot learn long-range dependencies); above 1 it **explodes** (gradient clipping is standard for RNNs). Training is also inherently sequential: step `t` needs step `t-1`.

            ### LSTM
            The LSTM keeps two states: the hidden state `h` and a **cell state** `c`. Three gates, each a sigmoid output between 0 and 1, control the cell:
            - **forget gate**: how much of the old `c` to keep
            - **input gate**: how much new candidate information to write
            - **output gate**: how much of `c` to expose as `h`

            The cell is updated by element-wise scaling and addition rather than by repeated matrix multiplication and squashing. When the forget gate stays near 1, information and gradient pass through many steps almost unchanged, which is what fixes most of the vanishing problem.

            ### GRU
            The GRU merges cell and hidden state and uses two gates: **update** (how much to replace the state) and **reset** (how much past state to use when forming the candidate). It has three weight blocks to the LSTM's four, so it is smaller and a little faster, and often performs about as well.

            ### In PyTorch
            ```python
            import torch
            import torch.nn as nn

            lstm = nn.LSTM(input_size=8, hidden_size=32, num_layers=1, batch_first=True)
            x = torch.randn(4, 10, 8)          # (batch, seq_len, features)
            output, (h_n, c_n) = lstm(x)
            output.shape   # torch.Size([4, 10, 32])  every time step
            h_n.shape      # torch.Size([1, 4, 32])   (num_layers, batch, hidden), last step
            ```
            Without `batch_first=True` the layer reads dimension 0 as time. Passing `(batch, seq, features)` then does not crash; it silently runs the recurrence across your batch instead of across time. `batch_first` never changes the layout of `h_n` and `c_n`.

            For classification, use the last step (`output[:, -1]` with `batch_first=True`, or `h_n[-1]`) and put a Linear layer on top.

            ### Why transformers took over
            - **Parallel training**: self-attention processes all positions at once; an RNN must walk step by step, which wastes GPUs.
            - **Direct long-range paths**: any token can attend to any other in one step, instead of passing information through dozens of hidden states.
            - **Scale**: these two properties let transformers train on far more data.

            The costs: attention compares every pair of positions, so compute and memory grow with the square of sequence length, and transformers need positional encodings because attention itself has no notion of order. RNNs keep a fixed-size state, so their memory per generated step stays constant, one reason recurrent-style and state-space models are studied again for very long sequences.

            **Use it when** you meet legacy sequence code, small streaming problems, or the interview question "why did transformers replace RNNs".
        """),
        interview=[
            card("Why do vanilla RNNs struggle with long sequences?",
                 "Training backpropagates through every time step, so the gradient is multiplied by the recurrent weights and activation derivatives once per step. Over long sequences that product vanishes (or explodes), so the network cannot learn dependencies between distant steps.",
                 twists=["Why is gradient clipping almost always used with RNNs?"]),
            card("How does an LSTM address vanishing gradients?",
                 "It adds a cell state updated by gated addition: the forget gate scales the old cell and the input gate adds new information. When the forget gate is near 1, the cell and its gradient flow across many steps almost unchanged, instead of being squashed through a matrix and tanh at every step.",
                 twists=["Name the three LSTM gates and what each controls.",
                         "What does a GRU drop compared to an LSTM, and what is the trade-off?"]),
            card("Why did transformers replace RNNs for most NLP tasks?",
                 "Attention connects every pair of positions directly and processes the whole sequence in parallel during training, so it captures long-range dependencies better and uses GPUs far more efficiently. RNNs must process tokens one after another.",
                 twists=["What do transformers give up compared with RNNs? Think about sequence length.",
                         "Which is NOT an advantage of transformers over RNNs: parallel training, constant memory per token, direct long-range paths?"], trap=True),
            card("Your LSTM trains but results are nonsense. Input is `(batch, seq_len, features)`. What do you check first?",
                 "Whether `batch_first=True` was set. By default `nn.LSTM` expects `(seq_len, batch, features)`, so without it the model treats the batch dimension as time.",
                 twists=["Does `batch_first=True` change the shape of `h_n`?"]),
        ],
        checks=[
            predict(r"""
                import math
                h = 0.0
                for x in [1.0, 0.0, 0.0]:
                    h = math.tanh(0.5 * h + x)
                print(round(h, 3))
            """, ["0.18", "0.762", "1.0", "0.0"], 0,
                    "The first input pushes `h` to 0.762, then each step with no input scales it down. Information about early inputs fades in a plain RNN."),
            concept("An RNN processes sequences of length 10 and later of length 1,000. How does its parameter count change?",
                    ["It stays the same: the same weights are reused at every step",
                     "It grows 100 times",
                     "It grows with the square of the length",
                     "It depends on the batch size"], 0,
                    "Recurrent weights are shared across time steps, so the parameter count does not depend on sequence length."),
            review("An AI wrote this sentiment classifier. Input `x` is `(batch, seq_len, 300)`. What's wrong?",
                   r"""
                   class SentimentRNN(nn.Module):
                       def __init__(self):
                           super().__init__()
                           self.lstm = nn.LSTM(input_size=300, hidden_size=128)
                           self.fc = nn.Linear(128, 2)

                       def forward(self, x):
                           out, _ = self.lstm(x)
                           return self.fc(out[:, -1, :])
                   """,
                   ["Line 4: missing batch_first=True, so the batch dimension is read as time",
                    "Line 5: the Linear layer should take 300 inputs",
                    "Line 9: should use out[0] for the last step",
                    "Nothing is wrong"], 0,
                   "`nn.LSTM` defaults to `(seq_len, batch, features)`. Here the recurrence runs across the batch instead of across time, so `out[:, -1, :]` is not each sentence's last step. Add `batch_first=True`."),
        ],
        docs="https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html",
    ),

    # ------------------------------------------------------------------ regularisation
    topic(
        "ai-dl-regularisation", "Regularisation and training tricks", "core", 3, 5, 25,
        covers=[
            "spotting overfitting from train vs validation curves",
            "dropout: inverted scaling, train vs eval",
            "batch norm: batch statistics in training, running statistics in eval",
            "layer norm: per-example, same in train and eval, used in transformers",
            "weight decay (L2) and AdamW",
            "early stopping with patience and best checkpoint",
            "data augmentation on training data only",
        ],
        brief=md(r"""
            - **Overfitting**: training loss keeps falling while validation loss rises.
            - **Dropout** zeroes each activation with probability `p` during training and scales survivors by `1/(1-p)`. In `eval()` it does nothing.
            - **Batch norm** normalises each feature over the batch, then learns a scale and shift. In eval it uses running averages. Small batches make it unstable.
            - **Layer norm** normalises across features within each example, so it behaves the same in training and eval; transformers use it.
            - **Weight decay** pulls weights toward zero; use `AdamW(..., weight_decay=0.01)`.
            - **Early stopping** halts when validation loss has not improved for `patience` epochs and restores the best weights.
            - **Data augmentation** (flips, crops, colour jitter) creates label-preserving variations of training data.
            - **Trap:** augmenting the validation or test set makes scores noisy and not comparable.
        """),
        deep=md(r"""
            ### Reading the curves
            Plot training and validation loss per epoch. Both falling: keep going. Training falling, validation flat or rising: overfitting, so regularise or stop. Both high: underfitting, so use a bigger model, train longer, or check for bugs. Regularisation trades a little training fit for better generalisation.

            ### Dropout
            During training, each activation is set to zero with probability `p`, and the rest are multiplied by `1 / (1 - p)` so the expected value stays the same (**inverted dropout**, what `nn.Dropout` does). At eval time it is the identity.
            ```python
            import numpy as np
            x = np.ones(4)
            mask = np.array([1, 0, 1, 1])     # one unit dropped
            x * mask / (1 - 0.25)              # [1.333, 0.0, 1.333, 1.333]
            ```
            The network cannot rely on any single unit, which reduces co-adaptation. Typical `p` is 0.1-0.5 (PyTorch's default is 0.5). Forgetting `model.eval()` leaves dropout on during evaluation and gives random, worse predictions.

            ### Batch normalisation
            `nn.BatchNorm2d` / `nn.BatchNorm1d` normalise each channel or feature using the **current batch's** mean and variance, then apply a learned scale (gamma) and shift (beta). It also keeps running averages of mean and variance, and in `eval()` it uses those instead. Benefits: smoother optimisation, higher usable learning rates, less sensitivity to initialisation. Weak points: the batch statistics are noisy with very small batches, and train/eval behaviour differs, which is a classic source of bugs.

            ### Layer normalisation
            `nn.LayerNorm` normalises across the features of each example on its own:
            ```python
            x = np.array([1.0, 2.0, 3.0])
            (x - x.mean()) / np.sqrt(x.var() + 1e-5)   # ~[-1.225, 0.0, 1.225]
            ```
            No batch statistics means identical behaviour in training and inference and no dependence on batch size, which is why transformers and RNNs use it.

            ### Weight decay
            Weight decay shrinks every weight a little at each step, which is equivalent to an L2 penalty for plain SGD. Smaller weights give smoother functions that generalise better. With Adam, use **AdamW**, which applies the decay to the weights directly. It is common to exclude biases and normalisation parameters from decay.

            ### Early stopping
            Track validation loss each epoch, save the best model, and stop after `patience` epochs without improvement:
            ```python
            best, wait = float("inf"), 0
            for epoch in range(max_epochs):
                train_one_epoch(model)
                val_loss = evaluate(model)
                if val_loss < best:
                    best, wait = val_loss, 0
                    torch.save(model.state_dict(), "best.pt")
                else:
                    wait += 1
                    if wait >= patience:
                        break
            model.load_state_dict(torch.load("best.pt"))
            ```
            Stopping on the validation set means that set is now part of model selection; report final numbers on a separate test set.

            ### Data augmentation
            Create new training examples by transforms that do not change the label: random crops, horizontal flips, small rotations, colour jitter for images; noise or time shifts for audio. With torchvision:
            ```python
            from torchvision import transforms
            train_tf = transforms.Compose([
                transforms.RandomResizedCrop(224),
                transforms.RandomHorizontalFlip(),
                transforms.ToTensor(),
            ])
            val_tf = transforms.Compose([
                transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
            ])
            ```
            Augment only training data, and only with label-preserving transforms: flipping a "6" can make it look like a "9", and a horizontal flip changes the meaning of left/right road signs.

            **Use it when** validation loss starts rising: add augmentation and weight decay first, dropout where layers are large, and always keep early stopping as the safety net.
        """),
        interview=[
            card("How does dropout work, and what changes at inference time?",
                 "During training each unit is zeroed with probability `p` and the survivors are scaled by `1/(1-p)` so expected activations are unchanged. At inference (`model.eval()`) dropout is disabled and passes inputs through unchanged. It stops units from co-adapting and acts like averaging many thinned networks.",
                 twists=["Why are surviving activations scaled up during training rather than scaled down at test time?",
                         "Your model's predictions change every time you run it on the same image. What did you forget?"]),
            card("What is the difference between batch norm and layer norm?",
                 "Batch norm normalises each feature using statistics across the batch and switches to stored running statistics in eval mode. Layer norm normalises across the features of each single example, so it does not depend on batch size and behaves the same in training and inference. CNNs typically use batch norm; transformers use layer norm.",
                 twists=["Why is batch norm a poor fit when your batch size is 2?",
                         "Which of the two behaves differently under `model.eval()`?"]),
            card("How do you detect overfitting, and name four ways to reduce it.",
                 "Training loss keeps dropping while validation loss stalls or rises. Remedies: more data or data augmentation, dropout, weight decay, early stopping, a smaller model.",
                 twists=["Training and validation loss are both high and flat. Is that overfitting?"], trap=True),
            card("What is early stopping and what is its main pitfall?",
                 "Stop training when validation loss has not improved for a set number of epochs, and restore the best checkpoint. Because the validation set now chooses the stopping point, its score is optimistic, so you need a separate test set for the final number.",
                 twists=["With patience 2, does early stopping see an improvement that would have come three epochs later?"]),
            card("Should you apply data augmentation to validation data?",
                 "No. Augmentation is a training-time regulariser. Validation and test data should go through deterministic preprocessing only (resize, centre crop, normalise), so scores are stable and comparable.",
                 twists=["What is a transform that is NOT label-preserving for digit recognition?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                x = np.ones(4)
                mask = np.array([1, 0, 1, 1])
                p = 0.25
                print(np.round(x * mask / (1 - p), 3).tolist())
            """, ["[1.333, 0.0, 1.333, 1.333]", "[0.75, 0.0, 0.75, 0.75]", "[1.0, 0.0, 1.0, 1.0]", "[1.25, 0.0, 1.25, 1.25]"], 0,
                    "Inverted dropout divides survivors by `1 - p` so the expected activation matches eval mode, where nothing is dropped."),
            predict(r"""
                import numpy as np
                x = np.array([1.0, 2.0, 3.0])
                y = (x - x.mean()) / np.sqrt(x.var() + 1e-5)
                print(np.round(y, 3).tolist())
            """, ["[-1.225, 0.0, 1.225]", "[-1.0, 0.0, 1.0]", "[0.0, 0.5, 1.0]", "[-0.816, 0.0, 0.816]"], 0,
                    "Layer norm subtracts the mean (2) and divides by the standard deviation (about 0.816) of the example's own features."),
            predict(r"""
                val = [0.90, 0.70, 0.65, 0.66, 0.67, 0.64, 0.68]
                patience, best, wait = 2, float("inf"), 0
                for epoch, v in enumerate(val):
                    if v < best:
                        best, best_epoch, wait = v, epoch, 0
                    else:
                        wait += 1
                        if wait >= patience:
                            break
                print(epoch, best_epoch, best)
            """, ["4 2 0.65", "5 5 0.64", "6 5 0.64", "3 2 0.65"], 0,
                    "Two epochs without improvement after epoch 2 stop training at epoch 4. The 0.64 at epoch 5 is never seen: patience is a trade-off."),
            review("An AI set up data loading for an image classifier. What's wrong?",
                   r"""
                   train_tf = transforms.Compose([
                       transforms.RandomResizedCrop(224),
                       transforms.RandomHorizontalFlip(),
                       transforms.ToTensor(),
                   ])
                   train_ds = ImageFolder("data/train", transform=train_tf)
                   val_ds = ImageFolder("data/val", transform=train_tf)
                   """,
                   ["Line 7: validation uses random augmentation, so scores are noisy and pessimistic",
                    "Line 3: RandomHorizontalFlip must come before RandomResizedCrop",
                    "Line 6: training data must not be augmented",
                    "Nothing is wrong"], 0,
                   "Validation should use a deterministic transform (resize, centre crop, to tensor). Random crops and flips make each evaluation different and not comparable across epochs."),
        ],
        docs="https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout.html",
    ),

    # ------------------------------------------------------------------ transfer learning
    topic(
        "ai-dl-transfer", "Transfer learning and fine-tuning", "core", 3, 5, 22,
        covers=[
            "why pretrained features transfer",
            "feature extraction: freeze the backbone, train a new head",
            "fine-tuning: unfreeze some or all layers",
            "replacing the head to match the number of classes",
            "lower learning rate for pretrained layers; parameter groups",
            "use the pretrained model's preprocessing",
            "choosing a strategy by data size and domain similarity",
            "catastrophic forgetting",
        ],
        brief=md(r"""
            - A model pretrained on a huge dataset has learned general features (edges, textures, word meanings) you can reuse.
            - **Replace the head**: swap the final layer for one with your number of classes.
            - **Feature extraction**: freeze the backbone (`requires_grad = False`), train only the new head. Best with little data.
            - **Fine-tuning**: also unfreeze some or all backbone layers, with a **lower learning rate** (e.g. 10x smaller) so pretrained weights are nudged, not wrecked.
            - Pass only trainable parameters to the optimiser, or use parameter groups with different learning rates.
            - Preprocess inputs exactly like the pretraining (same size and normalisation).
            - **Trap:** freezing after replacing the head freezes the new head too, so nothing learns.
        """),
        deep=md(r"""
            ### Why it works
            Early layers of a network trained on millions of images detect edges, colours and textures that are useful for almost any image task. Later layers become more specific to the original labels. Reusing those weights means your model starts from good features instead of random noise, so it needs far less data and compute. The same idea powers NLP: a pretrained language model already encodes syntax and meaning.

            ### Feature extraction
            ```python
            import torch
            import torch.nn as nn
            from torchvision import models

            weights = models.ResNet18_Weights.DEFAULT
            model = models.resnet18(weights=weights)
            preprocess = weights.transforms()          # the matching resize + normalisation

            for p in model.parameters():
                p.requires_grad = False                # freeze the backbone first

            model.fc = nn.Linear(model.fc.in_features, 5)   # new head, trainable by default

            optimizer = torch.optim.AdamW(model.fc.parameters(), lr=1e-3)
            ```
            Order matters: freeze, then create the head. A freshly created layer has `requires_grad=True`, so it is the only part that trains. For ResNet-18 the head is `512 * 5 + 5 = 2,565` parameters out of about 11.7 million.

            ### Fine-tuning
            Once the head has learned something, unfreeze some or all of the backbone and keep training with smaller steps:
            ```python
            for p in model.parameters():
                p.requires_grad = True

            optimizer = torch.optim.AdamW([
                {"params": model.fc.parameters(), "lr": 1e-3},
                {"params": [p for n, p in model.named_parameters() if not n.startswith("fc.")], "lr": 1e-4},
            ])
            ```
            The lower rate for pretrained layers protects what they already know. A high learning rate on the whole network can destroy the pretrained features in a few steps, known as **catastrophic forgetting**. Unfreezing from the top down (last block first) is a gentle middle ground.

            In NLP, Hugging Face does the head swap for you:
            ```python
            from transformers import AutoModelForSequenceClassification
            model = AutoModelForSequenceClassification.from_pretrained(
                "bert-base-uncased", num_labels=3)
            ```
            The library warns that the classifier weights are newly initialised, which is expected: that is the new head. Fine-tuning rates for such models are typically small, around `2e-5` to `5e-5`.

            ### Choosing a strategy
            - **Little data, similar domain**: freeze the backbone, train only the head.
            - **Little data, different domain**: keep early layers frozen, fine-tune the later ones carefully.
            - **Lots of data**: fine-tune everything with a low learning rate (train longer if the domain differs a lot).

            ### Gotchas
            - **Preprocessing must match**: a model pretrained on ImageNet-normalised 224x224 inputs gives poor features for unnormalised images. Use the weights' own `transforms()` or tokenizer.
            - **Batch norm in a frozen backbone** still updates its running statistics in `train()` mode, even with `requires_grad=False`. With small or unusual data, put the frozen backbone's batch norm layers in eval mode.
            - An optimiser built before unfreezing does not know about the newly trainable parameters if you passed it only the head; rebuild it or add a parameter group.
            - Licences and data of pretrained models vary; check them before shipping.

            **Use it when** you have limited labelled data or compute, which is most real projects: start from a pretrained model by default.
        """),
        interview=[
            card("What is transfer learning and why does it work?",
                 "Reusing a model pretrained on a large dataset as the starting point for a new task. Its early layers have learned general features (edges, textures, language structure) that transfer well, so you need much less data and training time than starting from random weights.",
                 twists=["Which layers of a pretrained CNN are most task-specific, early or late?"]),
            card("Feature extraction vs fine-tuning: when do you use each?",
                 "Feature extraction freezes the backbone and trains only a new head; use it with little data or a domain close to pretraining. Fine-tuning also updates backbone weights with a low learning rate; use it when you have more data or the domain differs more.",
                 twists=["You have 300 labelled X-ray images and an ImageNet model. Which approach first, and why?"]),
            card("Why use a lower learning rate when fine-tuning?",
                 "The pretrained weights are already good; large updates would overwrite them before the new head is useful, destroying the learned features (catastrophic forgetting). A smaller rate, often 10x lower for the backbone, adjusts them gently.",
                 twists=["What happens if you fine-tune a whole BERT model with `lr=1e-2`?"], trap=True),
            card("How do you freeze layers in PyTorch, and how do you check it worked?",
                 "Set `requires_grad = False` on their parameters (or call `module.requires_grad_(False)`), and give the optimiser only the parameters that still require grad. Check by counting `sum(p.numel() for p in model.parameters() if p.requires_grad)`.",
                 twists=["Does a frozen backbone's batch norm still change in `train()` mode?"]),
        ],
        checks=[
            predict(r"""
                in_features, num_classes = 512, 10
                head = in_features * num_classes + num_classes
                print(head)
            """, ["5130", "5120", "522", "5000"], 0,
                    "A Linear head on 512 features for 10 classes has 5,120 weights and 10 biases. With a frozen backbone, these are the only trainable parameters."),
            concept("You fine-tune a pretrained ImageNet model but feed images scaled to 0-255 without the ImageNet normalisation. What is the likely result?",
                    ["Noticeably worse accuracy, because the backbone sees inputs unlike its training data",
                     "No effect: the new head adapts to any input scale",
                     "A runtime shape error",
                     "Faster convergence"], 0,
                    "Pretrained features assume the original preprocessing. Use the weights' own transforms."),
            review("An AI wrote this to train only a new head on a pretrained ResNet. What's wrong?",
                   r"""
                   model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
                   model.fc = nn.Linear(model.fc.in_features, 5)
                   for p in model.parameters():
                       p.requires_grad = False
                   params = [p for p in model.parameters() if p.requires_grad]
                   optimizer = torch.optim.AdamW(params, lr=1e-3)
                   """,
                   ["Lines 3-4: freezing after replacing the head freezes the new head too, so nothing is trainable",
                    "Line 2: in_features should be 1000",
                    "Line 6: AdamW cannot be used for transfer learning",
                    "Nothing is wrong"], 0,
                   "The loop freezes every parameter, including the new `fc`. The list is empty and the optimiser raises an error. Freeze first, then assign the new head."),
        ],
    ),
]
