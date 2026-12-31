[Back to the README](../README.md)

# Roadmap

Three phases, split into milestones. A milestone is finished only when its "Done when" is true. There are no dates: order comes from the dependencies. Each issue holds the checklist.

| Milestone | Needs first | Done when | Issue |
|---|---|---|---|
| **Phase 1: Guide and criteria (current)** | | | |
| **M1** Guide published | none | The README and the pages in `docs/` are online | Done |
| **M2** Sources verified | M1 | No unchecked *to verify* mark is left in [sources](09-sources.md) | [#12](https://github.com/Oscarlino/trust-but-eval/issues/12) |
| **M3** Guide challenged by outside readers | M1 | At least three readers building real systems have given feedback, and each issue is answered or has an owner | [#13](https://github.com/Oscarlino/trust-but-eval/issues/13) |
| **Phase 2: Minimal runnable harness** | | | |
| **M4** Design decisions made | M1 | [Questions](#open-questions) 1, 4, 5, 7 and 8 have a written answer, which can change later | [#19](https://github.com/Oscarlino/trust-but-eval/issues/19) |
| **M5** Docs Helper example written | M4 (1, 7) | The other maintainer has read every case and agrees with its expected result | [#26](https://github.com/Oscarlino/trust-but-eval/issues/26) |
| **M6** Results exported | M4 (1, 5, 7, 8), M5 | One command runs all Docs Helper cases and writes result files | [#27](https://github.com/Oscarlino/trust-but-eval/issues/27) |
| **M7** Graders work | M4 (4), M6 | Stored traces can be graded again without calling the system, and every rule-based grader is right on its passing and failing examples | [#28](https://github.com/Oscarlino/trust-but-eval/issues/28) |
| **M8** Report and gate work | M7 | The gate returns one of the four verdicts with its exit code, lists the cases that caused it, and passes all [gate tests](07-architecture.md#test-the-gate-itself) | [#29](https://github.com/Oscarlino/trust-but-eval/issues/29) |
| **M9** A new reader can run it | M8 | Someone who did not build it gets a baseline report with one command, then sees the gate block a bad change and report `SETUP_ERROR` for a broken setup | [#30](https://github.com/Oscarlino/trust-but-eval/issues/30) |
| **Phase 3: Fuller harness (only if Phases 1 and 2 are used)** | | | |
| **M10** Go or no-go | M9, and time for outside use | The decision and its reasons are written down | [#31](https://github.com/Oscarlino/trust-but-eval/issues/31) |

M2, M3 and M4 can run in parallel. M3 does not block Phase 2, but its feedback may change the decisions in M4.

Phase 2 follows the [proposed architecture](07-architecture.md). If nobody uses it, we should improve the guide instead of building Phase 3.

## Open questions

Questions 2 and 3 are answered, in the [run tables](06-gate.md#how-many-runs) and the [noise band](02-vocabulary.md) definition. The others have no owner yet. Comments and proposals are welcome in issues.

| # | Question | Blocks |
|---|---|---|
| 1 | **Case format and result format.** JSONL, YAML, or both? How should expected tool calls with partially flexible arguments be written? What must a result file contain so that two runs can be paired? | M5, M6 |
| 4 | **Judge calibration.** How many human-graded cases are enough to trust a judge on a given rubric, and how should disagreement be reported? | M7 |
| 5 | **Held-out set hygiene.** How do we make it hard, in tooling, to look at held-out failures by accident? | M6 |
| 6 | **External benchmarks.** Should the guide point to public benchmarks as further reading? Any added must be flagged *to verify*, with no scores quoted from memory. | nothing |
| 7 | **Model for the example.** Does a new reader need their own API key, a local model, or recorded responses to run Docs Helper? | M5, M6 |
| 8 | **First tool.** The sketch proposes Inspect. Does a short trial confirm that its logs hold what the result format needs? | M6 |
| 9 | **Retired models.** What should a team do when a hosted model version is withdrawn and the reference cannot be run again? | nothing |
| 10 | **Numeric metrics.** How should the gate judge cost, latency or the share of supported claims? Its rules are defined only for pass rates. | nothing |
