"""Which part of each long video to play for a topic.

CLIPS[topic_id][youtube_id] = (start_seconds, end_seconds or None for "to the end").
Times come from the creator's own chapters, or YouTube's chapter list and transcript where the creator gave none,
read on 2026-12-30. A video that is short, or wholly about its topic, has no entry and plays whole.
LENGTHS holds each clipped video's length in seconds, so a clip can't run past the end.
"""

from __future__ import annotations

CLIPS: dict[str, dict[str, tuple[int, int | None]]] = {
    # Python
    "basics-variables": {"_AEJHKGk9ns": (85, 588)},          # names and values, assignment, sharing, rebinding
    "ds-mutability": {"_AEJHKGk9ns": (301, 855)},            # assignment doesn't copy, aliasing, immutable types
    "basics-loops": {"EnSu9hHGq5o": (0, 615)},               # beyond indexing, iterables, enumerate and zip
    "it-iterators": {"EnSu9hHGq5o": (777, 1504)},            # custom iteration, generators, the protocol
    "basics-style": {"wf-BqAjZb8M": (0, 690)},               # the problem with PEP 8
    "ds-looping": {"OSGv2VnC0go": (141, 952)},               # ranges, backwards, enumerate, zip, sorted, sentinel
    "ds-dicts": {"npw4s1QTmPg": (1428, 2053)},               # open addressing to the compact modern dict
    "ds-complexity": {"duvZ-2UK0fc": (1043, 1332)},          # cost of Python's built-in data structures
    "ds-unicode-bytes": {"sgHbC6udIqc": (134, 1549)},        # Unicode fundamentals to best practices
    "fn-basics": {"rrBJVMyD-Gs": (306, 1001)},               # function structure, inputs, outputs, return early
    "fn-decorators": {"FsAPt_9Bf3U": (275, None)},           # from the first decorator to functools.wraps
    "oop-classes": {"HTLu2DFOdTg": (260, 1184), "o9pEzgHorH0": (0, 1201)},
    "oop-methods": {"HTLu2DFOdTg": (1444, 1959)},            # class methods and static methods
    "oop-inheritance": {"EiOglTERPEo": (192, 1055)},         # inheritance, MRO and basic super()
    "oop-mro": {"EiOglTERPEo": (371, 1055)},                 # method resolution order and super()
    "oop-dataclasses-enum": {"T-TwcmT6Rcw": (900, 1681)},    # dataclasses vs named tuples, generated code
    "adv-memory": {"F6u5rhUQ6dU": (120, 1164)},              # references, counting, garbage collection, __del__
    "qa-pytest": {"FxSsnHeWQBY": (536, 1402)},               # unit test framework to advanced techniques
    "conc-threading": {"MCs5OvhV9S4": (91, 583)},            # a server with threads
    "conc-gil": {"MCs5OvhV9S4": (345, 978)},                 # threaded performance and the GIL
    "conc-asyncio": {"MCs5OvhV9S4": (978, 2203)},            # coroutines and a task scheduler
    "conc-asyncio-advanced": {"ZzfHjytDceU": (78, 1335)},    # asyncio basics, its history, rethinking it
    # AI and ML
    "ai-math-derivatives": {"IHZwWFHWa-w": (181, 781)},      # cost functions and gradient descent
    "ai-dl-optimisers": {"IHZwWFHWa-w": (415, 781)},         # gradient descent
    "ai-dl-cnn": {"KuXjwB4LzSA": (512, 822)},                # convolutions in image processing
    "ai-dl-backprop": {"VMj-3S1tku0": (1930, 3070)},         # manual backpropagation, worked by hand
    "ai-nlp-transformer": {"kCc8FmEb1nY": (3720, 5571)},     # self-attention through residuals
    "ai-nlp-tokenisation": {"zduSFxRajkE": (350, 2360)},     # tokenisation by example to training BPE
    "ai-nlp-pretraining": {"zjkBMFhNj_g": (257, 1265)},      # training, how they work, fine-tuning
    "ai-llm-risks": {"zjkBMFhNj_g": (2743, 3563)},           # jailbreaks, prompt injection, data poisoning
    # C++
    "cpp-start-first-program": {"vLnPwxZdW4Y": (524, 1195), "yGB9jhsEsr8": (806, 1203)},
    "cpp-basics-functions": {"CpHX1Du5R0Q": (450, 1182)},    # function basics and anatomy
    "cpp-mem-const": {"NZtr93iL3R0": (626, 2877)},           # declarations, const and pointers, parameters
    "cpp-class-rule-of-five": {"juAZDfsaMvY": (261, 1772)},  # the five functions and the rule of zero
    "cpp-oop-inheritance": {"_go74QpFPAw": (1719, 2066)},    # inheritance and polymorphism
    "cpp-mod-move": {"knEaMpytRMA": (91, 1732)},             # copy vs move to moved-from objects
    "cpp-tpl-basics": {"HqsEHG0QJXU": (70, 2039)},           # function templates to class templates
    "cpp-err-exceptions": {"0ojB8c0xUd8": (605, 1568)},      # how exceptions work, guarantees
    "cpp-stl-choosing": {"ZMUKa2kWtTk": (739, 2257), "okhdtEk1iKk": (110, 4128)},
    "cpp-conc-threads": {"8rEGu20Uw4g": (786, 1637)},        # std::thread basics
    "cpp-tool-debug": {"YzIBwqWC6EM": (1842, None)},         # gdb, its TUI and other tools
    "cpp-int-ub": {"k9N8OrhrSZw": (114, 1713)},
    "cpp-perf-cache": {"rX0ItVEVjHc": (1519, 2918)},         # memory access and a cache example
    "cpp-ll-principles": {"NH1Tta7purM": (0, 712)},          # what low latency means for trading
    "cpp-iv-quant": {"8uAW5FQtcvE": (0, 1146)},              # how fast is fast and data for speed
    # Java
    "java-start-first-program": {"BGTx91t8q50": (802, 1871)},  # first program, JShell, how Java runs
    "java-oop-classes": {"BSVKUk58K6U": (465, 3380), "bSrm9RXwBaI": (0, 1187)},
    "java-basics-strings": {"zL1DPZ0Ovlo": (36, 1681)},      # creation, pool, immutability, comparison
    "java-col-overview": {"9ogGan-R1pc": (50, 904)},         # the framework and Vector
    "java-fn-streams": {"HVID35J7h_I": (435, 1628)},         # basics, pipeline, collect and reduce
    "java-api-optional": {"fBYhtvY19xA": (182, 1433)},
    "java-jvm-gc": {"5wkzEy_BXdA": (87, 1005)},              # memory management and the collectors
    "java-conc-virtual": {"e9RsTS2sVW0": (1846, 2858)},      # virtual threads, structured concurrency
    "java-mod-17-21": {"uNeV3EBUS18": (600, 2313)},          # patterns, records, sealed types
    "java-des-behavioural": {"V7iW27F9oog": (514, 2192)},    # strategy to the decorator pattern
    "java-eco-spring": {"vtPkZShrvXQ": (0, 1565)},           # setup, layers, controller
    "java-iv-output": {"K7umnKFhcpI": (345, None)},          # the exercises
    # DSA
    "algo-start-big-o": {"PwKv8fOcriM": (143, 1292)},        # time complexity, Big O, space
    "algo-arr-sliding-window": {"-zSxTJkcdAo": (555, None)},
    "algo-tree-basics": {"-DzowlcaUmE": (19, 2458), "fAAZixBzIAI": (69, 2863)},
    "algo-graph-basics": {"eQA-m22wjTQ": (543, None)},       # adjacency matrix, list and edge list
    "algo-hash-design": {"wlODaRSgEWc": (3643, 5200)},       # how a hash map works, hash functions
    "algo-greedy-basics": {"HZOUwKCKF5o": (335, 1362)},      # the idea and the first two problems
    "algo-math-number": {"KdePjukNs98": (40, 2366)},
    "algo-bs-basics": {"GU7DpgHINWQ": (0, 631)},
    "algo-sd-basics": {"m8Icp_Cid5o": (0, 1032)},            # what the round is, requirements, diagram
    # Competitive programming
    "cp-gs-binary-search": {"GU7DpgHINWQ": (367, None)},     # searching on the answer onwards
    "cp-impl-stress": {"JXTVOyQpSGM": (78, 1246)},
    "cp-strat-practice": {"cQSIxGtCsIU": (1208, 1442)},      # how to practise
    "cp-quant-games": {"NT_I1MjckaU": (61, 1383)},           # the mock interview itself
}

