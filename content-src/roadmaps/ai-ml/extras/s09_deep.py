from lib import concept, fill, hook, order, predict, review, scenario

EXTRAS = {
    # ------------------------------------------------------------------ neurons and activations
    "ai-dl-neurons": {
        "hook": hook(
            picture="A neuron is a judge at a college cooking contest. Each dish quality (taste, look, smell) gets a weight for how much this judge cares about it, plus the judge's own mood as a bias. The score is the weighted total. With ReLU, a negative total just becomes 'no comment': zero.",
            remember="Weighted sum plus bias, then a bend. Without the bend, a hundred layers act like one.",
        ),
        "checks": [
            scenario(
                "You train a network to forecast tomorrow's minimum temperature for weather stations across India, including Leh and Kargil. It works well in Chennai but never predicts anything below 0 °C, even in January in Leh. The last layer is `nn.Linear(64, 1)` followed by `nn.ReLU()`. What's going on?",
                ["The model needs more hidden layers to learn cold places",
                 "Temperatures must be converted to Kelvin before training",
                 "The ReLU on the output clips every negative prediction to 0; a regression output should have no activation",
                 "The learning rate is too high, so negative weights die"], 2,
                "ReLU outputs `max(0, z)`, so the model literally cannot say -12. Regression outputs stay raw. Converting to Kelvin would hide the symptom but the output activation is still the wrong choice.",
            ),
            fill(
                "A dense layer stores `W` with shape `(out, in)`, like `nn.Linear`. Fill the blank so a batch of 4 attendance-feature rows goes through a layer with 3 inputs and 2 outputs.",
                r"""
                import numpy as np
                X = np.ones((4, 3))
                W = np.array([[1.0, 2.0, 3.0], [0.0, -1.0, 1.0]])
                b = np.array([0.5, 0.5])
                y = X @ ____ + b
                print(y.shape, y[0].tolist())
                """,
                ["W", "W.T", "X.T", "b.T"], 1,
                "`X` is `(4, 3)` and `W` is `(2, 3)`, so the layer needs `X @ W.T` to get `(4, 2)`. `X @ W` fails because the inner sizes 3 and 2 don't match.",
                expect="(4, 2) [6.5, 0.5]",
            ),
            predict(r"""
                import numpy as np
                x = np.array([1.0, -2.0])
                W1 = np.array([[1.0, 0.5], [-1.0, 1.0]])
                b1 = np.array([0.5, 0.0])
                W2 = np.array([2.0, -3.0])
                h = np.maximum(0, W1 @ x + b1)
                print(W2 @ h + 1.0)
            """, ["11.0", "2.0", "1.0", "-8.0"], 1,
                "Hidden pre-activations are `[0.5, -3.0]`; ReLU makes them `[0.5, 0.0]`, so the output is `2 * 0.5 + 1 = 2.0`. Forgetting the ReLU lets the -3 through and gives 11.0.",
                prompt="A tiny 2-2-1 network with ReLU. What does this forward pass print?"),
            scenario(
                "Your churn model's last layer is `Linear(64, 1)` followed by ReLU, trained with binary cross-entropy. Many customers get an output of exactly 0 and the loss stops improving. What's the fix?",
                ["Add more hidden layers before the output",
                 "Use sigmoid on the output (or output a raw logit and use BCEWithLogitsLoss); ReLU outputs aren't probabilities and are stuck at 0 for negative inputs",
                 "Switch the output to tanh so it can go negative",
                 "Raise the learning rate so ReLU wakes up"], 1,
                "A binary output should be a probability between 0 and 1, which is what sigmoid gives. ReLU cuts every negative value to 0 and passes no gradient there, so those examples stop teaching the model. Tanh gives -1 to 1, which isn't a probability either.",
            ),
            scenario(
                "After training with a large learning rate, you find 40% of the hidden ReLU units output 0 for every input in the dataset. Training has stalled. What's happening and what helps?",
                ["Overfitting; add dropout",
                 "Dying ReLU: big updates pushed those units' inputs negative everywhere, so they get no gradient. Lower the learning rate, use better initialisation, or try Leaky ReLU",
                 "Vanishing gradients from sigmoid; remove sigmoid",
                 "The units are fine; zeros mean they are confident"], 1,
                "ReLU's gradient is 0 for negative inputs. If a unit's input is negative for every example, nothing can push it back, so it's dead. Leaky ReLU keeps a small slope there, and gentler steps stop units dying in the first place.",
            ),
            predict(
                """
                import numpy as np
                z = 0.0
                s = 1 / (1 + np.exp(-z))
                print(s, s * (1 - s), np.tanh(z))
                """, ["0.5 0.25 0.0", "0.5 0.5 0.5", "0.0 0.25 0.0", "0.5 1.0 0.0"], 0,
                "Sigmoid of 0 is 0.5, and its slope s(1 - s) peaks right there at 0.25. That's why stacking sigmoids shrinks gradients: each layer passes on at most a quarter. Tanh is centred on zero, so tanh(0) is 0.",
            ),
            fill(
                "Count the learnable numbers in one dense layer from 20 inputs to 8 outputs. Fill the blank.",
                """
                in_f, out_f = 20, 8
                print(in_f * out_f + ____)
                """,
                ["out_f", "in_f", "1"], 0,
                "Each of the 8 outputs has 20 weights and one bias, so it's 20 x 8 weights plus 8 biases = 168. The bias belongs to each output neuron, not each input.",
                expect="168",
            ),
        ],
    },

    # ------------------------------------------------------------------ forward pass, softmax, losses
    "ai-dl-loss": {
        "hook": hook(
            picture="Cross-entropy is a quiz where you bet your confidence on each answer. Put 90% on the right answer and you lose a little. Put 1% on it and you lose a lot. Only the bet on the true answer is scored; how you split the rest does not matter.",
            remember="Loss is minus the log of the probability on the right answer. Give PyTorch losses logits, not probabilities.",
        ),
        "checks": [
            scenario(
                "A food delivery app trains a delivery-time model with MSE. Most orders take 25-45 minutes, but a few hundred took 3+ hours (heavy rain, restaurant shut). After training, the model overestimates ordinary orders by about 10 minutes. What's the most sensible fix?",
                ["Add a softmax to the output so times stay in range",
                 "Use MAE or Huber loss (or handle the outlier orders separately), since squared error lets a few huge errors dominate",
                 "Switch to cross-entropy loss",
                 "Train for more epochs until the outliers are fitted"], 1,
                "Squaring makes a 150-minute miss count 225 times more than a 10-minute miss, so the model shifts toward the outliers. MAE or Huber grows only linearly for big errors. Cross-entropy is for classes, not minutes.",
            ),
            order(
                "Arrange the lines to compute cross-entropy for true class 0 the stable way, with logsumexp.",
                ["import numpy as np",
                 "z = np.array([2.0, 1.0, 0.1])",
                 "m = z.max()",
                 "lse = m + np.log(np.exp(z - m).sum())",
                 "loss = lse - z[0]",
                 "print(round(float(loss), 3))"],
                "Cross-entropy is `-log_softmax(z)[c] = logsumexp(z) - z[c]`. Subtracting the max first keeps every exponent at or below 0, so nothing overflows.",
                expect="0.417",
            ),
            predict(r"""
                import numpy as np
                logits = np.array([[2.0, 0.0, 0.0],
                                   [0.0, 0.0, 3.0]])
                y = np.array([0, 1])
                logp = logits - np.log(np.exp(logits).sum(axis=1, keepdims=True))
                loss = -logp[np.arange(2), y].mean()
                print(round(float(loss), 3))
            """, ["0.24", "2.167", "1.667", "3.095"], 2,
                "Row 0 puts 0.787 on its true class (loss 0.240); row 1 puts only 0.045 on class 1 (loss 3.095). The mean is 1.667. `logp[np.arange(2), y]` picks one entry per row; `logp[:, y]` would pick a 2x2 block and give 2.167.",
                prompt="A batch of two examples with integer labels, the way `CrossEntropyLoss` takes them. What is the mean loss?"),
            scenario(
                "Your untrained 10-class image model reports a first-batch cross-entropy of 9.8. What does that suggest?",
                ["All normal; the first loss is always high",
                 "Something's off. A fresh model guessing evenly should start near ln(10), about 2.3. Check for huge initial logits, wrong labels, or softmax applied twice",
                 "The model has already overfit",
                 "The learning rate is too low"], 1,
                "With equal logits, each class gets 1/10 and the loss is -ln(0.1) = 2.3. A much higher start means the model is confidently wrong from the beginning, which usually points to a setup bug. It's a quick sanity check interviewers like.",
            ),
            scenario(
                "A support ticket can be tagged with several labels at once, such as 'refund' and 'late delivery'. A teammate uses softmax with CrossEntropyLoss over the 6 labels. What's the problem?",
                ["Nothing; softmax handles any number of labels",
                 "Softmax forces the labels to compete and sum to 1. For multi-label, use one sigmoid per label with BCEWithLogitsLoss",
                 "Use MSE instead, because labels are 0 or 1",
                 "Use 6 separate softmax layers, one per label"], 1,
                "Softmax suits 'exactly one of K'. When several can be true at once, each label is its own yes/no question, so each gets a sigmoid and binary cross-entropy. BCEWithLogitsLoss does both stably on raw logits.",
            ),
            predict(
                """
                import numpy as np
                z = np.array([1000.0, 1001.0])
                with np.errstate(all="ignore"):
                    naive = np.exp(z) / np.exp(z).sum()
                stable = np.exp(z - z.max()) / np.exp(z - z.max()).sum()
                print(naive.tolist())
                print(np.round(stable, 3).tolist())
                """, ["[nan, nan]\n[0.269, 0.731]", "[0.269, 0.731]\n[0.269, 0.731]", "[0.0, 1.0]\n[0.269, 0.731]", "Error: OverflowError"], 0,
                "exp(1000) overflows to infinity in float64, and infinity divided by infinity is nan. Subtracting the max first gives exp(-1) and exp(0), which are safe. Softmax doesn't change when you shift all logits by the same amount, so the answer is the same.",
            ),
            fill(
                "Complete binary cross-entropy for labels `y` and predicted probabilities `p`. Fill the blank.",
                """
                import numpy as np
                y = np.array([1, 0])
                p = np.array([0.8, 0.3])
                loss = -(y * np.log(p) + ____ * np.log(1 - p)).mean()
                print(round(float(loss), 3))
                """,
                ["(1 - y)", "y", "(1 - p)"], 0,
                "For a positive example only the first term counts; for a negative only the second. `(1 - y)` switches the second term on exactly when the label is 0. Here that's -ln(0.8) and -ln(0.7), averaging to 0.29.",
                expect="0.29",
            ),
        ],
    },

    # ------------------------------------------------------------------ backprop
    "ai-dl-backprop": {
        "hook": hook(
            picture="Backprop is tracing blame after a group project gets a bad mark. The last person hands blame back to whoever gave them work, scaled by how much that work changed the final result, and it keeps flowing back to the first person. If everyone passes on only a quarter, the first person hears almost nothing.",
            remember="A layer's gradient is the product of local slopes on the path back from the loss. Many small slopes means it vanishes.",
        ),
        "checks": [
            scenario(
                "You train a 20-layer fully connected network with sigmoid in every hidden layer. Training loss drops a little in the first epoch, then flattens. You log gradient norms: last layer about `1e-1`, first layer about `1e-9`. What change is most likely to help?",
                ["Increase the batch size to get cleaner gradients",
                 "Add more sigmoid layers so the network has more capacity",
                 "Lower the learning rate by 10x",
                 "Use ReLU with He initialisation (or add normalisation and residual connections) so gradients reach early layers"], 3,
                "Each sigmoid passes back at most 0.25, so after 20 layers the gradient has all but vanished and early layers stop learning. A smaller learning rate makes the tiny updates even tinier.",
            ),
            fill(
                "`x` feeds two branches, `a = 2x` and `b = x**2`, and `L = a + b`. When one value feeds several paths, their gradients add. Fill the blank so `dL/dx` at `x = 3` is right.",
                r"""
                x = 3.0
                a = 2 * x
                b = x ** 2
                L = a + b
                dL_da, dL_db = 1.0, 1.0
                dL_dx = dL_da * 2 + ____
                print(dL_dx)
                """,
                ["dL_db * x", "dL_db * 2 * x", "dL_db * 2", "dL_db * x ** 2"], 1,
                "The `b` path contributes `dL/db * db/dx = 1 * 2x = 6`, and the `a` path contributes 2, so the total is 8. Using `x` alone forgets the power rule's factor of 2.",
                expect="8.0",
            ),
            predict(r"""
                import numpy as np
                def clip(g, max_norm):
                    norm = np.linalg.norm(g)
                    return g * (max_norm / norm) if norm > max_norm else g
                print(clip(np.array([6.0, 8.0]), 2.5).tolist(), clip(np.array([0.3, 0.4]), 2.5).tolist())
            """, ["[2.5, 2.5] [0.3, 0.4]", "[1.5, 2.0] [1.875, 2.5]", "[0.6, 0.8] [0.3, 0.4]", "[1.5, 2.0] [0.3, 0.4]"], 3,
                "The first gradient has norm 10, so it is scaled by 0.25 and keeps its direction. The second has norm 0.5, already under the limit, so it is untouched. Clipping never scales small gradients up and never clips each value separately.",
                prompt="This is what `clip_grad_norm_` does to a gradient vector. What does it print?"),
            scenario(
                "Interview: 'A plain 100-layer network barely trains, but a 100-layer ResNet trains fine. Why?'",
                ["ResNets have fewer parameters",
                 "Skip connections add the input back (x + f(x)), so the gradient has a direct path through each block and doesn't shrink to nothing over 100 layers",
                 "ResNets use sigmoid, which has bigger gradients",
                 "ResNets don't use backprop"], 1,
                "The derivative of x + f(x) is 1 + f'(x). That 1 lets gradients flow back almost untouched, so early layers still learn. In a plain deep net the gradient is a long product of small factors and can vanish.",
            ),
            scenario(
                "You hand-wrote the backward pass for a custom loss layer. Training runs without errors but the loss never improves. What's the quickest reliable check?",
                ["Train for more epochs",
                 "Compare your gradient with a numerical one, (f(w + h) - f(w - h)) / 2h, on a tiny input in float64",
                 "Switch from SGD to Adam",
                 "Print the loss more often"], 1,
                "A gradient check compares your formula with a finite-difference estimate. If they disagree beyond a tiny tolerance, the backward pass is wrong. Use float64 and small inputs so rounding doesn't hide the answer.",
            ),
            predict(
                """
                import math
                z = 0.0
                s = 1 / (1 + math.exp(-z))
                loss = (s - 1) ** 2
                grad_z = 2 * (s - 1) * s * (1 - s)
                print(s, round(grad_z, 3))
                """, ["0.5 -0.25", "0.5 -1.0", "0.5 0.25", "0.0 -0.25"], 0,
                "Chain rule: dloss/ds = 2(s - 1) = -1, and ds/dz = s(1 - s) = 0.25. Multiply them to get -0.25. The sigmoid step cuts the gradient to a quarter even at its steepest point.",
            ),
            order(
                "Arrange a forward pass that caches `z`, then a backward pass that reuses it. It prints `2.0 1.0 -4.0 -2.0`.",
                ["x, w, b, t = 2.0, 0.5, 1.0, 3.0",
                 "z = w * x + b",
                 "loss = (z - t) ** 2",
                 "dz = 2 * (z - t)",
                 "dw, db = dz * x, dz",
                 "print(z, loss, dw, db)"],
                "Forward first: z = 2.0, loss = 1.0. Backward starts at the loss: dloss/dz = -2.0, then dz/dw = x and dz/db = 1. The backward pass reuses z and x saved from the forward pass instead of recomputing them.",
                expect="2.0 1.0 -4.0 -2.0",
            ),
        ],
    },

    # ------------------------------------------------------------------ optimisers
    "ai-dl-optimisers": {
        "hook": hook(
            picture="Training is walking downhill in thick fog, feeling only the slope under your feet. The learning rate is your stride: tiny strides take all night, giant strides jump right over the valley onto the far slope. Momentum is a bicycle: it keeps rolling where the road keeps going down.",
            remember="Step = learning rate x slope. When training misbehaves, check the learning rate before the model.",
        ),
        "checks": [
            scenario(
                "Your lab gets a bigger GPU, so you raise the batch size from 64 to 512 and keep everything else the same, including `lr=1e-3` and 20 epochs. Training is faster per epoch, but final validation accuracy is clearly worse. What's the most likely reason and fix?",
                ["8x fewer updates per epoch with the same step size; raise the learning rate (with a short warmup) or train longer",
                 "Bigger batches always overfit; add dropout",
                 "The GPU computes gradients less accurately at large batch sizes",
                 "Batch size must be a power of 10 for Adam"], 0,
                "With 512 per batch the model takes 8x fewer steps over the same 20 epochs. Gradients are smoother, so it can afford bigger steps; scaling the learning rate up with warmup is the usual fix.",
            ),
            order(
                "Arrange the lines to run two steps of SGD with momentum on `f(w) = w**2` (gradient `2w`).",
                ["w, v, lr, mu = 1.0, 0.0, 0.1, 0.9",
                 "for _ in range(2):",
                 "    grad = 2 * w",
                 "    v = mu * v + grad",
                 "    w = w - lr * v",
                 "print(round(w, 4))"],
                "Each step computes the gradient at the current `w`, folds it into the velocity, then moves by the velocity. Step 1 gives `w = 0.8`; step 2 has velocity `0.9 * 2 + 1.6 = 3.4`, so `w = 0.46`.",
                expect="0.46",
            ),
            predict(r"""
                import math
                g, lr, b1, b2, eps = 50.0, 0.001, 0.9, 0.999, 1e-8
                m = (1 - b1) * g
                v = (1 - b2) * g ** 2
                m_hat = m / (1 - b1)
                v_hat = v / (1 - b2)
                step = lr * m_hat / (math.sqrt(v_hat) + eps)
                print(round(m, 3), round(m_hat, 3), round(step, 6))
            """, ["5.0 5.0 0.0001", "5.0 50.0 0.001", "50.0 50.0 0.05", "5.0 50.0 0.05"], 1,
                "Raw averages start near zero (`m = 5`), so Adam divides by `1 - beta^t` to undo that bias. The first step is then about `lr` in size whatever the gradient's scale, because `m_hat / sqrt(v_hat)` is about 1.",
                prompt="Adam's very first update for one weight with gradient 50. What does it print?"),
            scenario(
                "In the first 20 steps your loss goes 2.3, 4.1, 9.7, 31.0, then nan. What's the most likely cause and fix?",
                ["Learning rate too low; raise it",
                 "Learning rate too high, so updates overshoot and blow up; lower it (and consider warmup)",
                 "Batch size too large; use 1",
                 "The data has too many classes"], 1,
                "A loss that grows step after step means each update jumps past the minimum by more than the last. A smaller learning rate, or warming it up from small to full, keeps early steps stable.",
            ),
            scenario(
                "After 50 epochs your loss has moved from 2.30 to 2.27, smoothly and slowly. Gradients look healthy. What do you try first?",
                ["Lower the learning rate further",
                 "Raise the learning rate, ideally by trying a range on a log scale (1e-4, 1e-3, 1e-2) for a few hundred steps each",
                 "Add more layers",
                 "Remove momentum"], 1,
                "A smooth but tiny decrease is the signature of a learning rate that's too low: every step points the right way but moves too little. A quick sweep on a log scale finds a better value.",
            ),
            predict(
                """
                n, batch_size, epochs = 10_000, 100, 5
                steps_per_epoch = n // batch_size
                print(steps_per_epoch, steps_per_epoch * epochs)
                """, ["100 500", "5 500", "100 50000", "500 100"], 0,
                "An epoch is one pass over all 10,000 rows. With batches of 100 that's 100 iterations (optimizer steps) per epoch, and 500 over 5 epochs. Schedules counted in steps need this number.",
            ),
            fill(
                "A step-decay schedule halves the learning rate every few epochs. Fill the blank so it prints `[0.1, 0.1, 0.05, 0.025]`.",
                """
                lrs = [0.1 * 0.5 ** (epoch // ____) for epoch in [0, 9, 10, 25]]
                print(lrs)
                """,
                ["10", "5", "25"], 0,
                "With a step of 10, epochs 0-9 use 0.1, 10-19 use 0.05 and 20-29 use 0.025. A step of 5 halves too early (epoch 9 would already be 0.05).",
                expect="[0.1, 0.1, 0.05, 0.025]",
            ),
        ],
    },

    # ------------------------------------------------------------------ PyTorch loop
    "ai-dl-pytorch-loop": {
        "hook": hook(
            picture="The training loop is a cricket nets session, ball after ball. Wipe yesterday's notes (zero_grad), bowl the ball (forward), see how far the shot was off (loss), the coach works out what each part of the technique contributed (backward), and the batter adjusts (step).",
            remember="zero_grad, forward, loss, backward, step. Every batch, in that order.",
        ),
        "checks": [
            scenario(
                "In Colab you write `model = Net().to(\"cuda\")` and start training. The first batch crashes with `RuntimeError: Expected all tensors to be on the same device, but found at least two devices, cuda:0 and cpu`. What do you change?",
                ["Reinstall PyTorch with CUDA support",
                 "Call `model.cuda()` a second time inside the loop",
                 "Lower the batch size; the GPU is out of memory",
                 "Move each batch too: `xb, yb = xb.to(device), yb.to(device)` inside the loop"], 3,
                "The model's weights are on the GPU but the DataLoader yields CPU tensors. Every tensor in one operation must share a device, so move the batch each iteration. Out-of-memory has a different error message.",
            ),
            fill(
                "A custom map-style dataset for exam marks. `DataLoader` needs to know how many items it has. Fill in the method name.",
                r"""
                class MarksDataset:
                    def __init__(self, rows):
                        self.rows = rows
                    def ____(self):
                        return len(self.rows)
                    def __getitem__(self, i):
                        name, marks = self.rows[i]
                        return marks, int(marks >= 40)
                ds = MarksDataset([("Asha", 72), ("Ravi", 35), ("Meera", 58)])
                print(len(ds), ds[1])
                """,
                ["__size__", "__getitem__", "__len__", "len"], 2,
                "`len(ds)` calls `__len__`, and `DataLoader` uses it to know how many indexes to sample. A method named `len` or `__size__` is never called by `len()`.",
                expect="3 (35, 0)",
            ),
            review(
                "An AI added gradient accumulation to simulate a 4x bigger batch on a small GPU. What's wrong?",
                r"""
                accum = 4
                for i, (x, y) in enumerate(loader):
                    optimizer.zero_grad()
                    loss = criterion(model(x), y) / accum
                    loss.backward()
                    if (i + 1) % accum == 0:
                        optimizer.step()
                """,
                ["Line 4: dividing the loss by `accum` makes the gradients 4x too small",
                 "Line 3: clearing every batch wipes the three earlier gradients; zero only right after each `step()`",
                 "Line 6: `step()` must run on every batch for accumulation to work",
                 "Nothing is wrong"], 1,
                "Accumulation relies on `.grad` adding up across `backward()` calls. Zeroing at the top of each batch means each step only uses the last batch, scaled down by 4. Dividing by `accum` is correct: it turns the sum into an average.",
            ),
            scenario(
                "Your training CSV is sorted by class: all 'cat' rows, then all 'dog' rows. With `DataLoader(train_ds, batch_size=64)`, the loss swings wildly and the model ends up predicting mostly 'dog'. What's the fix?",
                ["Lower the learning rate",
                 "Set `shuffle=True` on the training DataLoader so each batch mixes classes (keep validation unshuffled)",
                 "Use a bigger batch size so the swings average out",
                 "Train for fewer epochs"], 1,
                "Without shuffling, the model sees hundreds of cat batches, then hundreds of dog batches, and keeps chasing whichever came last. Shuffling the training set each epoch gives batches that look like the whole dataset.",
            ),
            scenario(
                "GPU memory grows every batch until training crashes out of memory. The loop logs with `running += loss` (no `.item()`). What's going on?",
                ["The batch size is too large",
                 "Adding the loss tensor keeps every batch's computation graph alive; use `running += loss.item()` to keep just a Python number",
                 "`loss.backward()` should be called twice",
                 "The optimizer needs `zero_grad()` before the forward pass"], 1,
                "A loss tensor carries its graph. Summing tensors builds one ever-growing graph that holds activations from every batch. `.item()` turns it into a plain float, so the graph can be freed.",
            ),
            fill(
                "A FastAPI endpoint serves a trained model. Fill the blank so predictions don't build autograd graphs.",
                """
                model.eval()
                with torch.____():
                    probs = torch.softmax(model(x), dim=1)
                """,
                ["inference_mode", "enable_grad", "autograd"], 0,
                "`torch.inference_mode()` (or `no_grad()`) turns off gradient tracking, saving memory and time at serving. `enable_grad` does the opposite, and `torch.autograd` is a module, not a context manager. `eval()` is still needed for dropout and batch norm.",
            ),
            concept("Why should you call `model(x)` instead of `model.forward(x)`?",
                    ["They're identical in every way",
                     "`model(x)` runs `__call__`, which also runs registered hooks (and other wrappers) around `forward`; calling `forward` directly skips them",
                     "`model.forward(x)` doesn't compute gradients",
                     "`model(x)` moves the input to the GPU automatically"], 1,
                    "`nn.Module.__call__` wraps `forward` with extra machinery such as hooks. Calling `forward` directly works in simple cases but silently skips that machinery. Neither call moves data between devices for you."),
        ],
    },

    # ------------------------------------------------------------------ CNNs
    "ai-dl-cnn": {
        "hook": hook(
            picture="A conv filter is a small magnifying glass you slide over every part of a photo, looking for one pattern, say a vertical edge. It is the same glass at every spot, so it finds the edge wherever it sits, and you only pay for one small glass instead of one per pixel.",
            remember="One small filter reused at every position: few weights, and it finds the pattern anywhere.",
        ),
        "checks": [
            scenario(
                "You classify 1024x1024 grayscale chest X-rays. A teammate flattens each image and feeds it to `nn.Linear(1024 * 1024, 512)`. The model won't fit in GPU memory and overfits badly on a small subset. What's the better design?",
                ["Keep the dense layer but train in float16 to halve memory",
                 "Shrink the first layer to 64 units and add dropout",
                 "Use convolutional layers with pooling (or a pretrained CNN): shared small filters need a tiny fraction of the weights",
                 "Rotate the images so the dense layer sees more variety"], 2,
                "That one dense layer has about 537 million weights, and none are shared, so the model must relearn the same pattern at every location. A 3x3 conv layer's parameter count doesn't depend on image size at all. Halving precision still leaves hundreds of millions of weights.",
            ),
            order(
                "Arrange the lines to follow a 32x32 RGB batch through 2x2 max pooling, flatten it, and build a 10-class Linear weight that fits.",
                ["import numpy as np",
                 "x = np.ones((1, 3, 32, 32))",
                 "pooled = x.reshape(1, 3, 16, 2, 16, 2).max(axis=(3, 5))",
                 "flat = pooled.reshape(1, -1)",
                 "W = np.ones((10, flat.shape[1]))",
                 "print(pooled.shape, (flat @ W.T).shape)"],
                "Pooling halves height and width to 16x16 while keeping 3 channels; flattening gives `3 * 16 * 16 = 768` features, and the classifier's weight must have exactly that many columns. Sizing the Linear layer from the real flattened shape avoids the classic mismatch error.",
                expect="(1, 3, 16, 16) (1, 10)",
            ),
            predict(r"""
                import numpy as np
                img = np.array([[0, 0, 0, 9, 9]] * 3)
                k = np.array([[-1, 0, 1]] * 3)
                out = [[int((img[:, j:j + 3] * k).sum()) for j in range(3)]]
                print(out)
            """, ["[[0, 27, 27]]", "[[0, 9, 9]]", "[[27, 27, 0]]", "[[0, 0, 27]]"], 0,
                "Each output position multiplies a 3x3 patch by the kernel and sums it. Over the flat dark area the left and right columns cancel (0); where the patch straddles the dark-to-bright change, each row adds 9, so 27. The filter lights up at the vertical edge.",
                prompt="A 3x5 image (dark left, bright right) and a vertical-edge filter, slid CNN-style. What does it print?"),
            scenario(
                "A PCB defect detector misses large scratches that span about 60 pixels, but catches small ones. The network is three 3x3 conv layers, stride 1, no pooling. What's the likely reason?",
                ["Too few filters per layer",
                 "The receptive field is only 7x7 pixels, so no unit sees a whole large scratch; add pooling or strides, or more layers, to grow it",
                 "Convolution can't detect lines",
                 "The images should be converted to grayscale"], 1,
                "Each 3x3 stride-1 layer grows the receptive field by 2: 3, 5, 7. A 60-pixel pattern is far bigger than any unit can see. Downsampling (pooling, stride) makes later layers cover much more of the image.",
            ),
            scenario(
                "You load images with PIL into a NumPy array of shape (32, 224, 224, 3) and feed it to `nn.Conv2d(3, 16, 3)`. PyTorch errors that it expected 3 input channels but got 224. What's the fix?",
                ["Change the conv to `nn.Conv2d(224, 16, 3)`",
                 "Reorder to (N, C, H, W), for example `x.permute(0, 3, 1, 2)`",
                 "Reshape to (32, 3, 224, 224) with `x.reshape`",
                 "Convert the images to grayscale"], 1,
                "PyTorch convolutions expect channels before height and width. `permute` moves the axes correctly. `reshape` would keep the memory order and scramble pixels into the wrong channels without any error.",
            ),
            predict(
                """
                rf, jump = 1, 1
                for k, s in [(3, 1), (2, 2), (3, 1)]:   # conv 3x3, maxpool 2x2, conv 3x3
                    rf += (k - 1) * jump
                    jump *= s
                print(rf)
                """, ["8", "7", "6", "12"], 0,
                "Each layer adds (k - 1) times the current jump to the receptive field: conv gives 3, pooling 4, then the second conv adds 2 x 2 because pooling doubled the step between units. Pooling is why later layers see much more of the image.",
            ),
            fill(
                "Fill the blank to run 2x2 max pooling with stride 2 on a 4x4 feature map.",
                """
                import numpy as np
                x = np.arange(16).reshape(4, 4)
                pooled = x.reshape(2, 2, 2, 2).____(axis=(1, 3))
                print(pooled.tolist())
                """,
                ["max", "mean", "sum"], 0,
                "The reshape groups each 2x2 block, and taking `max` over the two inner axes keeps the strongest value per block: 5, 7, 13, 15. `mean` would be average pooling and gives fractions.",
                expect="[[5, 7], [13, 15]]",
            ),
        ],
    },

    # ------------------------------------------------------------------ sequence models
    "ai-dl-sequences": {
        "hook": hook(
            picture="An RNN reads a sentence like you listen to a long voice note: one word at a time, keeping a running summary in your head. A plain RNN rewrites that whole summary at every word, so early details fade. An LSTM also keeps a notebook (the cell state) with gates that decide what to erase, what to write and what to read out.",
            remember="RNN: one running summary, the same weights every step. LSTM's gated cell state lets old information survive.",
        ),
        "checks": [
            scenario(
                "A smart-meter startup must predict the next reading on a cheap microcontroller that receives one reading every minute, forever, with a fixed few kilobytes of RAM. A teammate wants a transformer over all past readings. What's the stronger argument for a GRU or LSTM here?",
                ["Transformers can't process numbers, only text",
                 "An RNN keeps a fixed-size hidden state and updates it per reading, so memory and compute per step stay constant as the stream grows",
                 "RNNs train faster on GPUs because they're parallel across time",
                 "LSTMs have no vanishing gradient problem at all, so they always beat transformers"], 1,
                "A transformer attends over its whole context, so its cost per new reading grows with context length (you'd have to cut the window). An RNN carries a fixed-size summary. RNNs are the slower ones to train, since time steps run one after another.",
            ),
            fill(
                "PyTorch's `nn.LSTM(10, 20)` has 2,560 parameters. Each gate block has input weights, hidden weights and two bias vectors. Fill in the number of gate blocks.",
                r"""
                inp, hidden = 10, 20
                gates = ____
                per_gate = hidden * inp + hidden * hidden + 2 * hidden
                print(gates * per_gate)
                """,
                ["1", "3", "4", "2"], 2,
                "An LSTM has four blocks (input, forget and output gates plus the candidate cell), each `20*10 + 20*20 + 40 = 640` parameters. A GRU has three (1,920) and a plain RNN one (640).",
                expect="2560",
            ),
            predict(r"""
                import numpy as np
                h = np.array([1.0, 1.0])
                keep = np.array([0.9, 0.1])       # how much of the old state each unit keeps
                for x in [0.0, 0.0, 0.0]:
                    candidate = np.tanh(np.array([x, x]))
                    h = keep * h + (1 - keep) * candidate
                print(np.round(h, 3).tolist())
            """, ["[0.1, 0.9]", "[0.9, 0.1]", "[0.271, 0.999]", "[0.729, 0.001]"], 3,
                "A GRU-style unit blends old state and a new candidate. With nothing new coming in, the unit that keeps 90% still holds `0.9 ** 3 = 0.729` after three steps; the one that keeps 10% has almost forgotten. Gates let each unit choose its own memory length.",
                prompt="A GRU-style update with a learned keep gate per unit. What does it print after three empty steps?"),
            scenario(
                "Interview: 'Why did transformers replace LSTMs for machine translation?'",
                ["LSTMs can't learn from text",
                 "Transformers process all positions in parallel during training and connect any two words directly through attention, instead of passing information step by step",
                 "Transformers need less memory for long inputs",
                 "LSTMs have no learnable weights"], 1,
                "An LSTM must run step 1 before step 2, which is slow on GPUs, and distant words connect only through many steps. Attention links every pair directly and trains in parallel. The cost is memory that grows with sequence length squared.",
            ),
            scenario(
                "A plain RNN classifies long customer complaints. It does well when the key complaint is in the last sentence but ignores it when it's at the start. What's going on?",
                ["The vocabulary is too small",
                 "Vanishing gradients through time: signal from early words fades over many steps. Use an LSTM or GRU, whose gates keep information longer, or a transformer",
                 "The RNN needs a larger batch size",
                 "The text should be reversed every time"], 1,
                "Backpropagation through time multiplies many small factors, so early steps barely affect the loss. LSTM and GRU gates let the cell state carry information across long gaps.",
            ),
            scenario(
                "Training an LSTM on long sensor sequences, the loss is fine for a while, then suddenly jumps to nan. Logged gradient norms spike to 1e7 just before. What helps most?",
                ["Remove the LSTM's gates",
                 "Clip the gradient norm (for example to 1.0) before each optimizer step, and maybe lower the learning rate",
                 "Use a sigmoid output",
                 "Shuffle the time steps inside each sequence"], 1,
                "Gradients through many time steps can also explode. Clipping rescales them to a maximum norm so one bad batch can't throw the weights far away. Shuffling time steps would destroy the sequence itself.",
            ),
            predict(
                """
                inp, hidden = 10, 20
                per_block = hidden * inp + hidden * hidden + 2 * hidden
                print(3 * per_block, 4 * per_block)
                """, ["1920 2560", "2560 1920", "640 2560", "1920 1920"], 0,
                "A GRU has 3 gate blocks (reset, update, candidate) and an LSTM has 4 (input, forget, cell, output), each with the same shape here. So a GRU is about 25% smaller for the same hidden size.",
            ),
            fill(
                "Complete the LSTM cell-state update. Fill the blank.",
                """
                import numpy as np
                c_prev = np.array([1.0, 2.0])
                f = np.array([0.5, 0.5])   # forget gate
                i = np.array([1.0, 0.0])   # input gate
                o = np.array([0.2, 0.2])   # output gate
                g = np.array([3.0, 3.0])   # candidate values
                c = f * c_prev + ____ * g
                print(c.tolist())
                """,
                ["i", "o", "f"], 0,
                "The forget gate decides how much old memory stays; the input gate decides how much new candidate goes in. The output gate only affects what's read out as the hidden state, not what's stored.",
                expect="[3.5, 1.0]",
            ),
        ],
    },

    # ------------------------------------------------------------------ regularisation
    "ai-dl-regularisation": {
        "hook": hook(
            picture="Overfitting is the student who memorises last year's paper word for word, tops the mock test, then fails the real exam with new questions. Regularisation is the teacher's tricks against rote learning: hide some notes each day (dropout), rephrase the questions (augmentation), and stop revising when mock scores stop rising (early stopping).",
            remember="Judge by validation loss, not training loss. Regularise during training; evaluate on clean data.",
        ),
        "checks": [
            scenario(
                "You train a segmentation model on 2048x2048 satellite images. Only 2 images fit on the GPU, so `batch_size=2`. The network uses `BatchNorm2d` everywhere. Training loss is jumpy, and eval-mode results are much worse than training-mode results on the same images. What's the likely cause?",
                ["Dropout is too high in eval mode",
                 "Batch statistics from 2 images are very noisy, so the running averages used in eval don't match; use GroupNorm or LayerNorm, or a larger effective batch for the norm layers",
                 "Satellite images can't be normalised",
                 "The learning rate scheduler is stepping per batch"], 1,
                "Batch norm estimates mean and variance from the batch. With 2 examples those estimates swing wildly, and the running averages used at eval drift from what training saw. Group norm and layer norm compute statistics per example, so batch size doesn't matter. Dropout is already off in eval.",
            ),
            order(
                "BatchNorm starts with running mean 0 and, by PyTorch's default, moves it 10% toward each batch mean. Arrange the lines to see what a feature value of 6 looks like in eval mode after just one training batch.",
                ["import numpy as np",
                 "batch = np.array([4.0, 6.0, 8.0])",
                 "mu = batch.mean()",
                 "running = 0.9 * 0.0 + 0.1 * mu",
                 "eval_out = 6.0 - running",
                 "print(mu, round(running, 2), round(eval_out, 2))"],
                "Training normalises with the batch's own mean (6), but eval uses the running mean, which after one batch is only 0.6. That's why a model evaluated after very few steps behaves oddly in `eval()`: the running statistics haven't caught up yet.",
                expect="6.0 0.6 5.4",
            ),
            review(
                "An AI wrote this model with dropout. Validation accuracy changes every time you run it on the same data, even after `model.eval()`. Why?",
                r"""
                import torch.nn.functional as F

                class Classifier(nn.Module):
                    def __init__(self):
                        super().__init__()
                        self.fc1 = nn.Linear(100, 64)
                        self.fc2 = nn.Linear(64, 5)

                    def forward(self, x):
                        x = F.relu(self.fc1(x))
                        x = F.dropout(x, p=0.5)
                        return self.fc2(x)
                """,
                ["Line 11: `F.dropout` defaults to `training=True`, so it ignores `eval()`; pass `training=self.training` or use an `nn.Dropout` layer",
                 "Line 10: ReLU must come after dropout",
                 "Line 11: p=0.5 is too high for a hidden layer",
                 "Nothing is wrong"], 0,
                "`model.eval()` only flips the `training` flag on registered modules. The functional call doesn't read it, so dropout stays on at evaluation. An `nn.Dropout(0.5)` attribute follows `train()`/`eval()` automatically.",
            ),
            scenario(
                "A plant-disease classifier is trained on 800 phone photos. Training accuracy hits 99%, validation sits at 72%. More photos will take a month. What do you do now?",
                ["Train longer to push validation up",
                 "Add training-only augmentation (flips, crops, brightness changes), dropout or weight decay, and keep the best checkpoint by validation score",
                 "Augment the validation set too so it matches",
                 "Remove all regularisation to fit the data better"], 1,
                "A big train-validation gap on a small dataset is overfitting. Augmentation makes the 800 photos look like many more; dropout and weight decay limit memorising. Validation data must stay un-augmented so it reflects real photos.",
            ),
            scenario(
                "Interview: 'Why do transformers use LayerNorm instead of BatchNorm?'",
                ["LayerNorm is faster to write",
                 "LayerNorm normalises each example on its own, so it works with tiny or variable batches and padded sequences, and behaves the same in training and inference",
                 "BatchNorm can't be used with attention at all",
                 "LayerNorm has no learnable parameters"], 1,
                "BatchNorm depends on other examples in the batch and switches to running statistics at eval, which is awkward for variable-length text and small batches. LayerNorm uses only the current example's features. It does have learnable scale and shift.",
            ),
            predict(
                """
                import numpy as np
                X = np.array([[1.0, 2.0, 3.0],
                              [10.0, 20.0, 30.0]])
                ln = (X - X.mean(axis=1, keepdims=True)) / X.std(axis=1, keepdims=True)
                bn = (X - X.mean(axis=0)) / X.std(axis=0)
                print(np.round(ln[1], 3).tolist(), bn[0].tolist())
                """, ["[-1.225, 0.0, 1.225] [-1.0, -1.0, -1.0]", "[-1.0, -1.0, -1.0] [-1.225, 0.0, 1.225]", "[-1.225, 0.0, 1.225] [-1.225, 0.0, 1.225]", "[1.0, 1.0, 1.0] [-1.0, -1.0, -1.0]"], 0,
                "Layer norm works across the features of one row, so both rows become the same pattern. Batch norm works down each feature across the batch, so row 0 is below the mean in every column. Same formula, different axis.",
            ),
            fill(
                "Inverted dropout scales during training. Fill the blank for what it returns at evaluation time.",
                """
                import numpy as np
                def dropout(x, p, training, rng=np.random.default_rng(0)):
                    if not training:
                        return ____
                    mask = rng.random(x.shape) > p
                    return x * mask / (1 - p)
                print(dropout(np.array([2.0, 4.0]), 0.5, training=False).tolist())
                """,
                ["x", "x * (1 - p)", "x / (1 - p)"], 0,
                "Inverted dropout divides by (1 - p) during training so the expected value already matches. At eval it does nothing at all. Scaling again at eval (either way) shifts every activation.",
                expect="[2.0, 4.0]",
            ),
        ],
    },

    # ------------------------------------------------------------------ transfer learning
    "ai-dl-transfer": {
        "hook": hook(
            picture="Transfer learning is hiring an experienced chef for your new dosa restaurant. They already know knife work, heat and timing (the pretrained backbone); you only teach them your menu (the new head). Train someone from scratch and it takes years. Push the chef too hard to change everything and they forget their basics.",
            remember="Reuse the backbone, replace the head, and use a small learning rate when you unfreeze.",
        ),
        "checks": [
            scenario(
                "You train only the new head of a pretrained ResNet for 5 epochs with `optimizer = AdamW(model.fc.parameters(), lr=1e-3)`. Then you set `requires_grad = True` on `layer4` and train 5 more epochs with the same optimizer. Validation accuracy doesn't move, and `layer4`'s weights are identical to before. Why?",
                ["`layer4` needs `model.train()` called again before it learns",
                 "Pretrained layers can never change once a head is attached",
                 "The learning rate is too small for convolution layers",
                 "The optimizer only holds the head's parameters; rebuild it or add a parameter group for `layer4`"], 3,
                "`requires_grad = True` makes autograd fill `layer4`'s `.grad`, but `step()` only updates parameters the optimizer was given. Add a group like `{\"params\": model.layer4.parameters(), \"lr\": 1e-4}`.",
            ),
            fill(
                "You're fine-tuning a pretrained backbone and a brand-new head together. Fill in a sensible learning rate for the backbone group.",
                r"""
                optimizer = torch.optim.AdamW([
                    {"params": model.fc.parameters(), "lr": 1e-3},
                    {"params": backbone_params, "lr": ____},
                ])
                """,
                ["1e-2", "1e-4", "1e-3", "0.1"], 1,
                "Pretrained weights are already good, so they get a rate about 10x smaller than the fresh head. A rate equal to or higher than the head's risks overwriting the learned features (catastrophic forgetting).",
            ),
            predict(r"""
                import numpy as np
                mean = np.array([0.485, 0.456, 0.406])
                std = np.array([0.229, 0.224, 0.225])
                white = np.array([255.0, 255.0, 255.0])
                right = (white / 255 - mean) / std
                wrong = (white - mean) / std
                print(np.round(right, 2).tolist(), int(wrong[0]))
            """, ["[2.25, 2.43, 2.64] 1111", "[1.0, 1.0, 1.0] 255", "[2.25, 2.43, 2.64] 2", "[0.52, 0.54, 0.59] 1111"], 0,
                "ImageNet models expect pixels scaled to 0-1, then normalised per channel, so a white pixel becomes about 2.2-2.6. Skipping the `/ 255` gives values over 1,000, far outside anything the backbone saw in training.",
                prompt="A white pixel through ImageNet normalisation, done right and with the `/ 255` forgotten. What does it print?"),
            scenario(
                "You have 500 labelled photos of 4 kinds of packaged snacks. They look a lot like everyday ImageNet photos. What's the best starting strategy?",
                ["Train a CNN from scratch",
                 "Freeze a pretrained backbone and train only a new 4-class head (feature extraction)",
                 "Fine-tune every layer with a high learning rate",
                 "Use the pretrained model's 1000-class output as is"], 1,
                "Little data and a similar domain is the easy case: the pretrained features already describe these images well, and a small head learns fast without overfitting. Full fine-tuning with a high rate risks wrecking those features.",
            ),
            scenario(
                "You fine-tune a multilingual support model on 50,000 Hindi tickets. Hindi accuracy jumps, but English tickets, which it handled well before, now come out worse. What's this and what helps?",
                ["Data leakage; reshuffle the split",
                 "Catastrophic forgetting. Mix some English examples into fine-tuning, use a lower learning rate, or freeze more layers",
                 "The tokenizer broke; retrain it",
                 "English needs its own separate model"], 1,
                "Training hard on new data overwrites what the weights knew. Mixing in old-task data, smaller updates and freezing early layers all limit the damage.",
            ),
            scenario(
                "You have 2,000 labelled satellite images of crop fields. Your only pretrained backbone was trained on everyday photos. Which plan is most reasonable?",
                ["Freeze everything and train only the head; domain doesn't matter",
                 "Fine-tune the later blocks and the new head with a low learning rate, use strong augmentation, and compare against a satellite-pretrained backbone if one is available",
                 "Train from scratch, since pretrained weights can't help here",
                 "Fine-tune all layers at the same high learning rate as the head"], 1,
                "With a different domain, the generic early features (edges, textures) still help, but later features need adapting. A low learning rate keeps that adaptation gentle on a small dataset. A backbone pretrained on similar images would fit even better.",
            ),
            concept("Why do the early layers of a pretrained CNN usually transfer better to a new task than the last layers?",
                    ["Early layers have more parameters",
                     "Early layers learn general patterns like edges and textures; later layers learn features specific to the original classes",
                     "Early layers are trained with a higher learning rate",
                     "Later layers are randomly initialised"], 1,
                    "Lines, edges and textures appear in almost any image, so those filters are useful everywhere. Deeper layers combine them into parts of the original classes, which matter less for a new task. That's why we often freeze early layers and fine-tune later ones."),
            fill(
                "You fine-tune only the last block and the new head. Fill the blank so only those layers count as trainable.",
                """
                layers = {"conv1": 9408, "layer1": 147456, "layer4": 8388608, "fc": 2565}
                trainable = {name: name ____ ("layer4", "fc") for name in layers}
                print(sum(n for name, n in layers.items() if trainable[name]))
                """,
                ["in", "not in", "=="], 0,
                "`in` marks layer4 and fc as trainable, giving 8,391,173 parameters. `not in` would train the early layers instead, the opposite of the usual plan. `==` compares a string with a tuple and is always False.",
                expect="8391173",
            ),
        ],
    },
}
