from mediakit import arrow, box, diagram, video

# Diagrams and videos for AI/ML roadmap topics. Helpers and rules: ../mediakit.py

# ---------------------------------------------------------------- videos (ids, titles and authors checked with YouTube oEmbed)

V_NN = video("aircAruvnKk", "But what is a neural network? | Deep learning chapter 1", "3Blue1Brown",
             "Shows neurons, weights, biases and layers as pictures you can follow.")
V_GD = video("IHZwWFHWa-w", "Gradient descent, how neural networks learn | Deep Learning Chapter 2", "3Blue1Brown",
             "Makes the cost surface and the downhill step visible.")
V_BACKPROP = video("Ilg3gGewQ5U", "Backpropagation, intuitively | Deep Learning Chapter 3", "3Blue1Brown",
                   "Explains what each gradient is asking a weight to do, before any formulas.")
V_MICROGRAD = video("VMj-3S1tku0", "The spelled-out intro to neural networks and backpropagation: building micrograd",
                    "Andrej Karpathy",
                    "Builds autograd from scratch in plain Python, so backprop stops being magic.")
V_CONV = video("KuXjwB4LzSA", "But what is a convolution?", "3Blue1Brown",
               "Shows the sliding weighted sum behind a conv layer, including on images.")
V_TRANSFORMER = video("wjZofJX0v4M", "Transformers, the tech behind LLMs | Deep Learning Chapter 5", "3Blue1Brown",
                      "A visual tour from token embeddings to next-token probabilities.")
V_ATTN = video("eMlx5fFNoYc", "Attention in transformers, step-by-step | Deep Learning Chapter 6", "3Blue1Brown",
               "Walks through queries, keys, values and masking with clear animations.")
V_GPT = video("kCc8FmEb1nY", "Let's build GPT: from scratch, in code, spelled out.", "Andrej Karpathy",
              "Writes a small GPT in PyTorch, block by block, so you see every piece in code.")
V_LLM_INTRO = video("zjkBMFhNj_g", "[1hr Talk] Intro to Large Language Models", "Andrej Karpathy",
                    "A plain overview of pretraining, fine-tuning and the security problems LLMs bring.")
V_TOKENIZER = video("zduSFxRajkE", "Let's build the GPT Tokenizer", "Andrej Karpathy",
                    "Implements BPE in code and shows why tokens cause odd model behaviour.")
V_W2V = video("viZrOnJclY0", "Word Embedding and Word2Vec, Clearly Explained!!!", "StatQuest with Josh Starmer",
              "Shows how training on context puts similar words near each other.")
V_CONFUSION = video("Kdsp6soqA7o", "Machine Learning Fundamentals: The Confusion Matrix", "StatQuest with Josh Starmer",
                    "A short, slow walk through the four cells with a worked example.")
V_ROC = video("4jRBRDbJemM", "ROC and AUC, Clearly Explained!", "StatQuest with Josh Starmer",
              "Builds the ROC curve one threshold at a time.")
V_BIASVAR = video("EuBBz3bI-aA", "Machine Learning Fundamentals: Bias and Variance", "StatQuest with Josh Starmer",
                  "Shows underfitting and overfitting on one small dataset.")
V_CV = video("fSytzGwwBVw", "Machine Learning Fundamentals: Cross Validation", "StatQuest with Josh Starmer",
             "Shows how folds rotate so every row is used for validation once.")
V_TREES = video("_L39rN6gz7Y", "Decision and Classification Trees, Clearly Explained!!!", "StatQuest with Josh Starmer",
                "Computes Gini impurity by hand to choose real splits.")
V_RF = video("J4Wdy0Wc_xQ", "StatQuest: Random Forests Part 1 - Building, Using and Evaluating",
             "StatQuest with Josh Starmer",
             "Covers bootstrap samples, random feature choice and out-of-bag error.")
V_GB = video("3CC4N4z3GJc", "Gradient Boost Part 1 (of 4): Regression Main Ideas", "StatQuest with Josh Starmer",
             "Fits trees to residuals step by step, with the learning rate in action.")
