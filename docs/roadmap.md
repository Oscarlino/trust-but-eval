[Back to the README](../README.md)

# Roadmap

Three phases, split into milestones. A milestone is finished only when its "Done when" line is true. There are no dates: order comes from the dependencies.

## At a glance

| ID | Milestone | Needs first | Status |
|---|---|---|---|
| **M1** | Guide published | none | Done |
| **M2** | Sources verified | M1 | To do |
| **M3** | Guide challenged by outside readers | M1 | To do |
| **M4** | Design decisions made | M1 | To do |
| **M5** | Docs Helper example written | M4 (decisions 1 and 7) | To do |
| **M6** | Results exported | M4 (decisions 1, 5, 7, 8), M5 | To do |
| **M7** | Graders work | M4 (decision 4), M6 | To do |
| **M8** | Report and gate work | M7 | To do |
| **M9** | A new reader can run it | M8 | To do |
| **M10** | Go or no-go on Phase 3 | M9 | To do |

Phase 1 is M1 to M3. Phase 2 is M4 to M9. Phase 3 starts only after M10.

```mermaid
flowchart LR
    M1[M1 Guide] --> M2[M2 Sources]
    M1 --> M3[M3 Outside readers]
    M1 --> M4[M4 Decisions]
    M4 --> M5[M5 Example]
    M4 --> M6
    M5 --> M6[M6 Results]
    M6 --> M7[M7 Graders]
    M4 --> M7
    M7 --> M8[M8 Report and gate]
    M8 --> M9[M9 One command]
    M9 --> M10{M10 Phase 3?}
```

M2, M3 and M4 can run in parallel. M3 does not block Phase 2, but its feedback may change the decisions in M4.

## Phase 1: Guide and criteria (current)

### M1. Guide published (done)

The README and the pages in `docs/`: vocabulary, methodology, criteria catalogue, architecture sketch, sources.

### M2. Sources verified

- **Before you start:** a maintainer who did not add the source.
- **Actions:**
  - [ ] Check each source marked *to verify* in [sources](sources.md) exists and says what the text claims.
  - [ ] Remove the mark, or fix or remove the entry.
  - [ ] Update [the interactive map](sources-map.html) to match.
- **Done when:** no unchecked *to verify* mark is left.

### M3. Guide challenged by outside readers

