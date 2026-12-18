from lib import card, concept, fill, hook, md, order, predict, scenario, topic

STAGE = {"no": 0, "id": "ai-start", "title": "Start here: what AI and ML really are",
         "goal": "Know what AI, ML, deep learning and generative AI each mean, how a machine learns, and how a real ML project runs, before any maths."}

TOPICS = [
    # ------------------------------------------------------------------ AI vs ML
    topic(
        "ai-start-ai-vs-ml", "AI, ML, deep learning and generative AI: what's the difference", "core", 3, 4, 18,
        hook=hook(
            picture="A new chai stall wants every cup to taste the way regulars like it. One way: an aunt writes exact rules, two spoons of sugar, boil four minutes. Another way: the owner makes many cups, watches which ones customers finish, and adjusts. Both make a 'smart' stall, which is AI. Only the second learned from examples, which is ML.",
            remember="AI is the goal. ML is one way to reach it: the rules are learned from data, not written by hand.",
        ),
        covers=[
            "AI: the broad goal of machines doing tasks that seem to need intelligence",
            "ML: a way to build AI by learning rules from data instead of writing them",
            "deep learning: ML with many-layered neural networks that learn their own features",
            "generative AI: models that create new content; LLMs are the text kind",
            "the nested circles: AI > ML > deep learning > generative AI > LLMs",
            "rule-based AI that learns nothing: classic chess engines, hand-written spam rules, expert systems",
            "where data science overlaps ML and where it doesn't",
            "common myths and interview mistakes",
        ],
        brief=md(r"""
            - **AI (artificial intelligence)** is the broad goal: computers doing jobs that seem to need intelligence, like playing chess or understanding speech.
            - **ML (machine learning)** is one way to build AI. You don't write the rules; you show examples and the computer works the rules out.
            - **Deep learning** is ML with neural networks of many layers. It powers face unlock, speech-to-text and translation.
            - **Generative AI** creates new content: text, images, audio, code. Today it is built on deep learning.
            - **LLMs** (large language models, behind ChatGPT, Gemini, Claude) are generative models for text.
            - Picture nested circles: AI contains ML, which contains deep learning, which contains generative AI, which contains LLMs.
            - Rule-based systems are AI too: a classic chess engine or a hand-written spam filter learns nothing.
            - **Data science** overlaps ML but also covers SQL, dashboards and experiments with no model at all.
            - **Trap:** "all ML is AI" is true. "All AI is ML" is false.
        """),
        deep=md(r"""
            ### One job, four ways
            Say you want your phone to sort SMS into "spam" and "not spam".

            **Way 1: write the rules yourself.** If a message contains "lottery", "KYC expired" or a short link, mark it spam. This program is **AI** in the broad sense: it does a job that needed human judgement. But it learned nothing. Every rule came from you, and when spammers write "l0ttery" it breaks until you add another rule.

            **Way 2: let it learn.** Collect 50,000 messages that people already marked spam or not spam. A program looks through them and works out which words, senders and patterns go with spam. That is **machine learning**: the rules come from data. When spam changes, you retrain on fresh examples instead of rewriting code.

            **Way 3: a deep network.** In Way 2 you still chose what to count (words, links, sender). A **neural network** with many layers can read the raw text and build its own features. That is **deep learning**. It needs more data and computing power, and it shines on messy inputs like text, images and sound.

            **Way 4: generate.** A large language model can label the message and also write a polite reply to it. Models that produce new text, images, audio or code are **generative AI**. **LLMs** are the text kind.

            ### The nested circles
            ```
            AI                      any machine doing a smart-looking task
            └── Machine learning    rules learned from data
                └── Deep learning   many-layer neural networks
                    └── Generative AI   makes new content
                        └── LLMs        generate text
            ```
            Each inner circle is one kind of the outer one. Every LLM is deep learning, every deep learning model is ML, and all of it is AI. The reverse fails: plenty of AI is not ML, and plenty of ML is not deep learning (a decision tree is ML with no neural network at all).

            ### AI that doesn't learn
            - A classic **chess engine** looks millions of moves ahead and scores positions with a formula people wrote. Deep Blue beat the world champion this way in 1997. Modern engines such as Stockfish now add a small learned network to score positions, so the line blurs.
            - A route planner's **shortest-path search** through a road map is classic AI. The arrival time shown on top is usually predicted by a learned model.
            - **Expert systems** of the 1980s stored thousands of if-then rules collected from doctors or engineers.

            The test is simple: **where did the rules come from?** Written by a person: rule-based AI. Learned from examples: ML.

            ### Where data science fits
            Data science is getting answers out of data. Some of it is ML (predicting which customers will leave). Much of it is not: cleaning data, SQL queries, dashboards, A/B tests, statistics. ML engineering, in turn, includes things a data scientist may never touch, like serving a model to millions of users fast. The fields overlap; neither contains the other.

            ### What people get wrong
            - "AI and ML are the same thing." ML is a subset. Mixing them up is the most common slip in interviews.
            - "ChatGPT is AI." It is one product built on one kind of model, an LLM. AI is much bigger.
            - "AI understands like a person." Today's systems learn patterns from data. They can be very capable and still fail in ways no person would.
            - "Deep learning always wins." On a spreadsheet of a few thousand rows, a tree-based model often beats a neural network and is far cheaper to train and explain.

            **Remember:** AI is the goal, ML learns the rules from data, deep learning is ML with deep neural networks, and generative AI and LLMs are the newest, innermost circles.
        """),
        interview=[
            card("What's the difference between AI and machine learning?",
                 "AI is the broad goal of making machines do tasks that seem to need intelligence. ML is a subset of AI where the system learns its rules from data instead of following rules a person wrote. So all ML is AI, but not all AI is ML: a classic chess engine is AI with no learning.",
                 twists=["Give one example of AI that is not machine learning, and explain why it isn't.",
                         "Your manager calls the team's if-else loan eligibility checker 'our AI'. Is that wrong? Is it ML?"]),
            card("How is deep learning different from classical machine learning?",
                 "Deep learning uses neural networks with many layers that learn their own features from raw input such as pixels or text. Classical ML (linear models, trees) usually works on features people prepared. Deep learning needs more data and compute and wins on images, audio and text; classical ML often wins on small tables.",
                 twists=["You have 2,000 rows of loan applications in a spreadsheet. Would you start with deep learning? Why or why not?",
                         "Is a decision tree deep learning because it has many levels?"]),
            card("Where do generative AI and LLMs fit in?",
                 "Generative AI is the group of models that create new content, and today it is built on deep learning. LLMs are generative models for text, trained on huge amounts of text to predict the next token. So: LLMs are inside generative AI, inside deep learning, inside ML, inside AI.",
                 twists=["Is every generative AI model an LLM? Name one kind that isn't.",
                         "Can an LLM be used for a non-generative job like tagging reviews as positive or negative?"]),
            card("True or false: every AI system learns from data.",
                 "False. Rule-based systems are AI too: expert systems, classic search-based chess engines and hand-written fraud rules automate judgement without learning anything. Only the ML part of AI learns from data.",
                 twists=["Was Deep Blue, which beat Kasparov in 1997, a machine learning system?"], trap=True),
            card("Is data science the same as machine learning?",
                 "No, they overlap. Data science is about getting answers from data and includes SQL, statistics, dashboards and experiments that use no model. ML is about building systems that learn from data, and ML engineering also covers serving and scaling models, which isn't usually data science.",
                 twists=["Name a data science task that involves no model at all."]),
        ],
        checks=[
            concept("Which statement is true?",
                    ["Every ML model is a kind of AI, but not every AI system uses ML",
                     "Every AI system learns from data, so AI and ML are the same",
                     "Deep learning and ML are separate fields with no overlap",
                     "Generative AI is the widest circle and contains all of ML"], 0,
                    "ML sits inside AI, so all ML is AI, while rule-based systems are AI without ML. Deep learning is a part of ML, not a separate field, and generative AI is one of the innermost circles, not the outer one."),
            scenario("A college uses two systems. System A marks students present by matching faces from the classroom camera with photos taken at admission. System B flags any student whose attendance drops below 75%. Which one uses machine learning?",
                     ["Both, because together they are sold as an 'AI attendance system'",
                      "Only System B, because it makes a decision about students",
                      "Only System A: face matching is learned from many face images, while the 75% flag is a fixed rule",
                      "Neither: face matching just compares pixels one by one"], 2,
                     "Recognising faces reliably needs a model that learned from many face images; comparing raw pixels fails with new lighting or angles. The 75% cutoff is a rule someone wrote, so it is plain logic, even though it makes a decision."),
            scenario("A fintech startup's pitch deck says 'our AI blocks fraud'. In the code you find 40 if-else rules written by the risk team, such as 'block if more than 5 UPI payments go to new payees within 10 minutes'. In an interview, how should you describe it?",
                     ["Machine learning, because it detects fraud automatically",
                      "Rule-based AI: it automates a judgement, but nothing is learned from data, so it is not ML",
                      "Deep learning, because the rules are stacked in many layers",
                      "Generative AI, because it generates fraud alerts"], 1,
                     "What makes something ML is where the rules came from. People wrote these rules, so it is rule-based automation, which counts as AI in the broad sense but not as ML. Producing an alert is not generating new content."),
            order("Put these in order from the widest circle to the narrowest.",
                  ["Artificial intelligence",
                   "Machine learning",
                   "Deep learning",
                   "Generative AI",
                   "Large language models (LLMs)"],
                  "Each one is a kind of the one before it: LLMs generate text, generative AI is built on deep learning, deep learning is ML with deep neural networks, and ML is one way of building AI."),
            predict(r"""
                spam_words = {"lottery", "prize", "kyc"}

                def is_spam(msg):
                    return any(word in spam_words for word in msg.lower().split())

                msgs = ["You won a LOTTERY", "Your KYC expires today", "Win a prize!", "Lunch at 1?"]
                print([is_spam(m) for m in msgs])
            """, ["[True, True, True, False]", "[True, True, False, False]",
                  "[False, True, True, False]", "[True, False, True, False]"], 1,
                    "`lower()` catches LOTTERY and KYC, but `split()` leaves `'prize!'` with its exclamation mark, which isn't in the set. Hand-written rules break on small changes like this, which is why learned spam filters took over."),
        ],
        docs="https://scikit-learn.org/stable/tutorial/basic/tutorial.html",
    ),

    # ------------------------------------------------------------------ how machines learn
    topic(
        "ai-start-how-machines-learn", "How a machine learns from examples", "core", 3, 4, 20,
        hook=hook(
            picture="Learning to throw a paper ball into a dustbin. You throw, land 30 cm short, throw a little harder, land 10 cm long, ease off. Your arm's settings are the knobs, the miss is the error, and the practice is training. After enough throws you can hit a bin placed somewhere slightly new.",
            remember="A model is a function with knobs. Training turns the knobs until the error on examples is small.",
        ),
        covers=[
            "data: rows of examples",
            "features (inputs) and labels (the answers to predict)",
            "a model is a function with adjustable parameters (weights)",
            "loss: one number saying how wrong the model is",
            "training: adjusting parameters to shrink the loss, e.g. by gradient descent",
            "inference: using the trained, frozen model on new inputs",
            "generalising vs memorising (overfitting)",
            "hyperparameters are chosen by you, not learned",
            "a tiny pure-Python model: fitting y = w * x",
        ],
        brief=md(r"""
            - **Data** is a set of examples; each row is one flat, one order, one student.
            - **Features** are the inputs you know (area, number of rooms). The **label** is the answer you want to predict (price).
            - A **model** is a function from features to a prediction, with adjustable numbers called **parameters** or weights: `price = w * area + b`.
            - **Loss** is one number for how wrong the model is on the examples, such as the average squared error.
            - **Training** adjusts the parameters to shrink the loss, usually by small downhill steps: **gradient descent**.
            - **Inference** is using the trained, now fixed, model on new inputs.
            - **Hyperparameters** (learning rate, tree depth) are settings you choose before training; they are not learned.
            - **Generalising** means doing well on data the model never saw. **Memorising** (overfitting) means doing well only on the training rows.
            - **Trap:** low error on training data proves nothing. Always test on data you held back.
        """),
        deep=md(r"""
            ### The pieces, with one small example
            A teacher records hours studied and marks for four students:

            ```
            hours (feature)   marks (label)
                  1               12
                  2               19
                  3               31
                  4               39
            ```

            We guess the pattern looks like `marks = w * hours`. That is our **model**, and `w` is its one **parameter**, the knob. Training means finding the `w` that makes predictions closest to the real marks.

            To say "closest" we need a **loss**: a single number for how wrong we are. A common one is **mean squared error**: for each row, take prediction minus truth, square it (so misses up and down both count and big misses count more), then average.

            ```python
            xs = [1, 2, 3, 4]
            ys = [12, 19, 31, 39]

            def predict(w, x):
                return w * x

            def loss(w):
                return sum((predict(w, x) - y) ** 2 for x, y in zip(xs, ys)) / len(xs)

            # try every w from 5.0 to 15.0 in steps of 0.1 and keep the best
            best_w = min([w / 10 for w in range(50, 151)], key=loss)
            print(best_w, loss(best_w))   # 10.0 1.75
            print(predict(best_w, 5))     # 50.0  (inference on a new student)
            ```
            That is machine learning in miniature. Nobody told the program "multiply by 10". It found that from examples.

            ### Turning the knob smartly
            Trying every value works for one knob. A real model can have millions of knobs, and an LLM has billions, so trying every combination is impossible. **Gradient descent** instead checks which way the loss slopes and takes a small step downhill:

            ```python
            w = 0.0
            for step in range(50):
                grad = sum(2 * (w * x - y) * x for x, y in zip(xs, ys)) / len(xs)
                w -= 0.01 * grad       # step against the slope
            print(round(w, 2))         # 9.96, close to the best possible 9.97
            ```
            `0.01` is the **learning rate**. You choose it; the model doesn't learn it. Settings like this are **hyperparameters**. Too big and the steps overshoot and blow up; too small and training crawls.

            ### Training vs inference
            **Training** happens once (or every few weeks) and is expensive: it reads all the data many times. **Inference** happens every time a user asks: the knobs are frozen and the model just computes `predict`. When a food app shows "arriving in 28 minutes", that is inference.

            ### Generalising vs memorising
            Here is a "model" with zero training error:
            ```python
            answers = {1: 12, 2: 19, 3: 31, 4: 39}
            answers[5]   # KeyError: it has never seen 5 hours
            ```
            It memorised the table. It learned nothing it can use on a new student. Real models can do a softer version of this, called **overfitting**: they fit the noise in the training rows, look perfect on them, and then do badly on new data. It's the student who memorised last year's question paper and is lost when the questions change.

            That's why you always keep some data aside that the model never trains on, and judge it there. A model is only as good as its score on data it hasn't seen.

            **Remember:** features in, prediction out, loss measures the miss, training turns the knobs, and only a held-back test tells you whether it learned or memorised.
        """),
        interview=[
            card("What is a 'model' in machine learning, in plain terms?",
                 "A function that maps inputs (features) to an output (a prediction), with internal numbers called parameters that are set by training on data. The form is chosen by a person; the parameter values are learned.",
                 twists=["When you 'save a trained model' to a file, what actually gets saved?"]),
            card("What's the difference between a parameter and a hyperparameter?",
                 "Parameters are learned from data during training, like the weights of a linear model. Hyperparameters are set by you before training and control how learning happens, like the learning rate, the number of trees or the maximum depth.",
                 twists=["Is the learning rate learned during training?",
                         "In a random forest, is the number of trees a parameter or a hyperparameter?"]),
            card("What is a loss function and why do we need one?",
                 "It turns 'how wrong is the model' into one number that training can push down. Without it there is nothing to optimise. Mean squared error is common for numbers; cross-entropy (log loss) is common for categories.",
                 twists=["Why square the errors instead of just adding them up? What would go wrong with plain errors?"]),
            card("What's the difference between training and inference?",
                 "Training adjusts the parameters using labelled data and is slow and expensive. Inference uses the finished, frozen parameters to predict for new inputs and must usually be fast.",
                 twists=["For a chatbot with millions of users, which happens once and which happens on every message?"]),
            card("Your model gets 100% accuracy on its training data. Good news?",
                 "Not by itself. It may have memorised the training rows (overfitting). The only evidence that it learned something useful is a good score on data it never trained on.",
                 twists=["How would you tell memorising apart from genuine learning?"], trap=True),
        ],
        checks=[
            predict(r"""
                xs = [1, 2, 3]
                ys = [2, 4, 6.5]

                def loss(w):
                    return sum((w * x - y) ** 2 for x, y in zip(xs, ys))

                best = min([1.5, 2.0, 2.5], key=loss)
                print(best, best * 10)
            """, ["2.0 20.0", "2.5 25.0", "1.5 15.0", "2.0 20"], 0,
                    "The losses are 5.25 for 1.5, 0.25 for 2.0 and 2.25 for 2.5, so 2.0 wins even though the last point hints at a slightly bigger slope. `2.0 * 10` is a float, `20.0`."),
            fill("This gradient-descent loop should learn `w` for `y = w * x` from the data (the true answer is 3). What goes in the blank?",
                 r"""
                 xs, ys = [1, 2, 3], [3, 6, 9]
                 w = 0.0
                 for _ in range(100):
                     grad = sum(2 * (w * x - y) * x for x, y in zip(xs, ys)) / len(xs)
                     w ____ 0.05 * grad
                 print(round(w, 2))
                 """,
                 ["-=", "+=", "=", "*="], 0,
                 "The gradient points uphill, so you subtract it to go downhill and `w` settles at 3.0. Adding it climbs the loss and `w` explodes; `=` throws away the old value; `*=` keeps `w` stuck at 0.",
                 expect="3.0"),
            concept("A model `price = w * area + b` is trained on 1,000 flats. Which of these are its parameters?",
                    ["`area` and `price`", "`w` and `b`", "The 1,000 flats", "The learning rate used in training"], 1,
                    "Parameters are the numbers training adjusts: `w` and `b`. `area` is a feature and `price` is the label; the learning rate is a hyperparameter you pick."),
            scenario("A food delivery app wants to predict delivery time from distance, restaurant prep time, hour of the day and whether it's raining. When building the training data, what is the label?",
                     ["The distance from restaurant to customer",
                      "The ETA the app showed the customer at the time",
                      "Whether it was raining",
                      "How many minutes each past order actually took to arrive"], 3,
                     "The label is the true outcome you want to predict, recorded after the fact. The ETA the app showed was an old prediction, not the truth, and training on it would teach the model to copy its old mistakes."),
            scenario("A student trains a model to predict semester marks. It is almost perfect on the 200 students it was trained on, but far off for this year's new batch. What most likely happened?",
                     ["Inference is always less accurate than training, so this is normal",
                      "It memorised details of those 200 students instead of a general pattern (overfitting)",
                      "It should be trained for many more rounds on the same 200 students",
                      "The new batch should have been included in the loss function"], 1,
                     "Near-perfect on training rows but poor on new ones is the signature of overfitting. Training longer on the same rows usually makes it worse, and a small drop on new data is normal but a large one is not."),
            order("Put the steps of training and using a model in order.",
                  ["Start the parameters at some initial values",
                   "Predict on the training examples",
                   "Measure the loss against the true labels",
                   "Nudge the parameters in the direction that lowers the loss",
                   "Repeat until the loss stops improving, then freeze the parameters",
                   "Use the frozen model on new inputs (inference)"],
                  "Training is a loop of predict, measure, adjust. Only once the loop ends are the parameters frozen and the model used for inference."),
        ],
        docs="https://scikit-learn.org/stable/getting_started.html",
    ),

    # ------------------------------------------------------------------ learning types
    topic(
        "ai-start-learning-types", "Supervised, unsupervised, reinforcement and self-supervised learning", "core", 3, 4, 20,
        hook=hook(
            picture="Learning a new city. A friend rides with you and names every place you pass: supervised. You wander alone and notice some streets are all food stalls and others all offices: unsupervised. You try routes and judge them only by how early you arrive: reinforcement. You cover a word on a signboard and guess it from the rest: self-supervised.",
            remember="Ask what feedback you get: right answers, no answers, rewards, or answers hidden in the data itself.",
        ),
        covers=[
            "supervised learning: examples come with labels",
            "classification (a category) vs regression (a number)",
            "unsupervised learning: no labels; clustering, anomaly detection, dimensionality reduction",
            "semi-supervised: a few labels plus many unlabelled examples",
            "reinforcement learning: actions, rewards, a strategy (policy)",
            "self-supervised learning: labels made from the data itself; how LLMs pretrain",
            "matching problems to types: spam, house prices, customer groups, game-playing, chatbots",
        ],
        brief=md(r"""
            - **Supervised**: every example has a label (the right answer). The model learns input to answer.
              - **Classification**: the answer is a category: spam or not, fraud or genuine, which digit.
              - **Regression**: the answer is a number: flat price, ETA in minutes, tomorrow's temperature.
            - **Unsupervised**: no labels. Find structure: **clustering** customers into groups, spotting unusual transactions, squeezing 100 columns into a few.
            - **Semi-supervised**: a few labelled examples plus many unlabelled ones, when labelling is costly.
            - **Reinforcement learning (RL)**: an agent takes actions, gets rewards or penalties, and learns a strategy. Game-playing bots, robot control, part of tuning chatbots.
            - **Self-supervised**: the labels come from the data itself, e.g. hide the next word and predict it. This is how LLMs pretrain.
            - **Trap:** "logistic regression" is a classification method, and a 0/1 label is classification even though 0 and 1 are numbers.
        """),
        deep=md(r"""
            The types differ in one thing: **what feedback the learner gets**.

            ### Supervised: answers come with the questions
            You have inputs and the correct output for each. The model learns to map one to the other.
            - SMS to spam / not spam: **classification** (two classes, called binary).
            - Photo of a handwritten digit to 0-9: classification with ten classes.
            - Flat details to price in lakh: **regression**.
            - Order details to delivery minutes: regression.

            Quick test: if the answer is a label from a fixed list, it's classification; if it's a quantity where 31.5 is a sensible answer between 31 and 32, it's regression. Watch the naming trap: **logistic regression** outputs a probability and is used to classify.

            Supervised learning is the most common type at work, because businesses often already record the outcome: the loan defaulted or not, the order arrived at 8:42.

            ### Unsupervised: no answers at all
            Only inputs. The model finds structure by itself.
            - **Clustering**: group a store's customers by what and when they buy. Nobody told it the groups; it finds "late-night snack buyers" and "monthly bulk buyers", and a person names them afterwards.
            - **Anomaly detection**: flag the card transaction that looks unlike anything this user has done.
            - **Dimensionality reduction**: compress 300 columns into a handful that keep most of the information, for charts or faster models.

            Because there's no right answer, judging an unsupervised result is harder. You check whether the groups are useful, not whether they're "correct".

            ### Semi-supervised: a few answers
            Labels can be expensive. A doctor's time to label scans costs real money. Semi-supervised methods train on a small labelled set and use a large unlabelled set to learn what normal inputs look like, for example by labelling confident unlabelled cases and retraining.

            ### Reinforcement learning: rewards, not answers
            An **agent** acts in an **environment**, gets a **reward** (sometimes much later), and learns a **policy**: what to do in each situation. Nobody gives it the right move. A game bot only learns at the end whether it won, and must work out which of its hundred moves deserved the credit. Its own actions also change what it sees next, unlike supervised learning where the data is fixed.

            Uses: game-playing systems, robot control, and **RLHF** (reinforcement learning from human feedback), which helps tune chatbots towards answers people prefer.

            ### Self-supervised: the data labels itself
            Take a sentence, hide a word, and ask the model to predict it. The hidden word is the label, and nobody had to write it. That makes trillions of free training examples from ordinary text. LLMs **pretrain** this way by predicting the next token. It looks like supervised learning (there is a target), but the targets come from the raw data, which is why it gets its own name.

            ### How a chatbot uses three types
            1. **Pretraining** on huge amounts of text, predicting the next token: self-supervised.
            2. **Fine-tuning** on written examples of good question-and-answer pairs: supervised.
            3. **Preference tuning**, where people rank answers and the model is pushed towards preferred ones (RLHF or similar): reinforcement-style.

            **Use it when** a new problem lands on your desk: first ask "do I have the right answers for past examples?" Yes means supervised. No means unsupervised, or find a way to get labels.
        """),
        interview=[
            card("What's the difference between supervised and unsupervised learning?",
                 "Supervised learning trains on examples that have labels (the right answers) and learns to predict them. Unsupervised learning has no labels and looks for structure, such as groups or unusual points.",
                 twists=["You have 10 lakh customer records and no column saying which customers are 'premium'. Which kind of learning can you start with right away?"]),
            card("Classification or regression? Is logistic regression a regression algorithm?",
                 "Classification predicts a category; regression predicts a number. Logistic regression, despite its name, is a classification method: it outputs a probability of a class and you threshold it.",
                 twists=["Predicting how many orders a restaurant gets tomorrow: classification or regression?",
                         "Predicting 1-5 star ratings: can it be framed both ways? What changes?"], trap=True),
            card("How is reinforcement learning different from supervised learning?",
                 "In RL there is no correct answer per step. An agent acts, gets rewards that may come much later, and learns a policy. Its own actions also change the data it sees next, while supervised learning learns from a fixed labelled dataset.",
                 twists=["A game bot wins after 100 moves. Why is it hard to know which moves deserve the credit?"]),
            card("How is an LLM like GPT trained, in terms of learning types?",
                 "Self-supervised pretraining on large amounts of text (predict the next token), then supervised fine-tuning on example prompts and good responses, then preference tuning such as RLHF so outputs match what people prefer.",
                 twists=["Why is next-word prediction called self-supervised rather than unsupervised?"]),
            card("What is semi-supervised learning and when would you use it?",
                 "Training with a small labelled set plus a large unlabelled set. It helps when labels are expensive (expert time, manual review) but raw data is cheap.",
                 twists=["A hospital has 500 labelled X-rays and 50,000 unlabelled ones. How could the unlabelled ones help?"]),
        ],
        checks=[
            scenario("A payments app has 2 crore past UPI transactions, each marked 'fraud' or 'genuine' after investigation. It wants to score every new transaction in real time. Which framing fits?",
                     ["Supervised classification, because past transactions come with a fraud/genuine label",
                      "Regression, because the transaction amount is a number",
                      "Clustering, because fraud is rare and should form its own group",
                      "Reinforcement learning, because fraudsters change their behaviour"], 0,
                     "Labelled past examples and a category to predict means supervised classification. The amount is a feature, not the label; clustering ignores the labels you already paid to collect."),
            scenario("A bank wants to split its credit card customers into groups for different offers. Nobody has defined the groups in advance. Which approach fits first?",
                     ["Train a classifier on the customers' segment labels",
                      "Use regression to predict each customer's spend",
                      "Cluster customers by their spending patterns, then name and check the groups",
                      "Use reinforcement learning to reward the best customers"], 2,
                     "No predefined groups means no labels, so this is unsupervised: clustering finds the groups and people then decide what each group means. A classifier needs labels that don't exist yet."),
            concept("Which of these is a regression problem?",
                    ["Whether a loan applicant will default",
                     "Which of ten digits a handwritten image shows",
                     "Grouping news articles by topic with no labels",
                     "Tomorrow's onion price per kg at a mandi"], 3,
                    "A price is a quantity where in-between values make sense, so it's regression. Default yes/no and digit 0-9 are categories (classification), and grouping without labels is clustering."),
            order("Put the stages of building a chat assistant like ChatGPT in order.",
                  ["Pretrain on huge amounts of text by predicting the next token (self-supervised)",
                   "Fine-tune on example prompts with good written answers (supervised)",
                   "Tune towards answers people ranked higher (preference tuning such as RLHF)",
                   "Release it and answer users' messages (inference)"],
                  "The model first learns language from raw text, then learns the assistant format from examples, then is nudged towards preferred answers. Inference with users only starts once training is done."),
            predict(r"""
                # (hours of sleep, cups of coffee) -> how a student felt in class
                train = [((8, 1), "fresh"), ((4, 3), "tired"), ((7, 0), "fresh"), ((5, 4), "tired")]

                def predict(p):
                    def dist(row):
                        (s, c), _ = row
                        return (s - p[0]) ** 2 + (c - p[1]) ** 2
                    return min(train, key=dist)[1]

                print(predict((6, 1)), predict((4, 4)))
            """, ["fresh tired", "tired tired", "fresh fresh", "tired fresh"], 0,
                    "The model copies the label of the closest labelled example: (6, 1) is nearest (7, 0), so 'fresh'; (4, 4) is nearest the two 'tired' rows. It needs labels to work at all, which makes it supervised."),
        ],
        docs="https://scikit-learn.org/stable/tutorial/machine_learning_map/index.html",
    ),

    # ------------------------------------------------------------------ workflow
    topic(
        "ai-start-workflow", "An ML project from start to finish", "core", 3, 4, 22,
        hook=hook(
            picture="Cooking for a wedding. You fix the menu for these guests, then spend most of the day buying and cleaning vegetables. You make a plain dal first so you know what 'good enough' tastes like. Someone who didn't cook tastes the final dish, it is served, and you keep watching the plates as guests eat.",
            remember="Frame, data, baseline, split, train, evaluate, deploy, monitor. Most of the time goes to data.",
        ),
        covers=[
            "frame the problem: the decision, the label, the metric, what 'good enough' means",
            "get, clean and label the data; why it takes most of the time",
            "build a baseline first",
            "train / validation / test split and what each is for",
            "evaluate with the right metric; accuracy misleads on imbalanced data",
            "data leakage",
            "deploy: an API, a batch job or on-device",
            "monitor for drift and retrain",
        ],
        brief=md(r"""
            - **Frame** the problem: what decision will this help, what exactly is the label, which metric, what score counts as useful.
            - **Data**: collect, clean, label. This takes more time than anything else.
            - **Baseline** first: the dumbest thing that works (always predict the average, the most common class, or a simple rule). Your model must beat it.
            - **Split**: train (fit the model), validation (choose settings and models), test (one final honest score).
            - **Evaluate** with a metric that matches the cost of mistakes. 97% accuracy is useless if 97% of rows are 'genuine' and you catch no fraud.
            - **Deploy**: an API called live, a nightly batch job, or a model on the phone.
            - **Monitor**: the world changes (new users, monsoon, new scams). Watch inputs and errors; retrain.
            - **Trap:** **leakage**: a feature that secretly contains the answer, or test data peeking into training, gives scores that collapse in real use.
        """),
        deep=md(r"""
            Let's follow one project: predicting delivery time for a food app.

            ### 1. Frame it
            - **Decision**: show customers an ETA at checkout and warn riders about late orders.
            - **Label**: actual minutes from order placed to doorstep.
            - **Type**: regression.
            - **Metric**: mean absolute error (MAE), in minutes, because the team thinks in minutes. Being 10 minutes late annoys customers more than 10 minutes early, so also track how often you under-predict.
            - **Good enough**: better than today's rough ETA by a margin the business cares about.

            Skipping this step is how teams build a great model for the wrong question.

            ### 2. Data, which is where the time goes
            Pull past orders and you'll find: cancelled orders with no delivery time, GPS gaps, a 400-minute order caused by an app glitch, restaurants that changed names, time stored in two different time zones. Fixing, joining and checking this is slow, unglamorous and decides the result more than model choice does. If labels don't exist yet, someone has to create them, which costs time and money.

            ### 3. Baseline
            Predict the median delivery time for each city. Say that gives an MAE of 9 minutes. Now every model has a number to beat. If a fancy model gets 8.8, is it worth the extra complexity? Without a baseline you can't even ask.

            ### 4. Split
            - **Training set**: the model learns its parameters here.
            - **Validation set**: you compare models and tune settings here.
            - **Test set**: touched once at the end, for an honest final score. If you keep checking it and tweaking, it becomes a second validation set and the score stops being honest.

            Here the data has time in it, so split **by time**: train on older months, validate and test on the most recent ones. A random split would let the model learn from orders in the same evening it's tested on, which it can never do in real life.

            ### 5. Train and evaluate
            Train a few models, compare on validation, pick one, then check the test set once. Look beyond the average: errors on rainy days, at new restaurants, in small cities.

            Pick the metric for the problem. For fraud, where 3 in 100 transactions are fraud, "always genuine" scores 97% accuracy and catches nothing, so you look at how many frauds are caught (recall) and how many alerts are real (precision).

            ### Leakage
            **Leakage** means information that won't exist at prediction time slips into training. Examples: a `delivered_at` column used to predict delivery time; scaling features with the mean of the whole dataset, test rows included, before splitting. The validation score looks amazing, and production falls apart. If a first attempt looks too good, suspect leakage before celebrating.

            ### 6. Deploy
            The ETA model runs behind an API that the app calls at checkout; it must answer in well under a second. Other models run as a nightly **batch** job (tomorrow's demand forecast), or **on-device** (keyboard suggestions on a phone).

            ### 7. Monitor and retrain
            New neighbourhoods, festivals and monsoon shift the data. This is **drift**. Track the inputs, the predictions and, once true delivery times arrive, the error. When error creeps up, retrain on recent data. A deployed model is a living system, not a finished file.

            **Remember:** the model is one step of seven. Most failures come from a badly framed problem, dirty data or leakage, not from choosing the wrong algorithm.
        """),
        interview=[
            card("Walk me through an ML project end to end.",
                 "Frame the problem (decision, label, metric, success bar), gather and clean data, build a simple baseline, split into train/validation/test, train and compare models on validation, evaluate once on test, deploy, then monitor for drift and retrain.",
                 twists=["You have a two-day deadline. Which step would you shorten, and which would you never skip?"]),
            card("Why use a separate validation set and test set instead of just one?",
                 "The validation set is used over and over to choose models and settings, so its score gets optimistic. The test set is kept untouched until the end, so it gives an honest estimate of real performance.",
                 twists=["If you tune hyperparameters on the test set, what happens to the score you report?"]),
            card("What is a baseline and why build it first?",
                 "The simplest reasonable predictor: the mean, the most common class, or a business rule. It tells you whether a model adds any value, and it often reveals data problems early.",
                 twists=["Your churn model has 92% accuracy. What do you ask before celebrating?"]),
            card("What is data leakage? Give an example.",
                 "Leakage is when training uses information that won't be available at prediction time, so validation scores look far better than real performance. Examples: a column recorded after the outcome, or computing scaling statistics on the full dataset before splitting.",
                 twists=["You standardised all features using the mean of the whole dataset, then split. Is that leakage?",
                         "Your time-series model was trained on a random split. Why can that leak?"], trap=True),
            card("A model has been deployed for six months. What can go wrong?",
                 "The data can drift: new user types, seasons, prices or fraud patterns the model never saw. Performance quietly drops. You monitor input distributions, prediction distributions and, when labels arrive, the error, and retrain when needed.",
                 twists=["The true labels only arrive three months later. What can you monitor in the meantime?"]),
        ],
        checks=[
            order("Put the stages of an ML project in order.",
                  ["Frame the problem: decision, label, metric, success bar",
                   "Collect, clean and label the data",
                   "Build a simple baseline",
                   "Split into training, validation and test sets",
                   "Train models and compare them on validation",
                   "Score the chosen model once on the test set",
                   "Deploy it and monitor for drift"],
                  "You can't choose data or metrics before framing, can't build a baseline without data, and must split before training so the test set stays untouched until the final check."),
            fill("Before training, you want the average height to fill in missing values. Which data should the average come from so nothing leaks from the test set?",
                 r"""
                 heights = [150, 160, 170, 180, 190, 200]
                 train, test = heights[:4], heights[4:]
                 mean = sum(____) / len(train)
                 print(mean)
                 """,
                 ["heights", "train", "test", "train + test"], 1,
                 "Statistics used for preparing data must come from the training rows only. Using all `heights` lets the test rows influence training, which is leakage, and here it also divides the wrong total by 4.",
                 expect="165.0"),
            predict(r"""
                labels = ["genuine"] * 97 + ["fraud"] * 3
                preds = ["genuine"] * 100          # a 'model' that never flags anything
                acc = sum(p == y for p, y in zip(preds, labels)) / len(labels)
                caught = sum(p == y == "fraud" for p, y in zip(preds, labels))
                print(acc, caught)
            """, ["0.97 3", "0.03 0", "0.97 0", "1.0 0"], 2,
                    "Predicting the majority class gets 97% accuracy and catches zero frauds. That's why the baseline matters and why accuracy is the wrong metric when one class is rare."),
            scenario("A teammate's model predicts which students will fail a semester and gets 99% accuracy on the first try. Among its features is `backlogs_after_results`. What's your first move?",
                     ["Ship it; 99% on the first try means the features are strong",
                      "Train for more rounds to push it to 100%",
                      "Switch to deep learning to check whether it can do better",
                      "Remove the column: it is only known after results, so it leaks the answer"], 3,
                     "A feature recorded after the outcome won't exist when you need the prediction, so it leaks the label. Suspiciously high first scores are the classic sign; more training or a bigger model just learns the leak better."),
            scenario("An ETA model was trained on two years of orders with a random 80/20 split and scored very well. In production, errors are much higher. What's the most likely cause?",
                     ["The random split mixed future orders into training, so validation was easier than real life; split by time",
                      "Production is always worse, so nothing can be done",
                      "The training set was too large",
                      "MAE should be replaced by accuracy"], 0,
                     "With a random split, the model trains on orders from the same days it is tested on, which it can never do live. A time-based split gives an honest estimate. Accuracy doesn't even apply to a numeric prediction like minutes."),
            concept("What is the validation set for?",
                    ["Learning the model's weights",
                     "Comparing models and choosing hyperparameters",
                     "Giving the final, untouched performance number",
                     "Replacing the training set once the model is deployed"], 1,
                    "Training data sets the weights, validation data guides your choices, and the test set gives the final honest score. Using one set for two jobs makes the numbers optimistic."),
        ],
        skill="ml-data-splits",
        docs="https://scikit-learn.org/stable/modules/cross_validation.html",
    ),

    # ------------------------------------------------------------------ limits
    topic(
        "ai-start-limits", "What ML can't do, and when not to use it", "core", 2, 4, 20,
        hook=hook(
            picture="A new employee learned the job only from last year's files. Ask about anything like last year and they're sharp. Ask about a policy that changed this month and they still answer, confidently and in the same tone, because nothing in those files taught them to say 'I don't know'.",
            remember="A model only knows the patterns in its data, and it can be confidently wrong outside them.",
        ),
        covers=[
            "when plain rules beat ML: known, fixed logic",
            "needing enough representative data",
            "bias in data becomes bias in the model; proxies",
            "confidently wrong outputs; extrapolation outside the training data",
            "LLM hallucination and how products reduce it",
            "narrow AI vs general AI",
            "short history: the Turing test, expert systems, AI winters and hype cycles",
        ],
        brief=md(r"""
            - Use plain rules when the logic is known and fixed: GST on an invoice, a 75% attendance cutoff. ML only adds cost and errors there.
            - ML needs enough data that looks like the situations it will face. Trained only on Mumbai traffic, it may fail in Shimla.
            - **Bias**: a model copies patterns in its data, including unfair ones. Dropping a column like gender doesn't fix it if other columns (pin code, college) stand in for it.
            - Models can be **confidently wrong**, especially on inputs unlike their training data.
            - LLMs **hallucinate**: fluent, plausible, false text, like invented citations or fees.
            - Today's AI is **narrow**: each system is strong at particular tasks. No system is accepted as human-level at everything (**general AI**).
            - History: the Turing test (1950), "AI" named at Dartmouth (1956), expert systems (1980s), "AI winters" when promises outran results.
            - **Trap:** a high average score doesn't mean the model is right for every group or every new situation.
        """),
        deep=md(r"""
            ### When rules win
            If you can write the rule down and it doesn't change much, write it down. GST is a percentage. Exam eligibility is "attendance at least 75% or a medical certificate". A model would learn an approximation of a rule you already know exactly, and it would sometimes be wrong. Rules are also easy to explain and audit. ML earns its place when the rule is too fuzzy or too big to write by hand: recognising faces, spotting spam, ranking products.

            ### Not enough, or not the right, data
            A model learns from the examples it saw. If a crop-disease model saw only photos taken in bright sunlight, cloudy-day photos may confuse it. If a fraud model was trained before a new scam existed, it has no idea that scam is fraud. Lots of data isn't enough; it must **represent** the cases you care about.

            Outside its data, a model doesn't stop. It still gives an answer:
            ```python
            # learned from flats of 500-1500 sq ft: price in lakh = 0.08 * sqft - 10
            def price(sqft):
                return 0.08 * sqft - 10
            print(price(1000))   # 70.0, sensible
            print(price(60))     # about -5.2, a negative price
            ```
            Nothing in the formula knows it has wandered outside the range it learned.

            ### Bias
            If past loan approvals rarely went to certain neighbourhoods, a model trained on them learns to score those neighbourhoods low. Removing a sensitive column doesn't fix it when **proxies** remain: pin code, surname, school. Checking results group by group, and fixing the data or the objective, are part of the job.

            ### Confidently wrong, and hallucination
            Most models give a score or probability, but a high score is not a guarantee. They are often overconfident on unfamiliar inputs.

            LLMs are trained to produce likely-sounding text, not to check facts. When they don't have the answer, they can produce something fluent and false: a made-up court case, a fee that appears in no document, a library function that doesn't exist. This is **hallucination**. Products reduce it by giving the model the right documents to answer from (retrieval, covered later), asking it to cite sources, allowing "I don't know", and having people verify anything that matters.

            ### Narrow vs general
            Each AI system today is **narrow** in the sense that matters: strong at what it was built and trained for, unreliable outside it. LLMs cover a surprising range of tasks, but they still make basic mistakes no expert would and can't be trusted unchecked. **Artificial general intelligence (AGI)**, a system as capable as a person across almost everything, is a debated goal, not something anyone has shown.

            ### A short history of hype
            - **1950**: Alan Turing proposes the "imitation game", now called the **Turing test**: can a machine chat so that a judge can't tell it from a person? It's famous, but passing it shows the ability to imitate, not understanding. In the 1960s a simple pattern-matching chatbot, ELIZA, already convinced some users it understood them.
            - **1956**: the Dartmouth workshop gives the field the name "artificial intelligence", with very optimistic timelines.
            - **1970s and late 1980s**: **AI winters**. Funding and interest collapsed when results fell far short of promises.
            - **1980s**: **expert systems** stored if-then rules from specialists. They worked in narrow areas but were costly to build and keep updated, and broke on cases the rules didn't cover.
            - **2012 onwards**: deep learning wins on image recognition, then speech and language; the 2017 transformer leads to today's LLMs.

            The pattern repeats: a real breakthrough, promises that run ahead of it, disappointment, then steady progress. Knowing the limits is how you avoid building on the hype.

            **Remember:** use rules when you know the rule, check that your data matches the real world, test per group, and never trust a confident output you can't verify.
        """),
        interview=[
            card("When would you NOT use machine learning?",
                 "When the logic is known and stable enough to write as rules, when there isn't enough representative data, when mistakes are unacceptable and must be fully explainable, or when a simple baseline already meets the need.",
                 twists=["A product manager asks for an ML model to calculate GST on invoices. What do you say?"]),
            card("What is hallucination in LLMs and why does it happen?",
                 "It's fluent, confident output that is false or unsupported. LLMs are trained to produce likely text, not to verify facts, so when they lack the information they can still generate a plausible answer.",
                 twists=["Would a bigger model fully fix hallucination?",
                         "Name two ways a product can reduce it."]),
            card("How does bias get into a model?",
                 "Through the data: historical decisions, under-represented groups, or labels that reflect past unfairness. The model learns those patterns as if they were correct.",
                 twists=["You removed the gender column. Can the model still be biased by gender? How?"], trap=True),
            card("What's the difference between narrow AI and general AI?",
                 "Narrow AI is strong at specific tasks it was built or trained for. General AI would match people across almost any task. Every deployed system today is narrow in that sense; general AI is a goal under debate.",
                 twists=["A chess engine beats every human. Does that make it general AI?"]),
            card("What is the Turing test, and what is its main weakness?",
                 "Turing's 1950 test asks whether a machine can converse so that a judge can't tell it from a human. Its weakness is that it measures imitation: a system can fool people without understanding, as even the simple ELIZA chatbot showed in the 1960s.",
                 twists=["If a chatbot passes the Turing test, has it shown that it understands language?"]),
            card("What were the 'AI winters'?",
                 "Periods, roughly the mid-1970s and the late 1980s to early 1990s, when funding and interest in AI collapsed because results fell far short of the promises, including the limits of rule-based expert systems.",
                 twists=["What lesson from the expert-systems era still applies to AI products today?"]),
        ],
        checks=[
            scenario("A college exam cell wants 'an AI model' to decide whether a student can sit the exam. The rule is: attendance at least 75%, or a valid medical certificate. What do you recommend?",
                     ["Train a classifier on last year's eligibility decisions",
                      "Write the rule as plain code; it is known, fixed and must be explainable",
                      "Use an LLM to read each student's record and decide",
                      "Cluster students by attendance and let the clusters decide"], 1,
                     "The rule is already exact. A trained model would only approximate it, sometimes get it wrong, and be harder to justify to a student who was refused."),
            scenario("Your college's admission chatbot, built on an LLM, tells a parent the hostel fee is Rs 85,000. That number appears in no college document; the real fee is Rs 1,10,000. What's happening, and what's the best fix?",
                     ["The parent's question was too long; add a word limit",
                      "The model needs to be retrained from scratch on the internet",
                      "It hallucinated; make it answer only from the official fee documents and say when it doesn't know",
                      "Raise the model's randomness so it explores better answers"], 2,
                     "The model produced a plausible number it was never given. Grounding answers in the real documents and allowing 'I don't know' is the standard fix; more randomness makes invented answers more likely, not less."),
            scenario("A UPI fraud model trained in 2024 worked well, but in 2026 it misses a new scam where victims are tricked into approving 'collect' requests. What's the main reason, and what helps most?",
                     ["The model forgot what it learned; reload the same saved file",
                      "Fraud can't be predicted; switch the model off",
                      "The model is too accurate and needs more randomness",
                      "The scam wasn't in its training data; collect labelled examples of it, retrain, and add a rule for it meanwhile"], 3,
                     "A model only knows patterns it has seen. New patterns need new labelled data; a temporary rule covers the gap. Reloading the same file changes nothing."),
            concept("A loan model is never given applicants' religion. Can it still be unfair to a religious group?",
                    ["No, a model can't use information it isn't given",
                     "Yes, other columns such as surname or pin code can act as stand-ins",
                     "Only if it is a deep learning model",
                     "Only if the training set is very small"], 1,
                    "Features correlated with the removed column (proxies) let the model rebuild the same pattern. Fairness has to be checked on outcomes per group, not assumed from which columns were dropped."),
            order("Put these events in historical order.",
                  ["Turing proposes the imitation game (Turing test)",
                   "The Dartmouth workshop names the field 'artificial intelligence'",
                   "Expert systems boom in industry",
                   "Deep learning wins a major image-recognition contest",
                   "ChatGPT brings LLMs to the general public"],
                  "1950, 1956, the 1980s, 2012 and late 2022. Rule-based expert systems came decades before the deep learning wave that led to LLMs."),
            predict(r"""
                # learned from scooters 1-8 years old: resale value in thousands = 60 - 6 * age
                def resale(age):
                    return 60 - 6 * age
                print(resale(5), resale(12))
            """, ["30 0", "30 -12", "-12 30", "30 12"], 1,
                    "Within the data's range the answer is sensible, but at 12 years the formula happily outputs a negative value. A model doesn't know when it is outside what it learned."),
        ],
        docs="https://scikit-learn.org/stable/common_pitfalls.html",
    ),

    # ------------------------------------------------------------------ landscape
    topic(
        "ai-start-landscape", "Roles, tools and what to learn first", "core", 2, 3, 16,
        hook=hook(
            picture="Building a metro line takes surveyors who measure where people travel, planners who decide the route, engineers who build it and keep it running, and researchers who invent better tunnelling. An AI team splits the same way: analysts measure, data scientists decide and model, ML engineers build and run, researchers invent.",
            remember="Learn Python and data handling first. Every AI role stands on them.",
        ),
        covers=[
            "data analyst: SQL, dashboards, reports",
            "data scientist: questions, experiments, models",
            "ML engineer: training pipelines, serving, monitoring",
            "AI / LLM engineer: products built on pretrained models",
            "researcher: new methods and models",
            "tools: Python, Jupyter and Colab, NumPy, pandas, scikit-learn, PyTorch, TensorFlow/Keras, Hugging Face, Kaggle",
            "why Python dominates even though it is slow",
            "how this roadmap is ordered, and why",
        ],
        brief=md(r"""
            - **Data analyst**: SQL, spreadsheets, dashboards. Answers "what happened and why".
            - **Data scientist**: frames questions, runs experiments, builds models, explains results.
            - **ML engineer**: turns models into reliable systems: pipelines, APIs, monitoring, retraining.
            - **AI / LLM engineer**: builds products on pretrained models: prompts, retrieval, tools, evaluation, cost.
            - **Researcher**: invents new methods; usually needs strong maths and often a postgraduate degree.
            - Tools: **Python**; **Jupyter** notebooks and **Google Colab**; **NumPy** (arrays) and **pandas** (tables); **scikit-learn** (classical ML); **PyTorch** and **TensorFlow/Keras** (deep learning); **Hugging Face** (pretrained models); **Kaggle** (datasets, competitions).
            - Order here: maths, NumPy, pandas, EDA, data prep, classical ML, evaluation, special problems, deep learning, NLP, LLM apps, MLOps, interviews.
            - **Trap:** jumping straight to LLMs. Without data handling and evaluation you can't tell if anything works.
        """),
        deep=md(r"""
            ### What each role does on a normal day
            - **Data analyst**: writes SQL, cleans spreadsheets, builds dashboards, explains a drop in orders to the ops team. Little or no model building. A common first job.
            - **Data scientist**: turns a business question into a data question, explores data, runs A/B tests, builds and evaluates models, and presents what they mean. Job titles vary a lot between companies: in some it is mostly analytics, in others mostly modelling.
            - **ML engineer**: makes models work in the real world: training pipelines, feature stores, model APIs that answer fast, monitoring, retraining. More software engineering than statistics.
            - **AI / LLM engineer**: builds features on top of pretrained models, like a support chatbot over company documents. Writes prompts, sets up retrieval, connects tools, measures answer quality, keeps cost and latency down. Rarely trains a model from scratch.
            - **Researcher**: designs new models and training methods, runs large experiments, writes papers. Heavy on maths; most roles want a master's or PhD.

            Small companies blend these; one person may do all of them.

            ### The tools, in one line each
            - **Python**: the language almost all ML work uses. It's slow on its own, but the heavy number crunching happens inside libraries written in C, C++ or CUDA, so Python acts as the friendly control panel.
            - **Jupyter notebooks**: code, output and charts in one document, run cell by cell. **Google Colab** runs notebooks in the browser, with free (limited) GPU time.
            - **NumPy**: fast arrays and maths on whole arrays at once. Almost every other library is built on it.
            - **pandas**: tables (DataFrames): load CSVs, filter, group, join, clean.
            - **Matplotlib / seaborn**: charts.
            - **scikit-learn**: classical ML (linear models, trees, clustering, metrics, splits) with the same `fit` / `predict` pattern for everything. The default for tabular data.
            - **PyTorch**: the most widely used deep learning library in research and much of industry, including most open LLM work.
            - **TensorFlow / Keras**: Google's deep learning stack; Keras is its simpler high-level layer, and Keras 3 can also run on PyTorch or JAX.
            - **Hugging Face**: a hub of pretrained models and datasets plus the `transformers` library to download and use them in a few lines.
            - **Kaggle**: free datasets, competitions and notebooks; good for practice and for reading how strong people approach a problem.

            ### What to learn first, and why this roadmap is ordered this way
            You need the Python track's basics before this one. Then:
            1. **Maths you actually need**: vectors, matrices, gradients, probability. Just enough to read the code.
            2. **NumPy**, then **pandas**: every dataset you touch passes through them.
            3. **EDA** (exploratory data analysis): look at the data before modelling.
            4. **Data preparation**: missing values, encoding, scaling, without leakage.
            5. **Classical ML**: linear models, trees, ensembles, clustering. Still what most companies run on tables.
            6. **Evaluation**: metrics and validation, so you can tell good from lucky.
            7. **Special problems**: kinds of data that need extra care.
            8. **Deep learning**, then **NLP**: neural networks, then text.
            9. **LLM apps**: prompts, retrieval, agents, built on everything above.
            10. **MLOps**: shipping and monitoring models.
            11. **Interviews**: the questions and twists companies ask.

            Each step uses the one before. LLM apps still need data handling, evaluation and an eye for leakage and bias; skip those and you can't tell whether your chatbot is good or just sounds good.

            **Use it when** choosing what to study next: pick the role you're aiming for, then make sure its layer and every layer under it are solid.
        """),
        interview=[
            card("What's the difference between a data scientist and an ML engineer?",
                 "A data scientist focuses on questions, analysis, experiments and building models that answer them. An ML engineer focuses on making models run reliably in production: pipelines, serving, scaling and monitoring. The line varies by company.",
                 twists=["The model is live and its response time suddenly triples. Whose problem is that, usually?"]),
            card("Why is Python the main language for ML if it's slower than C++?",
                 "The heavy computation runs inside libraries written in C, C++ or CUDA, so Python's speed matters little. Python adds readability, fast experimenting and a huge ecosystem (NumPy, pandas, scikit-learn, PyTorch).",
                 twists=["When you multiply two large NumPy arrays, where does the work actually happen?"]),
            card("When would you use scikit-learn and when PyTorch?",
                 "scikit-learn for classical ML on tabular data: linear models, trees, clustering, quick baselines and metrics. PyTorch for neural networks, especially on images, audio, text and anything needing a GPU or custom architectures.",
                 twists=["Would you build a random forest in PyTorch? Why not?"]),
            card("What does an AI or LLM engineer do that a classical ML engineer might not?",
                 "Builds applications on top of pretrained models: prompt design, retrieval over documents, tool calling, evaluating output quality, guarding against bad outputs and controlling cost and latency. Usually adapts existing models instead of training new ones.",
                 twists=["Do you have to train your own model to ship an LLM product?"]),
            card("What is Hugging Face used for?",
                 "It hosts pretrained models and datasets and provides libraries such as `transformers` and `datasets`, so you can download a model and run or fine-tune it in a few lines instead of training from scratch.",
                 twists=["Your team needs a Hindi sentiment model by Friday. Where do you look first, and what do you check before using it?"]),
        ],
        checks=[
            scenario("At a quick-commerce company, one person spends the week writing SQL on order data, building a dashboard of late deliveries by area, and presenting it to the operations managers. No model is trained. Which role is this?",
                     ["ML engineer", "Researcher", "Data analyst", "AI / LLM engineer"], 2,
                     "SQL, dashboards and explaining what happened to the business is the analyst's core job. ML and LLM engineers build and run models, which isn't happening here."),
            scenario("You're a final-year student with three months before placements, aiming at data analyst and junior data scientist roles. What gives the best return?",
                     ["Implementing a transformer from scratch before anything else",
                      "Python, SQL, pandas, basic statistics and classical ML, with two solid end-to-end projects",
                      "Learning PyTorch, TensorFlow and JAX in parallel",
                      "Only collecting online course certificates"], 1,
                     "These roles test data handling, SQL, statistics and core ML, and projects show you can use them. Deep-learning internals and several frameworks matter more for research or specialised roles."),
            scenario("Your team must classify 5,000 rows of tabular loan data by tomorrow and explain the decisions to a credit manager. Which tool do you reach for first?",
                     ["scikit-learn, with a baseline and a tree-based or linear model",
                      "PyTorch, building a deep neural network",
                      "An LLM prompted with each row",
                      "A Hugging Face image model"], 0,
                     "Small tabular data with a need for explanations is scikit-learn's home ground. A deep network is slower to build, often no better on 5,000 rows, and harder to explain."),
            concept("Why does this roadmap teach pandas, EDA and evaluation before deep learning and LLMs?",
                    ["Deep learning doesn't use data, so it can wait",
                     "Older topics are easier, so they come first by tradition",
                     "Every later topic relies on handling data and judging results; without them you can't tell whether a model works",
                     "LLMs replace pandas and evaluation, so learning them first wastes time"], 2,
                    "Deep learning and LLM apps still need data loading, cleaning and honest evaluation. The order follows what each topic depends on, not which is older."),
            order("Put these parts of the AI/ML roadmap in the order you'd learn them.",
                  ["Maths you actually need",
                   "NumPy arrays",
                   "pandas tables",
                   "Classical ML with scikit-learn",
                   "Deep learning",
                   "LLM apps"],
                  "Each layer uses the one before: pandas sits on NumPy, classical ML needs data handling, deep learning extends classical ideas, and LLM apps are built on deep learning models."),
            fill("You want to split a dataset into training and test sets with scikit-learn. Which module does the function come from?",
                 r"""
                 from sklearn.____ import train_test_split
                 """,
                 ["preprocessing", "metrics", "model_selection", "datasets"], 2,
                 "`train_test_split` lives in `sklearn.model_selection`, next to cross-validation and grid search. `preprocessing` holds scalers and encoders, and `metrics` holds scores like accuracy."),
        ],
        docs="https://scikit-learn.org/stable/user_guide.html",
    ),
]


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER each topic's existing checks so saved check ids ("<topic>#c<n>") never move.
_MORE_CHECKS = {
    "ai-start-ai-vs-ml": [
        scenario("Your manager lists four features for a new food app and calls all of them 'AI'. Which one actually needs machine learning?",
                 ["Adding 5% GST to every bill",
                  "Sorting restaurants by distance from the user",
                  "Estimating delivery time from past orders, traffic and weather",
                  "Showing 'closed' after 11 PM"], 2,
                 "Delivery time depends on many messy factors, so the rule is best learned from past orders. GST, sorting by distance and closing time are fixed logic that a few lines of normal code handle exactly."),
        concept("ChatGPT writes an email for you. Which label fits it most precisely?",
                ["Rule-based AI: people wrote its replies in advance",
                 "Classic ML, but not deep learning",
                 "An LLM: generative AI built with deep learning, which is ML, which is AI",
                 "Not AI at all, just a search engine"], 2,
                "It sits in the innermost circle: a large language model, which is generative AI, built on deep neural networks, which are ML, which is a way of doing AI. Nobody wrote its replies in advance, and it creates new text instead of looking pages up."),
        scenario("A hospital tool looks at a chest X-ray and outputs 'pneumonia: 91%'. It is a 50-layer neural network trained on 1 lakh labelled X-rays. Which label fits best?",
                 ["Generative AI, because it uses a neural network",
                  "Deep learning, but not generative AI: it classifies, it doesn't create new content",
                  "A rule-based expert system",
                  "A data science dashboard"], 1,
                 "Many-layered networks make it deep learning. Generative AI means producing new images, text or audio; this model only picks a label and a confidence, so it's not generative even though it's 'AI'."),
        scenario("A telecom data scientist finds that customers who call support three or more times in a month churn twice as often, and presents a chart to management. No model is built or deployed. Is this machine learning?",
                 ["Yes, any work with data is ML",
                  "Yes, because churn is an ML word",
                  "No, it's data analysis: a pattern was found and reported, but nothing learned rules to predict new cases",
                  "No, and it isn't useful either"], 2,
                 "Data science overlaps ML but also includes plain analysis like this. It becomes ML when a model learns from the data to make predictions for new customers. The finding is still useful; it just isn't ML."),
        scenario("A 1990s chess program beats a world champion. It searches millions of moves and scores each position with a formula written by programmers and grandmasters. A friend says it 'learned chess from data'. What's the better description?",
                 ["It's AI but not ML: people wrote the scoring rules, and it searches with them",
                  "It's deep learning, because it plays so well",
                  "It's generative AI, because it creates new moves",
                  "It isn't AI, because it only searches"], 0,
                 "Playing chess at that level is an AI task, but this program learned nothing from examples: humans wrote the formula. Strong results don't make something ML; how the rules were made does."),
        fill("A tiny 'model' learns a rule from past orders: any distance at least as long as the shortest late delivery is risky. Fill the blank so the rule comes from the data.",
             r"""
             # (distance_km, was_late)
             orders = [(1, False), (2, False), (4, True), (6, True), (3, False)]
             cutoff = ____(d for d, late in orders if late)
             print(cutoff, [d >= cutoff for d in [2, 5]])
             """,
             ["min", "max", "sum", "len"], 0,
             "The shortest late delivery is 4 km, so `min` gives the cut-off 4: a new 2 km order is safe and a 5 km one is risky. Nobody typed 4 into the code; it came from the examples, which is the core idea of ML. `max` would set the bar at 6 and miss the 5 km risk.",
             expect="4 [False, True]"),
    ],
    "ai-start-how-machines-learn": [
        scenario("You're training a model and the loss barely drops with each step. Training would take days at this pace. What do you try first, and who sets it?",
                 ["Wait for the model to learn a better learning rate by itself",
                  "Raise the learning rate a little: it's a hyperparameter, chosen by you",
                  "Edit the weights by hand to bigger values",
                  "Add the test set to training"], 1,
                 "The learning rate is a setting you pick before training; the model never learns it. Too small means tiny steps. Editing weights by hand defeats training, and adding the test set leaks it."),
        scenario("A crop-yield model was trained on five years of farm data and shipped in an app. A farmer types in this season's rainfall and soil readings. What happens inside the model?",
                 ["It retrains on the farmer's numbers before answering",
                  "It looks for the exact same farm in its training data and fails if there isn't one",
                  "It runs inference: the trained, frozen weights turn the inputs into a prediction",
                  "It asks the farmer for the real yield to finish learning"], 2,
                 "Training happens before launch. In the app the weights stay fixed and the model only computes an answer from the new inputs. It doesn't need the exact farm in its data; working on new cases is the whole point."),
        predict(
            """
            actual = [30, 45, 20]          # delivery minutes
            pred_a = [32, 40, 20]
            pred_b = [30, 45, 35]

            def loss(pred):
                return sum((a - p) ** 2 for a, p in zip(actual, pred)) / len(actual)

            print(round(loss(pred_a), 2), round(loss(pred_b), 2))
            """,
            ["9.67 75.0", "29 225", "2.33 5.0", "75.0 9.67"], 0,
            "Model A is off by 2 and 5: (4 + 25 + 0) / 3 = 9.67. Model B is perfect twice but off by 15 once: 225 / 3 = 75.0. Squaring makes one big miss cost far more than a few small ones, and the whole model's error becomes one number."),
        order("Arrange the lines so the model learns `w` for `y = w * x` from three examples, then uses it on a new input (x = 10). It should print `20.0`.",
              ["w = 0.0",
               "for step in range(60):",
               "    grad = sum(2 * (w * x - y) * x for x, y in [(1, 2), (2, 4), (3, 6)]) / 3",
               "    w = w - 0.05 * grad",
               "print(round(w * 10, 1))"],
              "Start the weight somewhere, then repeat: measure which way the loss goes down (the gradient) and step against it. After training, `w` is about 2, and using it on x = 10 is inference.",
              expect="20.0"),
        scenario("A model spots damaged parcels from photos. Every 'damaged' training photo was taken in the warehouse's dim back room; every 'good' photo was taken near the bright front door. It scored 98% in testing, but in use it flags almost every parcel photographed in the evening. What did it learn?",
                 ["Damage, perfectly; evening parcels really are damaged",
                  "Lighting: dark photo means damaged. It found a shortcut, so collect photos of both kinds in both places",
                  "Nothing, because the learning rate was too high",
                  "It memorised each parcel's barcode"], 1,
                 "A model learns whatever pattern separates the labels most easily. Here that was brightness, not damage, and the test set had the same shortcut, so the score looked great. Mixing lighting in both classes forces it to learn the real thing."),
    ],
    "ai-start-learning-types": [
        scenario("A food-delivery company wants software that decides, minute by minute, which rider gets which order. In a simulator it earns a reward for on-time deliveries and a penalty for late ones, and improves its strategy by trying again and again. Which type of learning is this?",
                 ["Supervised regression", "Unsupervised clustering", "Reinforcement learning", "Self-supervised learning"], 2,
                 "Actions, rewards and a strategy improved by trial and error is reinforcement learning. There's no list of correct answers per order, so it isn't supervised."),
        scenario("A hospital has 2 lakh chest X-rays, but radiologists have labelled only 3,000 of them, and labelling costs about ₹200 an image. Which approach makes use of all the X-rays?",
                 ["Semi-supervised learning: learn from the 3,000 labels plus the many unlabelled images",
                  "Supervised learning on the 3,000 and throw the rest away",
                  "Reinforcement learning with the radiologists as rewards",
                  "Clustering only, and call each cluster a disease"], 0,
                 "Semi-supervised methods use a few labels with lots of unlabelled data, which is exactly this situation. Training on 3,000 alone works but wastes most of the data, and clusters don't come with disease names."),
        concept("An LLM pretrains on trillions of words that nobody labelled. Where do its 'answers' come from during pretraining?",
                ["Humans label every sentence first",
                 "The text itself: the label is simply the next word",
                 "Users give it rewards for each word",
                 "It groups similar sentences and needs no answers"], 1,
                "Hide the next word, predict it, check against the real text. The data supplies its own labels, which is what self-supervised means. Human feedback comes later, in a much smaller step."),
        scenario("A factory has sensor logs from 500 machines. No machine has ever been marked 'faulty', but engineers want an alert when a machine starts behaving unlike the others. What fits?",
                 ["Supervised classification of faulty vs healthy",
                  "Regression to predict each sensor value",
                  "Anomaly detection, an unsupervised method that flags unusual behaviour",
                  "Reinforcement learning on the machines"], 2,
                 "With no 'faulty' labels, a classifier has nothing to learn from. Anomaly detection learns what normal looks like and flags what doesn't fit."),
        fill("Self-supervised pretraining makes its own labels from text: each word's label is the word after it. Fill the blank.",
             r"""
             text = "the cat sat on the mat".split()
             pairs = [(text[i], text[____]) for i in range(len(text) - 1)]
             print(len(pairs), pairs[2])
             """,
             ["i + 1", "i", "i - 1", "-1"], 0,
             "Pairing each word with `text[i + 1]` turns plain text into (input, label) examples with no human labelling. Six words give five pairs, and the third is ('sat', 'on').",
             expect="5 ('sat', 'on')"),
        scenario("An e-commerce site first wants to group its 50,000 products into families of similar items, using only descriptions and prices; no categories exist yet. Later it wants to predict whether a user will click a recommendation, using two years of logs marked 'clicked' or 'not clicked'. Which pair of learning types?",
                 ["Unsupervised for the grouping, then supervised classification for clicks",
                  "Supervised for both, since data exists for both",
                  "Reinforcement learning for both",
                  "Regression for the grouping, then clustering for clicks"], 0,
                 "No labels for product families, so group them without supervision. The click logs come with a yes/no answer per example, which is supervised classification."),
    ],
    "ai-start-workflow": [
        scenario("Your first crop-yield model has an average error of 4.1 quintals per acre. Your teammate asks if that's good. What do you check first?",
                 ["Nothing; 4.1 is a small number",
                  "How a simple baseline does, like predicting each district's average yield",
                  "Whether a deep learning model would be better",
                  "The model's accuracy on the training data"], 1,
                 "An error means little alone. If predicting the district average is off by 4.0, your model added nothing. Training error only shows how well it memorised."),
        scenario("A hospital asks you to 'use AI to reduce readmissions'. What do you pin down before touching any data?",
                 ["Which neural network architecture to use",
                  "How many GPUs to rent",
                  "The decision it supports, the exact label (say, readmitted within 30 days), the metric, and what 'good enough' means",
                  "To collect every column the hospital has"], 2,
                 "Framing decides everything that follows: what to predict, for whom, and how to judge it. Models and hardware come after that, and 'every column' is how leakage and wasted weeks start."),
        scenario("A telecom churn model must score all 40 lakh customers once a week so the retention team can call the riskiest ones on Monday. How should it be deployed?",
                 ["A real-time API called for every customer, every second",
                  "A weekly batch job that writes scores to a table the team reads",
                  "On-device, inside each customer's phone",
                  "Keep running the notebook by hand"], 1,
                 "Nobody needs an answer within milliseconds here; they need a fresh list once a week. A scheduled batch job is simpler and cheaper than an always-on API."),
        scenario("Six months after launch, a mandi-price model's errors creep up month after month, though nobody changed the code. What should have been in place from day one?",
                 ["Monitoring of the incoming data and the live error, with a plan to retrain on recent data",
                  "A bigger model at launch",
                  "A higher test score before launch",
                  "More unit tests on the code"], 0,
                 "The world changed (drift), not the code. Monitoring catches it early and retraining fixes it. A higher score at launch only describes the old world."),
        order("Arrange the lines to build a baseline that always predicts the training average, then measure its average error on the test set. It should print `40.0 5.0`.",
              ["y_train, y_test = [30, 40, 50, 40], [35, 45]",
               "baseline = sum(y_train) / len(y_train)",
               "err = sum(abs(y - baseline) for y in y_test) / len(y_test)",
               "print(baseline, err)"],
              "The baseline comes from training data only, then it's judged on the test set. Any real model must beat an error of 5.0 to be worth its complexity.",
              expect="40.0 5.0"),
    ],
    "ai-start-limits": [
        scenario("A startup trains a skin-condition app on 8,000 photos, almost all of fair skin, from one city clinic. It will launch across India. What's the main risk?",
                 ["None; skin is skin",
                  "It will likely be worse on darker skin. Collect representative photos and report accuracy for each group",
                  "It will be slower on phones",
                  "It will be too accurate in other cities"], 1,
                 "A model only knows what its data showed it. One overall accuracy number can hide that it fails a large group, so check results group by group."),
        scenario("A company trains a CV-screening model on ten years of its own hiring decisions. In those years it hired very few women for engineering roles. What will the model most likely do?",
                 ["Be fair automatically, because it's maths",
                  "Copy the past pattern and score women lower",
                  "Hire more women to balance the past",
                  "Ignore gender completely as long as there's no gender column"], 1,
                 "The model learns to imitate past decisions, bias included. Dropping the gender column isn't enough either, because clues like college or hobbies can stand in for it."),
        concept("A model beats doctors at spotting diabetic eye disease in retina scans. What does that tell you?",
                ["It is narrow AI: excellent at this one task, unable to read an ECG or answer a question",
                 "It has general intelligence and can replace doctors",
                 "It understands medicine like a doctor does",
                 "It would also work on X-rays without retraining"], 0,
                "Today's systems are narrow: superhuman at one task and useless outside it. Doing one task well says nothing about general intelligence."),
        scenario("A cat-vs-dog photo classifier is shown a photo of a cow and answers 'dog: 97%'. Why?",
                 ["It has a bug in its code",
                  "Cows really look like dogs",
                  "It can only choose between the classes it knows, and its confidence doesn't mean it's right",
                  "97% means it is unsure"], 2,
                 "A classifier always picks one of its labels, even for things it never saw. High confidence is just its score, not proof. Real products add an 'unknown' option or check whether the input looks like the training data."),
        fill("The resale model was learned from scooters 1 to 8 years old. Fill the blank so it refuses to guess outside that range instead of extrapolating.",
             r"""
             train_ages = [1, 2, 3, 4, 5, 6, 7, 8]

             def resale(age):
                 if age ____ max(train_ages):
                     return "outside training data"
                 return 60 - 6 * age

             print(resale(5), resale(12))
             """,
             [">", "<", "==", "!="], 0,
             "A 12-year-old scooter would get a negative price from the straight line. Checking `age > max(train_ages)` returns a warning instead of a confident nonsense answer. `<` would block normal ages and let 12 through.",
             expect="30 outside training data"),
    ],
    "ai-start-landscape": [
        scenario("A churn model works in a notebook. Now it must answer 2,000 requests a second, retrain every month, and raise an alert when its accuracy drops. Whose job is this, usually?",
                 ["Data analyst", "ML engineer", "Researcher", "UI designer"], 1,
                 "Serving, retraining pipelines and monitoring are the ML engineer's core work. An analyst explains what happened; a researcher invents new methods."),
        scenario("A startup builds a support bot that answers from its help-centre articles using a hosted LLM. The team writes prompts, sets up retrieval over the articles and checks outputs for wrong answers. No model is trained. Which role is this?",
                 ["Researcher", "Data analyst", "AI / LLM engineer", "Database administrator"], 2,
                 "Building products on top of pretrained models, with prompts, retrieval and output checks, is what AI and LLM engineers do. Not training a model doesn't make it less of an AI job."),
        scenario("You're in a college lab on a computer with no Python set up, and you have 20 minutes to try a small pandas analysis and share it with a teammate. What's quickest?",
                 ["Install Anaconda and PyTorch first",
                  "Google Colab in the browser",
                  "Enter a Kaggle competition",
                  "Download a model from Hugging Face"], 1,
                 "Colab runs Python notebooks in the browser with pandas already installed, and sharing is a link. Installing tools eats the 20 minutes, and the other two don't solve the problem."),
        concept("Python is a slow language. Why do ML teams still train models with it?",
                ["Python is secretly faster than C++",
                 "The heavy maths runs inside libraries written in C, C++ or CUDA; Python just directs it",
                 "GPUs only understand Python",
                 "Models are small, so speed doesn't matter"], 1,
                "NumPy, PyTorch and friends do the number crunching in compiled code. Python adds readability and a huge ecosystem, and its slowness barely shows."),
        scenario("Your team needs a Hindi sentiment classifier for a product-reviews dashboard by Friday. What's the sensible start?",
                 ["Train a transformer from scratch on Hindi Wikipedia",
                  "Write 500 keyword rules",
                  "Pick a pretrained Hindi or multilingual sentiment model on Hugging Face, check its licence, and test it on your own reviews",
                  "Wait until you have a GPU cluster"], 2,
                 "Pretrained models get you most of the way in hours. Testing on your own reviews matters because a model trained on tweets or films may behave differently on product reviews."),
    ],
}

for _t in TOPICS:
    _t["checks"].extend(_MORE_CHECKS.get(_t["id"], []))
