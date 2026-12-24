"""YouTube videos for the cp roadmap. Every id was checked with YouTube's oEmbed (embedding allowed)."""
from __future__ import annotations

from mediakit import video

VIDEOS = {
    "cp-start-what": [
        video("xAeiXy8-9Y8", "How to start Competitive Programming? For beginners!", "Errichto Algorithms",
              "A strong competitive programmer explains where to start, which sites to use and how to practise."),
    ],
    "cp-impl-stress": [
        video("JXTVOyQpSGM", "How to test your solution in Competitive Programming, on Linux?", "Errichto Algorithms",
              "Shows how to stress test a solution against a brute force with a random test generator."),
    ],
    "cp-math-primes": [
        video("ai9qsbGughg", "L04: Sieve algorithm | NT 2025 Course", "CodeNCode",
              "Explains the sieve of Eratosthenes and its running time for contest problems."),
    ],
    "cp-gs-binary-search": [
        video("GU7DpgHINWQ", "Binary Search tutorial (C++ and Python)", "Errichto Algorithms",
              "Shows a bug-free binary search and how to search for the first value where a condition becomes true."),
    ],
    "cp-ds-fenwick": [
        video("B-BkW9ZpKKM", "Fenwick Tree point updates", "WilliamFiset",
              "Shows how a Fenwick tree updates a value and keeps prefix sums fast."),
    ],
    "cp-dp-classic": [
        video("YBSt1jYwVfU", "Dynamic Programming lecture #1 - Fibonacci, iteration vs recursion", "Errichto Algorithms",
              "Starts DP from Fibonacci and compares the iterative and recursive ways to write it."),
    ],
    "cp-gr-special": [
        video("QQ3jO1dKjYQ", "Eulerian Path Algorithm | Graph Theory | Source Code", "WilliamFiset",
              "Walks through finding an Eulerian path with Hierholzer's algorithm and its code."),
    ],
    "cp-str-suffix": [
        video("uxA__b23t2w", "Suffix Array | Set 1 | Introduction (Explanation) | GeeksforGeeks", "GeeksforGeeks",
              "Introduces the suffix array and how it is built by sorting suffixes."),
    ],
    "cp-geo-hull": [
        video("B2AJoQSZf4M", "Convex Hull Algorithm - Graham Scan and Jarvis March tutorial", "Stable Sort",
              "Animates Graham scan and Jarvis march and explains the cross-product turn test."),
    ],
    "cp-game-grundy": [
        video("MboYbpE76js", "Grundy Numbers - Combinatorial Game Theory - I", "Gaurav Sen",
              "Explains Grundy numbers and how they decide winning and losing positions."),
    ],
    "cp-adv-fft": [
        video("h7apO7q16V0", "The Fast Fourier Transform (FFT): Most Ingenious Algorithm Ever?", "Reducible",
              "Builds the FFT from polynomial multiplication with clear animations."),
    ],
    "cp-quant-games": [
        video("NT_I1MjckaU", "A Jane Street Trading Mock Interview with Graham and Andrea", "Jane Street",
              "Jane Street's own mock trading interview, showing how game and estimation questions are run."),
    ],
    "cp-strat-practice": [
        video("cQSIxGtCsIU", "My Competitive Programming Journey (and how to practice)", "Colin Galen",
              "A high-rated competitive programmer explains how he practised and what helped him improve."),
    ],
}