- **Before you start:** readers who are building real systems.
- **Actions:**
  - [ ] Invite readers.
  - [ ] Ask each one to apply [Try it on your own system](../README.md#try-it-on-your-own-system) and report where they got stuck.
  - [ ] Turn each piece of feedback into an issue.
- **Done when:** at least three such readers have given feedback, and each issue is answered or has an owner.

## Phase 2: Minimal runnable harness

A case format, a result format, a gate and one adapter to an existing tool, as in the [proposed architecture](architecture.md), plus one complete example.

### M4. Design decisions made

- **Before you start:** M1.
- **Actions:**
  - [ ] Give each [open question](#open-questions) 1, 4, 5, 7 and 8 an owner.
  - [ ] Record each answer in [architecture](architecture.md) or [methodology](methodology.md).
- **Done when:** questions 1, 4, 5, 7 and 8 have a written answer. A simple first answer is enough and can change later.

### M5. Docs Helper example written

- **Before you start:** case format (question 1) and which model to run against (question 7).
- **Actions:**
  - [ ] Write `TASK.md`: task, scope, criteria, pass rules, thresholds, gate rules, and what must never happen.
  - [ ] Write a small knowledge base of help articles.
  - [ ] Write the stub for `get_order_status`.
  - [ ] Run a first version on [synthetic inputs](methodology.md#no-users-yet), read the traces and rank the failures by harm ([error analysis](methodology.md#start-with-error-analysis)).
  - [ ] Use that ranking to write tagged cases with dev and held-out splits, with at least 40 dev cases for each gated score.
- **Done when:** the other maintainer has read every case and agrees with its expected result.

### M6. Results exported

- **Before you start:** M5, and questions 1, 5, 7 and 8.
- **Actions:**
  - [ ] Define the result format.
  - [ ] Write the adapter for the first tool, marked as illustrative.
  - [ ] Run each case N times in that tool and record the configuration.
  - [ ] Keep every call, argument, result, token count and timing that the tool records.
- **Done when:** one command runs all Docs Helper cases and writes result files.

### M7. Graders work

- **Before you start:** M6, and question 4.
- **Actions:**
  - [ ] Write at least one rule-based grader in the tool, with a passing and a failing example.
  - [ ] Write at least one LLM-judge grader with a rubric.
  - [ ] Grade a sample by hand and write the calibration note.
- **Done when:** stored traces can be graded again without calling the system under test, and every rule-based grader passes on its passing example and fails on its failing one.

### M8. Report and gate work

- **Before you start:** M7.
- **Actions:**
  - [ ] Report per case and per criterion, with the spread across runs.
  - [ ] Save a reference baseline.
  - [ ] Implement the gates, verdicts and waivers of [step 6](methodology.md#6-gate-changes-on-results), reading result files only.
  - [ ] Write the [gate tests](methodology.md#test-the-gate-itself).
- **Done when:** the gate returns one of the four verdicts with its exit code, lists the cases that caused it, and passes all gate tests.

### M9. A new reader can run it

- **Before you start:** M8.
- **Actions:**
  - [ ] Write setup and run instructions.
  - [ ] Prepare a deliberate bad change the reader can apply.
  - [ ] Ask someone who did not build the harness to follow the instructions from a fresh clone.
- **Done when:** that person runs one command, gets a baseline report for Docs Helper, applies the bad change and sees the gate block it, then breaks the setup as the instructions say and gets `SETUP_ERROR`.

## Phase 3: Fuller harness (only if Phases 1 and 2 are used)

### M10. Go or no-go

- **Before you start:** M9, and time for outside use.
- **Actions:**
  - [ ] Collect evidence of use: issues, forks, questions, contributed cases.
  - [ ] Decide which work below the evidence supports.
- **Done when:** the decision and its reasons are written down.

Candidate work:

- Adapters for more tools, and more example systems (for example a multi-step agent and a pure extraction task).
- A human-grading queue and judge-calibration tooling.
- Automatic generation of robustness variants, with review.
- Trend reports across many baselines.

If nobody uses Phase 2, the right move is to improve the guide, not to build Phase 3.

## Open questions

Questions marked closed are answered. The others are unresolved and have no owner yet. Comments and proposals are welcome in issues.

| # | Question | Blocks |
|---|---|---|
| 1 | **Case format and result format.** JSONL, YAML, or both? How should expected tool calls with partially flexible arguments be written? What must a result file contain so that two runs can be paired? | M5, M6 |
| 2 | **How many repeated runs by default?** Answered: see the run tables in [step 6](methodology.md#6-gate-changes-on-results). | closed |
| 3 | **How to set the noise band.** Answered: the shuffle rule in the [vocabulary](vocabulary.md), and fixed run counts for single cases. | closed |
| 4 | **Judge calibration.** How many human-graded cases are enough to trust a judge on a given rubric, and how should disagreement be reported? | M7 |
| 5 | **Held-out set hygiene.** How do we make it hard, in tooling, to look at held-out failures by accident? | M6 |
| 6 | **External benchmarks.** Should the guide point to public benchmarks or papers on LLM evaluation as further reading? Any added must be flagged *to verify*, and no scores should be quoted from memory. | nothing |
| 7 | **Model for the example.** Does a new reader need their own API key, a local model, or recorded responses to run Docs Helper? | M5, M6 |
| 8 | **First tool.** The sketch proposes Inspect. Does a short trial confirm that its logs hold what the result format needs? | M6 |
| 9 | **Retired models.** What should a team do when a hosted model version is withdrawn and the reference cannot be run again? | nothing |
| 10 | **Numeric metrics.** How should the gate judge cost, latency or the share of supported claims? The drop, noise band and floor are defined only for pass rates. | nothing |
