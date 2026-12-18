from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    # ------------------------------------------------------------------ tokenisation
    "ai-nlp-tokenisation": {
        "hook": hook(
            picture="A tokeniser is a stenographer's shorthand book. Very common words get one symbol each. Rare words are written as two or three syllable symbols. Anything never seen falls back to single letters. The model only ever reads the symbol numbers, and the bill counts symbols, not words.",
            remember="Models read token ids, not words. Common words cost one token; rare words, numbers and other scripts cost several.",
        ),
        "checks": [
            scenario(
                "A farmer-helpline chatbot answers in Hindi (Devanagari) and in English. For replies with the same meaning, the Hindi ones cost about three times as much and hit the length limit sooner. What's the most likely reason?",
                ["The provider charges a surcharge for non-English languages",
                 "Devanagari characters take 3 bytes in UTF-8 and the API bills per byte",
                 "The model translates Hindi to English internally and bills both versions",
                 "The tokeniser learned fewer merges for Devanagari, so the same meaning needs many more tokens; measure per language and compare models"], 3,
                "Billing and limits are in tokens. A tokeniser trained mostly on English splits Hindi into smaller pieces, so the token count balloons. The byte size explanation is tempting, but APIs bill tokens, not bytes.",
            ),
            fill(
                "One BPE merge step: replace every adjacent `('l', 'o')` with `'lo'`. Fill the blank so this prints `['lo', 'w', 'lo', 'w']`.",
                r"""
                tokens = list("lowlow")
                pair = ("l", "o")
                merged, i = [], 0
                while i < len(tokens):
                    if i + 1 < len(tokens) and (tokens[i], tokens[i + 1]) == pair:
                        merged.append(tokens[i] + tokens[i + 1])
                        i += ____
                    else:
                        merged.append(tokens[i])
                        i += 1
                print(merged)
                """,
                ["1", "2", "3"], 1,
                "A merge consumes both tokens of the pair, so jump 2 places. Jumping 1 re-reads the `o` as a separate token; jumping 3 skips the `w`.",
                expect="['lo', 'w', 'lo', 'w']",
            ),
            predict(
                r"""
                vocab = {"price", "s", "un", "a", "f", "o", "r", "d", "b", "l", "e"}
                def tok(word):
                    out = []
                    while word:
                        for n in range(len(word), 0, -1):
                            if word[:n] in vocab:
                                out.append(word[:n])
                                word = word[n:]
                                break
                    return out
                print(len(tok("prices")), len(tok("unaffordable")))
                """,
                ["1 1", "6 12", "2 11", "2 2"], 2,
                "Greedy longest match finds `price` + `s` (2 tokens). `unaffordable` has no big pieces in this vocabulary, so after `un` it falls back to 10 single letters: 11 tokens for one word.",
            ),
        ],
    },

    # ------------------------------------------------------------------ embeddings
    "ai-nlp-embeddings": {
        "hook": hook(
            picture="Picture every sentence as an arrow from the centre of a room. Sentences about refunds point toward one corner, sentences about cricket toward another. Cosine similarity measures only the angle between two arrows, so a long, wordy refund complaint and a short one still point the same way.",
            remember="Similar meaning, similar direction. Compare angles (cosine), not raw lengths, and only within one model's space.",
        ),
        "checks": [
            scenario(
                "Your college helpdesk bot matches the student message \"I can't log in to the portal\" to the FAQ \"I can log in but can't see my results\" with cosine 0.93, and shows the wrong answer. What should you do?",
                ["Normalise the vectors; the score is inflated by vector length",
                 "Lower the match threshold to 0.5 so more FAQs qualify",
                 "Accept it: 0.93 means the texts mean the same thing",
                 "Expect topic overlap to score high even when meaning differs; test on labelled pairs and add a reranker or a confirm step"], 3,
                "Embeddings capture shared topic ('log in', 'portal') strongly and small words like 'can't' weakly. A cross-encoder reranker or asking 'Did you mean...?' catches this. Cosine already ignores length, so normalising changes nothing.",
            ),
            order(
                "Arrange the lines to find the two products most similar to product 0 (skipping product 0 itself). It should print `[3, 1]`.",
                ["import numpy as np",
                 "vecs = np.array([[2.0, 0.0], [1.0, 1.0], [0.0, 3.0], [3.0, 0.5]])",
                 "norms = np.linalg.norm(vecs, axis=1, keepdims=True)",
                 "unit = vecs / norms",
                 "scores = unit @ unit[0]",
                 "print(np.argsort(-scores)[1:3].tolist())"],
                "Normalise every row, then one matrix-vector product gives cosine with product 0. Product 0 scores 1.0 with itself, so slice from position 1.",
                expect="[3, 1]",
            ),
            predict(
                r"""
                import numpy as np
                vec = {"student": np.array([1.0, 0.0, 0.5]),
                       "failed": np.array([0.0, 1.0, 0.0]),
                       "teacher": np.array([0.5, 0.0, 1.0])}
                def embed(s):
                    return np.mean([vec[w] for w in s.split()], axis=0)
                a, b = embed("student failed teacher"), embed("teacher failed student")
                print(round(float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b))), 3))
                """,
                ["1.0", "0.5", "0.0", "-1.0"], 0,
                "Averaging fixed word vectors ignores order, so both sentences get the identical vector and cosine 1.0. Contextual sentence-embedding models are trained to tell these apart.",
            ),
        ],
    },

    # ------------------------------------------------------------------ attention
    "ai-nlp-attention": {
        "hook": hook(
            picture="A student in a group study session has a question (query). Every classmate wears a badge naming what they know (key) and holds their notes (value). The student compares the question with every badge, copies a lot from the best matches and a little from the rest. The copying shares always add up to 100%.",
            remember="Query against keys gives weights; weights mix the values. Each query's weights sum to 1.",
        ),
        "checks": [
            scenario(
                "You add a padding mask that sets padded keys to `-inf`. Training then turns NaN on some batches. Those batches contain an empty review, so one sequence is all padding. Why?",
                ["`-inf` is not allowed in NumPy or PyTorch tensors",
                 "That row has every key at `-inf`, so softmax computes 0/0 and gives NaN; use a large finite negative value or drop empty sequences",
                 "The learning rate is too high for padded batches",
                 "Padding must be added at the start of the sequence, not the end"], 1,
                "Softmax divides by the sum of `exp(score)`. When every score in a row is `-inf`, that sum is 0. Masks with a very negative finite number (or skipping fully masked rows) avoid it. `-inf` itself is a valid float.",
            ),
            fill(
                "The last key is padding. Fill the blank so it gets exactly zero attention weight and this prints `[[0.73, 0.27, 0.0]]`.",
                r"""
                import numpy as np
                scores = np.array([[2.0, 1.0, 3.0]])
                pad = np.array([[False, False, True]])
                scores = np.where(pad, ____, scores)
                w = np.exp(scores - scores.max(axis=-1, keepdims=True))
                w = w / w.sum(axis=-1, keepdims=True)
                print(np.round(w, 2).tolist())
                """,
                ["0.0", "-1.0", "-np.inf", "scores.min()"], 2,
                "`exp(-inf)` is exactly 0, so the padded key drops out and the real keys share all the weight. Any finite score, even 0, -1 or the row's lowest score, still gets some weight, so the padding leaks into the output.",
                expect="[[0.73, 0.27, 0.0]]",
            ),
            predict(
                r"""
                import numpy as np
                Q = np.array([[2.0, 0.0], [0.0, 2.0]])
                K = np.array([[1.0, 0.0], [0.0, 1.0]])
                V = np.array([[100.0], [0.0]])
                s = Q @ K.T / np.sqrt(2)
                w = np.exp(s) / np.exp(s).sum(axis=1, keepdims=True)
                print(np.round(w @ V, 1).ravel().tolist())
                """,
                ["[100.0, 0.0]", "[80.4, 19.6]", "[50.0, 50.0]", "[19.6, 80.4]"], 1,
                "Query 0 matches key 0 (score 1.41 vs 0), giving weights about 0.80 and 0.20, so it takes 80.4 from the values. Query 1 matches key 1 and gets the mirror image. Neither is one-hot: softmax keeps a share for every key.",
            ),
        ],
    },

    # ------------------------------------------------------------------ transformer
    "ai-nlp-transformer": {
        "hook": hook(
            picture="Each transformer layer is a team meeting followed by desk work. In the meeting (attention) everyone hears from everyone and takes notes. Back at their desks (feed-forward) each person works alone on their own notes. Nobody throws away their old notes; they only add to them (residuals). Then the next meeting starts.",
            remember="Attention mixes information across tokens; the feed-forward works on each token alone; residuals add, never replace.",
        ),
        "checks": [
            scenario(
                "To save compute, a teammate changes `num_heads` from 12 to 10 in a model with `d_model = 768`. The model now fails to build. What's the full story?",
                ["Head count must be a power of two",
                 "Fewer heads halve the parameters, so the old checkpoint can't load",
                 "768 doesn't split evenly into 10 heads; and fewer heads wouldn't cut much compute anyway, since each head just gets wider",
                 "The feed-forward size must equal the number of heads"], 2,
                "Multi-head attention splits `d_model` into equal slices, so heads must divide it (12 × 64 = 768). The Q, K, V projections are `d_model × d_model` whatever the head count, so fewer, wider heads cost about the same.",
            ),
            order(
                "Arrange one pre-norm residual step in NumPy: normalise, apply the sublayer (a stand-in that doubles), then add the residual. It should print `[-1.45, 2.0, 5.45]`.",
                ["import numpy as np",
                 "x = np.array([1.0, 2.0, 3.0])",
                 "h = (x - x.mean()) / x.std()",
                 "h = h * 2",
                 "x = x + h",
                 "print(np.round(x, 2).tolist())"],
                "Pre-norm normalises a copy, runs the sublayer on it, and adds the result back to the untouched input. Overwriting `x` with the normalised values would lose the residual path.",
                expect="[-1.45, 2.0, 5.45]",
            ),
            review(
                "An AI wrote this embedding layer with learned positions. Inputs are `(batch, seq_len)` token ids. What's wrong?",
                r"""
                class Embed(nn.Module):
                    def __init__(self, vocab, d, max_len=512):
                        super().__init__()
                        self.tok = nn.Embedding(vocab, d)
                        self.pos = nn.Embedding(max_len, d)

                    def forward(self, ids):
                        pos = torch.arange(ids.shape[0], device=ids.device)
                        return self.tok(ids) + self.pos(pos)
                """,
                ["Line 9: positions should be multiplied with the token vectors, not added",
                 "Line 5: `max_len` must equal `vocab`",
                 "Line 8: `ids.shape[0]` is the batch size; positions must run over `ids.shape[1]`, the sequence length",
                 "Nothing is wrong"], 2,
                "The position ids must count tokens along the sequence. With the batch size, shapes break, or worse, silently line up when batch size equals sequence length. Adding position vectors to token vectors is the standard approach.",
            ),
        ],
    },

    # ------------------------------------------------------------------ pretraining
    "ai-nlp-pretraining": {
        "hook": hook(
            picture="Pretraining is a child learning a language by overhearing millions of conversations and guessing each next word. No teacher marks the guesses: the next word that is actually said is the answer. Fine-tuning comes later, like coaching that fluent speaker for one job, such as answering a bank's customer calls.",
            remember="Pretraining: raw text supplies its own labels. Fine-tuning shapes behaviour; for facts that change, use retrieval.",
        ),
        "checks": [
            scenario(
                "A startup has 300 customer emails labelled with one of 5 intents and wants an intent classifier on a CPU server. What's the best plan?",
                ["Pretrain their own language model on the 300 emails",
                 "Fully fine-tune a 70B-parameter LLM on the 300 emails",
                 "Collect a million more labels before building anything",
                 "Fine-tune a small pretrained encoder (or train a classifier on its sentence embeddings) and check it on held-out emails"], 3,
                "Pretraining has already learned language from huge text; 300 labels are enough to adapt a small encoder to 5 intents, and it runs on a CPU. Pretraining from scratch on 300 emails learns almost nothing; a 70B model won't fit the server.",
            ),
            fill(
                "Prepare one masked-language-model example: the loss should only score the masked positions. Fill the blank so this prints `[MASK] [None, 'train', None, 'pune', None, None]`.",
                r"""
                tokens = ["the", "train", "to", "pune", "is", "late"]
                masked = {1, 3}
                inputs = ["[MASK]" if i in masked else t for i, t in enumerate(tokens)]
                labels = [t if i in masked else ____ for i, t in enumerate(tokens)]
                print(inputs[1], labels)
                """,
                ["t", "None", "\"[MASK]\"", "tokens[i + 1]"], 1,
                "Unmasked positions get no target, so they add nothing to the loss (Hugging Face uses `-100` for this). Using `t` would ask the model to copy tokens it can already see, which teaches nothing.",
                expect="[MASK] [None, 'train', None, 'pune', None, None]",
            ),
            review(
                "An AI wrote this batch step for fine-tuning a causal LM with Hugging Face. The tokeniser pads to the longest text. What's wrong?",
                r"""
                batch = tokenizer(texts, padding=True, return_tensors="pt")
                labels = batch["input_ids"].clone()
                out = model(**batch, labels=labels)
                out.loss.backward()
                """,
                ["Line 2: padding positions stay in the labels, so the loss also trains on padding; set them to -100",
                 "Line 2: labels must be shifted one step left by hand first",
                 "Line 1: causal models can't use padding",
                 "Nothing is wrong"], 0,
                "Every pad position becomes a target, which wastes the loss on predicting padding and skews training. Use `labels[batch[\"attention_mask\"] == 0] = -100`. Hugging Face causal LMs shift labels internally, so manual shifting would misalign them.",
            ),
        ],
    },

    # ------------------------------------------------------------------ decoding
    "ai-nlp-decoding": {
        "hook": hook(
            picture="Decoding is a cricket captain picking the next bowler from a ranked list. Greedy always picks the top name. Top-k only looks at the first k names. Top-p keeps adding names from the top until they cover, say, 90% of the captain's confidence. Temperature is the captain's mood: low sticks with the favourite, high gives the underdogs a real chance.",
            remember="Temperature reshapes the odds; top-k and top-p cut the list; greedy takes the top every time.",
        ),
        "checks": [
            scenario(
                "Your quiz generator for a coaching app gives the same 5 questions to every student at temperature 0. At temperature 1.6 the questions start containing random, broken phrases. What's a sensible setup?",
                ["Temperature 2.0 with top-k 1",
                 "Temperature around 0.8 with top-p around 0.9, and vary the prompt (topic, seed facts) per student",
                 "Keep temperature 0 and call the API 5 times per student",
                 "Raise max output tokens so the model has more room"], 1,
                "Moderate temperature adds variety, and top-p cuts the long tail of junk tokens that high temperature lets in. Top-k 1 is greedy whatever the temperature, and repeated calls at temperature 0 return nearly the same text.",
            ),
            order(
                "Arrange a greedy generation loop that stops at the end token or a length limit. It should print `chai is ready`.",
                ["def greedy(table, limit=10):",
                 "    out = [\"<s>\"]",
                 "    while out[-1] != \"</s>\" and len(out) < limit:",
                 "        options = table[out[-1]]",
                 "        out.append(max(options, key=options.get))",
                 "    return \" \".join(out[1:-1])",
                 "print(greedy({\"<s>\": {\"chai\": 0.6, \"tea\": 0.4}, \"chai\": {\"is\": 0.9, \"</s>\": 0.1}, \"is\": {\"ready\": 0.7, \"hot\": 0.3}, \"ready\": {\"</s>\": 1.0}}))"],
                "Generation is a loop: look up the next-token probabilities for the last token, append the most likely one, repeat until the end token. The limit stops a model that never emits it.",
                expect="chai is ready",
            ),
            review(
                "An AI wrote this top-k sampler. What's wrong?",
                r"""
                import numpy as np

                def top_k_sample(probs, k, rng):
                    idx = np.argsort(probs)[-k:]
                    return int(rng.choice(idx, p=probs[idx]))
                """,
                ["Line 4: `argsort` sorts ascending, so this keeps the k least likely tokens",
                 "Line 5: the kept probabilities don't sum to 1; divide by their sum first (NumPy raises ValueError)",
                 "Line 5: `rng.choice` can't sample from an array of indices",
                 "Nothing is wrong"], 1,
                "After cutting to k tokens the remaining probabilities sum to less than 1, which `rng.choice` rejects. Renormalise with `p = probs[idx] / probs[idx].sum()`. Taking the last k of an ascending sort is correct: those are the largest.",
            ),
        ],
    },
}