LENGTHS: dict[str, int] = {
    "_AEJHKGk9ns": 1520, "EnSu9hHGq5o": 1754, "wf-BqAjZb8M": 3125, "OSGv2VnC0go": 2931, "npw4s1QTmPg": 2257,
    "duvZ-2UK0fc": 1731, "sgHbC6udIqc": 2180, "rrBJVMyD-Gs": 2490, "FsAPt_9Bf3U": 1827, "HTLu2DFOdTg": 2756,
    "o9pEzgHorH0": 1649, "EiOglTERPEo": 2812, "T-TwcmT6Rcw": 2708, "F6u5rhUQ6dU": 1620, "FxSsnHeWQBY": 2564,
    "MCs5OvhV9S4": 2809, "ZzfHjytDceU": 2985, "IHZwWFHWa-w": 1233, "KuXjwB4LzSA": 1381, "VMj-3S1tku0": 8752, "kCc8FmEb1nY": 6980,
    "zduSFxRajkE": 8014, "zjkBMFhNj_g": 3588, "vLnPwxZdW4Y": 14478, "yGB9jhsEsr8": 4609, "CpHX1Du5R0Q": 3935,
    "NZtr93iL3R0": 3693, "juAZDfsaMvY": 2310, "_go74QpFPAw": 3618, "knEaMpytRMA": 3726, "HqsEHG0QJXU": 3709,
    "0ojB8c0xUd8": 3704, "ZMUKa2kWtTk": 3858, "okhdtEk1iKk": 5239, "8rEGu20Uw4g": 3658, "YzIBwqWC6EM": 3679,
    "k9N8OrhrSZw": 1969, "rX0ItVEVjHc": 5266, "NH1Tta7purM": 3607, "8uAW5FQtcvE": 3584, "BGTx91t8q50": 44603,
    "BSVKUk58K6U": 6146, "bSrm9RXwBaI": 3986, "zL1DPZ0Ovlo": 5248, "9ogGan-R1pc": 1599, "HVID35J7h_I": 4381,
    "fBYhtvY19xA": 2901, "5wkzEy_BXdA": 2972, "e9RsTS2sVW0": 2885, "uNeV3EBUS18": 9416, "V7iW27F9oog": 3089,
    "vtPkZShrvXQ": 6569, "K7umnKFhcpI": 3542, "PwKv8fOcriM": 5141, "-zSxTJkcdAo": 1389, "-DzowlcaUmE": 4933,
    "fAAZixBzIAI": 6533, "eQA-m22wjTQ": 848, "wlODaRSgEWc": 11913, "HZOUwKCKF5o": 5390, "KdePjukNs98": 2648,
    "GU7DpgHINWQ": 1661, "m8Icp_Cid5o": 5106, "JXTVOyQpSGM": 1616, "cQSIxGtCsIU": 1714, "NT_I1MjckaU": 1542,
}


def apply(media: dict[str, list[dict]], errors: list[str]) -> None:
    """Give each video use its clip, copying the dict because one video object can serve several topics."""
    for tid, items in media.items():
        want = CLIPS.get(tid, {})
        for i, m in enumerate(items):
            if m.get("kind") == "video" and m["youtube"] in want:
                s, e = want[m["youtube"]]
                n = LENGTHS.get(m["youtube"])
                if n is None:
                    errors.append(f"clips: no length for {m['youtube']}")
                elif s >= n or (e is not None and e > n):
                    errors.append(f"clips: {tid}/{m['youtube']} runs past the video's {n}s")
                items[i] = {**m, "start": s, "end": e}
