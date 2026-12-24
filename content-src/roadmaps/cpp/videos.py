"""YouTube videos for the cpp roadmap. Every id was checked with YouTube's oEmbed (embedding allowed)."""
from __future__ import annotations

from mediakit import video

VIDEOS = {
    "cpp-start-first-program": [
        video("vLnPwxZdW4Y", "C++ Tutorial for Beginners - Full Course", "freeCodeCamp.org",
              "A full beginner course that sets up a compiler and walks through your first programs step by step."),
        video("yGB9jhsEsr8", "C++ Tutorial For Beginners: Learn C Plus Plus In Hindi", "CodeWithHarry",
              "A Hindi introduction to C++ and how to start writing programs.", lang="hi"),
    ],
    "cpp-basics-functions": [
        video("CpHX1Du5R0Q", "Back to Basics: Functions in C++ - Mike Shah - CppCon 2023", "CppCon",
              "Covers declaring, defining, overloading and passing arguments to functions in modern C++."),
        video("RFLFX1boGwo", "Functions & Function Prototypes in C++ | C++ Tutorials for Beginners #15", "CodeWithHarry",
              "Explains functions and prototypes in Hindi with small examples.", lang="hi"),
    ],
    "cpp-mem-const": [
        video("NZtr93iL3R0", "Back to Basics: Const as a Promise -  Dan Saks - CppCon 2019", "CppCon",
              "Shows how const on pointers, references and members works and what it promises."),
    ],
    "cpp-mem-pointers": [
        video("EvYmTCx9BFs", "Pointers in C++ | C++ Tutorials for Beginners #12", "CodeWithHarry",
              "Explains addresses, pointers and dereferencing in Hindi.", lang="hi"),
    ],
    "cpp-class-rule-of-five": [
        video("juAZDfsaMvY", "Back to Basics: The Rule of Five in C++ - Andre Kostur - CppCon 2023", "CppCon",
              "Walks through the special member functions and when you must write all five."),
    ],
    "cpp-class-ctors": [
        video("EEJUPXFKe8Q", "Constructors In C++ | C++ Tutorials for Beginners #29", "CodeWithHarry",
              "Introduces constructors and how objects get initialised, in Hindi.", lang="hi"),
    ],
    "cpp-mod-move": [
        video("knEaMpytRMA", "Back to Basics: C++ Move Semantics - Andreas Fertig - CppCon 2022", "CppCon",
              "Explains rvalue references, std::move and move constructors with clear examples."),
    ],
    "cpp-tpl-basics": [
        video("HqsEHG0QJXU", "Back to Basics: Templates in C++ - Nicolai Josuttis - CppCon 2022", "CppCon",
              "Teaches function and class templates and how the compiler instantiates them."),
        video("kKJeekDKU30", "C++ Templates: Must for Competitive Programming | C++ Tutorials for Beginners #63",
              "CodeWithHarry", "Introduces templates in Hindi with simple generic code.", lang="hi"),
    ],
    "cpp-stl-choosing": [
        video("ZMUKa2kWtTk", "Back to Basics: Standard Library Containers in Cpp - Rainer Grimm - CppCon 2022", "CppCon",
              "Tours the standard containers and how they differ in use and cost."),
        video("okhdtEk1iKk", "C++ STL Complete Tutorial | Standard Template Library - One Shot", "Apna College",
              "A Hindi walkthrough of the main STL containers and algorithms.", lang="hi"),
    ],
    "cpp-oop-inheritance": [
        video("_go74QpFPAw", "Back to Basics: Object-Oriented Programming in C++ - Amir Kirsh - CppCon 2022", "CppCon",
              "Covers inheritance, virtual functions and object-oriented design in C++."),
    ],
    "cpp-oop-virtual": [
        video("fB3JHNnlRfI", "Virtual Functions in C++ | C++ Tutorials for Beginners #56", "CodeWithHarry",
              "Explains virtual functions and runtime polymorphism in Hindi.", lang="hi"),
    ],
    "cpp-err-exceptions": [
        video("0ojB8c0xUd8", "Back to Basics: Exceptions - Klaus Iglberger - CppCon 2020", "CppCon",
              "Explains throwing and catching exceptions and the guarantees good code gives."),
    ],
    "cpp-conc-threads": [
        video("8rEGu20Uw4g", "Back to Basics: C++ Concurrency - David Olsen - CppCon 2023", "CppCon",
              "Introduces threads, mutexes, atomics and condition variables in standard C++."),
    ],
    "cpp-int-ub": [
        video("k9N8OrhrSZw",
              "Undefined Behavior in C++: What Every Programmer Should Know and Fear - Fedor Pikus - CppCon 2023",
              "CppCon", "Shows what undefined behaviour is and how compilers exploit it."),
    ],
    "cpp-perf-cache": [
        video("rX0ItVEVjHc", "CppCon 2014: Mike Acton \"Data-Oriented Design and C++\"", "CppCon",
              "Argues for designing around data and CPU caches, with concrete examples."),
    ],
    "cpp-ll-principles": [
        video("NH1Tta7purM",
              "CppCon 2017: Carl Cook \u201cWhen a Microsecond Is an Eternity: High Performance Trading Systems in C++\u201d",
              "CppCon", "A trading-firm engineer explains how low-latency C++ systems are built and measured."),
    ],
    "cpp-tool-debug": [
        video("YzIBwqWC6EM", "Back to Basics: Debugging in C++ - Mike Shah - CppCon 2022", "CppCon",
              "Demonstrates using a debugger to find bugs in C++ programs."),
    ],
    "cpp-iv-quant": [
        video("8uAW5FQtcvE",
              "Trading at light speed: designing low latency systems in C++ - David Gross - Meeting C++ 2022",
              "Meeting Cpp", "Shows the data structures and design choices used in real trading systems."),
    ],
}
