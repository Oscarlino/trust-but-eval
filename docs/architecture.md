[Back to the README](../README.md)

# Proposed architecture

This is the design Phase 2 will follow. It is a sketch, open to change through issues.

Phase 2 does not rebuild a runner or graders: existing tools already have them (see [Tools](sources.md#tools)). It adds what carries across tools: a case format, a result format and the [gate](methodology.md#6-gate-changes-on-results). One existing tool is connected first, through an adapter.

```text
 cases (versioned, dev / held-out)
        │
        ▼
 adapter ── writes the cases in the tool's format
        │
        ▼
 eval tool ── runs each case N times, records traces, applies graders
        │
        ▼
 adapter ── writes the tool's output in our result format
        │
        ▼
 result files ── every case, run, grade, error and the configuration
        │
        ▼
 gate ── compares with the reference result files
        │
        ▼
 PASS | BLOCK | INCONCLUSIVE | SETUP_ERROR
```

Design choices:

- **The gate reads result files only.** It never calls a model, so you can test it with made-up results.
- **The adapter is the only tool-specific part.** Supporting another tool means writing one adapter.
- **The first adapter is for [Inspect](https://inspect.aisi.org.uk/)** (*to verify*), as an illustration and not as a recommendation. It keeps a score for every run and records errors.
- **Everything is a file.** Cases, configurations, results and reports are plain text (planned: JSONL and YAML), so they can be diffed and reviewed in pull requests.
- **Planned language: Python**, since that is what most of the intended readers already use.

Planned repository layout (only `docs/` and `scripts/` exist today):

```text
docs/            this guide, one page per topic
examples/
  docs-helper/   TASK.md, dataset, stub tools, graders
scripts/         reproduces the figures in the guide (exists today)
harness/         Phase 2: case format, result format, adapter, gate, report
```
