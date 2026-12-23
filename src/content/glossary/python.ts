/** Python words. Format: see ./index.ts. */
export const DATA_PYTHON = String.raw`
variable | variable | variables | नाम वाला डिब्बा | A name that points at a value so you can use it later. | एक नाम जो किसी value की तरफ़ इशारा करता है, ताकि बाद में उसे इस्तेमाल कर सकें। | score = 90
value | value | values | मान | The actual data a name points at: a number, some text, a list. | असली data जिसकी तरफ़ नाम इशारा करता है: कोई number, text या list। | 90, "hi", [1, 2]
type | type | data type, data types, types | प्रकार | What kind of value something is, which decides what you can do with it. | Value किस तरह की है, इससे तय होता है कि उसके साथ क्या कर सकते हैं। | type(3.5) is float
integer | integer | int, ints, integers | पूर्ण संख्या | A whole number with no decimal point, as large as memory allows. | बिना दशमलव वाली पूरी संख्या, memory जितनी बड़ी चाहे। | 42, -7
float | float | floats, floating point, floating-point | दशमलव संख्या | A number with a decimal point, stored approximately. | दशमलव वाली संख्या, जो लगभग (approximately) store होती है। | 0.1 + 0.2 == 0.30000000000000004
string | string | strings, str | शब्दों/अक्षरों की लड़ी | Text: a sequence of characters that can't be changed in place. | Text: अक्षरों की एक लड़ी, जिसे उसी जगह बदला नहीं जा सकता। | name = "Asha"
boolean | boolean | bool, booleans | सही/गलत वाला मान | A value that is either True or False. | ऐसी value जो या तो True होती है या False। | is_ready = True
none | None | | कुछ नहीं | Python's one "no value here" object; functions without return give it. | Python का "यहाँ कोई value नहीं" वाला एक object; बिना return वाले functions यही देते हैं। | x is None
list | list | lists | सूची | An ordered, changeable collection of items. | Items का क्रम वाला collection, जिसे बदला जा सकता है। | nums = [3, 1, 2]
tuple | tuple | tuples | न बदलने वाली सूची | An ordered collection that can't be changed after it's made. | क्रम वाला collection जो बनने के बाद बदला नहीं जा सकता। | point = (3, 4)
dictionary | dictionary | dict, dicts, dictionaries | शब्दकोश जैसी जोड़ियाँ | Key-value pairs: look up a value by its key, fast. | Key-value जोड़ियाँ: key से value जल्दी ढूँढें। | ages = {"asha": 21}
set | set | sets | अनोखी चीज़ों का समूह | An unordered collection with no duplicates and fast membership checks. | बिना क्रम का collection, जिसमें duplicate नहीं होते और "है या नहीं" जल्दी पता चलता है। | {1, 2, 3}
key | key | keys | चाबी | The label you use to find a value in a dict; must be hashable. | वह label जिससे dict में value ढूँढते हैं; hashable होना चाहिए। | ages["asha"]
index | index | indexes, indices, indexing | स्थान संख्या | The position of an item, counted from 0. | किसी item की जगह, जो 0 से गिनी जाती है। | nums[0]
slice | slice | slices, slicing | टुकड़ा | A part of a sequence picked by start:stop:step. | start:stop:step से चुना गया sequence का हिस्सा। | s[1:4]
mutable | mutable | mutability | बदलने लायक | Can be changed in place after it's made (lists, dicts, sets). | बनने के बाद उसी जगह बदला जा सकता है (lists, dicts, sets)। | nums.append(4)
immutable | immutable | | न बदलने लायक | Can't be changed in place; any change makes a new object. | उसी जगह बदला नहीं जा सकता; हर बदलाव नया object बनाता है। | s.upper() returns a new str
object | object | objects | वस्तु | Any value in Python: it has a type, an identity and some data. | Python में हर value: उसका type, पहचान (identity) और data होता है। | id(obj)
identity | identity | | पहचान | Which exact object a name points at; compared with is. | नाम किस exact object की तरफ़ इशारा करता है; is से compare होता है। | a is b
alias | alias | aliasing, aliases | दूसरा नाम | A second name for the same object, so a change through one shows in both. | एक ही object का दूसरा नाम, इसलिए एक से बदलाव दोनों में दिखता है। | b = a
shallow copy | shallow copy | shallow copies | ऊपरी copy | A new outer container that still shares the inner objects. | नया बाहरी container, पर अंदर के objects वही साझा रहते हैं। | b = a.copy()
deep copy | deep copy | deepcopy, deep copies | पूरी copy | A copy of the container and everything inside it, all the way down. | Container और उसके अंदर की हर चीज़ की, अंदर तक पूरी copy। | copy.deepcopy(a)
function | function | functions | काम करने वाला हिस्सा | A named block of code you can call with inputs to get a result. | Code का नाम वाला हिस्सा, जिसे inputs के साथ call करके result मिलता है। | def add(a, b): return a + b
argument | argument | arguments, args | function को दिया गया मान | A value you pass to a function when you call it. | Function call करते समय उसे दी गई value। | add(2, 3)
parameter | parameter | parameters, params | function का input नाम | The name in a function's definition that receives an argument. | Function की definition में वह नाम जो argument लेता है। | def add(a, b)
return | return | returns, return value | वापस देना | Sends a value back from a function and ends it. | Function से value वापस भेजता है और उसे खत्म करता है। | return total
default argument | default argument | default arguments, default value, default parameter | पहले से तय मान | A parameter value used when the caller leaves it out; evaluated once. | Caller न दे तो इस्तेमाल होने वाली value; यह एक ही बार बनती है। | def f(x=0)
keyword argument | keyword argument | keyword arguments, kwargs | नाम से दिया argument | An argument passed by name, so order doesn't matter. | नाम से दिया गया argument, इसलिए क्रम मायने नहीं रखता। | print("a", end="")
scope | scope | scopes | दायरा | Where in the code a name can be seen and used. | Code में कहाँ तक कोई नाम दिखता और इस्तेमाल होता है। | local, enclosing, global, built-in
global | global | globals, global variable | पूरे file का | A name defined at the top level of a module. | Module के सबसे ऊपरी level पर बना नाम। | global count
local variable | local variable | local, locals, local variables | function के अंदर का | A name that exists only inside the function that made it. | ऐसा नाम जो सिर्फ़ उसी function के अंदर होता है जिसने उसे बनाया। | def f(): x = 1
closure | closure | closures | अपना माहौल साथ रखने वाला function | An inner function that remembers variables from the function around it. | अंदर का function जो बाहर वाले function के variables याद रखता है। | def outer(): n = 0; def inner(): return n
lambda | lambda | lambdas, lambda function | छोटा बिना नाम का function | A one-expression function written inline without def. | एक expression वाला function, जो def के बिना उसी line में लिखा जाता है। | key=lambda p: p[1]
decorator | decorator | decorators | function पर चढ़ा wrapper | A function that wraps another function to add behaviour. | ऐसा function जो दूसरे function को लपेटकर उसमें नया काम जोड़ता है। | @lru_cache
generator | generator | generators | ज़रूरत पर value बनाने वाला | A function with yield that produces values one at a time, on demand. | yield वाला function जो values एक-एक करके, ज़रूरत पड़ने पर बनाता है। | def count(): yield 1
yield | yield | yields | एक value देकर रुकना | Hands out one value and pauses the generator until the next one is asked for. | एक value देता है और generator को अगली value माँगे जाने तक रोक देता है। | yield n
iterator | iterator | iterators | एक-एक करके देने वाला | An object that gives the next item each time next() is called. | ऐसा object जो हर next() पर अगला item देता है। | it = iter([1, 2])
iterable | iterable | iterables | जिस पर loop चल सके | Anything you can loop over: lists, strings, files, generators. | जिस पर भी loop चल सके: lists, strings, files, generators। | for ch in "abc"
loop | loop | loops, looping | बार-बार चलना | Code that repeats, once per item or while a condition holds. | Code जो दोहराया जाता है, हर item के लिए या जब तक कोई शर्त सही है। | for x in nums:
comprehension | comprehension | list comprehension, list comprehensions, comprehensions, dict comprehension | एक line में collection बनाना | A short expression that builds a list, dict or set from a loop. | Loop से list, dict या set बनाने का छोटा तरीका। | [x * 2 for x in nums]
exception | exception | exceptions | गड़बड़ी का संकेत | An error raised while the program runs, which you can catch. | Program चलते समय आई गड़बड़ी, जिसे पकड़ा (catch) जा सकता है। | raise ValueError("bad")
try except | try/except | try, except, try-except, try block | गड़बड़ी पकड़ना | Runs code and catches a named error instead of crashing. | Code चलाता है और crash होने की जगह तय की गई error पकड़ लेता है। | try: int(s) except ValueError: ...
traceback | traceback | tracebacks, stack trace | गड़बड़ी का रास्ता | The report of which calls led to an error, last line first to read. | Error तक पहुँचे calls की report; सबसे नीचे वाली line पहले पढ़ें। | Traceback (most recent call last)
module | module | modules | code की file | A .py file whose names you can import. | एक .py file, जिसके नाम import किए जा सकते हैं। | import math
package | package | packages | modules का folder | A folder of modules that imports as one name. | Modules का folder, जो एक नाम से import होता है। | from sklearn import tree
import | import | imports, importing | लाना | Loads a module and makes its names available. | Module load करके उसके नाम इस्तेमाल के लिए देता है। | from pathlib import Path
virtual environment | virtual environment | venv, virtualenv, virtual environments | project का अलग माहौल | A folder with its own Python and packages, so projects don't clash. | अपना Python और packages वाला folder, ताकि projects आपस में न टकराएँ। | python -m venv .venv
pip | pip | | package लाने वाला tool | Python's tool for installing packages from PyPI. | PyPI से packages install करने वाला Python का tool। | pip install requests
class | class | classes | object बनाने का साँचा | A blueprint that defines the data and methods its objects have. | साँचा जो बताता है कि उसके objects में कौन-सा data और methods होंगे। | class Car: ...
instance | instance | instances | class से बना object | One object made from a class. | Class से बना एक object। | c = Car()
method | method | methods | object का function | A function defined in a class, called on its objects. | Class में लिखा function, जो उसके objects पर call होता है। | s.upper()
attribute | attribute | attributes | object की जानकारी | A named value stored on an object or class. | Object या class पर रखी नाम वाली value। | car.speed
self | self | | खुद object | The object a method was called on, passed in automatically. | वह object जिस पर method call हुआ, अपने आप पास होता है। | def drive(self): ...
constructor | constructor | __init__, init, constructors | बनाते समय चलने वाला | __init__ runs when an object is made and sets it up. | __init__ object बनते समय चलता है और उसे तैयार करता है। | def __init__(self, name):
inheritance | inheritance | inherit, inherits, subclass, subclasses, parent class, child class | विरासत | A class reusing and extending another class's code. | एक class का दूसरी class का code इस्तेमाल करके उसे आगे बढ़ाना। | class Dog(Animal): ...
polymorphism | polymorphism | | एक नाम, कई रूप | Different types answering the same method call in their own way. | अलग-अलग types एक ही method call का अपने तरीके से जवाब देते हैं। | shape.area()
encapsulation | encapsulation | | अंदर की चीज़ें छिपाना | Keeping an object's data behind its methods. | Object के data को उसके methods के पीछे रखना। | self._balance
abstraction | abstraction | abstract | ज़रूरी बात दिखाना, बाकी छिपाना | Showing what something does while hiding how. | क्या करता है यह दिखाना, कैसे करता है यह छिपाना। | file.read()
dunder method | dunder method | dunder methods, magic method, magic methods, special method, special methods | खास __नाम__ वाले methods | Methods like __len__ that Python calls for built-in syntax. | __len__ जैसे methods जिन्हें Python अपनी syntax के लिए खुद call करता है। | len(x) calls x.__len__()
dataclass | dataclass | dataclasses | data रखने वाली class का shortcut | A decorator that writes __init__, __repr__ and __eq__ for you. | Decorator जो आपके लिए __init__, __repr__ और __eq__ लिख देता है। | @dataclass class Point: x: int
property | property | properties | method जो attribute जैसा दिखे | A method read like an attribute, often to check or compute a value. | Attribute की तरह पढ़ा जाने वाला method, अक्सर value जाँचने या निकालने के लिए। | @property def area(self): ...
mro | MRO | method resolution order | method ढूँढने का क्रम | The order Python searches classes for a method. | वह क्रम जिसमें Python method ढूँढने के लिए classes देखता है। | D.__mro__
context manager | context manager | context managers, with statement, with block | साफ़-सफ़ाई अपने आप | An object used with with that cleans up for you, even on errors. | with के साथ इस्तेमाल होने वाला object जो error आने पर भी सफ़ाई कर देता है। | with open("a.txt") as f:
file | file | files | file | Data stored on disk that a program can read or write. | Disk पर रखा data जिसे program पढ़ या लिख सके। | open("notes.txt")
encoding | encoding | encodings, utf-8, UTF-8 | अक्षरों को bytes में बदलने का नियम | The rule that turns text into bytes and back. | Text को bytes में और वापस बदलने का नियम। | "हि".encode("utf-8")
bytes | bytes | byte | कच्चा data | Raw 8-bit data, what files and networks actually carry. | कच्चा 8-bit data, जो files और network असल में ले जाते हैं। | b"\x48\x69"
f-string | f-string | f-strings, formatted string | value भरी हुई string | A string with {expressions} filled in at run time. | ऐसी string जिसमें {expressions} चलते समय भर जाते हैं। | f"{name} scored {score}"
type hint | type hint | type hints, annotation, annotations, type annotation | type का इशारा | A note on a name's expected type, checked by tools, not at run time. | किसी नाम के type का इशारा, जिसे tools check करते हैं, Python चलते समय नहीं। | def f(x: int) -> str:
gil | GIL | global interpreter lock | एक समय में एक thread | CPython's lock that lets only one thread run Python bytecode at a time. | CPython का lock जो एक समय में एक ही thread को Python bytecode चलाने देता है। | threads help with I/O, not CPU
thread | thread | threads, threading, multithreading | एक साथ चलने वाली धारा | One line of execution inside a program; several can share memory. | Program के अंदर चलने की एक धारा; कई threads memory साझा कर सकते हैं। | threading.Thread(target=f)
process | process | processes, multiprocessing | अलग चलता program | A running program with its own memory. | अपनी memory वाला चलता हुआ program। | multiprocessing.Pool(4)
async | async | asyncio, async/await, coroutine, coroutines, await | इंतज़ार में दूसरा काम | Code that pauses at await so other tasks run while it waits. | Code जो await पर रुकता है ताकि इंतज़ार के समय दूसरे tasks चल सकें। | await fetch(url)
event loop | event loop | | tasks बारी-बारी चलाने वाला | The scheduler that runs async tasks in turns. | Scheduler जो async tasks को बारी-बारी चलाता है। | asyncio.run(main())
race condition | race condition | race conditions | दौड़ की गड़बड़ी | A bug where the result depends on which thread gets there first. | ऐसा bug जिसमें result इस पर निर्भर करता है कि कौन-सा thread पहले पहुँचा। | two threads doing count += 1
lock | lock | locks, mutex | ताला | Lets only one thread into a block of code at a time. | एक समय में सिर्फ़ एक thread को code के हिस्से में आने देता है। | with lock: count += 1
hashable | hashable | hash, hashing, hashed | hash बन सकने वाला | Has a fixed hash, so it can be a dict key or set item. | जिसका hash नहीं बदलता, इसलिए dict key या set item बन सकता है। | hash((1, 2))
truthy | truthy | truthiness, falsy | सही जैसा माना जाने वाला | How a value counts in an if: empty and zero are falsy, the rest truthy. | if में value कैसे गिनी जाती है: खाली और zero falsy, बाकी truthy। | if items:
short-circuit | short-circuit | short circuit, short-circuiting | जल्दी रुक जाना | and/or stop as soon as the answer is known. | and/or जवाब पता चलते ही रुक जाते हैं। | x and x.name
unpacking | unpacking | unpack, tuple unpacking | खोलकर बाँटना | Assigning the items of a sequence to several names at once. | Sequence के items को एक साथ कई नामों में बाँटना। | a, b = b, a
recursion limit | recursion limit | RecursionError | गहराई की सीमा | Python stops a call chain deeper than about 1000 calls. | Python लगभग 1000 से गहरे calls को रोक देता है। | sys.getrecursionlimit()
pep 8 | PEP 8 | pep8 | Python लिखने का style guide | Python's style guide for names, spacing and layout. | Names, spacing और layout के लिए Python का style guide। | snake_case for functions
docstring | docstring | docstrings | function का परिचय | A string right under def or class that explains it. | def या class के ठीक नीचे लिखी string जो उसे समझाती है। | """Return the total."""
regex | regular expression | regex, regular expressions, regexes, re module | text ढूँढने का pattern | A pattern language for finding and pulling out text. | Text ढूँढने और निकालने के लिए patterns की भाषा। | re.findall(r"\d+", s)
json | JSON | | data भेजने का आम format | A text format for data: objects, arrays, strings, numbers. | Data के लिए text format: objects, arrays, strings, numbers। | json.loads('{"a": 1}')
pytest | pytest | | test चलाने वाला tool | The most used tool for writing and running Python tests. | Python tests लिखने और चलाने का सबसे ज़्यादा इस्तेमाल होने वाला tool। | def test_add(): assert add(1, 2) == 3
mock | mock | mocks, mocking | नकली हिस्सा | A stand-in object used in tests instead of the real thing. | Test में असली चीज़ की जगह इस्तेमाल होने वाला नकली object। | @patch("app.send_email")
fixture | fixture | fixtures | test की तैयारी | Setup code pytest runs to give a test what it needs. | Setup code जो pytest test को ज़रूरी चीज़ देने के लिए चलाता है। | @pytest.fixture
interpreter | interpreter | | code चलाने वाला | The program that reads and runs your Python code. | वह program जो आपका Python code पढ़कर चलाता है। | python app.py
bytecode | bytecode | | बीच का code | The simpler instructions Python compiles your code into before running it. | आसान instructions, जिनमें Python आपका code चलाने से पहले बदलता है। | dis.dis(f)
garbage collection | garbage collection | garbage collector, gc, reference counting | बेकार memory की सफ़ाई | Freeing memory of objects nothing points at any more. | उन objects की memory खाली करना जिनकी तरफ़ अब कोई इशारा नहीं करता। | del big_list
metaclass | metaclass | metaclasses | class बनाने वाली class | The class of a class: it controls how classes are made. | Class की class: यह तय करती है कि classes कैसे बनें। | class Meta(type): ...
descriptor | descriptor | descriptors | attribute को control करने वाला object | An object that controls what happens when an attribute is read or set. | ऐसा object जो तय करता है कि attribute पढ़ने या set करने पर क्या हो। | property is a descriptor
pathlib | pathlib | Path | file path का module | The modern module for working with file paths as objects. | File paths को objects की तरह संभालने का नया module। | Path("data") / "a.csv"
logging | logging | logger, loggers | काम का हिसाब लिखना | Recording what a program does, with levels like INFO and ERROR. | Program क्या कर रहा है, INFO और ERROR जैसे levels के साथ लिखना। | logging.info("started")
api | API | APIs | दूसरे program से बात करने का तरीका | The set of calls one program offers another. | एक program दूसरे program को जो calls देता है, उनका set। | GET /users/7
http | HTTP | HTTP request, HTTP requests, request, requests | web पर बात करने का नियम | The protocol browsers and servers use to send requests and responses. | Browsers और servers के requests और responses भेजने का नियम। | requests.get(url)
pydantic | pydantic | | data जाँचने वाली library | A library that checks and converts data using type hints. | Library जो type hints से data जाँचती और बदलती है। | class User(BaseModel): age: int
enumerate | enumerate | | गिनती के साथ loop | Loops over items with their positions: (0, a), (1, b)... | Items पर उनकी position के साथ loop: (0, a), (1, b)... | for i, x in enumerate(names):
zip | zip | | जोड़ी बनाकर साथ चलाना | Walks several iterables together, stopping at the shortest. | कई iterables को साथ-साथ चलाता है, सबसे छोटे पर रुकता है। | for a, b in zip(xs, ys):
range | range | | संख्याओं की लड़ी | A lazy sequence of numbers: start, stop (not included), step. | संख्याओं का lazy sequence: start, stop (शामिल नहीं), step। | range(0, 10, 2)
walrus operator | walrus operator | := | बनाते-बनाते इस्तेमाल | := assigns a value inside an expression. | := किसी expression के अंदर ही value assign करता है। | while (line := f.readline()):
args kwargs | *args and **kwargs | *args, **kwargs | बाकी सारे arguments | Collect extra positional arguments into a tuple and keyword ones into a dict. | बचे हुए positional arguments को tuple में और keyword वालों को dict में इकट्ठा करना। | def log(*args, **kwargs):
main guard | if __name__ == "__main__" | __name__, main guard | सीधे चलाने पर ही | Runs code only when the file is run directly, not when imported. | Code तभी चलता है जब file सीधे चलाई जाए, import करने पर नहीं। | if __name__ == "__main__": main()
higher-order function | higher-order function | higher-order functions, map, filter | function लेने वाला function | A function that takes or returns other functions. | ऐसा function जो दूसरे functions लेता या लौटाता है। | sorted(words, key=len)
`;
