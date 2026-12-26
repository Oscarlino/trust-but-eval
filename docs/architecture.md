[Back to the README](../README.md)

# Proposed architecture

This is the design the Phase 2 harness will follow. It is a sketch, open to change through issues.

```text
 dataset (versioned, dev / held-out)
        │
        ▼
 runner ── repeats each case N times, records config
        │
        ▼
 adapter ── one small interface per model or agent stack
        │
        ▼
 system under test ── with stub tools and a pinned retrieval index
        │
        ▼
 trace store ── every call, argument, result, token count, timing
        │
        ▼
 graders ── rule-based | LLM-as-judge | human queue
        │
        ▼
 report ── per-case, per-criterion, spread across runs
        │
        ▼
 gate ── compares to baseline, returns pass or block
```

Design choices:

- **The adapter is the only vendor-specific part.** Everything else works on plain data: inputs, traces, verdicts. Adding a new model or framework means writing one adapter.
- **Graders read traces, not live systems.** You can re-grade old runs with a new grader without paying to re-run the model.
- **Everything is a file.** Datasets, configs, traces and reports are plain text (planned: JSONL and YAML), so they can be diffed and reviewed in pull requests.
- **Planned language: Python**, since that is what most of the intended readers already use.

Planned repository layout (only `docs/` exists today):

```text
docs/            this guide, one page per topic
examples/
  docs-helper/   TASK.md, dataset, stub tools, graders
harness/         Phase 2: runner, adapter interface, graders, report, gate
```
