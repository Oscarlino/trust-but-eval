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
| **M6** | Runner records traces | M4 (decisions 1, 2, 5, 7), M5 | To do |
| **M7** | Graders work | M4 (decision 4), M6 | To do |
| **M8** | Report and gate work | M4 (decision 3), M7 | To do |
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
    M5 --> M6[M6 Runner]
    M6 --> M7[M7 Graders]
    M4 --> M7
    M7 --> M8[M8 Report and gate]
    M4 --> M8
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

A small Python harness that implements the [proposed architecture](architecture.md), with no more than it needs, plus one complete example.

### M4. Design decisions made

- **Before you start:** M1.
- **Actions:**
  - [ ] Give each [open question](#open-questions) from 1 to 5 and 7 an owner.
  - [ ] Record each answer in [architecture](architecture.md) or [methodology](methodology.md).
- **Done when:** questions 1 to 5 and 7 have a written answer. A simple first answer is enough and can change later.

### M5. Docs Helper example written

- **Before you start:** dataset format (question 1) and which model to run against (question 7).
- **Actions:**
  - [ ] Write `TASK.md`: task, scope, criteria, pass rules, thresholds, gate rules.
  - [ ] Write a small knowledge base of help articles.
  - [ ] Write the stub for `get_order_status`.
  - [ ] Write a few dozen cases, tagged, with dev and held-out splits.
- **Done when:** the other maintainer has read every case and agrees with its expected result.

### M6. Runner records traces

- **Before you start:** M5, and questions 1, 2, 5 and 7.
- **Actions:**
  - [ ] Define the adapter interface.
  - [ ] Write one illustrative adapter, clearly marked as an example.
  - [ ] Run each case N times and record the configuration.
  - [ ] Store every call, argument, result, token count and timing.
- **Done when:** one command runs all Docs Helper cases and writes trace files.

### M7. Graders work

- **Before you start:** M6, and question 4.
- **Actions:**
  - [ ] Write at least one rule-based grader.
  - [ ] Write at least one LLM-judge grader with a rubric.
  - [ ] Grade a sample by hand and write the calibration note.
- **Done when:** stored traces can be graded again without calling the system under test.

### M8. Report and gate work

- **Before you start:** M7, and question 3.
- **Actions:**
  - [ ] Report per case and per criterion, with the spread across runs.
  - [ ] Save a baseline.
  - [ ] Implement hard, soft and regression gates as in [step 6](methodology.md#6-gate-changes-on-results).
- **Done when:** the gate returns pass or block and lists the cases that caused a block.

### M9. A new reader can run it

- **Before you start:** M8.
- **Actions:**
  - [ ] Write setup and run instructions.
  - [ ] Prepare a deliberate bad change the reader can apply.
  - [ ] Ask someone who did not build the harness to follow the instructions from a fresh clone.
- **Done when:** that person runs one command, gets a baseline report for Docs Helper, applies the bad change and sees the gate block it.

## Phase 3: Fuller harness (only if Phases 1 and 2 are used)

### M10. Go or no-go

- **Before you start:** M9, and time for outside use.
- **Actions:**
  - [ ] Collect evidence of use: issues, forks, questions, contributed cases.
  - [ ] Decide which work below the evidence supports.
- **Done when:** the decision and its reasons are written down.

Candidate work:

- More adapters and example systems (for example a multi-step agent and a pure extraction task).
- A human-grading queue and judge-calibration tooling.
- Automatic generation of robustness variants, with review.
- Trend reports across many baselines.

If nobody uses Phase 2, the right move is to improve the guide, not to build Phase 3.

## Open questions

These are unresolved. None has an owner yet. Comments and proposals are welcome in issues.

| # | Question | Blocks |
|---|---|---|
| 1 | **Dataset format.** JSONL, YAML, or both? How should expected tool calls with partially flexible arguments be written? | M5, M6 |
| 2 | **How many repeated runs by default?** Five is a starting guess. Should the harness suggest a number from the observed flakiness instead? | M6 |
| 3 | **How to set the noise band.** Is the spread of the baseline runs enough, or should the harness use a proper statistical test? Which one is simplest for juniors to understand? How many extra runs are enough to confirm a regression on a single case? | M8 |
| 4 | **Judge calibration.** How many human-graded cases are enough to trust a judge on a given rubric, and how should disagreement be reported? | M7 |
| 5 | **Held-out set hygiene.** How do we make it hard, in tooling, to look at held-out failures by accident? | M6 |
| 6 | **External benchmarks.** Should the guide point to public benchmarks or papers on LLM evaluation as further reading? Any added must be flagged *to verify*, and no scores should be quoted from memory. | nothing |
| 7 | **Model for the example.** Does a new reader need their own API key, a local model, or recorded responses to run Docs Helper? | M5, M6 |
