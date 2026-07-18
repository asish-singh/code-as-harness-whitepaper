# Code as Agent Harness, an Empirical Check

A small controlled experiment testing the central claim of the
[Awesome Code as Agent Harness Papers](https://github.com/YennNing/Awesome-Code-as-Agent-Harness-Papers)
survey, that giving a language model an executable code harness turns silent
reasoning errors into visible, correctable feedback and measurably improves
reliability on verifiable tasks.

## What it does

The same model (Claude Haiku 4.5) answers the same 8 deterministic tasks under
two conditions, 3 trials each, 48 independent sessions in total.

- **Control.** All tools disabled. The model must answer from pure reasoning.
- **Test.** The model may write and execute code through a Bash harness.

Every task has machine computed ground truth (seed 42), and grading is exact
match, so no human judgment is involved.

## How to run it

```bash
python3 scripts/make_tasks.py       # generates results/tasks.json
python3 scripts/run_experiment.py   # runs all 48 sessions (needs claude CLI)
python3 scripts/analyze.py          # prints the results table
```

The write up of the findings is in `whitepaper.md`.
