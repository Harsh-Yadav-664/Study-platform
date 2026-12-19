from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {
    "no": 10,
    "id": "ai-nlp",
    "title": "Language models and transformers",
    "goal": "Explain how text becomes tokens and vectors, how attention and transformers work, and how a model picks its next word.",
}

TOPICS = [
    # ------------------------------------------------------------------ classic NLP
    topic(
        "ai-nlp-text-preprocessing", "Classic NLP: cleaning text, bag of words and TF-IDF", "core", 2, 5, 24,
        covers=[
            "cleaning and normalising: case, Unicode, HTML, URLs, numbers; decide per task",
            "word-level tokenising for classic models (different from LLM subword tokens)",
            "stopwords, and why negations must survive for sentiment",
            "stemming vs lemmatisation",
            "bag of words: one column per vocabulary word, order thrown away",
            "n-grams bring back short-range order ('not good')",
            "TF-IDF computed by hand: term frequency times log(N / document frequency)",
            "scikit-learn's TF-IDF defaults: smoothed idf, L2 rows, fit on train only",
            "classic pipelines: TF-IDF + linear model for sentiment; tagging, features and gazetteers for NER",
            "when a classic model beats an LLM: cost, speed, volume, labelled data, privacy",
        ],
        brief=md(r"""
            - Classic NLP turns text into a table of counts, then trains an ordinary model on it.
            - **Clean** to fit the task: lowercase, strip HTML and URLs, normalise Unicode. Don't strip what carries signal (emojis and "!!!" matter for sentiment).
            - **Stopwords** ("the", "is") add little, but never drop **negations** for sentiment.
            - **Stemming** chops suffixes by rule (`studies` → `studi`). **Lemmatisation** looks words up (`studies` → `study`, `better` → `good`).
            - **Bag of words**: one column per word, value = count. Order is lost; **n-grams** like `not good` bring some back.
            - **TF-IDF** = how often a word is in this document × `log(N / documents containing it)`. Words in every document score 0.
            - TF-IDF + logistic regression is a strong, cheap text classifier.
            - **Trap:** fitting the vectoriser on test data, or building a new one for test. Fit on train, `transform` the rest.
        """),
        deep=md(r"""
            An LLM reads raw text. A classic model (logistic regression, naive Bayes, SVM) only reads numbers in fixed columns. Classic NLP is the recipe for building those columns. It is still everywhere: spam filters, ticket routing, search ranking, and as the baseline every text project should beat. Subword tokenisation and dense embeddings (later in this stage) are the modern versions of the same idea.

            ### Cleaning and normalising
            There is no universal cleaning; each step is a bet about what matters.
            - **Lowercase** merges `Refund` and `refund`, but also `US` and `us`.
            - **Unicode normalisation** (`unicodedata.normalize("NFKC", s)`) makes look-alike characters such as full-width digits match.
            - Strip **HTML tags and URLs**; replace numbers, emails or order ids with placeholders like `<NUM>` if the exact value doesn't matter.
            - Keep emojis, `!!!` and words like `not` when the task is sentiment.

            ### Stopwords, stemming, lemmatisation
            Stopwords are very common words. Removing them shrinks the vocabulary, which helped older models. Stock stopword lists often contain `not`, `no` and `never`, which flips "not good" into "good". Check the list, and skip stopword removal entirely for transformer models.

            A **stemmer** (Porter, Snowball) applies suffix rules: fast, no dictionary, sometimes ugly (`university` and `universe` both become `univers`). A **lemmatiser** uses a dictionary and the part of speech to return a real word (`was` → `be`). Lemmas are cleaner; stems are cheaper.

            ### Bag of words and n-grams
            Build a vocabulary from the training texts; each document becomes a row of counts. "not good, just bad" and "not bad, just good" get identical rows, because order is thrown away. Adding **bigrams** (pairs of neighbouring words) gives them columns like `not good` and `not bad`, at the cost of a much bigger, sparser table.

            ### TF-IDF by hand
            Raw counts reward words that are everywhere. TF-IDF multiplies a word's frequency in this document (**TF**) by how rare it is across documents (**IDF**):

            ```python
            import math
            docs = ["refund not received yet", "refund received thanks", "app crashes on login"]
            tokens = [d.split() for d in docs]
            N = len(tokens)

            def tfidf(word, doc):
                tf = doc.count(word) / len(doc)
                df = sum(word in d for d in tokens)      # documents containing the word
                return tf * math.log(N / df)

            for w in ["refund", "not", "received"]:
                print(w, round(tfidf(w, tokens[0]), 3))
            # refund 0.101
            # not 0.275
            # received 0.101
            ```
            `not` is in one document, so it scores highest for the first ticket. A word in all three would get `log(3/3) = 0`.

            scikit-learn's `TfidfVectorizer` uses a smoothed version, `idf = ln((1 + N) / (1 + df)) + 1`, so no word ever gets exactly 0, and it scales each row to length 1 (**L2 norm**) so long documents don't dominate. Its default token pattern drops one-character tokens like `5` or `a`. Fit it on training text only, then call `.transform` on validation and test so the columns mean the same thing everywhere. BM25, the keyword search in vector-search systems, is a tuned relative of TF-IDF.

            ### Classic pipelines
            - **Sentiment or topic:** clean → TF-IDF with unigrams and bigrams → logistic regression or linear SVM. Thousands of predictions per second on one CPU, and the weights show which words drove a decision.
            - **NER** (names, places, organisations): label each token with tags like `B-LOC` and `I-LOC` and train a sequence model (classically a CRF) on features such as capitalisation, word shape, suffixes and lists of known names (**gazetteers**). Strict formats like PIN codes or PAN numbers are often matched with plain regex.

            ### When classic beats an LLM
            - **Volume and cost:** millions of short texts a day cost far less on a CPU model than per-token API calls.
            - **Speed:** microseconds per text, no network.
            - **Enough labels:** with a few thousand labelled examples of a narrow task, TF-IDF + a linear model is often close to an LLM.
            - **Privacy and control:** runs on your machine, gives the same answer every time, and is easy to explain.

            An LLM wins with few or no labels, open-ended outputs, or text that needs real understanding.

            **Use it when** you need a fast baseline, a cheap high-volume classifier, or keyword features for search.
        """),
        interview=[
            card("What is TF-IDF, and why not just use word counts?",
                 "TF-IDF weights a word's count in a document by how rare it is across all documents, `tf × log(N / df)`. Raw counts let words that appear everywhere ('the', 'order') dominate; IDF pushes them toward zero so distinctive words stand out.",
                 twists=["A word appears in every document of the corpus. What is its IDF with `log(N / df)`, and why does scikit-learn's version not give exactly that?",
                         "Two tickets both say 'refund' once, but one is 5 words long and the other 200. Which gets the higher TF, and what does L2 normalisation do on top?"]),
            card("Stemming vs lemmatisation: what's the difference?",
                 "Stemming cuts suffixes by fixed rules, so it is fast but can produce non-words and merge unrelated words (`universe`, `university` → `univers`). Lemmatisation uses a dictionary and part of speech to return the real base word (`better` → `good`, `ran` → `run`).",
                 twists=["Which of the two can turn 'was' into 'be', and what extra information does it need to do that?"]),
            card("Should you always remove stopwords?",
                 "No. Many stock lists contain `not`, `no` and `never`, which destroys sentiment. Stopword removal helped bag-of-words models with small vocabularies; transformer models are trained on full sentences and should get raw text.",
                 twists=["After preprocessing, your sentiment model labels 'not worth the money' as positive. What did preprocessing probably remove?"],
                 trap=True),
            card("What does bag of words lose, and how do n-grams help?",
                 "It throws away word order, so sentences with the same words in a different order get identical vectors. N-grams add neighbouring word pairs or triples as extra columns, recovering short-range order such as 'not good', at the cost of a far larger and sparser vocabulary.",
                 twists=["Why does adding trigrams often make a model worse on a small dataset?"]),
            card("When would you pick TF-IDF + logistic regression over an LLM for text classification?",
                 "When volume is high, latency and cost must be low, there are enough labelled examples, the labels are a fixed set, or data must stay on your servers. It trains in seconds, predicts in microseconds and is easy to explain.",
                 twists=["You have zero labelled examples and need a working classifier by tomorrow. Which side wins now, and how could you get labels for the classic model later?"]),
            card("How was named entity recognition done before LLMs?",
                 "As sequence labelling: each token gets a tag such as `B-PER`, `I-PER` or `O`, and a model like a CRF predicts tags from features (capitalisation, word shape, prefixes and suffixes, neighbouring words, gazetteer lists). Fixed formats are often caught with regex.",
                 twists=["Why do you need separate `B-` and `I-` tags for 'New Delhi Railway Station' next to 'Mumbai'?"]),
        ],
        checks=[
            predict(r"""
                import math
                docs = [["chai", "is", "hot"], ["coffee", "is", "hot"], ["chai", "is", "sweet"]]
                N = len(docs)
                def idf(w):
                    return math.log(N / sum(w in d for d in docs))
                print(round(idf("is"), 2), round(idf("sweet"), 2))
            """, ["1.0 0.33", "0.0 1.1", "0.0 0.33", "1.1 0.0"], 1,
                    "`is` appears in all 3 documents, so IDF is `log(3/3) = 0`. `sweet` appears in 1, so `log(3) ≈ 1.1`. IDF rewards rarity; it is not a fraction like `1/3`."),
            predict(r"""
                from collections import Counter
                def grams(s, n):
                    w = s.split()
                    return Counter(tuple(w[i:i + n]) for i in range(len(w) - n + 1))
                a, b = "not good just bad", "not bad just good"
                print(grams(a, 1) == grams(b, 1), grams(a, 2) == grams(b, 2))
            """, ["True True", "False False", "True False", "False True"], 2,
                    "Both reviews use the same four words, so their unigram bags match even though they mean opposite things. Bigrams `('not', 'good')` and `('not', 'bad')` differ, which is why n-grams help sentiment."),
            fill("A sentiment pipeline removes stopwords but must keep negation. Fill the blank so this prints `['food', 'not', 'good']`.",
                 r"""
                 STOP = {"the", "is", "was", "a", "not"}
                 KEEP = ____
                 words = "the food was not good".split()
                 print([w for w in words if w not in STOP - KEEP])
                 """,
                 ["set()", "{\"good\"}", "{\"not\"}", "\"not\""], 2,
                 "`STOP - KEEP` takes `not` out of the stopword set, so it survives. An empty set or `{\"good\"}` leaves `not` in `STOP` and it gets dropped; a plain string can't be subtracted from a set.",
                 expect="['food', 'not', 'good']"),
            order("Arrange the cleaning function for food-delivery reviews so it prints `['honestly', 'pizza', 'cold', 'never', 'again']`.",
                  ["def clean(review, stop=frozenset({\"the\", \"was\", \"so\"})):",
                   "    text = review.lower()",
                   "    words = [w.strip(\".,!?\") for w in text.split()]",
                   "    words = [w for w in words if w and w not in stop]",
                   "    return words",
                   "print(clean(\"Honestly, the pizza was COLD. So, never again!\"))"],
                  "Lowercase first so `The` and `So` match the stopword set, strip punctuation next so `so,` becomes `so`, and only then filter. Filtering before stripping would let `so,` slip through.",
                  expect="['honestly', 'pizza', 'cold', 'never', 'again']"),
            review("An AI wrote this to score a review classifier on the test set. What's wrong?",
                   r"""
                   vec = TfidfVectorizer(ngram_range=(1, 2))
                   X_tr = vec.fit_transform(train["review"])
                   clf = LogisticRegression(max_iter=1000).fit(X_tr, train["label"])
                   X_te = TfidfVectorizer(ngram_range=(1, 2)).fit_transform(test["review"])
                   print(clf.score(X_te, test["label"]))
                   """,
                   ["Line 3: logistic regression can't be trained on a sparse matrix",
                    "Line 1: bigrams always cause overfitting",
                    "Line 4: a new vectoriser builds a different vocabulary, so test columns don't match training; use `vec.transform`",
                    "Nothing is wrong"], 2,
                   "Column 57 means one word in training and a different word (or nothing) in the new test matrix, so the score errors out or is garbage. Fit once on train and `transform` everything else. Sparse input is fine for logistic regression."),
            scenario("A food-delivery app must tag 2 million reviews a day as positive, negative or delivery issue for a dashboard. It has 40,000 labelled reviews. An LLM API was quoted at about ₹0.03 per review. What's the sensible first build?",
                     ["Send every review to the LLM; accuracy matters more than about ₹60,000 a day",
                      "TF-IDF with bigrams and logistic regression trained on the 40,000 labels, run on CPU; send only low-confidence reviews to the LLM",
                      "Pretrain a new language model on the reviews",
                      "Use keyword rules only, since labelled data isn't needed for them"], 1,
                     "A fixed label set, plenty of labels and huge volume is exactly where a classic model shines: near-zero cost per review and millisecond latency. Routing the uncertain few percent to an LLM keeps quality high. Rules alone miss too many phrasings."),
            scenario("On a college website's search, the query 'universities in Pune' also returns a page about 'the universe and black holes'. The search index uses a Porter stemmer. What's going on?",
                     ["The stemmer reduces both 'universities' and 'universe' to `univers`, so they match; a lemmatiser or no stemming on titles avoids it",
                      "TF-IDF gives 'universe' a high IDF, which forces it into results",
                      "Stopword removal deleted 'in Pune'",
                      "The pages were embedded with the wrong model"], 0,
                     "Rule-based stemmers chop suffixes without knowing meaning, so unrelated words can collapse to one stem. A lemmatiser keeps `university` and `universe` apart. IDF only weights terms; it doesn't create matches."),
            scenario(
                "You build a TF-IDF spam filter for SMS. The cleaning step lowercases, deletes every URL and every number. Recall on spam drops sharply. Why?",
                ["Lowercasing removes the meaning of words",
                 "URLs and amounts (like 'win 5000 now') are strong spam signals; replace them with tokens such as <url> and <num> instead of deleting them",
                 "TF-IDF can't handle short texts like SMS",
                 "Spam detection needs stemming, not cleaning"], 1,
                "Cleaning choices depend on the task. For spam, the presence of a link or a money amount matters more than its exact value. Swapping each for a placeholder token keeps the signal while shrinking the vocabulary.",
            ),
            scenario(
                "A pharmacy chain wants medicine names pulled out of scanned bills. It has a list of 20,000 known drug names and only 300 labelled bills. What's a sound classic first approach?",
                ["Train a transformer from scratch on the 300 bills",
                 "Match against the drug-name list (a gazetteer), plus simple features like capitalisation and nearby dosage words ('mg', 'tab') for a small tagger",
                 "Use bag of words over the whole bill and classify it",
                 "Remove all stopwords and numbers, then guess the longest word"], 1,
                "Classic NER combines lookup lists with token features. A gazetteer catches known names right away, and features around a token help with spelling variants. Removing numbers would throw away the dosage clues.",
            ),
            predict(
                """
                import unicodedata
                a = "cafe\\u0301"     # 'e' followed by a combining accent
                b = "caf\\u00e9"      # a single accented 'e'
                print(a == b, unicodedata.normalize("NFC", a) == b)
                """, ["False True", "True True", "False False", "True False"], 0,
                "Both strings look like 'café' on screen, but they're made of different code points, so they don't match. Unicode normalisation (NFC here) turns them into one form, so counts and lookups don't split one word into two.",
            ),
            fill(
                "You want the TF-IDF vocabulary to include two-word phrases like 'not good'. Fill the blank.",
                """
                from sklearn.feature_extraction.text import TfidfVectorizer
                vec = TfidfVectorizer(ngram_range=(1, ____)).fit(["food not good", "food good"])
                print("not good" in vec.vocabulary_)
                """,
                ["2", "1", "0"], 0,
                "`ngram_range=(1, 2)` keeps single words and adjacent pairs, which brings back short-range order. `(1, 1)` is the default, words only. `(1, 0)` is invalid and raises an error.",
                expect="True",
            ),
        ],
        docs="https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction",
        hook=hook(
            picture="Bag of words is tipping a sentence into a jar and counting the word slips. TF-IDF then asks how special each slip is: 'the' is in every jar in the shop, so it's worth nothing; 'refund' is in only a few, so it tells you what this jar is about.",
            remember="Count the words, then weight each by how rare it is across documents. Order is gone unless you add n-grams.",
        ),
    ),

    # ------------------------------------------------------------------ tokenisation
    topic(
        "ai-nlp-tokenisation", "Tokenisation: turning text into numbers", "core", 3, 4, 18,
        covers=[
            "models read integer token ids, not characters or words",
            "word-level vs character-level vs subword tokenisers",
            "BPE in plain words: start from characters or bytes, merge the most frequent pair, repeat",
            "tokens are not words: common words are one token, rare words, names, numbers and code split up",
            "vocabulary size and its trade-off; unknown tokens and byte-level fallback",
            "special tokens (start, end, padding, chat role markers)",
            "token counts set cost, speed and how much fits in the context window",
            "each model has its own tokeniser; counts differ across models and languages",
        ],
        brief=md(r"""
            - A model never sees text. A **tokeniser** maps text to integer **token ids** from a fixed **vocabulary**, and back.
            - Word-level vocabularies explode and can't handle new words. Character-level makes sequences very long. **Subword** tokenisers sit in between.
            - **BPE** (byte pair encoding): start with single characters (or bytes), find the most frequent adjacent pair in the training text, merge it into a new token, repeat until the vocabulary is the size you want.
            - **Tokens are not words.** `" the"` may be one token; a rare surname, a long number or non-English text can be many.
            - **Special tokens** mark things like end of text, padding or chat roles.
            - You pay for, wait for and fit **tokens**, not words or characters.
            - **Trap:** estimating prompt length with `len(text.split())`. Count with the model's own tokeniser.
        """),
        deep=md(r"""
            Neural networks do maths on numbers, so text has to become a list of integers first. The tokeniser is a fixed lookup learned before the model is trained, and the model is stuck with it.

            ```python
            # what a tokeniser does, conceptually
            text  = "unbelievable prices"
            tokens = ["un", "believ", "able", " prices"]   # depends on the tokeniser
            ids    = [403, 18211, 540, 7397]                # positions in its vocabulary
            ```

            ### Three ways to split text
            - **Words:** every distinct word needs its own entry, so the vocabulary is huge and any unseen word (a typo, a new product name) becomes an unknown token.
            - **Characters:** tiny vocabulary, nothing is unknown, but sequences get several times longer and each token carries little meaning.
            - **Subwords:** frequent words stay whole, rare words break into reusable pieces. This is what modern language models use.

            ### BPE in plain words
            Byte pair encoding learns its vocabulary from a training corpus:
            1. Start with every single character (or every byte) as a token.
            2. Count every adjacent pair of tokens in the corpus.
            3. Merge the most frequent pair into one new token and record the merge.
            4. Repeat until the vocabulary reaches a target size.

            ```python
            from collections import Counter
            words = ["low", "lower", "lowest", "slow"]
            pairs = Counter(a + b for w in words for a, b in zip(w, w[1:]))
            print(pairs.most_common(2))   # [('lo', 4), ('ow', 4)]
            ```
            After a few merges, `low` is one token and `lowest` becomes `low` + `est`. To tokenise new text, the learned merges are applied in the same order. **Byte-level BPE** starts from the 256 byte values, so any string (emoji, any script) can be encoded with no unknown token. WordPiece (used by BERT) and Unigram are related subword methods with different rules for choosing pieces.

            ### Vocabulary size is a trade-off
            A bigger vocabulary means shorter sequences but a larger embedding table and output layer, and rarer tokens that get less training. Vocabularies of tens of thousands to a few hundred thousand tokens are common.

            ### Special tokens
            Tokenisers reserve ids for structure: end of sequence, padding for batches, separators, and in chat models markers for system, user and assistant turns. Chat APIs add these for you, which is one reason a short message still costs a few extra tokens.

            ### Why counts matter
            - **Cost:** APIs bill per input and output token.
            - **Speed:** output is produced one token at a time, so more output tokens means more waiting.
            - **Context window:** the limit is in tokens, input and output together.
            - **Fairness across languages and content:** text in languages that were rare in the tokeniser's training data, and things like long numbers, URLs or base64, often take many more tokens for the same content.
            - **Odd behaviour:** a model can struggle to count letters in a word because it sees `"strawberry"` as a few chunks, not ten letters.

            Each model family has its own tokeniser, so the same text gives different counts on different models. When the number matters, count with the tokeniser that matches the model (for open models, the Hugging Face `AutoTokenizer` for that checkpoint).

            **Use it when** you estimate cost, check a prompt fits, debug strange output on numbers or spelling, or prepare text for a model.
        """),
        interview=[
            card("What is tokenisation and why do LLMs use subword tokens?",
                 "Tokenisation maps text to integer ids from a fixed vocabulary. Subwords keep common words as single tokens while splitting rare words into known pieces, so the vocabulary stays manageable, sequences stay reasonably short, and no word is truly unknown.",
                 twists=["Why not just use one token per word?",
                         "What goes wrong with a purely character-level model?"]),
            card("Explain byte pair encoding in plain words.",
                 "Start with single characters or bytes as tokens. Repeatedly find the most frequent adjacent pair in the training text and merge it into a new token, until the vocabulary hits a target size. New text is tokenised by replaying those merges in order.",
                 twists=["After BPE training, why might `lowest` become `low` + `est`?",
                         "What does starting from bytes instead of characters buy you?"]),
            card("Is one token the same as one word?",
                 "No. Common words, often with their leading space, can be one token; rare words, names, numbers, code and many non-English words split into several. Count with the model's tokeniser rather than words or characters.",
                 twists=["Your prompt has 6,000 words and the limit is 8,000 tokens. Is it safe?"], trap=True),
            card("Why do token counts matter when building an LLM app?",
                 "You are billed per token, latency grows with output tokens, and the context window limit counts input plus output tokens. Token-heavy inputs (long numbers, some languages, pasted data) cost more than their word count suggests.",
                 twists=["Two prompts have the same number of characters. Why might one cost noticeably more?"]),
            card("Why do LLMs often fail to count the letters in a word?",
                 "They see tokens, not characters. A word may be two or three subword chunks, so the individual letters are not directly visible in the input.",
                 twists=["Which tokeniser design would make letter counting trivially easy, and what would it cost?"]),
        ],
        checks=[
            predict(r"""
                from collections import Counter
                words = ["low", "lower", "lowest", "slow"]
                pairs = Counter(a + b for w in words for a, b in zip(w, w[1:]))
                print(pairs.most_common(1)[0])
            """, ["('lo', 4)", "('ow', 4)", "('we', 2)", "('low', 4)"], 0,
                    "`lo` and `ow` both appear 4 times; `most_common` keeps first-seen order on ties, so `lo` wins. BPE would merge that pair first."),
            review("An AI wrote this to stop prompts from overflowing an 8,000-token context window. What's wrong?",
                   r"""
                   def fits_context(prompt, max_tokens=8000):
                       return len(prompt.split()) <= max_tokens
                   """,
                   ["Line 2: counts words, not tokens; most text has more tokens than words, so long prompts slip through",
                    "Line 2: should use `<` instead of `<=`",
                    "Line 1: the default should be 4,000",
                    "Nothing is wrong"], 0,
                   "Token count is usually higher than word count, and much higher for numbers, code or some languages. Count with the model's tokeniser and leave room for the output."),
            concept("Which statement about BPE is NOT true?",
                    ["It needs a dictionary of English words to work",
                     "It learns merges from frequent adjacent pairs",
                     "Byte-level BPE can encode any string without an unknown token",
                     "The same text can get different token counts under different tokenisers"], 0,
                    "BPE is learned purely from pair frequencies in a corpus; it needs no word list and works for any language or code."),
        ],
        docs="https://huggingface.co/docs/transformers/tokenizer_summary",
    ),

    # ------------------------------------------------------------------ embeddings
    topic(
        "ai-nlp-embeddings", "Embeddings: meaning as vectors", "core", 3, 4, 18,
        covers=[
            "one-hot ids carry no similarity; dense embeddings do",
            "word embeddings: one fixed vector per word (word2vec, GloVe) and the polysemy problem",
            "contextual token embeddings from transformers",
            "sentence and document embeddings for search and clustering",
            "cosine similarity: formula, range, and normalise-then-dot",
            "what 'meaning as direction' means",
            "limits: negation, similar is not relevant, model-specific spaces, bias",
        ],
        brief=md(r"""
            - An **embedding** is a dense vector (hundreds to thousands of numbers) where similar meanings land near each other. One-hot ids can't express that.
            - **Word embeddings** (word2vec, GloVe) give each word one fixed vector, so "bank" (river) and "bank" (money) share one.
            - Transformers produce **contextual** vectors: the same word gets a different vector in each sentence.
            - **Sentence embeddings** squeeze a whole text into one vector, used for search, clustering and deduplication.
            - **Cosine similarity** = `a·b / (|a||b|)`, from -1 to 1. It compares direction and ignores length. Normalise vectors to length 1 and a plain dot product is the cosine.
            - Limits: "I love it" and "I don't love it" can score close; vectors from different models can't be compared.
            - **Trap:** ranking by raw dot product on unnormalised vectors, which favours long vectors over relevant ones.
        """),
        deep=md(r"""
            A token id like `4512` says nothing about meaning; id 4512 is not "closer" to 4513. An **embedding** replaces each item with a learned vector so that geometry carries meaning: items used in similar ways end up pointing in similar directions.

            ### Word embeddings
            word2vec and GloVe learn one vector per vocabulary word from which words appear near each other. They showed that some relationships appear as rough directions; the famous `king - man + woman ≈ queen` works approximately for some pairs, not reliably. Their big limit is **one vector per word**: every sense of "bank" or "apple" is blended together.

            ### Contextual and sentence embeddings
            Inside a transformer, every token's vector is updated by attention to the rest of the sentence, so "bank" next to "river" ends up somewhere else from "bank" next to "loan". A **sentence embedding model** is trained so that one vector for the whole text (often a pooled or special-token output) is close for texts that mean similar things. That single vector is what you store for semantic search and RAG.

            ### Cosine similarity
            ```python
            import numpy as np
            def cos(a, b):
                return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

            a = np.array([1.0, 2.0, 0.0])
            print(cos(a, 2 * a))                        # 1.0  same direction, length ignored
            print(cos(a, np.array([0.0, 0.0, 3.0])))    # 0.0  unrelated (orthogonal)
            ```
            Range: 1 same direction, 0 orthogonal, -1 opposite. In practice many text embedding models give mostly positive scores, so judge scores relative to each other, not against a universal threshold.

            For many vectors, **normalise once** and use matrix products:
            ```python
            D = docs / np.linalg.norm(docs, axis=1, keepdims=True)
            q = query / np.linalg.norm(query)
            scores = D @ q          # cosine for every doc at once
            top3 = np.argsort(-scores)[:3]
            ```
            Without normalising, `D @ q` is a raw dot product: a long vector can beat a better-aligned short one. Some embedding models already return unit-length vectors; check rather than assume, since normalising again is cheap.

            ### "Meaning as direction" and its limits
            Each embedding is a point in a high-dimensional space, and the angle between two points is the similarity. Useful, but:
            - **Similar is not relevant.** "How do I reset my password?" is close to "How do I reset my router?" by topic, yet the second does not answer the first.
            - **Negation and small words** often barely move the vector.
            - **Spaces are model-specific.** Vectors from two different models (or two versions) live in unrelated spaces; re-embed everything when you switch.
            - **Bias:** embeddings learn associations from their training text, including stereotypes.
            - **Long texts get blurred.** One vector for a long document averages many topics, which is why RAG chunks text first.

            **Use it when** you need search by meaning, clustering, deduplication, recommendations or features for a classifier.
        """),
        interview=[
            card("What is an embedding, and why not just use one-hot vectors?",
                 "An embedding is a learned dense vector where similar items are close together. One-hot vectors are huge, sparse and all equally far apart, so they carry no notion of similarity.",
                 twists=["In a one-hot encoding, what is the cosine similarity between any two different words?"]),
            card("What is cosine similarity and why is it preferred over Euclidean distance for text embeddings?",
                 "It is the dot product divided by both lengths, so it measures the angle and ignores magnitude. Embedding length often reflects things like text length or frequency rather than meaning. On unit-normalised vectors, cosine and Euclidean distance give the same ranking.",
                 twists=["If every vector is normalised to length 1, how are dot product, cosine and Euclidean distance related?",
                         "What would break if you ranked documents by raw dot product on unnormalised vectors?"]),
            card("How do word2vec embeddings differ from contextual embeddings from a transformer?",
                 "word2vec gives one fixed vector per word regardless of context, so all senses of a word share it. A transformer produces a different vector for each occurrence, shaped by the surrounding tokens.",
                 twists=["How many vectors does word2vec have for 'bank'? How many might BERT produce in a document that uses it 5 times?"]),
            card("What are the limits of embedding similarity for search?",
                 "Similar topic is not the same as answering the question, negation often barely changes the vector, long texts get averaged into a blur, and scores are only comparable within one model's space.",
                 twists=["You upgrade your embedding model but keep the old document vectors. What happens to search?"], trap=True),
        ],
        checks=[
            predict(r"""
                import numpy as np
                def cos(x, y):
                    return float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y)))
                a = np.array([1.0, 2.0, 0.0])
                b = np.array([2.0, 4.0, 0.0])
                c = np.array([0.0, 0.0, 3.0])
                print(round(cos(a, b), 3), round(cos(a, c), 3))
            """, ["1.0 0.0", "0.5 0.0", "10.0 0.0", "1.0 -1.0"], 0,
                    "`b` is `a` scaled by 2, so the angle is zero and cosine is 1. `c` is orthogonal to `a`, so cosine is 0, not -1."),
            predict(r"""
                import numpy as np
                q = np.array([1.0, 0.0])
                docs = np.array([[3.0, 3.0], [1.0, 0.1]])
                dot = docs @ q
                cosine = dot / np.linalg.norm(docs, axis=1)
                print(int(dot.argmax()), int(cosine.argmax()))
            """, ["0 1", "0 0", "1 1", "1 0"], 0,
                    "The long vector `[3, 3]` wins on raw dot product, but `[1, 0.1]` points almost exactly along the query, so it wins on cosine."),
            review("An AI wrote this semantic search. What's wrong?",
                   r"""
                   import numpy as np

                   def search(query_vec, doc_vecs, k=3):
                       scores = doc_vecs @ query_vec
                       return np.argsort(-scores)[:k]
                   """,
                   ["Line 4: raw dot product on unnormalised vectors favours long vectors; normalise first for cosine",
                    "Line 5: `argsort(-scores)` returns the lowest scores",
                    "Line 4: should be `query_vec @ doc_vecs.T`",
                    "Nothing is wrong"], 0,
                   "Unless the vectors are already unit length, the dot product mixes direction with magnitude. Divide each row and the query by their norms, then the dot product is the cosine."),
        ],
        skill="ml-embeddings",
    ),

    # ------------------------------------------------------------------ attention
    topic(
        "ai-nlp-attention", "Attention: queries, keys and values", "interview", 3, 5, 25,
        covers=[
            "why attention: every token can look at every other token directly",
            "queries, keys and values as three learned projections",
            "scaled dot-product attention: softmax(QK^T / sqrt(d_k)) V",
            "why divide by sqrt(d_k)",
            "softmax runs over keys, one row per query",
            "a tiny numeric example by hand",
            "causal masking with -inf above the diagonal",
            "self-attention vs cross-attention",
            "cost grows with the square of sequence length",
        ],
        brief=md(r"""
            - **Attention** lets each token build its new vector as a weighted mix of all tokens' information, with weights it computes on the fly.
            - Each token is projected three ways: a **query** (what I'm looking for), a **key** (what I contain), a **value** (what I hand over).
            - Scores are `Q @ K.T / sqrt(d_k)`; a **softmax over each row** turns them into weights that sum to 1; output is `weights @ V`.
            - Dividing by `sqrt(d_k)` stops large dot products from making softmax nearly one-hot, which would kill gradients.
            - **Causal masking** sets scores for future positions to `-inf` so a decoder can't peek ahead.
            - **Self-attention**: Q, K, V from the same sequence. **Cross-attention**: Q from one sequence, K and V from another.
            - Cost is O(n²) in sequence length.
            - **Trap:** softmax over the wrong axis, so weights don't sum to 1 per query.
        """),
        deep=md(r"""
            Older sequence models (RNNs) passed information step by step, so word 1 reached word 50 only through 49 updates. Attention lets every position read from every other position in one step, and the model learns which ones matter.

            ### Queries, keys, values
            For input vectors `X` (shape `n × d_model`), three learned weight matrices give:
            ```python
            Q = X @ W_q    # n × d_k   "what each token is looking for"
            K = X @ W_k    # n × d_k   "what each token offers to be matched on"
            V = X @ W_v    # n × d_v   "the information each token passes on"
            ```
            Think of a fuzzy dictionary lookup: a query is compared to every key, and instead of returning one value you get a blend of all values, weighted by how well each key matched.

            ### Scaled dot-product attention
            ```python
            import numpy as np
            def attention(Q, K, V, mask=None):
                scores = Q @ K.T / np.sqrt(K.shape[-1])      # n_q × n_k
                if mask is not None:
                    scores = np.where(mask, -np.inf, scores)
                w = np.exp(scores - scores.max(axis=-1, keepdims=True))
                w = w / w.sum(axis=-1, keepdims=True)        # each row sums to 1
                return w @ V, w
            ```
            Row `i` of `w` says how much query `i` takes from each key. The softmax must run along the **key** axis (the last one).

            ### Why divide by sqrt(d_k)?
            If query and key entries are roughly unit variance, their dot product has variance about `d_k`. With `d_k = 64`, raw scores would swing by around ±8 or more, softmax would put almost all weight on one key, and gradients through the others would be close to zero. Dividing by `sqrt(d_k)` keeps scores in a range where softmax stays soft.

            ### A tiny example by hand
            One query `[1, 0]`, two keys `[1, 0]` and `[0, 1]`, values `10` and `20`:
            - scores: `[1, 0] / sqrt(2)` = `[0.707, 0]`
            - softmax: `[0.67, 0.33]`
            - output: `0.67 × 10 + 0.33 × 20 ≈ 13.3`

            The query matched the first key better, so the output leans toward its value but still includes some of the second.

            ### Causal masking
            A model that generates left to right must not see future tokens during training, or it would learn to copy the answer. Mask every position above the diagonal:
            ```python
            n = 3
            mask = np.triu(np.ones((n, n), dtype=bool), k=1)   # True = blocked
            _, w = attention(np.zeros((n, 2)), np.zeros((n, 2)), np.eye(n), mask)
            print(np.round(w, 3).tolist())
            # [[1.0, 0.0, 0.0], [0.5, 0.5, 0.0], [0.333, 0.333, 0.333]]
            ```
            `exp(-inf)` is 0, so blocked positions get zero weight. Token 0 sees only itself; token 2 sees all three.

            ### Self vs cross attention
            In **self-attention** Q, K and V come from the same sequence. In **cross-attention** (encoder-decoder models, or text attending to image features), queries come from the decoder and keys/values from the encoder's output.

            ### Cost
            The score matrix is `n × n`, so time and memory grow with the square of the sequence length. Doubling the context roughly quadruples attention work, which is why long context is expensive and why there is so much work on efficient attention kernels.

            **Use it when** explaining how transformers mix information across tokens, debugging shapes, or reasoning about long-context cost.
        """),
        interview=[
            card("Explain queries, keys and values.",
                 "Each token's vector is linearly projected three ways. A query is compared with every key by dot product to get relevance scores; softmax turns them into weights; the output is the weighted sum of the values. It is a soft, learned lookup.",
                 twists=["Why use separate key and value projections instead of one?",
                         "In cross-attention, which of Q, K, V come from the encoder?"]),
            card("Write the formula for scaled dot-product attention and explain the scaling.",
                 "`softmax(QK^T / sqrt(d_k)) V`. Dot products grow with dimension (variance about `d_k`), which would push softmax into a near one-hot regime with tiny gradients. Dividing by `sqrt(d_k)` keeps the scores at a sensible scale.",
                 twists=["What would break if you dropped the `sqrt(d_k)` with `d_k = 128`?",
                         "Why `sqrt(d_k)` and not `d_k`?"]),
            card("What is causal masking and why is it needed?",
                 "In a decoder, each position may only attend to itself and earlier positions. Scores for future positions are set to `-inf` before softmax so their weights are exactly zero. Without it the model would see the token it is supposed to predict during training.",
                 twists=["Why `-inf` and not 0 in the masked scores?"], trap=True),
            card("What is the time and memory complexity of self-attention in sequence length?",
                 "O(n²): every query is scored against every key, giving an n × n matrix per head per layer. Doubling the context roughly quadruples that work.",
                 twists=["Your context goes from 4k to 32k tokens. Roughly how much bigger is each attention score matrix?"]),
            card("Along which axis does the softmax run in attention?",
                 "Along the keys (the last axis of the score matrix), so for each query the weights over all keys sum to 1.",
                 twists=["If you softmax along axis 0 instead, what sums to 1?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                Q = np.array([[1.0, 0.0]])
                K = np.array([[1.0, 0.0], [0.0, 1.0]])
                V = np.array([[10.0], [20.0]])
                s = Q @ K.T / np.sqrt(2)
                w = np.exp(s) / np.exp(s).sum(axis=-1, keepdims=True)
                print(np.round(w, 2).tolist(), round(float((w @ V)[0, 0]), 1))
            """, ["[[0.67, 0.33]] 13.3", "[[1.0, 0.0]] 10.0", "[[0.5, 0.5]] 15.0", "[[0.73, 0.27]] 12.7"], 0,
                    "Scores are `[0.707, 0]`; softmax gives about `[0.67, 0.33]`, so the output is a blend leaning toward the first value: about 13.3."),
            predict(r"""
                import numpy as np
                n = 3
                scores = np.zeros((n, n))
                scores[np.triu(np.ones((n, n), dtype=bool), k=1)] = -np.inf
                w = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)
                print(np.round(w[1], 3).tolist())
            """, ["[0.5, 0.5, 0.0]", "[0.333, 0.333, 0.333]", "[0.0, 1.0, 0.0]", "[1.0, 0.0, 0.0]"], 0,
                    "Row 1 can see positions 0 and 1; position 2 is masked to `-inf`, which becomes weight 0. Equal scores split the rest evenly."),
            review("An AI wrote this attention function. What's wrong?",
                   r"""
                   import numpy as np

                   def attention(Q, K, V):
                       scores = Q @ K.T / np.sqrt(K.shape[1])
                       w = np.exp(scores - scores.max())
                       w = w / w.sum(axis=0, keepdims=True)
                       return w @ V
                   """,
                   ["Line 6: normalises down each column (over queries); it must sum over keys with `axis=-1`",
                    "Line 4: should divide by `K.shape[1]`, not its square root",
                    "Line 5: subtracting the max changes the result",
                    "Nothing is wrong"], 0,
                   "Each query's weights over the keys must sum to 1, which is a softmax along the last axis. Subtracting the max is a standard stability trick and does not change softmax."),
        ],
        skill="ml-attention",
    ),

    # ------------------------------------------------------------------ transformer
    topic(
        "ai-nlp-transformer", "The transformer architecture", "interview", 3, 5, 25,
        covers=[
            "token embeddings in, logits over the vocabulary out",
            "positional information: attention alone ignores order; learned, sinusoidal and rotary positions",
            "the block: attention then a position-wise feed-forward network",
            "multi-head attention: split, attend in parallel, concatenate, project",
            "residual connections and layer norm; pre-norm vs post-norm",
            "stacking N identical blocks",
            "encoder-only, decoder-only and encoder-decoder models",
            "why transformers replaced RNNs: parallel training over the sequence",
        ],
        brief=md(r"""
            - Input: token ids → **embedding** vectors + **positional** information. Output: **logits**, one score per vocabulary token.
            - Attention by itself ignores word order, so position is added: learned position vectors, fixed sinusoids, or **rotary** embeddings (RoPE) applied to Q and K.
            - A **block** = multi-head self-attention, then a small **feed-forward** MLP applied to each position. Models stack many identical blocks.
            - **Multi-head**: split `d_model` into `h` heads, run attention in each, concatenate, project back. Heads can track different relations.
            - **Residuals** (`x + sublayer(x)`) and **layer norm** keep deep stacks trainable. Most modern LLMs normalise before each sublayer (**pre-norm**).
            - **Encoder** (BERT): sees both directions, good for understanding. **Decoder** (GPT): causal, generates. **Encoder-decoder** (T5, original transformer): input → output tasks like translation.
            - **Trap:** thinking self-attention knows word order on its own.
        """),
        deep=md(r"""
            The transformer was introduced in 2017 for machine translation. Almost every current language model is a variation of it.

            ### Data flow in a decoder-only LLM
            ```python
            x = token_embedding[ids]            # (seq, d_model)
            # position information is added here, or inside attention (RoPE)
            for block in blocks:                # N identical blocks
                x = x + attn(norm1(x))          # mix information across tokens
                x = x + ffn(norm2(x))           # process each token on its own
            logits = norm_f(x) @ W_vocab        # (seq, vocab_size)
            ```
            The logits at the last position are the model's scores for the next token.

            ### Why position must be added
            Self-attention treats its input as a set: shuffle the tokens and the outputs shuffle the same way, with identical values. So "dog bites man" and "man bites dog" would look alike. Fixes:
            - **Sinusoidal** encodings (original paper): fixed sine/cosine patterns added to embeddings.
            - **Learned** position embeddings (BERT, GPT-2): one trained vector per position, capped at a maximum length.
            - **Rotary** embeddings (RoPE), used by many recent LLMs: rotate query and key vectors by an angle that depends on position, so attention scores depend on relative distance.

            ### Multi-head attention
            Rather than one attention over `d_model` dimensions, split into `h` heads of size `d_model / h`:
            ```python
            import numpy as np
            x = np.zeros((2, 10, 512))                  # batch, seq, d_model
            h = 8
            heads = x.reshape(2, 10, h, 512 // h).transpose(0, 2, 1, 3)
            print(heads.shape)                          # (2, 8, 10, 64)
            ```
            Each head has its own Q, K, V projections and its own attention pattern; one may follow syntax, another nearby words. Outputs are concatenated back to `d_model` and passed through an output projection. The cost is similar to one big head.

            ### Feed-forward network
            After attention, each position goes through the same two-layer MLP, typically widening to about 4× `d_model` with a non-linearity (ReLU in the original, GELU or gated variants in newer models). Attention moves information between tokens; the feed-forward layers do much of the per-token processing, and a large share of the parameters live here.

            ### Residuals and layer norm
            Each sublayer adds its output to its input (`x + f(x)`), so gradients have a direct path through dozens of layers and each block learns a correction rather than a full rewrite. **Layer norm** normalises each token's vector to stable mean and variance. The original paper applied it after the residual add (**post-norm**); most modern LLMs apply it before each sublayer (**pre-norm**), which tends to train more stably in deep stacks.

            ### Three families
            - **Encoder-only** (BERT): no causal mask, every token sees the whole input. Used for classification, tagging and embeddings.
            - **Decoder-only** (GPT-style): causal mask, predicts the next token. Most chat LLMs.
            - **Encoder-decoder** (original transformer, T5): the encoder reads the input fully, the decoder generates while cross-attending to it. Natural for translation and summarisation.

            ### Why it replaced RNNs
            An RNN must process token 1 before token 2. A transformer computes all positions of a training sequence at once with matrix multiplications, which suits GPUs, and any two tokens are one attention step apart. The price is O(n²) attention cost in sequence length.

            **Use it when** reading model cards, choosing an encoder vs a decoder model, or answering "walk me through a transformer block".
        """),
        interview=[
            card("Walk me through a transformer block.",
                 "Input vectors go through multi-head self-attention, which mixes information across positions, with a residual add and layer norm. Then a position-wise feed-forward MLP, again with residual and norm. Models stack many such blocks, then project to vocabulary logits.",
                 twists=["Which part of the block moves information between tokens, and which processes each token alone?",
                         "Where do pre-norm and post-norm put the layer norm?"]),
            card("Why does a transformer need positional encodings?",
                 "Self-attention is permutation-equivariant: reorder the inputs and the outputs are reordered the same way with the same values. Without position information, word order would be invisible. Sinusoidal, learned or rotary position encodings fix that.",
                 twists=["Which is NOT true: (a) RoPE rotates Q and K by position, (b) learned position embeddings have a maximum length, (c) self-attention knows order without them."], trap=True),
            card("What is multi-head attention and why use it?",
                 "The model dimension is split into several heads, each with its own Q, K, V projections and attention pattern. Their outputs are concatenated and projected. Different heads can focus on different relationships at about the same cost as one big head.",
                 twists=["With `d_model = 768` and 12 heads, what is each head's dimension?"]),
            card("What do residual connections do in a transformer?",
                 "They add each sublayer's input to its output, giving gradients a direct path through deep stacks and letting each layer learn a small correction. Without them very deep transformers are hard to train.",
                 twists=["What would likely happen if you removed the residual adds from a 48-layer model?"]),
            card("Encoder-only vs decoder-only vs encoder-decoder: when would you use each?",
                 "Encoder-only (BERT-style) sees the whole input both ways: classification, tagging, embeddings. Decoder-only (GPT-style) is causal and generates text: chat and completion. Encoder-decoder suits mapping one sequence to another, like translation or summarisation.",
                 twists=["You need sentence embeddings for search. Which family is the natural first pick and why?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                x = np.zeros((2, 10, 512))
                h = 8
                heads = x.reshape(2, 10, h, 512 // h).transpose(0, 2, 1, 3)
                print(heads.shape)
            """, ["(2, 8, 10, 64)", "(2, 10, 8, 64)", "(8, 2, 10, 64)", "(2, 8, 64, 10)"], 0,
                    "Reshape splits 512 into 8 heads of 64, giving `(2, 10, 8, 64)`; the transpose moves heads before the sequence axis."),
            predict(r"""
                import numpy as np
                rng = np.random.default_rng(0)
                X = rng.normal(size=(4, 3))
                def attn(X):
                    s = X @ X.T / np.sqrt(3)
                    w = np.exp(s - s.max(axis=1, keepdims=True))
                    w = w / w.sum(axis=1, keepdims=True)
                    return w @ X
                print(np.allclose(attn(X[::-1]), attn(X)[::-1]))
            """, ["True", "False", "Error: ValueError"], 0,
                    "Reversing the input just reverses the output rows with the same values: attention without positional information cannot tell order apart."),
            review("An AI wrote this pre-norm transformer block in PyTorch. What's wrong?",
                   r"""
                   class Block(nn.Module):
                       def forward(self, x):
                           x = self.attn(self.norm1(x))
                           x = x + self.ffn(self.norm2(x))
                           return x
                   """,
                   ["Line 3: the residual is missing; it should be `x = x + self.attn(self.norm1(x))`",
                    "Line 4: the feed-forward must come before attention",
                    "Line 3: layer norm must come after attention, never before",
                    "Nothing is wrong"], 0,
                   "Line 3 throws away the input instead of adding to it, breaking the residual stream. Pre-norm (norm before the sublayer) is valid and common."),
        ],
        skill="ml-attention",
    ),

    # ------------------------------------------------------------------ pretraining
    topic(
        "ai-nlp-pretraining", "Pretraining and fine-tuning", "interview", 3, 5, 22,
        covers=[
            "self-supervised pretraining on raw text: labels come from the text itself",
            "next-token (causal) objective and how one sentence gives many training examples",
            "masked language modelling (BERT masks about 15% of tokens)",
            "BERT-style encoders vs GPT-style decoders: what each is good at",
            "fine-tuning: continue training on task data",
            "instruction tuning and preference tuning, in plain words",
            "LoRA: freeze weights, train a small low-rank update",
            "choosing between prompting, RAG and fine-tuning; catastrophic forgetting",
        ],
        brief=md(r"""
            - **Pretraining** learns from huge amounts of raw text with no human labels: the text supplies its own targets.
            - **Next-token** objective (GPT-style): predict token `t+1` from tokens up to `t`. Every position in a sequence is a training example.
            - **Masked** objective (BERT): hide about 15% of tokens and predict them from both sides.
            - Encoders trained this way are strong for classification and embeddings; decoders for generation.
            - **Fine-tuning** continues training a pretrained model on smaller, task-specific data.
            - **Instruction tuning** fine-tunes on (instruction, good response) pairs so the model follows requests; **preference tuning** (RLHF, DPO) then nudges it toward answers people prefer.
            - **LoRA** freezes the original weights and trains two small matrices whose product is the update, a tiny fraction of the parameters.
            - **Trap:** fine-tuning to add fresh facts. Retrieval usually works better for that.
        """),
        deep=md(r"""
            ### Pretraining: labels for free
            The model reads raw text and the text itself provides targets, so no one has to label anything. This is called **self-supervised** learning.

            **Next-token prediction** (causal language modelling): shift the sequence by one.
            ```python
            tokens  = ["The", "cat", "sat", "down"]
            inputs  = tokens[:-1]   # ['The', 'cat', 'sat']
            targets = tokens[1:]    # ['cat', 'sat', 'down']
            ```
            With a causal mask, position `i` sees only `inputs[:i+1]` and is trained to predict `targets[i]`, so one sequence of length n gives n-1 predictions in a single forward pass. The loss is cross-entropy on the true next token.

            **Masked language modelling** (BERT): pick about 15% of tokens, replace most of them with a `[MASK]` token (some with a random token or left unchanged), and predict the originals using context on both sides. Only the selected positions contribute to the loss.

            ### BERT style vs GPT style
            - **BERT-style encoder:** sees the whole input in both directions, trained on masked tokens, good at classification, tagging and embeddings.
            - **GPT-style decoder:** sees only earlier tokens, trained on the next token, good at generating text and chat.

            A masked model can't generate fluently left to right; a causal model only gets one-sided context for each token, but that is exactly what generation needs.

            ### Fine-tuning
            Start from pretrained weights and keep training on your task's data, usually with a lower learning rate. For an encoder, add a small classification head on top. Risks: **overfitting** small datasets and **catastrophic forgetting**, where the model loses general skills it had.

            ### Instruction tuning and preference tuning
            A raw pretrained model continues text; ask it a question and it may continue with more questions. **Instruction tuning** (supervised fine-tuning) trains on many examples of instructions paired with good responses, so it learns to answer. **Preference tuning** uses comparisons between responses: RLHF trains a reward model on human preferences and optimises against it; DPO learns from preference pairs directly. Together these turn a text predictor into an assistant.

            ### LoRA in plain words
            Full fine-tuning updates every weight, which needs lots of GPU memory and stores a full copy of the model per task. **LoRA** (low-rank adaptation) freezes the original weight matrix `W` and learns an update `B @ A`, where `A` is `r × d` and `B` is `d × r` with a small rank `r`:
            ```python
            d, r = 4096, 8
            full = d * d          # 16,777,216 weights in one square matrix
            lora = 2 * d * r      # 65,536 trainable weights (about 0.39%)
            # effective weight: W + B @ A  (often scaled by a constant)
            ```
            You train and store only the small adapters, can swap them per task, and can merge `B @ A` into `W` for inference with no extra latency. QLoRA does the same on top of a quantised (lower-precision) base model to save more memory. The Hugging Face PEFT library implements LoRA and related methods.

            ### Prompt, retrieve or fine-tune?
            - **Prompting** first: cheapest, instant to change.
            - **RAG** when the model needs your documents or facts that change.
            - **Fine-tuning** when you need a consistent style, format or behaviour that prompting can't get reliably, or a smaller model to do one narrow task well.

            **Use it when** choosing a base model, deciding whether to fine-tune, or explaining how chat models are made.
        """),
        interview=[
            card("What is the difference between BERT's and GPT's pretraining objectives?",
                 "BERT uses masked language modelling: hide about 15% of tokens and predict them from context on both sides. GPT uses next-token prediction with a causal mask: predict each token from only the tokens before it.",
                 twists=["Why is a BERT-style model awkward for open-ended text generation?",
                         "How many next-token predictions does one 1,000-token training sequence give a GPT-style model?"]),
            card("Why is pretraining called self-supervised?",
                 "The targets come from the data itself (the next token, or the masked token), so no human labels are needed. That is what lets it scale to huge amounts of text.",
                 twists=["Where do the 'labels' come from when training a model to predict the next word?"]),
            card("What is instruction tuning, and how is it different from pretraining?",
                 "Pretraining teaches a model to continue text from raw corpora. Instruction tuning is supervised fine-tuning on instruction-response pairs, teaching it to follow requests and answer helpfully. Preference tuning (RLHF or DPO) usually follows to align responses with what people prefer.",
                 twists=["A base model answers your question with three more questions. What training step is it missing?"]),
            card("Explain LoRA.",
                 "LoRA freezes the pretrained weights and learns a low-rank update `B @ A` for selected matrices, with a small rank `r`. Only those small matrices are trained and stored, cutting memory and storage, and they can be merged into the weights for inference.",
                 twists=["For a 4096 × 4096 matrix and rank 8, roughly what fraction of its weights does LoRA train?",
                         "What does a larger rank `r` trade off?"]),
            card("When would you fine-tune instead of using RAG?",
                 "Fine-tune to change behaviour: a consistent format, tone or narrow skill, or to make a smaller model good at one task. Use RAG for knowledge, especially facts that change or need citations. They can be combined.",
                 twists=["Your company's prices change weekly. Fine-tune or RAG, and why?"], trap=True),
        ],
        checks=[
            predict(r"""
                d, r = 4096, 8
                full = d * d
                lora = 2 * d * r
                print(full, lora, round(100 * lora / full, 2))
            """, ["16777216 65536 0.39", "16777216 32768 0.2", "8192 65536 800.0", "16777216 65536 3.91"], 0,
                    "A and B together hold `2 × d × r` = 65,536 weights, about 0.39% of the 16.8 million in the full matrix."),
            predict(r"""
                tokens = ["The", "cat", "sat", "down"]
                inputs, targets = tokens[:-1], tokens[1:]
                print(len(inputs), list(zip(inputs, targets))[-1])
            """, ["3 ('sat', 'down')", "4 ('down', None)", "3 ('cat', 'sat')", "4 ('sat', 'down')"], 0,
                    "Shifting by one gives 3 (input, target) pairs; the last one predicts 'down' from 'sat' (with earlier context)."),
            review("An AI wrote this evaluation for a fine-tuned PyTorch classifier. What's wrong?",
                   r"""
                   def evaluate(model, loader):
                       correct = 0
                       for x, y in loader:
                           preds = model(x).argmax(dim=-1)
                           correct += (preds == y).sum().item()
                       return correct / len(loader.dataset)
                   """,
                   ["No `model.eval()` or `torch.no_grad()`: dropout stays on and gradients are tracked",
                    "Line 4: `argmax(dim=-1)` should be `dim=0`",
                    "Line 6: should divide by `len(loader)`",
                    "Nothing is wrong"], 0,
                   "In training mode dropout randomly zeroes activations, so scores are noisy and too low. Wrap evaluation in `model.eval()` and `torch.no_grad()`. Dividing by the dataset size is correct; `len(loader)` is the number of batches."),
        ],
        docs="https://huggingface.co/docs/peft/index",
    ),

    # ------------------------------------------------------------------ decoding
    topic(
        "ai-nlp-decoding", "Decoding, sampling and the context window", "core", 3, 4, 20,
        covers=[
            "logits → softmax → next-token probabilities; generation is a loop",
            "greedy decoding and its repetition problem; beam search briefly",
            "temperature: divide logits before softmax",
            "top-k sampling",
            "top-p (nucleus) sampling",
            "why output varies between runs, even at temperature 0 on hosted APIs",
            "context window: input plus output tokens; max output tokens; stop sequences",
        ],
        brief=md(r"""
            - The model outputs **logits** for every vocabulary token; softmax turns them into probabilities. Generation picks one token, appends it, and runs again.
            - **Greedy**: always take the top token. Deterministic, but prone to dull or repetitive text.
            - **Temperature** divides logits before softmax: below 1 sharpens toward the top token, above 1 flattens. Near 0 behaves like greedy.
            - **Top-k**: sample only from the k most likely tokens. **Top-p** (nucleus): sample from the smallest set whose probabilities add up to at least p.
            - Output varies because tokens are **sampled**. Hosted APIs can still differ slightly at temperature 0.
            - The **context window** limits input + output tokens together; **max tokens** caps the output.
            - **Trap:** applying temperature to probabilities after softmax and renormalising, which changes nothing.
        """),
        deep=md(r"""
            A language model is a next-token predictor. Text comes out of a loop:
            ```python
            ids = tokenize(prompt)
            for _ in range(max_new_tokens):
                logits = model(ids)[-1]          # scores for the next token
                next_id = choose(logits)         # the decoding strategy
                if next_id == END: break
                ids.append(next_id)
            ```
            Everything in this topic is about `choose`.

            ### Greedy and beam search
            **Greedy** takes `argmax(logits)` every step: same prompt, same output. It often gets stuck in loops or bland phrasing, because the locally best token is not always part of the best sentence. **Beam search** keeps the `b` best partial sequences at each step; it suits tasks with one right answer (translation, short extraction) more than open-ended writing.

            ### Temperature
            ```python
            import numpy as np
            def softmax(z, t=1.0):
                z = z / t
                e = np.exp(z - z.max())
                return e / e.sum()

            logits = np.array([2.0, 1.0, 0.0])
            softmax(logits, 1.0)   # [0.67, 0.24, 0.09]
            softmax(logits, 0.5)   # [0.87, 0.12, 0.02]  sharper
            softmax(logits, 2.0)   # [0.51, 0.31, 0.19]  flatter
            ```
            Temperature must divide the **logits**. Low values suit extraction, code and factual answers; higher values give more variety for brainstorming. Very high values let unlikely tokens through and output drifts into nonsense.

            ### Top-k and top-p
            Plain sampling can still pick one of thousands of very unlikely tokens. Truncation removes the long tail before sampling:
            - **Top-k**: keep the k highest-probability tokens, renormalise, sample. A fixed k is too many when the model is confident and too few when it isn't.
            - **Top-p** (nucleus): sort by probability and keep the smallest set whose cumulative probability reaches p (say 0.9). The set shrinks when the model is confident and grows when it isn't.

            ```python
            probs = np.array([0.05, 0.5, 0.15, 0.3])
            order = np.argsort(probs)[::-1]                      # [1, 3, 2, 0]
            cum = np.cumsum(probs[order])                        # [0.5, 0.8, 0.95, 1.0]
            keep = order[: int(np.searchsorted(cum, 0.75)) + 1]  # [1, 3]
            ```
            Libraries let you combine these with temperature. Some providers' API docs recommend changing temperature or top-p, not both.

            ### Why output varies
            With sampling, each run draws different tokens, and one different early token sends the rest of the text down another path. Setting temperature to 0 makes decoding near-greedy, but hosted services can still produce small differences because of floating-point and batching effects. Don't build features that assume byte-identical replies; validate the output instead.

            ### The context window
            The **context window** is the maximum number of tokens the model can attend to: the prompt (system text, history, retrieved documents) plus the tokens it generates. If the prompt is near the limit, there is little room left to answer. Related controls:
            - **max output tokens**: hard cap on generated length; a reply that hits it is cut off mid-thought.
            - **stop sequences**: strings that end generation early.

            In long chats, older turns must be dropped or summarised once the total nears the limit. A commonly reported tendency: models use information at the very start and end of a long context more reliably than material buried in the middle, so put key instructions and facts where they will be noticed and test with your own data.

            **Use it when** setting generation parameters, explaining inconsistent outputs, or budgeting a long prompt.
        """),
        interview=[
            card("What does temperature do in LLM sampling?",
                 "It divides the logits before softmax. Below 1 the distribution sharpens toward the most likely tokens; above 1 it flattens so unlikely tokens are picked more. As it approaches 0, sampling approaches greedy decoding.",
                 twists=["What happens to the probabilities as temperature goes to infinity?",
                         "An engineer applies temperature by dividing the softmax probabilities and renormalising. What changes?"], trap=True),
            card("Explain top-k vs top-p sampling.",
                 "Top-k samples from a fixed number of most likely tokens. Top-p keeps the smallest set of tokens whose probabilities sum to at least p, so the candidate set adapts: few tokens when the model is confident, many when it isn't.",
                 twists=["If the top token alone has probability 0.95 and p is 0.9, how many tokens can top-p sample from?"]),
            card("Why does an LLM give different answers to the same prompt?",
                 "Decoding samples from a probability distribution, so different tokens get picked, and an early difference changes everything after it. Even at temperature 0, hosted inference can vary slightly from floating-point and batching effects.",
                 twists=["Your test asserts the exact text of an LLM reply and fails randomly. What should it check instead?"]),
            card("What is the context window, and what counts against it?",
                 "The maximum number of tokens the model can process at once. The whole prompt (system instructions, conversation history, retrieved documents, tool results) and the generated output all count.",
                 twists=["The prompt uses 7,900 of an 8,000-token window. What happens to the answer?"]),
            card("Why can greedy decoding produce worse text than sampling?",
                 "Picking the single most likely token each step is locally optimal, not globally. It tends to repeat itself and produce bland phrasing; mild sampling or beam search can find better overall sequences.",
                 twists=["For which tasks is greedy or low temperature still the right choice?"]),
        ],
        checks=[
            predict(r"""
                import numpy as np
                def softmax(z, t):
                    z = z / t
                    e = np.exp(z - z.max())
                    return e / e.sum()
                logits = np.array([2.0, 1.0, 0.0])
                print(np.round(softmax(logits, 1.0), 2).tolist(), np.round(softmax(logits, 0.5), 2).tolist())
            """, ["[0.67, 0.24, 0.09] [0.87, 0.12, 0.02]",
                  "[0.67, 0.24, 0.09] [0.51, 0.31, 0.19]",
                  "[0.5, 0.33, 0.17] [0.67, 0.24, 0.09]",
                  "[0.67, 0.24, 0.09] [0.67, 0.24, 0.09]"], 0,
                    "Temperature 0.5 doubles the logits to `[4, 2, 0]`, which sharpens the distribution toward the top token."),
            predict(r"""
                import numpy as np
                probs = np.array([0.05, 0.5, 0.15, 0.3])
                order = np.argsort(probs)[::-1]
                cum = np.cumsum(probs[order])
                keep = order[: int(np.searchsorted(cum, 0.75)) + 1]
                print(keep.tolist())
            """, ["[1, 3]", "[1]", "[1, 3, 2]", "[0, 1]"], 0,
                    "Sorted, the cumulative sums are 0.5, 0.8, ... The smallest set reaching 0.75 is tokens 1 and 3."),
            review("An AI wrote this sampler with temperature. What's wrong?",
                   r"""
                   import numpy as np

                   def sample(logits, temperature, rng):
                       probs = np.exp(logits - logits.max())
                       probs = probs / probs.sum()
                       probs = probs / temperature
                       probs = probs / probs.sum()
                       return rng.choice(len(probs), p=probs)
                   """,
                   ["Line 6: dividing probabilities by T is undone by line 7; temperature must divide the logits before `exp`",
                    "Line 4: subtracting the max changes the probabilities",
                    "Line 8: `rng.choice` cannot take `p=`",
                    "Nothing is wrong"], 0,
                   "Scaling every probability by the same constant and renormalising gives the same distribution, so temperature has no effect. Use `np.exp((logits - logits.max()) / temperature)`."),
            concept("You need the same JSON extraction from an invoice every time. Which setting is the best starting point?",
                    ["Temperature 0 (or near it), then validate the output",
                     "Temperature 1.5 with top-p 0.99",
                     "Top-k 1000",
                     "A larger context window"], 0,
                    "Low temperature makes decoding close to greedy, which suits tasks with one right answer. Still validate, since output is not guaranteed identical."),
        ],
        docs="https://huggingface.co/docs/transformers/llm_tutorial",
    ),
]