V_KMEANS = video("4b5d3muPQmA", "StatQuest: K-means clustering", "StatQuest with Josh Starmer",
                 "Runs the assign-and-move loop by hand and shows how to pick k.")
V_PCA = video("FgakZw6K1QQ", "StatQuest: Principal Component Analysis (PCA), Step-by-Step", "StatQuest with Josh Starmer",
              "Builds principal components and explained variance from a tiny dataset.")


# ---------------------------------------------------------------- diagrams

D_SPLIT = diagram(
    "Three sets, three jobs",
    "Fit on train, choose settings on validation, and score on test once at the end. Every look at a score makes that set less unseen.",
    [
        box("data", "all labelled rows", 0, 1, tone="object"),
        box("train", "train", 2, 0, "fit the model"),
        box("val", "validation", 2, 1, "pick model and settings"),
        box("test", "test", 2, 2, "touch once", tone="accent"),
        box("score", "final score", 4, 2, "the number you report"),
    ],
    [arrow("data", "train"), arrow("data", "val"), arrow("data", "test"), arrow("test", "score")],
)

D_KFOLD = diagram(
    "5-fold cross-validation",
    "The training data is cut into 5 folds. Each round trains on 4 and validates on the fifth, so every row is validated once.",
    [
        box("r1", "round 1", 0, 0, "val = fold 1"),
        box("r2", "round 2", 1, 0, "val = fold 2"),
        box("r3", "round 3", 2, 0, "val = fold 3"),
        box("r4", "round 4", 3, 0, "val = fold 4"),
        box("r5", "round 5", 4, 0, "val = fold 5"),
        box("mean", "5 scores", 2, 2, "mean and std of scores", tone="accent"),
    ],
    [arrow("r1", "mean"), arrow("r2", "mean"), arrow("r3", "mean"), arrow("r4", "mean"), arrow("r5", "mean")],
)

D_LEAK = diagram(
    "Split first, fit on train only",
    "The scaler learns its mean and std from training rows only, then the same fitted scaler transforms the test rows.",
    [
        box("raw", "all rows", 0, 1, tone="object"),
        box("split", "train_test_split", 1, 1),
        box("fit", "scaler.fit(X_train)", 2, 0, "learns mean and std", tone="accent"),
        box("tr", "transform train", 4, 0),
        box("te", "transform test", 4, 2, "same fitted scaler"),
        box("bad", "fit on all rows", 0, 3, "before splitting", tone="muted"),
        box("leak", "score too good", 2, 3, "test stats leaked in", tone="muted"),
    ],
    [arrow("raw", "split"), arrow("split", "fit", "train"), arrow("split", "te", "test"),
     arrow("fit", "tr"), arrow("fit", "te"), arrow("bad", "leak", "wrong", dashed=True)],
)

D_PIPE = diagram(
    "A Pipeline with a ColumnTransformer",
    "Numbers get scaled, strings get one-hot encoded, then the model fits. Columns you don't list are dropped, and in cross_val_score every fold refits all steps.",
    [
        box("x", "X", 0, 1, "DataFrame", tone="object"),
        box("ct", "ColumnTransformer", 1, 1),
        box("num", "StandardScaler", 2, 0, "numeric columns"),
        box("cat", "OneHotEncoder", 2, 2, "string columns"),
        box("model", "Ridge", 3, 1, "last step", tone="accent"),
        box("out", "predictions", 4, 1),
    ],
    [arrow("x", "ct"), arrow("ct", "num"), arrow("ct", "cat"), arrow("num", "model"), arrow("cat", "model"),
     arrow("model", "out", "predict")],
)

D_CONFUSION = diagram(
    "scikit-learn's confusion matrix",
    "For 0/1 labels, rows are the true label and columns the prediction, so the top-left cell is TN. Precision = TP / (TP + FP); recall = TP / (TP + FN).",
    [
        box("p0", "predicted 0", 1, 0, tone="muted"),
        box("p1", "predicted 1", 2, 0, tone="muted"),
        box("t0", "true 0", 0, 1, tone="muted"),
        box("t1", "true 1", 0, 2, tone="muted"),
        box("tn", "TN", 1, 1, "said no, was no"),
        box("fp", "FP", 2, 1, "false alarm"),
        box("fn", "FN", 1, 2, "a miss"),
        box("tp", "TP", 2, 2, "said yes, was yes", tone="accent"),
    ],
    [],
)

