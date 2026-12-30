"""YouTube videos for the java roadmap. Every id was checked with YouTube's oEmbed (embedding allowed)."""
from __future__ import annotations

from mediakit import video

VIDEOS = {
    "java-start-first-program": [
        video("BGTx91t8q50", "Java Tutorial for Beginners", "Telusko",
              "A beginner course that sets up Java and walks through the first programs."),
    ],
    "java-start-types": [
        video("LusTv0RlnSU", "Variables in Java | Input Output | Complete Placement Course | Lecture 2", "Apna College",
              "Explains variables, data types and input/output in Hindi.", lang="hi"),
    ],
    "java-basics-strings": [
        video("zL1DPZ0Ovlo", "Strings and StringBuilder in Java", "Kunal Kushwaha",
              "Covers string immutability, the string pool and when to use StringBuilder."),
        video("vCRD36bG8xQ", "Strings | Lecture 12 | Java Placement Series", "Apna College",
              "Explains Java strings and common string operations in Hindi.", lang="hi"),
    ],
    "java-oop-classes": [
        video("BSVKUk58K6U", "OOP 1 | Introduction & Concepts - Classes, Objects, Constructors, Keywords",
              "Kunal Kushwaha", "Explains classes, objects, constructors and how objects live in memory."),
        video("bSrm9RXwBaI", "Java OOPs in One Shot | Object Oriented Programming | Java Language | Placement Course",
              "Apna College", "Covers the main object-oriented ideas in Java in Hindi.", lang="hi"),
    ],
    "java-api-optional": [
        video("fBYhtvY19xA", "Optional by Stuart Marks", "Devoxx",
              "A JDK engineer explains how Optional is meant to be used and common misuses."),
    ],
    "java-exc-basics": [
        video("IBttEEFkH_Y", "#79  Exception Hierarchy in Java", "Telusko",
              "Shows the exception class hierarchy and the checked vs unchecked split."),
    ],
    "java-gen-basics": [
        video("K1iu1kXkVoA", "Generics In Java - Full Simple Tutorial", "Coding with John",
              "Builds up generic classes and methods from a simple non-generic example."),
    ],
    "java-col-overview": [
        video("9ogGan-R1pc", "OOP 7 | Collections Framework, Vector Class, Enums in Java", "Kunal Kushwaha",
              "Introduces the Collections framework interfaces and classes."),
    ],
    "java-fn-streams": [
        video("HVID35J7h_I", "Streams: The Real Powerhouse in Java 8", "v JUG",
              "Shows how streams replace loops with map, filter and reduce pipelines."),
    ],
    "java-jvm-gc": [
        video("5wkzEy_BXdA", "Garbage Collection in Java: The progress since JDK 8  by Stefan Johansson", "Devoxx",
              "A GC engineer explains how the JVM's collectors work and how they improved."),
    ],
    "java-conc-executors": [
        video("mRdHvv7zW6M", "Java ExecutorService Tutorial", "Jakob Jenkov",
              "Explains thread pools and submitting tasks with ExecutorService."),
    ],
    "java-conc-virtual": [
        video("e9RsTS2sVW0", "Are Virtual Threads Going to Make Reactive Programming Irrelevant? by José Paumard",
              "Jfokus", "Explains virtual threads and how they change concurrent server code."),
    ],
    "java-io-files": [
        video("ScUJx4aWRi0", "Java File Input/Output - It's Way Easier Than You Think", "Coding with John",
              "Shows reading and writing text files in Java with simple code."),
    ],
    "java-mod-17-21": [
        video("uNeV3EBUS18", "Java 21 \U0001f4a3\U0001f4a5 By Nicolai Parlog", "Devoxx",
              "The part on records, pattern matching and sealed types, the main language changes from Java 17 to 21."),
    ],
    "java-des-behavioural": [
        video("V7iW27F9oog", "Design Patterns Revisited in Modern Java by Venkat Subramaniam", "Devoxx UK",
              "Shows how classic design patterns look simpler with lambdas in modern Java."),
    ],
    "java-eco-spring": [
        video("vtPkZShrvXQ", "Spring Boot Tutorial for Beginners (Java Framework)", "freeCodeCamp.org",
              "A beginner course that builds a Spring Boot application step by step."),
    ],
    "java-iv-output": [
        video("K7umnKFhcpI", "Know your Java? [1/2] \u2022 Venkat Subramaniam \u2022 Devoxx Poland 2024", "Devoxx Poland",
              "Tricky Java code puzzles that test what you really know about the language."),
    ],
}
