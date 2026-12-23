/** General programming, tools and interview words. Format: see ./index.ts. */
export const DATA_GENERAL = String.raw`
code | code | source code | program का लिखा हिस्सा | The instructions you write for the computer. | Computer के लिए लिखे गए निर्देश। | print("hi")
program | program | programs | चलने वाला code | A set of instructions the computer runs. | निर्देशों का set जिसे computer चलाता है। | python app.py
syntax | syntax | SyntaxError | लिखने के नियम | The rules for how code must be written. | Code किस तरह लिखा जाए, इसके नियम। | missing colon after if
bug | bug | bugs | गलती | A mistake in code that makes it do the wrong thing. | Code की गलती जिससे वह गलत काम करे। | off-by-one in a loop
debugging | debugging | debug, debugger | गलती ढूँढना और ठीक करना | Finding why code misbehaves and fixing it. | Code गलत क्यों चल रहा है यह ढूँढना और ठीक करना। | print(x) to check a value
off-by-one | off-by-one | off by one | एक से चूकना | Going one step too far or stopping one short. | एक step ज़्यादा चले जाना या एक पहले रुक जाना। | range(len(a) + 1)
input | input | inputs | अंदर आने वाला data | Data a program or function receives. | Data जो program या function को मिलता है। | input("name? ")
output | output | outputs | बाहर निकला result | What a program prints or a function returns. | Program जो print करता है या function जो return करता है। | 42
condition | condition | conditions, if statement, if-else | शर्त | An expression that is True or False and picks a branch. | ऐसा expression जो True या False हो और रास्ता चुने। | if age >= 18:
operator | operator | operators | चिह्न जो काम करे | A symbol that does something with values, like + or ==. | ऐसा चिह्न जो values के साथ काम करे, जैसे + या ==। | 7 // 2 == 3
expression | expression | expressions | value देने वाला हिस्सा | A piece of code that produces a value. | Code का हिस्सा जो एक value बनाता है। | a + b * 2
statement | statement | statements | एक निर्देश | One instruction, like an assignment or an if. | एक निर्देश, जैसे assignment या if। | x = 5
assignment | assignment | assign, assigned | नाम देना | Binding a name to a value with =. | = से किसी नाम को value से जोड़ना। | total = 0
constant | constant | constants | न बदलने वाला मान | A value meant to stay the same; Python writes it in CAPITALS by habit. | ऐसी value जो बदलनी नहीं चाहिए; Python में आदत से CAPITALS में लिखते हैं। | MAX_USERS = 100
library | library | libraries | तैयार code का संग्रह | Ready-made code you import instead of writing it yourself. | तैयार code जिसे खुद लिखने की जगह import करते हैं। | import numpy
framework | framework | frameworks | ढाँचा जिसमें code भरते हैं | A structure that calls your code, like a web framework. | ढाँचा जो आपके code को call करता है, जैसे web framework। | FastAPI, Django
git | Git | git, commit, commits, branch, branches | code का इतिहास | A tool that tracks every change to your code. | Tool जो आपके code के हर बदलाव का हिसाब रखता है। | git commit -m "fix login"
terminal | terminal | command line, shell, CLI, command prompt | commands लिखने की जगह | A text window where you type commands. | Text वाली window जिसमें commands लिखते हैं। | python --version
ide | IDE | editor, code editor, VS Code | code लिखने का program | A program for writing, running and debugging code. | Code लिखने, चलाने और debug करने का program। | VS Code
compiler | compiler | compile, compiled, compilation | पहले से अनुवाद करने वाला | Translates code into machine instructions before it runs. | Code को चलने से पहले machine instructions में बदलता है। | g++ main.cpp
memory | memory | RAM | याददाश्त | Where a running program keeps its data. | जहाँ चलता program अपना data रखता है। | a list of 1 crore ints takes ~ 80 MB
pointer | pointer | pointers, reference, references | पते की तरफ़ इशारा | A value that refers to where an object lives in memory. | ऐसी value जो बताती है object memory में कहाँ है। | Python names work like references
database | database | databases, DB | data का भंडार | Organised storage for data you query. | Data का व्यवस्थित भंडार जिससे query करते हैं। | PostgreSQL, SQLite
sql | SQL | query, queries | database से पूछने की भाषा | The language for asking a database for data. | Database से data माँगने की भाषा। | SELECT name FROM users
index (database) | database index | db index | तेज़ खोज के लिए सूची | A structure that makes database lookups on a column fast. | ऐसा ढाँचा जिससे किसी column पर database lookup तेज़ हो। | CREATE INDEX on email
transaction | transaction | transactions, ACID | सब या कुछ नहीं | A group of database changes that all happen or none do. | Database बदलावों का group जो या तो सब होते हैं या कोई नहीं। | transfer money in one transaction
server | server | servers | सेवा देने वाला computer | A program or machine that answers requests from others. | Program या machine जो दूसरों के requests का जवाब देती है। | a web server on port 8000
client | client | clients | सेवा लेने वाला | The side that sends requests to a server, like a browser. | वह तरफ़ जो server को requests भेजती है, जैसे browser। | requests.get(url)
cache | cache | caches, caching | जल्दी मिलने वाली copy | A store of recent results so repeat requests are fast. | हाल के results का store, ताकि दोबारा माँगने पर जल्दी मिलें। | Redis
latency | latency | | देरी | How long one request takes to get an answer. | एक request का जवाब आने में कितना समय लगता है। | 120 ms
throughput | throughput | | कितना काम प्रति second | How many requests or items are handled per second. | प्रति second कितने requests या items संभाले जाते हैं। | 500 requests per second
scalability | scalability | scale, scaling up, scalable | बढ़ने की क्षमता | How well a system keeps working as load grows. | Load बढ़ने पर system कितना ठीक चलता रहता है। | add more servers behind a load balancer
concurrency | concurrency | concurrent | एक साथ कई काम संभालना | Handling several tasks in overlapping time. | एक ही समय में कई tasks संभालना। | asyncio, threads
parallelism | parallelism | parallel | सच में एक साथ चलना | Running several tasks at the exact same time on different cores. | अलग-अलग cores पर कई tasks ठीक एक साथ चलाना। | multiprocessing
deadlock | deadlock | deadlocks | एक-दूसरे का इंतज़ार | Two tasks each waiting for the other forever. | दो tasks जो हमेशा के लिए एक-दूसरे का इंतज़ार करते रहें। | A holds lock 1, waits for lock 2
unit test | unit test | unit tests, unit testing | छोटे हिस्से की जाँच | A test of one small piece of code on its own. | Code के एक छोटे हिस्से की अकेले जाँच। | test_add
integration test | integration test | integration tests | हिस्से मिलाकर जाँच | A test that checks parts working together. | ऐसा test जो हिस्सों को साथ मिलकर चलते हुए जाँचे। | API plus database
refactoring | refactoring | refactor | code सुधारना, काम वही | Changing code's shape without changing what it does. | Code क्या करता है वह बदले बिना उसका ढाँचा सुधारना। | split a long function in two
technical debt | technical debt | tech debt | बाद में चुकाने वाली जल्दबाज़ी | Shortcuts that make later changes slower. | ऐसे shortcuts जिनसे बाद के बदलाव धीमे हो जाते हैं। | copy-pasted logic in 5 places
version | version | versions, versioning, semantic versioning | संस्करण | A numbered release of software. | Software का numbered release। | 3.12.1
dependency | dependency | dependencies | ज़रूरी दूसरा package | Another package your code needs to run. | दूसरा package जिसके बिना आपका code नहीं चलता। | requirements.txt
environment variable | environment variable | environment variables, env var, env vars | बाहर से दी गई setting | A setting given to a program from outside its code, like a secret key. | Code के बाहर से program को दी गई setting, जैसे secret key। | os.environ["API_KEY"]
deployment | deployment | deploy, deploys, deployed | असली users तक पहुँचाना | Putting software where real users can reach it. | Software को वहाँ रखना जहाँ असली users उस तक पहुँच सकें। | docker push, then release
docker | Docker | container, containers | बंद डिब्बे में app | Packs an app with everything it needs so it runs the same anywhere. | App को उसकी हर ज़रूरी चीज़ के साथ पैक करता है ताकि हर जगह एक जैसा चले। | docker run app
cloud | cloud | | किराए के computers | Computers and services you rent over the internet. | Internet पर किराए पर लिए computers और services। | AWS, GCP, Azure
security | security | secure | सुरक्षा | Keeping data and systems safe from misuse. | Data और systems को गलत इस्तेमाल से बचाना। | never store passwords in plain text
sql injection | SQL injection | injection attack | query में घुसपैठ | Attack where user input changes a database query. | ऐसा attack जिसमें user का input database query बदल दे। | use parameters: cur.execute(sql, (name,))
authentication | authentication | auth, login, sign in | पहचान जाँचना | Checking who someone is. | यह जाँचना कि कोई कौन है। | password plus OTP
authorization | authorization | authorisation, permissions | इजाज़त जाँचना | Checking what someone is allowed to do. | यह जाँचना कि किसी को क्या करने की इजाज़त है। | only admins can delete
open source | open source | open-source | खुला code | Software whose code anyone can read and reuse under its licence. | ऐसा software जिसका code कोई भी उसकी licence के तहत पढ़ और इस्तेमाल कर सके। | Python itself
interview | interview | interviews | interview | A conversation where a company tests if you fit the role. | बातचीत जिसमें company जाँचती है कि आप role के लायक हैं या नहीं। | coding round, HR round
online assessment | online assessment | OA, online test, coding test | online test | A timed online test, often the first round of hiring. | समय वाला online test, जो अक्सर hiring का पहला round होता है। | MCQs plus two coding problems
system design | system design | | बड़ा system बनाने की योजना | Planning how parts of a large system fit and scale. | योजना कि बड़े system के हिस्से कैसे जुड़ेंगे और बढ़ेंगे। | design a URL shortener
dry run | dry run | dry-run, trace by hand | हाथ से चलाकर देखना | Walking through code by hand with an example input. | किसी example input के साथ code को हाथ से चलाकर देखना। | track i and total on paper
pseudocode | pseudocode | | आसान भाषा में steps | Steps written in plain words before real code. | असली code से पहले आसान शब्दों में लिखे steps। | for each word: count it
time limit exceeded | time limit exceeded | TLE | समय सीमा पार | A judge's verdict that your code was too slow. | Judge का फ़ैसला कि आपका code बहुत धीमा था। | O(n²) on n = 10⁵
rate limit | rate limit | rate limits, rate limiting | सीमा प्रति मिनट | A cap on how many requests a user may send in a time window. | एक समय में user कितने requests भेज सकता है, उसकी सीमा। | 60 requests per minute
hash function | hash function | hash functions, sha256 | छोटा fingerprint बनाना | Turns data into a fixed-size number; the same input always gives the same output. | Data को fixed-size number में बदलता है; एक ही input से हमेशा वही output। | hashlib.sha256(b"x")
recursion depth | call stack | call stack, stack frame, stack frames | calls का ढेर | The list of function calls still running, newest on top. | अभी चल रहे function calls की list, सबसे नया ऊपर। | f calls g calls h
competitive programming | competitive programming | CP, contests, contest | coding प्रतियोगिता | Solving algorithm problems fast under time and memory limits. | Time और memory limits में algorithm problems जल्दी हल करना। | Codeforces-style rounds
`;