D_BIASVAR = diagram(
    "Read the train/validation gap",
    "Both scores poor means the model is too simple. A great train score with a poor validation score means it memorised noise.",
    [
        box("under", "Underfitting", 0, 0, "high bias", tone="name"),
        box("us", "train poor, val poor", 2, 0, "small gap"),
        box("uf", "more flexible model", 4, 0, "more features, less reg"),
        box("over", "Overfitting", 0, 2, "high variance", tone="name"),
        box("os", "train great, val poor", 2, 2, "big gap", tone="accent"),
        box("of", "regularise, more data", 4, 2, "simpler model, early stop"),
    ],
    [arrow("under", "us", "symptom"), arrow("us", "uf", "fix"), arrow("over", "os", "symptom"), arrow("os", "of", "fix")],
)

D_GD = diagram(
    "The gradient descent loop",
    "The gradient points uphill, so the update subtracts it. The learning rate lr sets the step size.",
    [
        box("w", "weights w", 0, 0, tone="name"),
        box("loss", "loss L(w)", 2, 0, "how wrong we are"),
        box("grad", "gradient dL/dw", 4, 0, "points uphill"),
        box("step", "w = w - lr * grad", 2, 1, "step downhill", tone="accent"),
    ],
    [arrow("w", "loss", "compute"), arrow("loss", "grad", "differentiate"), arrow("grad", "step"),
     arrow("step", "w", "repeat", dashed=True)],
)

D_TREE = diagram(
    "A decision tree",
    "Each node asks a yes/no question about one feature, chosen to make the children as pure as possible. A leaf predicts the majority class (or the mean, for regression).",
    [
        box("root", "income <= 40000?", 2, 0, "biggest impurity drop", tone="accent"),
        box("age", "age <= 30?", 1, 1),
        box("leafr", "leaf: class B", 3, 1, "mostly B", tone="object"),
        box("leafa", "leaf: class A", 0, 2, tone="object"),
        box("leafb", "leaf: class B", 2, 2, tone="object"),
    ],
    [arrow("root", "age", "yes"), arrow("root", "leafr", "no"), arrow("age", "leafa", "yes"), arrow("age", "leafb", "no")],
)

D_FOREST = diagram(
    "Random forest: many trees in parallel",
    "Each tree trains on rows drawn with replacement and a random subset of features at every split. Averaging their different mistakes cuts variance.",
    [
        box("data", "training rows", 0, 1, tone="object"),
        box("b1", "bootstrap sample 1", 1, 0, "~63% unique rows"),
        box("b2", "bootstrap sample 2", 1, 1, "~63% unique rows"),
        box("b3", "bootstrap sample 3", 1, 2, "~63% unique rows"),
        box("t1", "tree 1", 2, 0, "random features per split"),
        box("t2", "tree 2", 2, 1, "random features per split"),
        box("t3", "tree 3", 2, 2, "random features per split"),
        box("vote", "vote or average", 4, 1, tone="accent"),
    ],
    [arrow("data", "b1"), arrow("data", "b2"), arrow("data", "b3"),
     arrow("b1", "t1"), arrow("b2", "t2"), arrow("b3", "t3"),
     arrow("t1", "vote"), arrow("t2", "vote"), arrow("t3", "vote")],
)

D_BOOST = diagram(
    "Gradient boosting: trees in sequence",
    "Each shallow tree fits what the current model still gets wrong, and is added shrunk by the learning rate. Stop when the validation score stops improving.",
    [
        box("f0", "F = mean of y", 0, 0, "first guess", tone="name"),
        box("res", "residuals", 2, 0, "y - F"),
        box("tree", "shallow tree", 4, 0, "fits the residuals"),
        box("upd", "F = F + lr * tree", 2, 1, tone="accent"),
        box("stop", "stop", 0, 1, "early stopping on val", tone="muted"),
    ],
    [arrow("f0", "res"), arrow("res", "tree", "fit"), arrow("tree", "upd"), arrow("upd", "res", "repeat", dashed=True),
     arrow("upd", "stop", "val stops improving", dashed=True)],
)

