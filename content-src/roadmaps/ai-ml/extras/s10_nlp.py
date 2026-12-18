from lib import concept, fill, hook, order, predict, review, scenario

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
            scenario(
                "A user asks your chatbot how many times 'r' appears in 'strawberry', and it confidently gets it wrong. An interviewer asks why this happens. Best answer?",
                ["The model was trained on too little English",
                 "The model reads subword tokens, not letters; 'strawberry' may be one or two tokens, so it never directly sees the characters",
                 "Temperature was too high",
                 "The context window was full"], 1,
                "Tokenisers merge common letter groups into single ids. The model learns about tokens, so character-level tasks like counting letters or reversing words are surprisingly hard for it. Asking it to spell first, or using code, helps.",
            ),
            scenario(
                "Your LLM bill tripled after you started sending each customer's full order history as JSON, with long order ids and timestamps, in every prompt. The text 'looks short'. What's the most likely cause?",
                ["The provider raised prices",
                 "Ids, timestamps, digits and JSON punctuation split into many tokens each; trim fields to what the answer needs and count with the model's tokeniser",
                 "JSON is billed per character, not per token",
                 "Longer prompts make the model answer in more languages"], 1,
                "Cost follows tokens, not words or looks. Random ids and numbers break into many small pieces, and JSON adds quotes and braces. Sending only the fields the task needs cuts tokens directly.",
            ),
            scenario(
                "A prompt that fits in model A's 8,000-token window overflows model B's, which is also 8,000 tokens. Nothing in the prompt changed. Why?",
                ["Model B has a bug",
                 "Each model has its own tokeniser, so the same text becomes a different number of tokens",
                 "Context windows are counted in words for some models",
                 "Model B adds the output tokens before reading the prompt"], 1,
                "Token counts depend on the tokeniser's vocabulary. The same text can be noticeably longer under another model's tokeniser, especially for code, numbers or non-English text. Always count with the target model's tokeniser.",
            ),
            predict(
                """
                batch = [[101, 7, 8, 102], [101, 9, 102]]   # 101 = start, 102 = end
                L = max(map(len, batch))
                ids = [s + [0] * (L - len(s)) for s in batch]
                mask = [[1] * len(s) + [0] * (L - len(s)) for s in batch]
                print(ids[1], mask[1])
                """, ["[101, 9, 102, 0] [1, 1, 1, 0]", "[0, 101, 9, 102] [0, 1, 1, 1]", "[101, 9, 102, 0] [1, 1, 1, 1]", "[101, 9, 102] [1, 1, 1]"], 0,
                "To batch sequences of different lengths, the short one is padded with a special pad id (0 here). The attention mask marks real tokens with 1 and padding with 0, so the model ignores the pad.",
            ),
            fill(
                "Byte-level tokenisers never hit an unknown token, because any text can be written as bytes. Fill the blank so this prints the byte count of '₹5'.",
                """
                print(len("₹5".encode(____)))
                """,
                ["\"utf-8\"", "\"ascii\"", "\"latin-1\""], 0,
                "In UTF-8 the rupee sign takes 3 bytes and '5' takes 1, so 4 bytes. ASCII and Latin-1 can't encode '₹' at all and raise an error, which is exactly the gap byte-level fallback avoids.",
                expect="4",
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
            scenario(
                "Your FAQ search uses one fixed word2vec vector per word. The query 'river bank erosion' keeps returning banking FAQs about loans. What's the root cause and fix?",
                ["The vectors are too short; use 1,000 dimensions",
                 "Static word vectors give 'bank' one meaning in every sentence; use contextual or sentence embeddings from a transformer",
                 "Cosine similarity should be replaced with Euclidean distance",
                 "Remove the word 'bank' from the vocabulary"], 1,
                "A static embedding blends every sense of a word into one vector. Transformer embeddings depend on the surrounding words, so 'bank' near 'river' lands somewhere different from 'bank' near 'loan'.",
            ),
            scenario(
                "Your RAG app's search suddenly returns nonsense. The team upgraded the embedding model last week and embedded only new documents with it; old documents keep their old vectors. What happened?",
                ["The new model is worse; roll it back",
                 "Vectors from different embedding models live in different spaces and can't be compared; re-embed every document (and queries) with the same model",
                 "The index needs more RAM",
                 "Cosine similarity only works on new vectors"], 1,
                "Each embedding model invents its own coordinate system. A query vector from model B compared with document vectors from model A gives meaningless scores. Switching models means re-embedding the whole corpus.",
            ),
            scenario(
                "A resume screener ranks candidates by embedding similarity to a job description. An audit finds it scores some groups lower for the same skills. What's the most honest explanation?",
                ["Embeddings are pure maths, so they can't be biased",
                 "Embeddings learn associations from their training text, including social biases; audit outcomes by group and don't use raw similarity alone for decisions about people",
                 "The cosine formula has a bug",
                 "The job description was too short"], 1,
                "Embeddings reflect patterns in the text they learned from, good and bad. For high-stakes decisions, measure outcomes across groups, add human review, and avoid letting a similarity score decide on its own.",
            ),
            predict(
                """
                import numpy as np
                onehot = np.eye(3)                   # cat, dog, car
                cat, dog = np.array([0.9, 0.1]), np.array([0.8, 0.3])
                cos = cat @ dog / (np.linalg.norm(cat) * np.linalg.norm(dog))
                print(float(onehot[0] @ onehot[1]), round(float(cos), 2))
                """, ["0.0 0.97", "1.0 0.97", "0.0 0.0", "0.5 0.75"], 0,
                "Every pair of one-hot vectors is at right angles, so 'cat' is as unrelated to 'dog' as to 'car': similarity 0. Dense embeddings can place related words close together, here about 0.97.",
            ),
            fill(
                "Normalise each document vector (each row) so a plain dot product gives cosine similarity. Fill the blank.",
                """
                import numpy as np
                V = np.array([[3.0, 4.0], [6.0, 8.0], [0.0, 5.0]])
                unit = V / np.linalg.norm(V, axis=____, keepdims=True)
                print((unit @ unit[0]).round(2).tolist())
                """,
                ["1", "0", "None"], 0,
                "`axis=1` takes each row's length, so every row becomes a unit vector and dot products become cosines: rows 0 and 1 point the same way (1.0). `axis=0` divides by column lengths, and `None` by one overall length, so the dots aren't cosines.",
                expect="[1.0, 1.0, 0.8]",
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
            scenario(
                "You raise a model's context from 4,000 to 16,000 tokens and the attention layers run out of GPU memory, though the other layers are fine. Why?",
                ["The vocabulary grew",
                 "Attention scores form a sequence-by-sequence grid, so 4x the length means about 16x the score memory",
                 "Longer inputs need more attention heads",
                 "Feed-forward layers grow with the square of length"], 1,
                "Every token attends to every other token, so the score matrix is n x n. Doubling length quadruples it. That's why long-context work uses tricks like memory-efficient attention kernels.",
            ),
            scenario(
                "You train a small text generator. Training loss quickly drops near zero, but generated text is gibberish. You find the attention has no causal mask. What went wrong?",
                ["The learning rate was too low",
                 "Without the mask, each position could see the next token it was meant to predict, so it learned to copy instead of predict",
                 "The model needs cross-attention",
                 "Softmax should run over queries instead of keys"], 1,
                "A decoder must only look left. The causal mask sets future scores to -inf so their weight is 0. Without it, training is an open-book test, and at generation time the 'answers' aren't there.",
            ),
            scenario(
                "A speech-to-text model has an audio encoder and a text decoder. Where do the decoder's attention inputs come from when it looks at the audio?",
                ["Queries, keys and values all from the audio",
                 "Cross-attention: queries from the decoder's text states, keys and values from the encoder's audio states",
                 "Queries from the audio, keys and values from the text",
                 "It uses self-attention over the text only"], 1,
                "In cross-attention, the side that is asking (the decoder) supplies queries, and the side being looked up (the encoder output) supplies keys and values. Self-attention takes all three from the same sequence.",
            ),
            predict(
                """
                import numpy as np
                def softmax(z):
                    e = np.exp(z - z.max())
                    return e / e.sum()
                scores = np.array([16.0, 8.0])   # q . k for two keys, d_k = 64
                print(np.round(softmax(scores), 3).tolist(), np.round(softmax(scores / np.sqrt(64)), 3).tolist())
                """, ["[1.0, 0.0] [0.731, 0.269]", "[0.731, 0.269] [1.0, 0.0]", "[0.667, 0.333] [0.667, 0.333]", "[1.0, 0.0] [1.0, 0.0]"], 0,
                "Dot products grow with the vector size, and large scores make softmax almost one-hot, which kills gradients. Dividing by sqrt(d_k) = 8 brings them back to 2 and 1, giving a softer, trainable spread.",
            ),
            fill(
                "The attention weights for one query are ready. Fill the blank to produce the output.",
                """
                import numpy as np
                Q = np.array([[1.0, 0.0]])
                K = np.array([[1.0, 0.0], [0.0, 1.0]])
                V = np.array([[10.0], [20.0]])
                w = np.array([[0.25, 0.75]])     # softmax over the 2 keys
                print((w @ ____).tolist())
                """,
                ["V", "K", "Q"], 0,
                "The weights say how much of each value to take: 0.25 x 10 + 0.75 x 20 = 17.5. Keys are only for scoring against the query; the output is a weighted mix of values.",
                expect="[[17.5]]",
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
            scenario(
                "You need to sort 5 million support tickets a day into 12 categories on CPU servers. No text needs to be generated. Which transformer family fits best?",
                ["A large decoder-only chat model",
                 "A small encoder-only model (BERT-style) with a classification head",
                 "An encoder-decoder translation model",
                 "Any model, since they're all the same"], 1,
                "Encoder-only models read the whole text in both directions and give a summary vector, ideal for classification, and small ones run fast on CPU. Decoder-only models shine at generating text, which isn't needed here.",
            ),
            scenario(
                "Interview: 'If you remove all positional information from a transformer, what happens with \"dog bites man\" and \"man bites dog\"?'",
                ["Nothing changes; attention already knows word order",
                 "The model sees the same set of tokens either way, so it can't tell the two apart; attention by itself ignores order",
                 "The model crashes because positions are required",
                 "Only the first word's position is lost"], 1,
                "Self-attention treats its input as an unordered set: shuffle the tokens and each token's output just moves with it. Positional embeddings (learned, sinusoidal or rotary) are what tell the model who did what to whom.",
            ),
            scenario(
                "A 48-layer post-norm transformer keeps diverging early in training unless you use a very long warmup. What change commonly fixes this?",
                ["Remove the residual connections",
                 "Switch to pre-norm: apply layer norm before each sublayer, inside the residual branch",
                 "Use BatchNorm instead of LayerNorm",
                 "Remove the feed-forward layers"], 1,
                "In pre-norm, the residual path stays a clean identity from input to output, which keeps gradients well behaved in deep stacks. Post-norm puts a norm on the main path after each addition, which is harder to train deep.",
            ),
            predict(
                """
                d_model, d_ff = 768, 3072
                ffn = d_model * d_ff + d_ff + d_ff * d_model + d_model
                print(ffn)
                """, ["4722432", "4718592", "2359296", "589824"], 0,
                "The feed-forward network is two linear layers: 768 → 3072 and back, each with its own biases. That's 2 x 768 x 3072 weights plus 3072 + 768 biases. In most transformers this part holds more parameters than attention.",
            ),
            concept("A transformer stacks 12 identical blocks. Do the 12 blocks share the same weights?",
                    ["Yes, identical blocks means identical weights",
                     "No. They have the same shape, but each block has its own weights",
                     "Only the attention weights are shared",
                     "Only the first and last block share weights"], 1,
                    "'Identical' refers to the design: same layers, same sizes. Each block learns its own parameters, which is why parameter count grows with depth. A few research models share weights, but the standard transformer doesn't."),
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
            scenario(
                "A support bot must answer from refund and delivery policies that change every week. The team plans to fine-tune a model on the policies each week. What do you suggest?",
                ["Fine-tune weekly as planned; it's the only way to add knowledge",
                 "Use RAG: retrieve the current policy text and put it in the prompt, so updates are instant and answers can cite the source",
                 "Pretrain a new model from scratch every week",
                 "Raise the temperature so it adapts"], 1,
                "Facts that change often belong in retrieval, not in weights. Fine-tuning is slow to update, can blend old and new rules, and can't cite where an answer came from. Fine-tuning suits behaviour and format.",
            ),
            scenario(
                "Your extraction prompt returns your company's strict JSON format correctly about 90% of the time, even with careful prompting. You have 8,000 good input-output examples. What's a reasonable next step?",
                ["Add more capital letters to the prompt",
                 "Fine-tune (for example with LoRA) on the examples so the format becomes the model's habit, and keep schema validation",
                 "Use RAG to retrieve the JSON format",
                 "Pretrain on the examples with masked language modelling"], 1,
                "Consistent format and style are what fine-tuning teaches well, and thousands of examples is plenty. LoRA keeps it cheap. Validating the JSON in code still catches the rare miss.",
            ),
            scenario(
                "You send 'What is the capital of Karnataka?' to a base pretrained model, not a chat model. It replies with more quiz questions instead of an answer. Why?",
                ["The model doesn't know the answer",
                 "A base model only learned to continue text, and quiz-like text often continues with more questions; instruction tuning is what teaches answering",
                 "The temperature was zero",
                 "The tokenizer split 'Karnataka' wrongly"], 1,
                "Pretraining teaches next-token prediction on raw text. Instruction tuning on prompt-response pairs, and preference tuning after, teach the model to follow requests helpfully.",
            ),
            concept("Which task suits a BERT-style encoder better than a GPT-style decoder of similar size?",
                    ["Writing a long story from a prompt",
                     "Classifying a sentence or tagging each word, where seeing words on both sides helps",
                     "Chatting with a user turn by turn",
                     "Completing code line by line"], 1,
                    "Encoders see the whole input at once, left and right, which helps understanding tasks like classification and tagging. Decoders see only the left side and are built to generate."),
            fill(
                "LoRA adds a small update `A @ B` to a frozen weight `W`. `B` starts at zero, so at step 0 the model is unchanged. Fill the blank.",
                """
                import numpy as np
                x = np.array([[1.0, 2.0, 3.0, 4.0]])
                W = np.eye(4)                    # frozen pretrained weight
                A = np.full((4, 2), 0.5)         # trainable, rank 2
                B = np.zeros((2, 4))             # trainable, starts at zero
                y = x @ W + x @ A @ ____
                print(y.ravel().tolist())
                """,
                ["B", "A.T", "W"], 0,
                "The low-rank path goes x → A (4 to 2) → B (2 to 4). With B at zero, the output equals the original model's, so training starts from the pretrained behaviour. Using A.T would change outputs from the start.",
                expect="[1.0, 2.0, 3.0, 4.0]",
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
            scenario(
                "Users complain your summariser's answers stop mid-sentence. Logs show the finish reason is 'length'. What's the fix?",
                ["Lower the temperature",
                 "The reply hit the max output tokens limit; raise it, or ask for a shorter summary",
                 "Add a stop sequence",
                 "The context window is full of the user's text, so switch to greedy decoding"], 1,
                "A 'length' finish means generation was cut by the output token cap, not that the model chose to stop. Give it more room or ask for less. A stop sequence would only end it earlier.",
            ),
            scenario(
                "A product-description generator with greedy decoding keeps producing loops like 'soft cotton, soft cotton, soft cotton'. What usually helps?",
                ["Make it more greedy with beam size 1",
                 "Sample with a moderate temperature and top-p (and optionally a repetition penalty) instead of always taking the top token",
                 "Shorten the context window",
                 "Remove the end-of-text token"], 1,
                "Greedy decoding always takes the single most likely token, and once a phrase repeats it can keep reinforcing itself. Sampling from the top of the distribution breaks loops while staying sensible.",
            ),
            predict(
                """
                window, prompt_tokens, max_output = 8192, 7900, 500
                print(min(max_output, window - prompt_tokens))
                """, ["292", "500", "8192", "7900"], 0,
                "Input and output share one context window. With 7,900 tokens of prompt, only 292 are left for the reply, however high you set the output limit. Some APIs reject the request instead of shortening it.",
            ),
            fill(
                "Your app cuts the model's reply at a stop sequence. Fill the blank so this prints `Answer: 42`.",
                """
                raw = "Answer: 42\\n###\\nQuestion: what next?"
                stop = "###"
                print(raw.split(____)[0].strip())
                """,
                ["stop", "\"Question\"", "\"Answer\""], 0,
                "Everything from the stop sequence on is dropped, and `strip()` removes the leftover newline. Splitting on 'Question' would leave '###' in the reply, and splitting on 'Answer' leaves nothing.",
                expect="Answer: 42",
            ),
        ],
    },
}
