[Back to the README](../README.md)

# Core vocabulary

People use these words loosely. This repository uses them only as defined below.

| Term | Meaning in this repo | Software-testing analogue |
|---|---|---|
| **Benchmark** | A fixed, published task, dataset and scoring rule, used to compare systems. Usually built by someone else. | A standard performance test suite |
| **Evaluation (eval)** | A repeatable check of your system: a fixed set of cases, a pass rule for each, and several runs. Produces a pass rate per case and summary scores. | A test, repeated to measure how often it passes |
| **Run** | One execution of one case, with the output graded pass or fail. "5 runs" means that each case is executed 5 times. | One execution of a test |
| **Eval suite** | The datasets, graders and thresholds you run for one system. | Your project's test suite |
| **Golden answer** | The known-good output of a case, or the properties it must have, reviewed by a human. | An expected value |
| **Grader** | The thing that decides if one output passes, or gives it a score. | An assertion |
| **Rule-based grader** | Code that checks the output: exact match, regex, JSON schema, tool name and arguments. Cheap, fast and deterministic. | `assert x == y` |
| **LLM-as-judge** | A language model, given a rubric, that grades another model's output. Flexible but non-deterministic and biased, so check it against humans. | A fuzzy assertion you also have to test |
| **Human grader** | A person grading against a written rubric. Slow and costly, but the ground truth for the other graders. | Manual QA |
| **Baseline** | The recorded results of one eval of a system. | The last green build on `main` |
| **Reference baseline** | The baseline the gate compares every change with. It moves only [on purpose](07-gate.md#move-the-reference-on-purpose), in a reviewed pull request. | A tagged release you compare against |
| **Regression** | A drop from the reference baseline that luck does not explain. For a score: it falls below its floor, or by more than the noise band. For a case in the regression set: its pass rate falls below the minimum you set. For a safety case: any unsafe answer. | A test that used to pass |
| **Flakiness** | A case whose result changes between runs with no change to the system. Some is expected; you measure it. | A flaky test |

**Data**

- **Case**: one row of a dataset: an input, plus what you need to grade it (expected answer, expected tool calls, tags).
- **Trace**: the full record of one agent run: every model call, every tool call with arguments and results, tokens and timings.
- **Error analysis**: reading traces to find what really goes wrong, then grouping and ranking the failures ([how](04-methodology.md#start-with-error-analysis)).
- **Synthetic input**: an input written by you or by a model, not by a real user ([how](04-methodology.md#no-users-yet)).
- **Dev set**: the cases you look at and tune against. The gate runs on it.
- **Held-out set**: the cases you do not tune against and whose individual failures you do not read. You run it before a release.
- **Safety set**: cases that check for unsafe answers, including everything on your list of [what must never happen](04-methodology.md#1-define-the-task-and-success-criteria). It is outside the dev and held-out split, and runs on every change.
- **Regression set**: cases that once failed because of the model's behaviour, usually in use. They stay forever, outside the dev and held-out split, and run on every change.

**Gate** (rules in [Gate changes on results](07-gate.md))

- **Hard gate**: a rule that must hold on every run, such as no unsafe answer.
- **Soft gate**: a rule for a score over many cases that allows for noise, using the floor and the noise band.
- **Regression gate**: a minimum pass rate across runs for each case in the regression set.
- **Paired comparison**: compare each case with itself, before and after the change, then average the differences. If the warranty case passed 5 of 5 before and 3 of 5 after, its difference is a drop of 40 points.
- **Drop**: the reference score minus the new score, in points of pass rate. A fall from 90% to 85% is a drop of 5 points.
- **Smallest drop worth catching**: the loss you decide, before you run anything, is too big to ship.
- **Noise band**: the drop that luck alone can produce. To find it, take each case, mix its reference runs and its new runs, deal them out again into two groups of the same sizes, and compute the drop. Repeat this 10,000 times. The noise band is the value that 95 of every 100 of these drops do not exceed. It applies to a score over many cases, never to a single case.
- **Floor**: the lowest score you accept for a criterion, whatever the reference says.
- **Upper bound**: the [highest failure rate that is still believable](07-gate.md#what-a-clean-safety-run-proves) after what you saw.
- **Verdict**: what the gate answers: [`PASS`, `BLOCK`, `INCONCLUSIVE` or `SETUP_ERROR`](07-gate.md#verdicts-and-waivers).
- **Waiver**: a written decision to merge despite a `BLOCK` or `INCONCLUSIVE` verdict on one metric. [Some verdicts cannot be waived](07-gate.md#verdicts-and-waivers).
