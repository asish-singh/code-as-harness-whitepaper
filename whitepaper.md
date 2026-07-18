# Does a Code Harness Actually Make an Agent More Reliable? Two Small Controlled Experiments and the Boundary of the Claim

**Author** Asish Singh
**Date** 2026-07-19
**Code and raw data** all scripts, task definitions, and per session transcript tails are in this repository and the experiment is fully reproducible from a fixed random seed.

## 1. Motivation

The survey *Awesome Code as Agent Harness Papers* argues that code has shifted from being a generated artifact to being the harness through which agents reason and act. The claimed mechanism is that reasoning expressed as executable code turns silent errors into visible, checkable feedback, which makes agent behavior verifiable and more reliable.

That is a mechanism claim, and mechanism claims can be tested. This note reports a small controlled experiment that isolates exactly one variable, whether the model may execute code, and measures the effect on accuracy, error character, and latency.

## 2. Method

**Model.** Claude Haiku 4.5 (claude-haiku-4-5-20251001) in both conditions, run headlessly through the Claude Code CLI. Each session is independent, with no shared context.

**Tasks.** Eight deterministic tasks generated from random seed 42, each with ground truth computed by the generator script, so grading needs no human judgment. The tasks are counting a letter in a 900 character string, summing forty six digit integers, finding the median of 51 integers, naming the weekday of a far future date, counting vowels in a 700 character string, multiplying two six digit integers, a compound interest calculation, and predicting the printed output of a short branching Python program. Every task is solvable in principle without code, so the control condition is fair.

**Conditions.**

- *Control.* All tools disabled. The prompt instructs the model to answer from reasoning alone.
- *Test.* Identical prompt, plus permission to write and run code through a Bash tool.

**Protocol.** 8 tasks, 2 conditions, 3 trials each, 48 sessions in total. Answers are given on a machine readable final line and graded by exact match after normalizing whitespace, commas, and case.

## 3. Results

| Task | Control | Test (code harness) |
|---|---|---|
| Letter count | 3/3 | 3/3 |
| Big sum | 3/3 | 3/3 |
| Median of 51 | 3/3 | 3/3 |
| Future weekday | 3/3 | 3/3 |
| Vowel count | 2/3 | 3/3 |
| Six digit product | 2/3 | 3/3 |
| Compound interest | 1/3 | 3/3 |
| Code trace | 3/3 | 3/3 |
| **Total** | **20/24 (83%)** | **24/24 (100%)** |

Mean wall clock time per session was 30 seconds for control and 9 seconds for test. Writing and running a five line program was roughly three times faster than producing a long chain of mental arithmetic.

## 4. The interesting part is not the score, it is the shape of the errors

The control condition was stronger than the folk claim "LLMs cannot do arithmetic" suggests. It solved exact 8 digit sums and full code tracing reliably. The harness advantage did not come from tasks the model cannot do, it came from tasks the model *almost* does.

Every control failure was a near miss that looks completely plausible on the page.

- Product answered 323881941070 where the truth is 323881940970, wrong by 100 in the middle of twelve digits.
- Compound interest answered 23559 and 23566 in two separate trials where the truth is 23567, one of them off by a single unit from rounding drift.
- Vowel count answered 142 where the truth is 144.

No reader, and no downstream agent, could catch these by inspection. They carry no signal of being wrong. In the test condition the model wrote a short program, the program printed the value, and the printed value was the answer. The error class did not shrink, it disappeared, and it disappeared for a structural reason. Correctness stopped depending on a long chain of internal token predictions and started depending on a Python interpreter.

This is precisely the survey's claimed mechanism, observed directly. The harness does not make the model smarter. It changes where the reliability comes from, moving the load bearing computation out of the model and into an executable substrate whose failures are loud (an exception, an obviously absurd number) rather than silent.

## 5. Experiment two, probing the boundary

If the harness mechanism is real, it should also have a boundary. It should give no advantage where no executable ground truth exists, and it should fail to protect against intent errors, cases where code runs cleanly but computes the wrong quantity. A second experiment tested both, with 8 new tasks, the same two conditions, 3 trials each, 48 more sessions.

**Group J, judgment tasks.** Four pairs of paragraphs, one well written and one deliberately degraded version of the same content (redundancy, flab, broken rhythm), presented in randomized order. The model picks the better one. There is nothing here for code to execute.

**Group T, intent traps.** Four classic ambiguity traps where the naive program is wrong, an average of averages that must be weighted, an overlapping substring count (Python's built in `str.count` misses overlaps), a round trip average speed requiring the harmonic mean, and a half up rounding question where Python's default `round` gives the banker's answer.

**Results.** Every cell hit the ceiling. Judgment, control 12/12 and harness 12/12. Traps, control 12/12 and harness 12/12.

Two readings, one per group.

On the judgment tasks the harness advantage from experiment one (plus 17 points) collapsed to exactly zero, which is what the boundary hypothesis predicts. The honest caveat is that both conditions were at ceiling, so these tasks were too easy to show whether code access could ever help or hurt here. The narrow conclusion stands, on tasks with no executable ground truth the mechanism has nothing to grip.

On the trap tasks the model recognized every classic trap in both conditions, so the predicted failure mode (clean execution of the wrong program) did not appear. This is a negative result for the strong critique, not evidence for it. These traps are famous and almost certainly well represented in training data. Demonstrating real intent failure would need novel ambiguities rather than textbook ones, and we flag that as the natural next experiment.

## 6. Honest limitations

- Small scale, 48 sessions, one model, one model size. The gap would likely widen with harder tasks and may narrow with larger models, though frontier models still exhibit the same near miss arithmetic failures at higher digit counts.
- The task set favors computation. Tasks with no executable ground truth (judging prose quality, negotiation, taste) receive no benefit from this mechanism, and the survey's framing is weakest exactly there.
- Passing execution is not the same as being correct. The harness verifies the program ran, not that the program encodes the right intent. Our tasks were simple enough that intent errors did not appear, at larger scale they become the dominant failure mode, which is an argument for the survey's further layers (tests, traces, multi agent verification) rather than against the thesis.
- Three trials per cell gives directional, not tight, confidence intervals. The qualitative finding, that all control errors were silent near misses and all harness runs were exact, is the robust part.
- Experiment two suffered ceiling effects in both groups, and its trap tasks were textbook classics the model plainly knew. Grading also initially miscounted six answers over unit suffixes like "km/h" and a dollar sign, which we corrected with unit tolerant normalization before analysis, a small reminder that the verifier is part of the experiment too.

## 7. Conclusion

On identical tasks with identical prompts and the same model, adding nothing but the ability to execute code took accuracy from 83 percent to 100 percent, cut latency by roughly two thirds, and eliminated a specific and dangerous error class, the plausible near miss. The "code as harness" thesis holds up where an executable ground truth exists, and experiment two locates its boundary, on pure judgment tasks the advantage measured exactly zero. The strong critique, that harnesses lull agents into cleanly executing the wrong program, did not materialize on classic traps and remains open for novel ones. The harness is best understood not as a capability boost but as a change in the trust model, from trusting a token stream to trusting an interpreter, and that trust transfer only happens where an interpreter has something to say.

## Appendix, reproduction

```bash
python3 scripts/make_tasks.py
python3 scripts/run_experiment.py
python3 scripts/analyze.py
```

Raw per session results including the wrong answers quoted above are in `results/runs.json`.
