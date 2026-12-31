[Back to the README](../README.md)

# Templates

Blank files to copy into your own project. Each one is something the [methodology](../docs/03-methodology.md) asks you to show a reviewer. Replace every `[...]`, and delete the rows you do not need.

| Step | Copy this | What it holds |
|---|---|---|
| [1. Define the task](../docs/03-methodology.md#1-define-the-task-and-success-criteria) | [TASK.md](TASK.md) | Task, scope, criteria, what must never happen, gates |
| [2. Build the dataset](../docs/03-methodology.md#2-build-the-dataset) | [cases.yaml](cases.yaml) | One case of each kind |
| [4. Run the baseline](../docs/03-methodology.md#4-run-the-baseline) | [baseline-report.md](baseline-report.md) | Configuration, scores, pass rate per case |
| [5. Iterate](../docs/03-methodology.md#5-iterate) | [changelog.md](changelog.md) | One entry per change |
| [6. Gate changes](../docs/06-gate.md) | [gate-report.md](gate-report.md) | Verdict, the cases that caused it, waiver |

Step 3 has no template: a grader is code or a rubric written for your own task.

The format of `cases.yaml` is illustrative. The harness will settle the real one ([open question 1](../docs/08-roadmap.md#open-questions)).
