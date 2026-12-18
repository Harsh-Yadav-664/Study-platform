from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {"no": 9, "id": "ai-deep", "title": "Deep learning",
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

    # ------------------------------------------------------------------ frameworks
    topic(
        "ai-dl-frameworks", "PyTorch, TensorFlow/Keras and JAX: what to use", "core", 2, 4, 18,
        covers=[
            "what every framework gives you: tensors, autograd, layers, losses, optimisers",
            "tensors: dtype and device; float32 default vs NumPy float64",
            "autograd in one picture: a tape recorded forward, replayed backward",
            "eager vs graph execution; torch.compile, tf.function, jax.jit",
            "PyTorch: research default and widely used in industry",
            "TensorFlow and Keras: Keras's compile/fit API, Keras 3 multi-backend, production and mobile",
            "JAX: NumPy-style, immutable arrays, grad/jit/vmap, TPUs",
            "Hugging Face libraries sit on top of a framework",
            "what a beginner should learn first",
        ],
        hook=hook(
            picture="Frameworks are like UPI apps. Different screens and buttons, but every one of them moves money over the same rails underneath. PyTorch, Keras and JAX all move tensors and gradients the same way; once you know one well, the others are a new layout, not a new subject.",
            remember="Same ideas everywhere: tensors, autograd, layers, a training loop. Learn PyTorch first; the rest transfers.",
        ),
        brief=md(r"""
            - Every framework gives you **tensors** (n-d arrays with a `dtype` and a `device`), **autograd** (record the forward pass, replay it backwards for gradients), and ready-made layers, losses and optimisers.
            - **PyTorch**: the default in research and common in industry. Runs **eagerly**, line by line, like normal Python. Most Hugging Face models are built on it.
            - **Keras** is the high-level API: `compile`, `fit`, `evaluate`. **Keras 3** runs on TensorFlow, JAX or PyTorch. **TensorFlow** still powers many production and mobile deployments.
            - **JAX**: NumPy-style arrays plus function transforms `grad`, `jit` and `vmap`; popular for large-scale research on TPUs.
            - **Graph/compiled mode** traces code once and optimises it: `torch.compile`, `tf.function`, `jax.jit`. Slower first call, faster after.
            - Learn PyTorch first, then pick up Keras or JAX when a job needs it.
            - **Trap:** frameworks default to `float32` while NumPy defaults to `float64`; mixing them gives dtype errors.
        """),
        deep=md(r"""
            ### One idea, three packagings
            Every deep learning framework solves the same two problems. First, do maths on big arrays fast, on a CPU, GPU or TPU. Second, work out the gradient of a loss with respect to millions of weights without you writing a single derivative. The differences are in style: how you write the model, when the code actually runs, and which tools grow around it.

            ### Tensors
            A **tensor** is a NumPy-like array that also knows its **device** (`cpu`, `cuda`, `mps`, a TPU) and its `dtype`. Deep learning defaults to `float32`, half the memory of NumPy's default `float64`, and GPUs are much faster at it. That gap causes a classic bug: `torch.from_numpy(X)` keeps `float64`, the model's weights are `float32`, and the forward pass refuses to mix them. Cast with `.float()`.

            ### Autograd in one picture
            As the forward pass runs, the framework writes every operation onto a **tape**: multiply, add, square. Calling backward reads the tape in reverse, applying the chain rule at each entry, and leaves a gradient on every weight.
            ```python
            import torch
            w = torch.tensor(3.0, requires_grad=True)
            loss = (2 * w - 10) ** 2
            loss.backward()
            print(w.grad)                  # tensor(-16.)
            ```
            JAX does the same thing as a function transform: you give it a function and get back its gradient function.
            ```python
            import jax
            f = lambda w: (2 * w - 10) ** 2
            print(jax.grad(f)(3.0))        # -16.0
            ```

            ### Eager vs graph
            **Eager** execution runs each line as Python reaches it. You can print a tensor mid-forward, use a normal `if`, and step through with a debugger. PyTorch is eager by default, and TensorFlow 2 is too.

            **Graph** (compiled) execution traces the code once into a graph of operations, then optimises it: fusing small operations, planning memory, generating fast kernels. `torch.compile(model)`, `@tf.function` and `jax.jit` all do this. The first call is slow because of the tracing; later calls are faster and give the same results up to tiny floating-point differences. Tracing has a cost in flexibility: inside `jax.jit`, a Python `if` on an array's value fails, because the tracer doesn't know the value yet, so you use `jnp.where` or `jax.lax.cond`.

            ### Who uses what
            - **PyTorch** is where most new research code is published, and it is widely used in industry for training and serving. `nn.Module` plus your own training loop gives full control.
            - **TensorFlow** runs many established production systems, with serving tools and **TensorFlow Lite** (now called LiteRT) for phones and small devices. You usually write TensorFlow models through **Keras**.
            - **Keras** hides the loop behind `fit`. Since Keras 3, the same Keras code can run on a TensorFlow, JAX or PyTorch backend.
            - **JAX** is NumPy with `grad`, `jit` and `vmap` (auto-vectorise a function over a batch). Arrays are immutable (`x = x.at[0].set(1.0)` instead of `x[0] = 1.0`) and functions are expected to be pure. It shines on TPUs and in large research labs.

            The same small classifier in Keras:
            ```python
            import keras
            model = keras.Sequential([
                keras.Input(shape=(20,)),
                keras.layers.Dense(64, activation="relu"),
                keras.layers.Dense(3),
            ])
            model.compile(optimizer="adam",
                          loss=keras.losses.SparseCategoricalCrossentropy(from_logits=True),
                          metrics=["accuracy"])
            model.fit(X_train, y_train, epochs=10, validation_split=0.2)
            ```
            In PyTorch the same model is an `nn.Module` and the loop is yours to write (see the training loop topic).

            ### Hugging Face on top
            **Hugging Face** `transformers` gives you thousands of pretrained models through `from_pretrained`, with `tokenizers`, `datasets` and a `Trainer` that wraps the training loop. It is not a separate framework: it sits on top of one, mainly PyTorch. When a fine-tuning run breaks, you end up debugging PyTorch.

            ### What to learn first
            1. PyTorch: tensors, autograd, `nn.Module`, `DataLoader`, the training loop.
            2. Hugging Face on top of it, for NLP and pretrained models.
            3. Keras when a course, exam lab or team uses TensorFlow; it takes a day once you know the concepts.
            4. JAX if you head into research or TPU work.

            **Use it when** choosing a stack: match the team's framework at work, and default to PyTorch when learning.
        """),
        interview=[
            card("PyTorch or TensorFlow: which would you use, and why?",
                 "For research and most new projects, PyTorch: it is eager and Pythonic, easy to debug, and most new papers and pretrained models ship with PyTorch code. TensorFlow with Keras is a solid choice where a team already has TensorFlow pipelines, serving or mobile deployment. The core ideas are the same, so the choice is mostly about ecosystem and team.",
                 twists=["The team you're interviewing with uses TensorFlow and you've only used PyTorch. How do you answer without bluffing?"]),
            card("How does PyTorch compute gradients?",
                 "Autograd records each operation on tensors that require gradients while the forward pass runs, building a graph on the fly. `backward()` walks that graph in reverse, applying the chain rule, and accumulates results into each parameter's `.grad`. Because the graph is rebuilt every run, normal Python control flow works inside `forward`.",
                 twists=["Why can a PyTorch `forward` contain a Python `if` on a tensor's value, while the same line fails inside `jax.jit`?"]),
            card("What is the difference between eager and graph execution?",
                 "Eager runs each operation immediately, which makes debugging easy. Graph mode traces the code once into a graph of operations, then optimises and compiles it, so it runs faster but is less flexible. `torch.compile`, `tf.function` and `jax.jit` all switch code into graph mode.",
                 twists=["After `torch.compile(model)`, the first batch takes 40 seconds and the rest are faster. Explain.",
                         "Does compiling a model change what it computes?"]),
            card("Is Keras a framework? How does it relate to TensorFlow?",
                 "Keras is a high-level API for building and training models (`Sequential`, `compile`, `fit`). It was bundled into TensorFlow 2 as `tf.keras`, and Keras 3 is multi-backend: the same code can run on TensorFlow, JAX or PyTorch.",
                 twists=["Can you run Keras code on PyTorch? What decides which backend it uses?"], trap=True),
            card("What do JAX's `grad`, `jit` and `vmap` do?",
                 "`grad` turns a function into one that returns its gradient. `jit` compiles a function with XLA for speed. `vmap` vectorises a function written for one example so it runs over a batch without a Python loop. They compose: `jit(vmap(grad(loss)))` is normal JAX.",
                 twists=["What does `vmap` save you from writing by hand?"]),
            card("If Hugging Face can fine-tune a model in ten lines, why learn the PyTorch training loop?",
                 "`Trainer` wraps exactly that loop. When loss goes to `nan`, memory runs out or a custom loss is needed, you have to read and change what happens inside it. Knowing the loop also makes Keras's `fit` and any other wrapper easy to understand.",
                 twists=["Is Hugging Face Transformers a deep learning framework? What does it run on?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                a = np.zeros((1024, 1024))
                print(a.dtype, a.nbytes // 2**20, a.astype(np.float32).nbytes // 2**20)
            """, ["float32 4 4", "float64 8 8", "float64 8 4", "int64 8 4"], 2,
                    "NumPy defaults to `float64`, 8 bytes per value, so a 1024x1024 array is 8 MiB. `float32`, the deep learning default, halves it to 4 MiB. That's why you cast NumPy data with `.float()` before a PyTorch model sees it.",
                    prompt="NumPy's default dtype vs the deep learning default. What does it print (sizes in MiB)?"),
            predict(r"""
                tape = []
                def mul(a, b):
                    tape.append("mul")
                    return a * b
                def add(a, b):
                    tape.append("add")
                    return a + b
                y = add(mul(2.0, 3.0), 4.0)
                print(y, tape, tape[::-1])
            """, ["10.0 ['add', 'mul'] ['mul', 'add']", "10.0 ['mul', 'add'] ['add', 'mul']", "14.0 ['mul', 'add'] ['add', 'mul']", "10.0 ['mul', 'add'] ['mul', 'add']"], 1,
                    "Python evaluates the inner `mul` first, so the tape records `mul` then `add`. Backward reads it in reverse, starting from the last operation, which is how autograd applies the chain rule from the loss inwards.",
                    prompt="A toy autograd tape: operations are recorded as they run, and backward reads them in reverse. What does it print?"),
            scenario(
                "You join a research group whose code is in JAX. To mask out a bad sensor reading you write `x[0] = 0.0` on a `jnp` array and get a `TypeError` saying JAX arrays are immutable. What's the JAX way to do this?",
                ["Wrap the line in `jax.jit` so it becomes allowed",
                 "Write `x.copy()[0] = 0.0`",
                 "Convert to a Python list, edit it and convert back every step",
                 "`x = x.at[0].set(0.0)`, which returns a new array with the change"], 3,
                "JAX arrays can't be changed in place, which keeps functions pure so `grad` and `jit` work. `x.at[i].set(v)` builds the updated array (and under `jit` it is usually done in place for you). A copy is still a JAX array, so assigning into it fails the same way.",
            ),
            fill(
                "A Keras model for 10 classes. The labels are integer class ids like `[3, 0, 7]`, not one-hot, and the last layer is `Dense(10, activation=\"softmax\")`. Fill the loss.",
                r"""
                model.compile(optimizer="adam",
                              loss=____,
                              metrics=["accuracy"])
                """,
                ['"binary_crossentropy"', '"categorical_crossentropy"', '"sparse_categorical_crossentropy"', '"mean_squared_error"'], 2,
                "The `sparse_` version takes integer labels; plain `categorical_crossentropy` expects one-hot vectors and fails on shape. Binary cross-entropy is for yes/no or multi-label outputs.",
            ),
            order(
                "Arrange the Keras workflow for a 3-class classifier on 20 features.",
                ["import keras",
                 "model = keras.Sequential([keras.Input(shape=(20,)), keras.layers.Dense(64, activation=\"relu\"), keras.layers.Dense(3, activation=\"softmax\")])",
                 "model.compile(optimizer=\"adam\", loss=\"sparse_categorical_crossentropy\", metrics=[\"accuracy\"])",
                 "model.fit(X_train, y_train, epochs=10, validation_split=0.2)",
                 "print(model.evaluate(X_test, y_test))"],
                "Build the layers, then `compile` attaches the optimiser, loss and metrics, then `fit` trains, and only then does `evaluate` on held-out data mean anything. `fit` before `compile` raises an error.",
            ),
            review(
                "An AI wrote this to run features saved from a pandas pipeline through a PyTorch layer. What's wrong?",
                r"""
                import numpy as np
                import torch
                X = np.load("features.npy")            # float64, shape (5000, 20)
                layer = torch.nn.Linear(20, 3)
                xb = torch.from_numpy(X[:32])
                out = layer(xb)
                """,
                ["Line 5: `from_numpy` copies the data, doubling memory use",
                 "Line 5: `from_numpy` keeps float64, but the layer's weights are float32, so line 6 raises a dtype error; add `.float()`",
                 "Line 4: `Linear` needs the batch size as an argument",
                 "Nothing is wrong"], 1,
                "The tensor inherits NumPy's `float64`; PyTorch layers default to `float32` and won't mix them. `from_numpy` shares memory with the array rather than copying it.",
            ),
            concept("You wrap a model with `torch.compile(model)`. The first batch takes about 40 seconds; later batches run 30% faster. What explains this?",
                    ["The first call switches the model to eval mode, which is slow once",
                     "PyTorch downloads optimised weights on the first call",
                     "The first call traces the Python code into a graph and generates optimised kernels; later calls reuse them",
                     "The first batch is trained at a higher learning rate"], 2,
                    "Compilation happens lazily on the first call, so its cost lands there. It doesn't change the model's mode or weights, only how the same maths is executed."),
            scenario(
                "A teammate says: 'We use Hugging Face transformers, so we don't need PyTorch or to understand tensors.' Is that right?",
                ["Yes, Hugging Face replaces the framework",
                 "No. Hugging Face models run on a framework (usually PyTorch). You still handle tensors, devices, dtypes and training loops when anything goes beyond the defaults",
                 "Yes, as long as you only use the pipeline API in production",
                 "No, because Hugging Face only works with JAX"], 1,
                "Hugging Face libraries are a layer on top: model code, tokenisers, a trainer. The tensors and gradients underneath are the framework's. Shape errors, GPU memory and fine-tuning all need that knowledge.",
            ),
            scenario(
                "A final-year student asks which deep learning framework to learn first for placements and projects. What's sound advice?",
                ["Learn all three at once to look versatile",
                 "Start with one, usually PyTorch (Keras is also fine), and learn tensors, autograd and the training loop well; the ideas transfer",
                 "Skip frameworks and learn only Hugging Face",
                 "Learn JAX first because it's the newest"], 1,
                "The core ideas (tensors, autograd, layers, losses, optimisers) are the same in every framework. One learned deeply makes the others quick to pick up. Hugging Face sits on top and doesn't replace the basics.",
            ),
            predict(
                """
                import numpy as np
                print(np.array([1, 2, 3]).dtype, np.array([1.0]).dtype, np.array([1.0]).astype(np.float32).itemsize)
                """, ["int64 float64 4", "int32 float32 4", "int64 float32 8", "int64 float64 8"], 0,
                "NumPy defaults to 64-bit numbers, while deep learning frameworks default to float32, 4 bytes each. Converting a pandas or NumPy array to float32 before training halves memory and avoids dtype mismatch errors.",
            ),
            concept("You put `print(\"step\")` inside a function decorated with `jax.jit` (or `tf.function`) and call it 100 times with same-shaped inputs. How many times does `step` print?",
                    ["100, once per call",
                     "Once, when the function is traced and compiled; later calls run the compiled graph",
                     "Never, printing is disabled inside frameworks",
                     "Twice, once per backend"], 1,
                    "Graph compilation runs the Python code once to trace it, and then reuses the compiled graph. Python side effects like print only happen at trace time. That's a classic surprise when moving from eager mode."),
        ],
        docs="https://docs.pytorch.org/docs/stable/notes/autograd.html",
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

    # ------------------------------------------------------------------ vision tasks
    topic(
        "ai-dl-vision-tasks", "Computer vision tasks: classification, detection, segmentation", "interview", 2, 5, 24,
        covers=[
            "classification vs detection vs segmentation: what each outputs",
            "bounding box formats: corners vs centre/width/height",
            "IoU: formula, matching predictions to ground truth, mAP thresholds",
            "two-stage (Faster R-CNN) vs one-stage (YOLO, SSD) detectors; the single-shot grid idea",
            "non-max suppression",
            "semantic vs instance vs panoptic segmentation; U-Net encoder-decoder",
            "vision transformers: image patches as tokens",
            "data augmentation must move boxes and masks with the image",
            "pretrained backbones and fine-tuning a detector",
        ],
        hook=hook(
            picture="Show a photo of a cricket ground to three people. One says 'cricket match' (classification). One draws a rectangle round each player and labels it (detection). One colours every pixel: grass green, pitch brown, players red, and if asked, each player a different red (segmentation).",
            remember="Classify: what. Detect: what and where, as boxes. Segment: which pixels. IoU scores the overlap, NMS removes duplicates.",
        ),
        brief=md(r"""
            - **Classification**: one label per image. **Detection**: a box plus a label for every object. **Segmentation**: a label for every pixel.
            - Boxes are corners `(x1, y1, x2, y2)` or centre plus size `(cx, cy, w, h)`; check your dataset's format.
            - **IoU** = overlap area / union area, from 0 to 1. A detection usually counts as correct at IoU ≥ 0.5; COCO's mAP averages over thresholds from 0.5 to 0.95.
            - **Two-stage** detectors (Faster R-CNN) propose regions, then classify them. **One-stage** detectors (YOLO, SSD) predict boxes and classes in a single pass: faster.
            - **Non-max suppression (NMS)** keeps the best-scoring box and drops others that overlap it above an IoU threshold.
            - **Semantic** segmentation labels pixels by class; **instance** segmentation also separates each object.
            - **Vision transformers** cut the image into patches and treat each patch as a token.
            - **Trap:** flipping or cropping a detection image without moving its boxes teaches the model wrong answers.
        """),
        deep=md(r"""
            ### Three questions about one image
            Classification asks "what is in this photo?" and returns one label. Detection asks "what is where?" and returns a list of boxes, each with a class and a confidence score. Segmentation asks "which pixels belong to what?" and returns a label map the same size as the image. Each step costs more labelling effort, so pick the cheapest task that answers the real question: counting cars needs detection, measuring a tumour's area needs segmentation.

            ### Boxes and IoU
            A box is four numbers. Pascal VOC style uses corners `(x1, y1, x2, y2)`; COCO stores `(x, y, w, h)` from the top-left corner; YOLO label files use the centre `(cx, cy, w, h)` scaled to 0-1. Mixing formats silently ruins training, so convert once and check by drawing a few boxes.

            **Intersection over Union** measures how well two boxes agree:
            ```python
            def iou(a, b):
                x1, y1 = max(a[0], b[0]), max(a[1], b[1])
                x2, y2 = min(a[2], b[2]), min(a[3], b[3])
                inter = max(0, x2 - x1) * max(0, y2 - y1)   # 0 if they don't overlap
                area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
                return inter / (area(a) + area(b) - inter)

            iou((0, 0, 10, 10), (5, 0, 15, 10))   # 50 / 150 = 0.333
            ```
            IoU decides whether a prediction matches a ground-truth box (true positive at IoU ≥ 0.5, say). From those matches you get precision and recall, and **AP** is the area under the precision-recall curve for one class. **mAP** averages AP over classes; "mAP@0.5" uses one threshold, while COCO's main metric averages over 0.5, 0.55, ..., 0.95, so it rewards tight boxes.

            ### Two-stage and one-stage detectors
            **Two-stage** detectors like Faster R-CNN first propose a few hundred regions likely to contain something, then classify and refine each. Accurate, slower.

            **One-stage** detectors like YOLO and SSD skip the proposal step. The YOLO idea: lay a grid over the image; every grid cell predicts a few boxes (position and size), an objectness score and class scores, all in one forward pass of one network. Some versions start from preset "anchor" box shapes; recent YOLO versions predict boxes directly (anchor-free). One pass is why YOLO runs in real time on video.

            ### Non-max suppression
            A detector fires several overlapping boxes on the same object. NMS cleans up, usually per class:
            1. Sort boxes by score.
            2. Keep the top box.
            3. Remove every remaining box whose IoU with it is above a threshold (often 0.45-0.5).
            4. Repeat with what is left.

            Threshold too low and two people standing close become one detection; too high and duplicates survive.

            ### Segmentation
            - **Semantic**: every pixel gets a class (road, car, person). Two touching cars are one "car" blob.
            - **Instance**: each object gets its own mask (car 1, car 2). Mask R-CNN adds a mask branch to a two-stage detector.
            - **Panoptic**: both, covering "stuff" like sky and road plus countable "things".

            The classic semantic segmentation network is **U-Net**: an encoder shrinks the image into rich features, a decoder upsamples back to full size, and skip connections pass fine detail across. The output has one logit per class per pixel, `(N, C, H, W)`, trained with per-pixel cross-entropy (often plus Dice loss when the object is tiny).

            ### Vision transformers
            A **ViT** cuts the image into fixed patches (16x16 pixels is common), flattens each patch, projects it to a vector and adds a position embedding. The patches are now tokens, and a standard transformer encoder attends between them. ViTs have less built-in bias than CNNs (no assumption that nearby pixels matter most), so they need large-scale pretraining to shine; with it, they match or beat CNNs and serve as backbones for detection and segmentation too.

            ### Augmentation and transfer
            Geometric augmentations (flip, crop, rotate, scale) must be applied to the boxes and masks too; colour changes need no label change. For a horizontal flip of an image `W` pixels wide, `x1' = W - x2` and `x2' = W - x1`. `torchvision.transforms.v2` can transform images, boxes and masks together.

            You almost never train a detector from scratch: start from a model pretrained on COCO and fine-tune it on your classes (see transfer learning).

            **Use it when** turning a vision problem into a model: decide the output (label, boxes or masks) first, then pick the architecture and metric that match.
        """),
        interview=[
            card("What is IoU and where is it used in object detection?",
                 "Intersection over Union is the overlap area of two boxes divided by the area of their union, from 0 (no overlap) to 1 (identical). It decides whether a predicted box matches a ground-truth box during evaluation and training, and it drives non-max suppression.",
                 twists=["Two boxes don't overlap at all. What is their IoU, and what bug in an IoU function makes it come out positive?"]),
            card("Explain non-max suppression.",
                 "Sort the detections by confidence, keep the highest, discard every other box that overlaps it with IoU above a threshold, and repeat on what remains, usually per class. It turns many overlapping boxes on one object into one.",
                 twists=["In a crowded railway platform photo, what goes wrong if the NMS threshold is too low? Too high?"], trap=True),
            card("One-stage vs two-stage detectors: what's the difference?",
                 "Two-stage detectors (Faster R-CNN) first propose candidate regions, then classify and refine each one: accurate but slower. One-stage detectors (YOLO, SSD) predict boxes and classes for a dense grid in a single forward pass: much faster, which suits real-time video.",
                 twists=["Why is YOLO called 'You Only Look Once'?"]),
            card("Semantic vs instance segmentation?",
                 "Semantic segmentation assigns a class to every pixel but doesn't separate objects of the same class. Instance segmentation gives each object its own mask, so two touching people are two separate masks. Panoptic segmentation combines both.",
                 twists=["A system must count pedestrians crossing a road. Is semantic segmentation enough? Why not?"]),
            card("How does a vision transformer turn an image into tokens?",
                 "It splits the image into fixed-size patches (say 16x16), flattens and linearly projects each patch into an embedding, adds position embeddings (and often a class token), then runs a transformer encoder over the patch tokens.",
                 twists=["Why do ViTs usually need more data or pretraining than CNNs to do well?",
                         "How many patch tokens does a 224x224 image give with 16x16 patches?"]),
            card("What extra care does data augmentation need in detection and segmentation?",
                 "Every geometric transform applied to the image must be applied to the labels: boxes for detection, masks for segmentation. Colour and brightness changes leave labels unchanged. Crops can also cut boxes partly or fully out of frame, which must be clipped or dropped.",
                 twists=["You rotate training images by 90 degrees but leave the box coordinates as they were. What does the model learn?"]),
        ],
        checks=[
            predict(r"""
                def iou(a, b):
                    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
                    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
                    inter = max(0, x2 - x1) * max(0, y2 - y1)
                    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
                    return inter / (area(a) + area(b) - inter)
                pred, truth = (50, 50, 150, 150), (100, 100, 200, 200)
                print(round(iou(pred, truth), 3), iou(pred, (200, 200, 260, 260)))
            """, ["0.25 0.0", "0.143 0.0", "0.5 0.0", "0.167 0.0"], 1,
                    "The overlap is 50x50 = 2,500; the union is 10,000 + 10,000 - 2,500 = 17,500, so IoU is 0.143. A box shifted halfway in both directions overlaps far less than half. Disjoint boxes give 0.",
                    prompt="IoU of a predicted box against the ground truth, and against a far-away box. What does it print?"),
            review(
                "An AI wrote this IoU function for a helmet detector's evaluation script. Some predictions on empty road get matched to helmets. Why?",
                r"""
                def iou(a, b):
                    w = min(a[2], b[2]) - max(a[0], b[0])
                    h = min(a[3], b[3]) - max(a[1], b[1])
                    inter = w * h
                    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
                    return inter / union
                """,
                ["Line 5: the union should add the areas without subtracting the intersection",
                 "Line 6: integer division is needed here",
                 "Line 4: when boxes are apart in both directions, `w` and `h` are both negative and their product is positive; clamp each with `max(0, ...)`",
                 "Nothing is wrong"], 2,
                "For boxes separated diagonally, both widths go negative and multiply to a positive 'overlap', so far-apart boxes look like matches. Clamp `w` and `h` at zero. Subtracting the intersection in the union is correct.",
            ),
            fill(
                "Augmenting a detection dataset with a horizontal flip of a 640-pixel-wide image. Fill in the new `x1` so the box still covers the same object.",
                r"""
                W = 640
                x1, y1, x2, y2 = 100, 50, 220, 300
                flipped = (____, y1, W - x1, y2)
                print(flipped)
                """,
                ["W - x1", "x1", "W - x2", "W - x2 - x1"], 2,
                "After a flip the right edge becomes the left edge: the new left is `W - x2 = 420` and the new right is `W - x1 = 540`. Using `W - x1` for both gives a zero-width box.",
                expect="(420, 50, 540, 300)",
            ),
            order(
                "Boxes 0-3 come with scores and their pairwise IoUs. Arrange the lines to run non-max suppression with threshold 0.5.",
                ["scores, overlap = [0.9, 0.75, 0.6, 0.3], {(0, 1): 0.7, (0, 2): 0.1, (0, 3): 0.05, (1, 2): 0.2, (1, 3): 0.1, (2, 3): 0.8}",
                 "keep, order = [], sorted(range(4), key=lambda i: -scores[i])",
                 "while order:",
                 "    best = order.pop(0)",
                 "    keep, order = keep + [best], [i for i in order if overlap[min(i, best), max(i, best)] < 0.5]",
                 "print(keep)"],
                "Box 0 has the top score and suppresses box 1 (IoU 0.7). Of the rest, box 2 is best and suppresses box 3 (IoU 0.8). Two objects remain: `[0, 2]`.",
                expect="[0, 2]",
            ),
            scenario(
                "A traffic camera system counts vehicles at a busy junction. When two cars wait bumper to bumper in the same lane, it often counts one. Raw detector outputs before post-processing show a separate, confident box on each car. What's the most likely cause?",
                ["The NMS IoU threshold is too low, so the second car's box overlaps the first enough to be suppressed; raise it or tune it on crowded scenes",
                 "The model needs a segmentation head to count cars",
                 "The confidence threshold is too high",
                 "Cars are too similar for a CNN to separate"], 0,
                "The detector already found both cars; post-processing removed one. Neighbouring boxes overlap, and a strict NMS threshold treats them as duplicates. A too-high confidence threshold would drop low-scoring boxes, but both boxes here are confident.",
            ),
            concept("A hospital wants to measure the exact area of each separate lesion on a skin photo, where several lesions may touch. Which task fits?",
                    ["Image classification",
                     "Semantic segmentation",
                     "Object detection with boxes",
                     "Instance segmentation"], 3,
                    "Area needs pixel masks, and touching lesions must be told apart, which is instance segmentation. Semantic segmentation would merge touching lesions into one blob; boxes overestimate area."),
            predict(r"""
                for size, patch in [(224, 32), (384, 16)]:
                    n = (size // patch) ** 2
                    print(n, patch * patch * 3)
            """, ["7 3072\n24 768", "49 1024\n576 256", "49 3072\n576 768", "196 3072\n1152 768"], 2,
                    "A 224x224 image cut into 32x32 patches is a 7x7 grid, 49 tokens, each 32*32*3 = 3,072 raw values. At 384 with 16x16 patches it's a 24x24 grid, 576 tokens of 768 values. Token count grows with the square of the image side.",
                    prompt="Patch tokens a vision transformer makes, and raw values per RGB patch. What does it print?"),
            scenario(
                "A city wants to count two-wheeler riders without helmets at a junction camera and send a cropped image of each. Which task fits?",
                ["Image classification: helmet or no helmet per frame",
                 "Object detection: a box and label for each rider, so you can count and crop them",
                 "Semantic segmentation of every pixel as road or not road",
                 "Image captioning"], 1,
                "Classification gives one label per image, which can't count riders or say where they are. Detection outputs a box per object, which gives counts and crops. Segmentation is more detail than needed.",
            ),
            scenario(
                "Your detector trains well, but the evaluation script reports mAP near zero. The model outputs boxes as (centre x, centre y, width, height); the script expects (x1, y1, x2, y2). What happened?",
                ["The model is overfitting",
                 "The box formats don't match, so IoUs are computed on wrong boxes; convert to corners before evaluating",
                 "mAP only works for two-stage detectors",
                 "The IoU threshold is too high"], 1,
                "Treating width and height as corner coordinates gives boxes in the wrong place, so almost nothing overlaps its ground truth. Convert formats in one place and test it with a box you can check by hand.",
            ),
            predict(
                """
                cx, cy, w, h = 50, 40, 20, 10
                print((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
                """, ["(40.0, 35.0, 60.0, 45.0)", "(50, 40, 70, 50)", "(40.0, 30.0, 60.0, 50.0)", "(30.0, 35.0, 70.0, 45.0)"], 0,
                "Corners are the centre minus and plus half the size: 50 ± 10 across, 40 ± 5 down. Using the full width instead of half is the usual slip.",
            ),
            concept("A detector scores mAP@0.5 = 0.82 but mAP@0.5:0.95 = 0.41. What does that tell you?",
                    ["The model misses most objects",
                     "It finds most objects, but its boxes are loose; they overlap enough for IoU 0.5 but not for stricter thresholds",
                     "The two numbers should be equal; the evaluation is broken",
                     "It has too many false positives at low confidence"], 1,
                    "mAP@0.5:0.95 averages over IoU thresholds up to 0.95, so it rewards tight boxes. A big drop from the 0.5 score means localisation is the weak point, not finding objects."),
        ],
        docs="https://docs.pytorch.org/vision/stable/ops.html",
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

    # ------------------------------------------------------------------ generative models
    topic(
        "ai-dl-generative", "Generative models: autoencoders, VAEs, GANs and diffusion", "interview", 2, 5, 25,
        covers=[
            "discriminative vs generative models",
            "autoencoder: encoder, latent bottleneck, decoder, reconstruction loss",
            "autoencoder uses: compression, denoising, anomaly detection",
            "why a plain autoencoder is a poor generator",
            "VAE: mean and variance, reparameterisation trick, reconstruction + KL loss",
            "GAN: generator vs discriminator game, alternating updates, mode collapse, instability",
            "diffusion: forward noising, learning to predict noise, iterative denoising",
            "latent diffusion and text conditioning",
            "where each family is used today",
        ],
        hook=hook(
            picture="Diffusion is restoring a photo that someone kept photocopying until it became pure static. You learn to undo one photocopy at a time. Once you can do that reliably, you can start from fresh static and, step by step, 'restore' a photo that never existed.",
            remember="Autoencoders compress, VAEs make the compressed space sample-able, GANs win by fooling a critic, diffusion learns to remove noise.",
        ),
        brief=md(r"""
            - **Discriminative** models separate classes (spam or not). **Generative** models learn what the data looks like, so they can make new samples.
            - **Autoencoder**: an **encoder** squeezes the input into a small **latent** vector, a **decoder** rebuilds it, trained on reconstruction error. Good for denoising and anomaly detection.
            - **VAE**: the encoder outputs a mean and a variance; you sample `z = mu + sigma * eps` (the **reparameterisation trick**). A **KL** term pulls the latents toward `N(0, 1)`, so random `z` decode into sensible outputs.
            - **GAN**: a **generator** turns noise into fakes; a **discriminator** tries to spot them. They train against each other. Sharp outputs, unstable training, risk of **mode collapse**.
            - **Diffusion**: add noise to data in many small steps, train a network to predict that noise, then generate by denoising pure noise step by step. Most image generators work this way.
            - **Trap:** a plain autoencoder isn't a generator: random latent vectors usually decode to garbage.
        """),
        deep=md(r"""
            ### Telling apart vs making new
            A spam filter only needs to know which side of a line an email falls on. That is a **discriminative** model. A **generative** model has to learn the data itself well enough to produce new examples: a face that has never existed, a fresh product photo, a sentence. LLMs are generative too (they predict the next token; see the LLM stages). This topic covers the families used for images and other continuous data.

            ### Autoencoders
            An **autoencoder** is two networks with a narrow pipe between them:
            ```python
            encoder = nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 16))
            decoder = nn.Sequential(nn.Linear(16, 128), nn.ReLU(), nn.Linear(128, 784))
            x_hat = decoder(encoder(x))
            loss = F.mse_loss(x_hat, x)
            ```
            The 16-number **latent** vector is a bottleneck, so the network must keep only what matters to rebuild the input. Uses:
            - **Compression and features**: the latent vector is a compact description.
            - **Denoising**: feed a noisy input, train against the clean one.
            - **Anomaly detection**: train only on normal data (healthy machine vibrations, genuine transactions). Inputs that reconstruct badly are unusual.

            Why not generate by decoding random latent vectors? Nothing forces the latent space to be filled evenly. Training images land in scattered clusters with gaps between them, and a random point usually lands in a gap the decoder has never seen.

            ### Variational autoencoders
            A **VAE** fixes the gaps. The encoder outputs a mean `mu` and a log-variance for each latent dimension, and the decoder gets a *sample* from that distribution:
            ```python
            mu, log_var = encoder(x)
            eps = torch.randn_like(mu)
            z = mu + torch.exp(0.5 * log_var) * eps    # reparameterisation trick
            x_hat = decoder(z)
            ```
            Sampling directly would block gradients, since you can't differentiate "draw a random number". Writing the sample as `mu + sigma * eps`, with the randomness in `eps`, lets gradients flow into `mu` and `sigma`.

            The loss has two parts: **reconstruction** (rebuild the input) plus **KL divergence** pulling each latent distribution toward a standard normal. For one dimension, `KL = 0.5 * (mu^2 + sigma^2 - 1 - log(sigma^2))`. That pull packs the latents into one smooth cloud around zero, so to generate you sample `z ~ N(0, 1)` and decode. Too little KL weight and it behaves like a plain autoencoder; too much and the latents carry no information. VAE images tend to be blurry, because a pixel-wise reconstruction loss rewards averaging plausible outputs.

            ### GANs
            A **GAN** is a forger and an inspector. The **generator** `G` maps random noise to a fake sample. The **discriminator** `D` outputs the probability that a sample is real. Training alternates:
            1. Update `D` to label real samples 1 and `G`'s fakes 0 (with the fakes detached, so `G` isn't changed here).
            2. Update `G` so that `D` labels its fakes 1. Gradients flow through `D` into `G`.

            When it works, the results are sharp and generation is one fast forward pass. But it is a two-player game, not a single loss going down:
            - **Mode collapse**: `G` finds a few outputs that fool `D` and produces only those, losing variety.
            - **Instability**: losses oscillate; if `D` wins too easily, `G` gets almost no useful gradient.

            ### Diffusion models
            The **forward process** is fixed, no learning: add a little Gaussian noise to an image, again and again, until after `T` steps (often 1,000) it is pure static. Any noisy version can be made in one jump:
            ```
            x_t = sqrt(a_bar_t) * x_0 + sqrt(1 - a_bar_t) * noise
            ```
            where `a_bar_t` falls from 1 toward 0 as `t` grows. **Training**: take a real image, pick a random `t`, add noise, and train a network (a U-Net or a transformer) to predict the noise that was added, with MSE. **Generation**: start from pure noise and repeatedly subtract the predicted noise, a little at a time, for tens to hundreds of steps.

            Two ideas made diffusion practical. **Latent diffusion** (Stable Diffusion) runs the process in a VAE's compressed latent space instead of on full-size pixels, which is far cheaper. **Conditioning** feeds a text embedding into the denoiser, so the prompt steers each step. The cost is speed: many network calls per image, which newer samplers and distilled models cut down.

            ### Where each is used today
            - **Diffusion**: text-to-image, image editing, video and audio generation.
            - **GANs**: fast, single-pass jobs such as super-resolution and face generation, and as an extra "realism" loss inside other models.
            - **VAEs**: the compressor inside latent diffusion; smooth latent spaces for science and design.
            - **Autoencoders**: anomaly detection, denoising, compact features.

            **Use it when** you need new samples rather than labels, or a model of what "normal" looks like.
        """),
        interview=[
            card("What's the difference between a discriminative and a generative model?",
                 "A discriminative model learns the boundary between classes, `p(y | x)`, to label inputs. A generative model learns the distribution of the data itself, so it can produce new samples (and often score how likely an input is).",
                 twists=["Is a spam classifier generative? Is an LLM? Explain each in a sentence."]),
            card("How is a VAE different from a plain autoencoder?",
                 "A plain autoencoder maps each input to one latent point and only learns to reconstruct. A VAE's encoder outputs a distribution (mean and variance), the decoder sees a sample from it, and a KL term pulls all latents toward a standard normal. That makes the latent space smooth and filled, so decoding random `z ~ N(0, 1)` gives sensible new samples.",
                 twists=["What happens if you set the KL weight to zero? To something huge?",
                         "Why are VAE samples often blurry?"]),
            card("What is the reparameterisation trick and why is it needed?",
                 "Sampling `z` from `N(mu, sigma^2)` isn't differentiable with respect to `mu` and `sigma`. Writing `z = mu + sigma * eps`, with `eps` drawn from `N(0, 1)`, moves the randomness into `eps`, so gradients flow through `mu` and `sigma` to the encoder.",
                 twists=["Why can't backprop go through `z = np.random.normal(mu, sigma)` directly?"], trap=True),
            card("How does a GAN train, and what is mode collapse?",
                 "A generator turns noise into fakes and a discriminator classifies real vs fake; they are updated in turns, the generator trying to make the discriminator call its fakes real. Mode collapse is when the generator settles on a few outputs that fool the discriminator and stops producing variety.",
                 twists=["The discriminator reaches 100% accuracy early in training. Why is that bad news for the generator?"]),
            card("Explain diffusion models in plain words.",
                 "Gradually add Gaussian noise to real images until they are pure noise; train a network to predict the noise added at any step. To generate, start from random noise and repeatedly remove the predicted noise, step by step, until an image appears. Text conditioning steers each step toward the prompt.",
                 twists=["Why is diffusion sampling slower than a GAN, and what does latent diffusion change?",
                         "During training, does the model run all 1,000 noising steps for each image?"]),
            card("Which generative approach would you pick for anomaly detection on factory sensor data, and why?",
                 "An autoencoder (or VAE) trained only on normal data: it reconstructs normal patterns well and unusual ones badly, so reconstruction error becomes the anomaly score. No labelled failures are needed, which suits factories where failures are rare.",
                 twists=["Why train the autoencoder on normal data only, not on everything you have?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                w = np.array([0.6, 0.8])      # the single latent direction it learned
                def reconstruct(x):
                    z = x @ w                 # encode: 2 numbers -> 1
                    return z * w              # decode: 1 number -> 2
                for x in [np.array([3.0, 4.0]), np.array([4.0, -3.0])]:
                    print(round(float(((x - reconstruct(x)) ** 2).sum()), 2))
            """, ["0.0\n0.0", "25.0\n0.0", "0.0\n25.0", "5.0\n0.0"], 2,
                    "A tiny linear autoencoder that learned 'normal readings lie along [0.6, 0.8]'. The first reading is on that line and rebuilds perfectly; the second is at right angles to it, encodes to 0 and loses everything, so its error is 25. High reconstruction error flags an anomaly.",
                    prompt="A one-number autoencoder trained on normal sensor readings. What reconstruction errors does it print?"),
            predict(r"""
                import numpy as np
                mu, log_var = 2.0, np.log(4.0)
                sigma = np.exp(0.5 * log_var)
                eps = np.array([-1.0, 0.0, 0.5])
                z = mu + sigma * eps
                kl = 0.5 * (mu ** 2 + sigma ** 2 - 1 - log_var)
                print(z.tolist(), round(float(kl), 3))
            """, ["[1.0, 2.0, 2.5] 2.807", "[0.0, 2.0, 3.0] 0.0", "[-2.0, 0.0, 1.0] 2.807", "[0.0, 2.0, 3.0] 2.807"], 3,
                    "`log_var = ln 4` means variance 4, so `sigma = 2` and `z = 2 + 2 * eps`. The KL is not zero because this latent sits away from `N(0, 1)` (mean 2, variance 4); it is zero only when `mu = 0` and `sigma = 1`.",
                    prompt="A VAE latent with mean 2 and log-variance ln(4), sampled with three fixed `eps` values. What does it print?"),
            scenario(
                "A startup trains a GAN to create synthetic number-plate images to train a plate reader. After a day, the generator's outputs all look like the same white plate with nearly the same characters, whatever noise vector goes in. The discriminator's loss swings up and down. What is happening?",
                ["Mode collapse: the generator found a few outputs that fool the discriminator and lost variety",
                 "The discriminator has overfitted, so the generator is perfect",
                 "The noise vector is too large; use a single number instead",
                 "This is expected; GANs always converge to one best image"], 0,
                "Ignoring the noise input and producing near-identical samples is the textbook sign of mode collapse. A model that ignores its noise is not 'perfect': real plates vary, and a reader trained on these would fail on them.",
            ),
            fill(
                "Diffusion's forward process jumps straight to step `t`. With `a_bar = 0.64`, fill in the noise scale so the result keeps unit variance.",
                r"""
                import numpy as np
                x0 = np.array([1.0, -1.0])
                noise = np.array([0.5, 0.5])
                a_bar = 0.64
                x_t = np.sqrt(a_bar) * x0 + ____ * noise
                print(np.round(x_t, 2).tolist())
                """,
                ["np.sqrt(a_bar)", "(1 - a_bar)", "a_bar", "np.sqrt(1 - a_bar)"], 3,
                "The signal is scaled by `sqrt(a_bar) = 0.8` and the noise by `sqrt(1 - a_bar) = 0.6`; since `0.8^2 + 0.6^2 = 1`, the total variance stays 1. Using `1 - a_bar` without the square root adds too little noise.",
                expect="[1.1, -0.5]",
            ),
            order(
                "Arrange the lines for a toy diffusion sampler: start from noise and remove the denoiser's predicted noise three times.",
                ["import numpy as np",
                 "x = np.array([8.0])",
                 "for t in range(3):",
                 "    predicted_noise = x / 2",
                 "    x = x - predicted_noise",
                 "print(x.tolist())"],
                "Generation starts from pure noise and repeats one move: predict the noise in the current sample, subtract it. Here the toy denoiser halves the sample each step, 8 to 4 to 2 to 1. A real denoiser is a trained network that also takes `t`.",
                expect="[1.0]",
            ),
            review(
                "An AI wrote this GAN training loop. The discriminator learns, but the generator's samples never improve. What's wrong?",
                r"""
                for real in loader:
                    z = torch.randn(real.size(0), 100)
                    fake = G(z).detach()
                    d_loss = bce(D(real), ones) + bce(D(fake), zeros)
                    opt_d.zero_grad(); d_loss.backward(); opt_d.step()
                    g_loss = bce(D(fake), ones)
                    opt_g.zero_grad(); g_loss.backward(); opt_g.step()
                """,
                ["Line 4: real and fake losses must be multiplied, not added",
                 "Line 3: `fake` is detached once and reused for `g_loss`, so no gradient ever reaches `G`; detach only in the discriminator step",
                 "Line 6: the generator should use `zeros` as its target",
                 "Nothing is wrong"], 1,
                "Detaching for the discriminator step is right, but `g_loss` needs `D(G(z))` with the graph through `G` intact. Here `G`'s gradients stay `None`, so `opt_g.step()` does nothing. The generator's target is 'real' (ones): it wants `D` fooled.",
            ),
            concept("Why can't you make new faces by feeding random vectors into a plain autoencoder's decoder?",
                    ["The decoder only accepts vectors produced by the encoder's exact weights",
                     "Nothing organises the latent space, so training images sit in scattered clusters and random points fall into gaps the decoder never learned",
                     "Autoencoders can only reconstruct grayscale images",
                     "The decoder's output is always identical to its input"], 1,
                    "Reconstruction loss only cares about the points the encoder actually produces. A VAE's KL term packs latents into a smooth cloud around zero, which is what makes random sampling work."),
            scenario(
                "A furniture shop wants new product-style images from text like 'teak study table in a sunlit room'. Which model family fits best today?",
                ["A plain autoencoder trained on product photos",
                 "A text-conditioned latent diffusion model",
                 "A logistic regression classifier",
                 "A GAN with no text input"], 1,
                "Latent diffusion denoises in a compressed space and is guided by a text encoder, which is how text-to-image systems work. A plain autoencoder can't generate good new images, and an unconditioned GAN can't follow a prompt.",
            ),
            scenario(
                "Interviewer: 'Your spam filter outputs P(spam | email). Is it a generative model?'",
                ["Yes, any model that outputs a probability is generative",
                 "No. It's discriminative: it models the label given the input. A generative model learns the data itself, P(x), so it can create new emails",
                 "Yes, because spam filters are trained on generated data",
                 "No, because it uses a neural network"], 1,
                "Discriminative models draw a boundary between classes. Generative models learn what the data looks like, which is what lets them sample new examples. Outputting a probability doesn't make a model generative.",
            ),
            predict(
                """
                import math
                def kl(mu, var):
                    return 0.5 * (mu ** 2 + var - 1 - math.log(var))
                print(kl(0.0, 1.0), kl(1.0, 1.0))
                """, ["0.0 0.5", "0.5 0.0", "0.0 1.0", "1.0 0.5"], 0,
                "This is a VAE's KL term for one latent number against a standard normal. A latent with mean 0 and variance 1 costs nothing; moving the mean to 1 costs 0.5. The KL term keeps latents close to the prior, so sampling from it gives sensible outputs.",
            ),
            fill(
                "A diffusion model predicted the noise `eps` in `x_t`. Fill the blank to recover the clean estimate `x0_hat`.",
                """
                import numpy as np
                a_bar = 0.64
                x0 = np.array([1.0, -1.0])
                eps = np.array([0.5, 0.5])
                x_t = np.sqrt(a_bar) * x0 + np.sqrt(1 - a_bar) * eps
                x0_hat = (x_t - np.sqrt(1 - a_bar) * eps) / ____
                print(np.round(x0_hat, 3).tolist())
                """,
                ["np.sqrt(a_bar)", "a_bar", "np.sqrt(1 - a_bar)"], 0,
                "Noising scaled x0 by sqrt(a_bar) and added scaled noise. Undoing it means removing the noise part and dividing by the same sqrt(a_bar). Dividing by a_bar itself over-scales the result.",
                expect="[1.0, -1.0]",
            ),
        ],
        docs="https://keras.io/examples/generative/",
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