D_KMEANS = diagram(
    "The k-means loop",
    "Each pass lowers inertia, the sum of squared distances to the centroids. It can settle in a local minimum, so it runs several starts (n_init).",
    [
        box("init", "pick k centroids", 0, 0, "k-means++ seeding", tone="name"),
        box("assign", "assign each row", 2, 0, "to nearest centroid"),
        box("move", "move centroids", 4, 0, "to mean of their rows"),
        box("check", "anything changed?", 4, 1),
        box("done", "done", 4, 2, "cluster id per row", tone="accent"),
    ],
    [arrow("init", "assign"), arrow("assign", "move"), arrow("move", "check"),
     arrow("check", "assign", "yes", dashed=True), arrow("check", "done", "no")],
)

D_PCA = diagram(
    "What PCA keeps",
    "Components are perpendicular and ordered by explained variance. Keep the first few; each one mixes all original features.",
    [
        box("x", "X: 100 features", 0, 1, tone="object"),
        box("std", "standardise", 1, 1, "or big units win"),
        box("pca", "PCA.fit(X_train)", 2, 1, "directions of max variance", tone="accent"),
        box("pc1", "PC1", 4, 0, "most variance"),
        box("pc2", "PC2", 4, 1, "next most, perpendicular"),
        box("rest", "PC3 ... PC100", 4, 2, "small share, often dropped", tone="muted"),
    ],
    [arrow("x", "std"), arrow("std", "pca"), arrow("pca", "pc1"), arrow("pca", "pc2"), arrow("pca", "rest", dashed=True)],
)

D_NEURON = diagram(
    "One neuron",
    "A weighted sum plus a bias, then a non-linear activation. A dense layer runs many neurons at once as x @ W.T + b.",
    [
        box("x1", "x1", 0, 0, tone="name"),
        box("x2", "x2", 0, 1, tone="name"),
        box("x3", "x3", 0, 2, tone="name"),
        box("z", "z = w · x + b", 2, 1, "weighted sum"),
        box("a", "a = ReLU(z)", 3, 1, "activation", tone="accent"),
        box("out", "output a", 4, 1, tone="object"),
    ],
    [arrow("x1", "z", "w1"), arrow("x2", "z", "w2"), arrow("x3", "z", "w3"), arrow("z", "a"), arrow("a", "out")],
)

D_BACKPROP = diagram(
    "Forward, then backward",
    "The forward pass computes and caches each value. The backward pass applies the chain rule from the loss back, reusing those cached values.",
    [
        box("x", "x", 0, 0, "input", tone="name"),
        box("h", "h = relu(W1 x)", 1, 0),
        box("y", "y_hat = W2 h", 2, 0),
        box("loss", "loss L", 3, 0, tone="accent"),
        box("gy", "dL/dy_hat", 3, 1),
        box("gh", "dL/dh", 1, 1, "chain rule through W2"),
        box("gw1", "dL/dW1", 0, 1, "uses cached x"),
        box("gw2", "dL/dW2", 2, 2, "uses cached h"),
    ],
    [arrow("x", "h"), arrow("h", "y"), arrow("y", "loss"), arrow("loss", "gy", "backward", dashed=True),
     arrow("gy", "gh"), arrow("gy", "gw2"), arrow("gh", "gw1")],
)

D_TORCH = diagram(
    "The PyTorch training loop",
    "Gradients accumulate, so clear them every step. Evaluation needs both model.eval() and torch.no_grad().",
    [
        box("batch", "next batch", 0, 0, "from the DataLoader", tone="name"),
        box("zero", "optimizer.zero_grad()", 1, 0),
        box("fwd", "out = model(x)", 2, 0, "forward"),
        box("loss", "loss = loss_fn(out, y)", 3, 0),
        box("bwd", "loss.backward()", 4, 0, "fills .grad"),
        box("step", "optimizer.step()", 4, 1, "updates weights", tone="accent"),
        box("eval", "model.eval() + no_grad()", 0, 2, "when you validate", tone="muted"),
    ],
    [arrow("batch", "zero"), arrow("zero", "fwd"), arrow("fwd", "loss"), arrow("loss", "bwd"), arrow("bwd", "step"),
     arrow("step", "batch", "repeat", dashed=True)],
)

