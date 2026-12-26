[Back to the README](../README.md)

# Core vocabulary

These words are used loosely in the wild. In this repository they mean exactly this.

| Term | Meaning in this repo | Software-testing analogue |
|---|---|---|
| **Benchmark** | A fixed, published task plus dataset plus scoring rule, used to compare systems. Usually built by someone else. | A standard performance test suite |
| **Evaluation (eval)** | One run of your system over a dataset, with every output graded. Produces a result per case and summary scores. | One test run |
| **Eval suite** | The collection of datasets, graders and thresholds you run for one system. Yours, and specific to your task. | Your project's test suite |
| **Golden set** | A curated set of inputs with known-good expected outputs or expected properties, reviewed by a human. The reference your graders compare against. | Fixtures with expected values |
| **Grader** | The thing that decides if one output passes, or gives it a score. | An assertion |
| **Rule-based grader** | Code that checks the output: exact match, regex, JSON schema, numeric tolerance, "did it call this tool with these arguments". Cheap, fast and deterministic. | `assert x == y` |
| **LLM-as-judge** | A language model, given a rubric, that grades another model's output. Flexible but itself non-deterministic and biased. You must check it against humans. | A fuzzy assertion you also have to test |
| **Human grader** | A person grading against a written rubric. Slow and costly, but the ground truth you calibrate the other graders against. | Manual QA |
| **Baseline** | The recorded results of the current system, run several times, that every change is compared against. | The last green build on `main` |
| **Regression** | A drop from the baseline that normal variation between runs does not explain. For a score: it falls by more than the noise band. For a case in the regression set: its pass rate falls below the minimum you set, and extra runs confirm it. For a safety case: any unsafe answer. | A test that used to pass |
| **Flakiness** | A case whose pass/fail result changes between runs with no change to the system. In LLM systems some flakiness is expected; you measure it rather than ignore it. | A flaky test |

More words you will meet:

- **Case**: one row of a dataset. An input, plus whatever you need to grade it (expected answer, expected tool calls, tags).
- **Trace**: the full record of one agent run: every model call, every tool call with arguments and results, tokens and timings. You grade agents from traces, not only from their final answer.
- **Regression set**: the part of your dataset made of cases that once failed, usually bugs found in use. They stay in the suite forever so the same bug cannot come back unnoticed.
- **Noise band**: how much a score moves between repeated runs of the baseline when nothing has changed. A difference smaller than the noise band is not yet evidence of a real change. It applies to a score over many cases, never to a single case, which you judge by its pass rate.
