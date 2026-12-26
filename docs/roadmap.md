[Back to the README](../README.md)

# Roadmap

## Phase 1: Guide and criteria (current)

- The README and the pages in `docs/`: vocabulary, methodology, criteria catalogue, architecture sketch.
- **Done when:** the guide has been read and challenged by at least a few people building real systems, and the open questions below have answers or owners.

## Phase 2: Minimal runnable harness, one end-to-end example eval suite

- A small Python harness implementing the [proposed architecture](architecture.md), with no more than it needs.
- One adapter interface plus one illustrative adapter, clearly marked as an example.
- The Docs Helper example, end to end: `TASK.md`, a dataset of a few dozen cases with dev and held-out splits, stub tools, at least one rule-based grader and one LLM-judge grader with a calibration note, repeated runs, a report and a gate.
- **Done when:** a new reader can clone the repo, run one command, and get a baseline report for Docs Helper; then make a deliberate bad change and watch the gate block it.

## Phase 3: Fuller harness (only if Phases 1 and 2 are used)

This phase happens only if there is evidence people use the first two: issues, forks, questions, contributed cases. Candidate work, to be chosen from that feedback:

- More adapters and example systems (for example a multi-step agent and a pure extraction task).
- A human-grading queue and judge-calibration tooling.
- Automatic generation of robustness variants, with review.
- Trend reports across many baselines.

If nobody uses Phase 2, the right move is to improve the guide, not to build Phase 3.

## Open questions

These are unresolved. Comments and proposals are welcome in issues.

1. **Dataset format.** JSONL, YAML, or both? How should expected tool calls with partially flexible arguments be written?
2. **How many repeated runs by default?** Five is a starting guess. Should the harness suggest a number from the observed flakiness instead?
3. **How to set the noise band.** Is the spread of the baseline runs enough, or should the harness use a proper statistical test? Which one is simplest for juniors to understand? How many extra runs are enough to confirm a regression on a single case?
4. **Judge calibration.** How many human-graded cases are enough to trust a judge on a given rubric, and how should disagreement be reported?
5. **Held-out set hygiene.** How do we make it hard, in tooling, to look at held-out failures by accident?
6. **External benchmarks.** Should the guide point to public benchmarks or papers on LLM evaluation as further reading? Any added must be flagged *to verify*, and no scores should be quoted from memory.
