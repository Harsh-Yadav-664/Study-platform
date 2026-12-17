from lib import fill, hook, order, predict, review, scenario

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
        ],
    },
}
