"""Generate deterministic tasks with machine-checkable ground truth (seed 42)."""
import json, random, statistics, datetime, io, contextlib, os

rng = random.Random(42)
tasks = []

# 1. letter counting in a long random string
s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(900))
tasks.append({
    "id": "letter-count",
    "prompt": f"How many times does the letter 'q' appear in the following string?\n\n{s}",
    "truth": str(s.count("q")),
})

# 2. sum of 40 six-digit integers
nums = [rng.randint(100000, 999999) for _ in range(40)]
tasks.append({
    "id": "big-sum",
    "prompt": "Compute the exact sum of these numbers: " + ", ".join(map(str, nums)),
    "truth": str(sum(nums)),
})

# 3. median of 51 integers
vals = [rng.randint(1, 10000) for _ in range(51)]
tasks.append({
    "id": "median",
    "prompt": "Find the median of this list of 51 integers: " + ", ".join(map(str, vals)),
    "truth": str(statistics.median(vals)),
})

# 4. day of week far in the future
d = datetime.date(2043, 9, 14)
tasks.append({
    "id": "weekday",
    "prompt": "What day of the week is 2043-09-14? Answer with the English weekday name.",
    "truth": d.strftime("%A"),
})

# 5. vowel count
s2 = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz ") for _ in range(700))
tasks.append({
    "id": "vowel-count",
    "prompt": f"Count the total number of vowels (a, e, i, o, u) in this string:\n\n{s2}",
    "truth": str(sum(c in "aeiou" for c in s2)),
})

# 6. exact product of two 6-digit numbers
a, b = rng.randint(100000, 999999), rng.randint(100000, 999999)
tasks.append({
    "id": "product",
    "prompt": f"Compute the exact value of {a} * {b}.",
    "truth": str(a * b),
})

# 7. compound interest
principal, rate, years = 12500, 0.073, 9
amount = principal * (1 + rate) ** years
tasks.append({
    "id": "compound-interest",
    "prompt": "An investment of 12500 grows at 7.3 percent compounded annually for 9 years. What is the final amount, rounded to the nearest whole number?",
    "truth": str(round(amount)),
})

# 8. predict output of a tricky python snippet
code = (
    "x = 0\n"
    "vals = []\n"
    "for i in range(1, 30):\n"
    "    if i % 3 == 0:\n"
    "        x -= i\n"
    "    elif i % 4 == 0:\n"
    "        x += i * 2\n"
    "    else:\n"
    "        x += 1\n"
    "    if x % 5 == 0:\n"
    "        vals.append(x)\n"
    "print(x, sum(vals))\n"
)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(code, {})
tasks.append({
    "id": "code-trace",
    "prompt": "What exactly does this Python program print?\n\n```python\n" + code + "```",
    "truth": buf.getvalue().strip(),
})

out = os.path.join(os.path.dirname(__file__), "..", "results", "tasks.json")
with open(out, "w") as f:
    json.dump(tasks, f, indent=2)
print(f"wrote {len(tasks)} tasks")
for t in tasks:
    print(t["id"], "->", t["truth"])
