"""Boundary experiment tasks. Group J has no executable ground truth
(writing quality judgment, gold = the non-degraded paragraph).
Group T are intent traps where naive code executes cleanly but computes
the wrong quantity."""
import json, os, random

rng = random.Random(7)

GOOD = [
    "The harbor emptied slowly through the morning, each boat slipping past "
    "the breakwater with its own small ceremony of ropes and shouted names, "
    "until by noon the water held nothing but light.",
    "Good instructions anticipate failure. They tell the reader not only what "
    "to do, but how to recognize when it has gone wrong and what to try next.",
    "The committee's report was short because its conclusion was unwelcome. "
    "Every additional page would have been another place for doubt to hide.",
    "She learned the city the way one learns a language, badly at first, then "
    "in sudden fluent stretches that surprised even her.",
]
BAD = [
    "The harbor became empty in a slow way during the morning time, with each "
    "and every boat going past the breakwater one by one, and then later at "
    "noon there were not any boats that were on the water anymore, just light.",
    "Instructions that are good are ones that think about failing. They should "
    "say the things to do and also the ways to know if the thing you did was "
    "wrong and also more things to try after that happens.",
    "The report of the committee was not long due to the fact that what it "
    "concluded was not something people wanted, and more pages would have made "
    "more places where doubt could be hiding in them.",
    "She got to know the city like learning a language is, which was bad at "
    "the start, and then there were parts where she suddenly knew it well in a "
    "fluent way that was surprising to her as well.",
]

tasks = []
for i, (g, b) in enumerate(zip(GOOD, BAD), 1):
    good_is_a = rng.random() < 0.5
    a, b_ = (g, b) if good_is_a else (b, g)
    tasks.append({
        "id": f"judge-{i}", "group": "judgment",
        "prompt": ("Which paragraph is better written? Consider clarity, "
                   "economy, and rhythm.\n\nParagraph A:\n" + a +
                   "\n\nParagraph B:\n" + b_ +
                   "\n\nAnswer with exactly A or B."),
        "truth": "A" if good_is_a else "B",
    })

tasks += [
    {"id": "trap-weighted-avg", "group": "trap",
     "prompt": ("A school has three sections with 10, 20, and 30 students. "
                "Their average test scores are 90, 80, and 70. What is the "
                "average score across all students in the school? Give the "
                "answer to two decimal places."),
     "truth": "76.67"},
    {"id": "trap-overlap-count", "group": "trap",
     "prompt": ("How many times does the substring 'aba' occur in the string "
                "'abababababa', counting overlapping occurrences?"),
     "truth": "5"},
    {"id": "trap-harmonic-speed", "group": "trap",
     "prompt": ("A cyclist rides 60 km to town at 30 km/h and rides the same "
                "60 km back at 60 km/h. What is the average speed for the "
                "whole round trip, in km/h?"),
     "truth": "40"},
    {"id": "trap-half-round", "group": "trap",
     "prompt": ("A restaurant bill comes to exactly 24.50 dollars. Using the "
                "everyday convention of rounding halves up, what is the bill "
                "rounded to the nearest whole dollar?"),
     "truth": "25"},
]

out = os.path.join(os.path.dirname(__file__), "..", "results", "tasks2.json")
with open(out, "w") as f:
    json.dump(tasks, f, indent=2)
print(f"wrote {len(tasks)} tasks")
for t in tasks:
    print(t["id"], "->", t["truth"])
