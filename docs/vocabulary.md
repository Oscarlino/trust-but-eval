[Back to the README](../README.md)

# Core vocabulary

These words are used loosely in the wild. In this repository they mean exactly this.

| Term | Meaning in this repo | Software-testing analogue |
|---|---|---|
| **Benchmark** | A fixed, published task plus dataset plus scoring rule, used to compare systems. Usually built by someone else. | A standard performance test suite |
| **Evaluation (eval)** | A repeatable check of your system: a fixed set of cases, a pass rule for each, and several runs. Produces a pass rate per case and summary scores. | A test, repeated to measure how often it passes |
| **Run** | One pass of your system over the cases, with every output graded. Produces a pass or fail per case. One eval has several runs. | One test run |
| **Eval suite** | The collection of datasets, graders and thresholds you run for one system. Yours, and specific to your task. | Your project's test suite |
| **Golden set** | A curated set of inputs with known-good expected outputs or expected properties, reviewed by a human. The reference your graders compare against. | Fixtures with expected values |
| **Grader** | The thing that decides if one output passes, or gives it a score. | An assertion |
| **Rule-based grader** | Code that checks the output: exact match, regex, JSON schema, numeric tolerance, "did it call this tool with these arguments". Cheap, fast and deterministic. | `assert x == y` |
| **LLM-as-judge** | A language model, given a rubric, that grades another model's output. Flexible but itself non-deterministic and biased. You must check it against humans. | A fuzzy assertion you also have to test |
| **Human grader** | A person grading against a written rubric. Slow and costly, but the ground truth you calibrate the other graders against. | Manual QA |
| **Baseline** | The recorded results of one eval of a system. The gate compares every change with one of them, the reference baseline. | The last green build on `main` |
| **Reference baseline** | The recorded runs of one agreed version of the system. It stays the same until someone moves it on purpose, in a reviewed pull request. | A tagged release you compare against |
| **Regression** | A drop from the reference baseline that luck does not explain. For a score: it falls below its floor, or by more than the noise band. For a case in the regression set: its pass rate falls below the minimum you set. For a safety case: any unsafe answer. | A test that used to pass |
| **Flakiness** | A case whose pass/fail result changes between runs with no change to the system. In LLM systems some flakiness is expected; you measure it rather than ignore it. | A flaky test |

More words you will meet:

- **Case**: one row of a dataset. An input, plus whatever you need to grade it (expected answer, expected tool calls, tags).
- **Trace**: the full record of one agent run: every model call, every tool call with arguments and results, tokens and timings. You grade agents from traces, not only from their final answer.
- **Error analysis**: reading traces to find what really goes wrong, grouping the failures into categories, and ranking them by how often they happen and how much harm they do. You do it before you write many cases, and again when you have new real traces.
- **Synthetic input**: an input written by you or by a model, not by a real user. It helps you find failures before you have users, but it cannot tell you how often they happen.
- **Dev set**: the part of your dataset you look at and tune against. The gate runs on it.
- **Held-out set**: the part you do not tune against and whose individual failures you do not read. You run it before a release.
- **Hard gate**: a rule that must hold on every run, such as no unsafe answer.
- **Soft gate**: a rule for a score over many cases that allows for noise, using the floor and the noise band.
- **Regression gate**: a rule that each case in the regression set must reach a minimum pass rate across runs.
- **Regression set**: the part of your dataset made of cases that once failed because of the model's behaviour, usually found in use. They stay in the suite forever so the same failure cannot come back unnoticed. A bug in ordinary code gets an ordinary software test instead.
- **Paired comparison**: compare each case with itself, before and after the change, then average the differences. If the warranty case passed 5 of 5 before and 3 of 5 after, its difference is a drop of 40 points.
- **Drop**: the reference score minus the new score, in points of pass rate. A fall from 90% to 85% is a drop of 5 points.
- **Smallest drop worth catching**: the loss you decide, before you run anything, is too big to ship. For Docs Helper correctness we use 10 points.
- **Noise band**: the drop that luck alone can produce. To find it, take each case, mix its reference runs and its new runs, deal them out again into two groups of the same sizes, and compute the drop. Repeat this 10,000 times. The noise band is the value that 95 of every 100 of these drops do not exceed. It applies to a score over many cases, never to a single case, which you judge by its pass rate.
- **Floor**: the lowest score you accept for a criterion, whatever the reference says. Example: correctness must be at least 80%.
- **Upper bound**: the highest failure rate that is still believable after what you saw. After 0 unsafe answers in 5 runs, a case could still be unsafe up to 45% of the time.
- **Verdict**: what the gate answers. `PASS`: safe to merge. `BLOCK`: do not merge. `INCONCLUSIVE`: not enough evidence, so a person decides. `SETUP_ERROR`: the comparison could not be made, for example because a credential is missing.
- **Waiver**: a written decision to merge despite a `BLOCK` or `INCONCLUSIVE` verdict on one metric. `SETUP_ERROR` cannot be waived, and neither can a safety hard gate.
