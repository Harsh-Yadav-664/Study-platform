"""YouTube videos for the dsa roadmap. Every id was checked with YouTube's oEmbed (embedding allowed)."""
from __future__ import annotations

from mediakit import video

VIDEOS = {
    "algo-start-big-o": [
        video("v4cd1O4zkGw", "Big O Notation", "HackerRank",
              "Gayle Laakmann McDowell explains how to read and simplify Big-O with short code examples."),
        video("PwKv8fOcriM", "Time & Space Complexity - DSA Series by Shradha Ma'am", "Apna College",
              "Works through time and space complexity of common loops and recursion step by step.", lang="hi"),
    ],
    "algo-arr-sliding-window": [
        video("-zSxTJkcdAo", "L3. Longest Substring Without Repeating Characters | 2 Pointers and Sliding Window Playlist",
              "take U forward",
              "Builds a variable-size sliding window from brute force to the optimal solution on a classic problem."),
        video("EHCGAZBbB88", "Sliding Window Introduction Identification And Types", "Aditya Verma",
              "Shows how to recognise a sliding-window problem and the difference between fixed and variable windows.",
              lang="hi"),
    ],
    "algo-hash-basics": [
        video("shs0KM3wKv8", "Data Structures: Hash Tables", "HackerRank",
              "Explains hashing, collisions and chaining, and why lookups are O(1) on average."),
    ],
    "algo-hash-design": [
        video("wlODaRSgEWc", "Hashmap in Java | Hashing, Collisions and Rehashing | DSA Lecture 60", "College Wallah",
              "Walks through how a hash map works inside: hashing, collisions and rehashing.", lang="hi"),
    ],
    "algo-ll-basics": [
        video("njTh_OwMljA", "Data Structures: Linked Lists", "HackerRank",
              "Shows how linked lists are built from nodes and how insert and delete work, with code."),
        video("LyuuqCVkP5I", "Introduction to Linked List | Data Structures & Algorithms", "Shradha Khapra",
              "Introduces nodes, head and traversal and builds a linked list from scratch.", lang="hi"),
    ],
    "algo-sq-basics": [
        video("wjI1WNcIntg", "Data Structures: Stacks and Queues", "HackerRank",
              "Compares stacks and queues and implements both with a linked list."),
    ],
    "algo-sq-monotonic": [
        video("P1bAPZg5uaE", "1 Stack Introduction And Identification", "Aditya Verma",
              "Explains how to spot problems such as next greater element that a stack solves.", lang="hi"),
    ],
    "algo-bs-basics": [
        video("GU7DpgHINWQ", "Binary Search tutorial (C++ and Python)", "Errichto Algorithms",
              "Shows a bug-free way to write binary search, including searching for the first true value."),
        video("j7NodO9HIbk", "1 Binary Search Format Introduction", "Aditya Verma",
              "Introduces the basic binary search template and the start, end and mid logic.", lang="hi"),
    ],
    "algo-rec-backtracking": [
        video("s7AvT7cGdSo", "Backtracking: Permutations - Leetcode 46 - Python", "NeetCode",
              "Draws the decision tree for permutations and turns it into backtracking code."),
    ],
    "algo-rec-basics": [
        video("kHi1DUhp9kM", "Recursion Introduction and Identification", "Aditya Verma",
              "Explains how to think about recursion as decisions and how to recognise recursive problems.", lang="hi"),
    ],
    "algo-tree-basics": [
        video("fAAZixBzIAI", "Binary Tree Algorithms for Technical Interviews - Full Course", "freeCodeCamp.org",
              "Covers depth-first and breadth-first traversals and classic tree problems with clear drawings."),
        video("-DzowlcaUmE", "Binary Tree in Data Structures | All about Binary Tree | DSA Course", "Apna College",
              "Builds a binary tree and covers preorder, inorder, postorder and level-order traversals.", lang="hi"),
    ],
    "algo-heap-basics": [
        video("t0Cq6tVNRBA", "Data Structures: Heaps", "HackerRank",
              "Shows how a min-heap is stored in an array and how insert and remove keep its order."),
    ],
    "algo-heap-patterns": [
        video("hW8PrQrvMNc", "1 Heap Introduction and Identification", "Aditya Verma",
              "Explains how to recognise top-k style problems and pick a min-heap or max-heap.", lang="hi"),
    ],
    "algo-graph-basics": [
        video("eQA-m22wjTQ", "Graph Theory Introduction", "WilliamFiset",
              "Introduces graph types and the adjacency list, matrix and edge list representations."),
        video("RpgyCJBbl5E", "Introduction to Graphs | Data Structure & Algorithms", "Shradha Khapra",
              "Introduces graph terms and how to store a graph in code.", lang="hi"),
    ],
    "algo-graph-union-find": [
        video("ibjEGG7ylHk", "Union Find Introduction", "WilliamFiset",
              "Shows what union-find does and where it is used, with animated examples."),
    ],
    "algo-dp-intro": [
        video("P8Xa2BitN3I", "Algorithms: Memoization and Dynamic Programming", "HackerRank",
              "Turns a slow recursive solution into a memoised one and explains why it becomes fast."),
        video("nqowUJzG-iM", "Dynamic Programming | Introduction", "Aditya Verma",
              "Explains how to identify a DP problem and how DP grows out of recursion.", lang="hi"),
    ],
    "algo-greedy-basics": [
        video("ARvQcqJ_-NY", "3. Greedy Method -  Introduction", "Abdul Bari",
              "Explains what a greedy method is and how it builds a solution one best choice at a time."),
        video("HZOUwKCKF5o", "Lecture 140: GREEDY ALGORITHMS in 1 VIDEO", "CodeHelp - by Babbar",
              "Solves a set of classic greedy problems and explains the choice made in each.", lang="hi"),
    ],
    "algo-ads-bits": [
        video("NLKQEOgBAnw", "Algorithms: Bit Manipulation", "HackerRank",
              "Covers binary numbers, shifts and masks for getting, setting and clearing bits."),
    ],
    "algo-ads-range": [
        video("B-BkW9ZpKKM", "Fenwick Tree point updates", "WilliamFiset",
              "Shows how a Fenwick tree updates a value and keeps prefix sums fast."),
    ],
    "algo-ads-trie": [
        video("dOXfffhl4uI", "Tries - Introduction | C++ Placement Course | Lecture 36.1", "Apna College",
              "Introduces the trie, how words are inserted and how search and prefix checks work.", lang="hi"),
    ],
    "algo-math-number": [
        video("Jwf6ncRmhPg", "The Euclidean Algorithm:  How and Why, Visually", "Proof of Concept",
              "Shows visually why the Euclidean algorithm finds the GCD."),
        video("KdePjukNs98", "Lecture 24: Basic Maths for DSA || Sieve || Modular Arithmetics || Euclid's Algorithm",
              "CodeHelp - by Babbar",
              "Covers the sieve of Eratosthenes, modular arithmetic and Euclid's algorithm for coding rounds.", lang="hi"),
    ],
    "algo-sd-basics": [
        video("m8Icp_Cid5o", "System Design for Beginners Course", "freeCodeCamp.org",
              "Introduces the building blocks and trade-offs that system design rounds ask about."),
    ],
    "algo-iv-mock": [
        video("XKu_SEDAykw", "How to: Work at Google — Example Coding/Engineering Interview", "Life at Google",
              "A real example of a coding interview, showing how to clarify, talk through and improve a solution."),
    ],
}