D_CNN = diagram(
    "Shapes through a small CNN",
    "A 3x3 kernel with padding 1 keeps the size; 2x2 max pooling halves it. The Linear layer must match the flattened size exactly.",
    [
        box("img", "image", 0, 0, "(N, 3, 32, 32)", tone="object"),
        box("conv", "Conv2d 3→16, k=3, p=1", 1, 1, "(N, 16, 32, 32)"),
        box("pool", "MaxPool 2x2", 2, 0, "(N, 16, 16, 16)"),
        box("flat", "flatten", 3, 1, "16 * 16 * 16 = 4096"),
        box("fc", "Linear(4096, 10)", 4, 0, "10 class logits", tone="accent"),
    ],
    [arrow("img", "conv"), arrow("conv", "pool"), arrow("pool", "flat"), arrow("flat", "fc")],
)

D_ATTN = diagram(
    "Scaled dot-product attention",
    "Each token's output is a weighted mix of all value vectors. In a decoder, a causal mask sets future scores to -inf before the softmax.",
    [
        box("x", "token vectors X", 0, 1, tone="object"),
        box("q", "Q = X Wq", 1, 0, "what I look for"),
        box("k", "K = X Wk", 1, 1, "what I contain"),
        box("v", "V = X Wv", 1, 2, "what I hand over"),
        box("s", "Q K^T / sqrt(d_k)", 2, 0, "one row per query"),
        box("w", "softmax per row", 3, 0, "weights sum to 1"),
        box("out", "weights @ V", 4, 1, "new token vectors", tone="accent"),
    ],
    [arrow("x", "q"), arrow("x", "k"), arrow("x", "v"), arrow("q", "s"), arrow("k", "s"), arrow("s", "w"),
     arrow("w", "out"), arrow("v", "out")],
)

D_BLOCK = diagram(
    "One transformer block (pre-norm)",
    "Attention mixes information across tokens; the MLP then works on each position alone. Residual adds and layer norm keep a deep stack trainable.",
    [
        box("in", "x", 0, 0, "embeddings + position", tone="name"),
        box("attn", "multi-head attention", 2, 0, "on LayerNorm(x)"),
        box("add1", "x = x + attention", 4, 0, "residual"),
        box("mlp", "feed-forward MLP", 4, 1, "on LayerNorm(x), per token"),
        box("add2", "x = x + mlp", 2, 1, "residual"),
        box("out", "next block", 0, 1, "× N, then logits", tone="accent"),
    ],
    [arrow("in", "attn"), arrow("attn", "add1"), arrow("add1", "mlp"), arrow("mlp", "add2"), arrow("add2", "out")],
)

D_RAG = diagram(
    "RAG: index once, retrieve per question",
    "Documents and questions must go through the same embedding model. When answers are wrong, check whether retrieval found the right chunk first.",
    [
        box("docs", "documents", 0, 0, tone="object"),
        box("chunk", "chunk", 1, 0, "split + overlap"),
        box("emb", "embed", 2, 0, "embedding model"),
        box("store", "vector store", 3, 0, "vectors, text, metadata"),
        box("q", "question", 0, 1, tone="name"),
        box("qemb", "embed", 2, 1, "same model"),
        box("top", "top-k chunks", 3, 1, "into prompt with ids"),
        box("llm", "LLM", 4, 1, "answer + citations", tone="accent"),
    ],
    [arrow("docs", "chunk"), arrow("chunk", "emb"), arrow("emb", "store"),
     arrow("q", "qemb"), arrow("qemb", "store", "search"), arrow("store", "top"), arrow("top", "llm", "prompt")],
)

D_AGENT = diagram(
    "The agent loop",
    "The model only asks for a tool; your code validates and runs it. Cap the steps, and get a person's confirmation before anything that sends, pays or deletes.",
    [
        box("user", "user request", 0, 0, tone="name"),
        box("model", "model", 2, 0, "decides next step", tone="accent"),
        box("call", "tool call", 4, 0, "name + JSON arguments"),
        box("code", "your code", 4, 1, "validate, run the tool"),
        box("result", "tool result", 2, 1, "sent back as a message"),
        box("final", "final answer", 0, 1, "or step limit hit", tone="object"),
    ],
    [arrow("user", "model"), arrow("model", "call"), arrow("call", "code"), arrow("code", "result"),
     arrow("result", "model", "loop", dashed=True), arrow("model", "final", "done")],
)

D_MONITOR = diagram(
    "Serve, watch, then decide",
    "Log what the model sees and says, compare it with the training data, and check live metrics when labels arrive. Drift alone does not prove accuracy fell.",
    [
        box("train", "train + save Pipeline", 0, 0, tone="object"),
        box("serve", "serve", 2, 0, "model loaded once"),
        box("log", "log inputs + outputs", 4, 0),
        box("drift", "drift + data quality", 4, 1, "vs training data"),
        box("live", "live metrics", 4, 2, "once labels arrive"),
        box("decide", "worse? investigate", 2, 2, "then retrain", tone="accent"),
    ],
    [arrow("train", "serve"), arrow("serve", "log"), arrow("log", "drift"), arrow("drift", "live"), arrow("live", "decide"),
     arrow("decide", "train", "retrain", dashed=True)],
)

D_DRIFT = diagram(
    "Four ways production differs",
    "Each one breaks a model in a different way. Training-serving skew is a bug in your own code, not a change in the world.",
    [
        box("data", "data drift", 0, 0, "P(X) changes", tone="name"),
        box("e1", "a new user segment", 2, 0),
        box("concept", "concept drift", 0, 1, "P(y | X) changes", tone="name"),
        box("e2", "fraud tactics change", 2, 1),
        box("prior", "prior shift", 0, 2, "P(y) changes", tone="name"),
        box("e3", "the label rate moves", 2, 2),
        box("skew", "training-serving skew", 0, 3, "same feature, other code", tone="accent"),
        box("e4", "units or fills differ", 2, 3),
    ],
    [arrow("data", "e1", "e.g."), arrow("concept", "e2", "e.g."), arrow("prior", "e3", "e.g."), arrow("skew", "e4", "e.g.")],
)


MEDIA: dict[str, list[dict]] = {
    "ai-math-derivatives": [D_GD, V_GD],
    "ai-prep-splits": [D_SPLIT],
    "ai-prep-cross-validation": [D_KFOLD, V_CV],
    "ai-prep-leakage": [D_LEAK],
    "ai-prep-pipelines": [D_PIPE],
    "ai-model-decision-trees": [D_TREE, V_TREES],
    "ai-model-random-forests": [D_FOREST, V_RF],
    "ai-model-gradient-boosting": [D_BOOST, V_GB],
    "ai-model-clustering": [D_KMEANS, V_KMEANS],
    "ai-model-pca": [D_PCA, V_PCA],
    "ai-eval-confusion": [D_CONFUSION, V_CONFUSION],
    "ai-eval-thresholds-auc": [V_ROC],
    "ai-eval-bias-variance": [D_BIASVAR, V_BIASVAR],
    "ai-dl-neurons": [D_NEURON, V_NN],
    "ai-dl-backprop": [D_BACKPROP, V_BACKPROP, V_MICROGRAD],
    "ai-dl-optimisers": [D_GD, V_GD],
    "ai-dl-pytorch-loop": [D_TORCH],
    "ai-dl-cnn": [D_CNN, V_CONV],
    "ai-nlp-tokenisation": [V_TOKENIZER],
    "ai-nlp-embeddings": [V_W2V],
    "ai-nlp-attention": [D_ATTN, V_ATTN],
    "ai-nlp-transformer": [D_BLOCK, V_TRANSFORMER, V_GPT],
    "ai-nlp-pretraining": [V_LLM_INTRO],
    "ai-llm-rag": [D_RAG],
    "ai-llm-agents": [D_AGENT],
    "ai-llm-risks": [V_LLM_INTRO],
    "ai-ops-monitoring": [D_MONITOR, D_DRIFT],
}
