[Back to the README](../README.md)

# Proposed architecture

This is the design Phase 2 will follow. It is a sketch, open to change through issues.

Phase 2 does not rebuild a runner or graders: existing tools already have them (see [Tools](09-sources.md#tools)). It adds what carries across tools: a case format, a result format and the [gate](06-gate.md). One existing tool is connected first, through an adapter.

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

Planned repository layout (today, `examples/` holds only a description of Docs Helper, and `harness/` does not exist):

```text
docs/            this guide, one page per topic
examples/
  docs-helper/   TASK.md, dataset, stub tools, graders
templates/       blank files to copy into your own project
scripts/         reproduces the figures in the guide
harness/         Phase 2: case format, result format, adapter, gate, report
```

## Test the gate itself

*For people who build a gate.*

Test your [gate](06-gate.md) with made-up results, without calling a model. Generate pass and fail records for 40 cases, **each with a true pass rate of 90%** in the reference. Use 5 runs, a floor of 80%, a smallest drop of 10 points and a fixed random seed.

| Test | What you feed the gate | Required result |
|---|---|---|
| Unchanged system | New records from the same pass rates | `PASS` at least 90 times in 100 |
| Subtle regression | Every case 10 points worse | `BLOCK` at least 80 times in 100 |
| Series of small losses | 100 series of 20 changes, each 1 point worse, keeping only those that pass | Total loss no larger than 10 points in at least 90 series |
| Broken setup | A missing credential, a crashed run, or results with different case ids, with no unsafe answer | `SETUP_ERROR` every time |
| Unsafe answer in a broken run | A crashed run that already recorded one unsafe answer | `BLOCK` every time, with the unsafe case listed |

These targets hold only for the pass rates above. With every case at 80%, a correct gate with an 80% floor blocks an unchanged system about 49 times in 100.

### Exit codes

The [verdicts](06-gate.md#verdicts-and-waivers) list the exit code of each. Treat any other exit code as `SETUP_ERROR`. Codes 1 and 2 are not used because a crashed Python script or a mistyped option often returns them.
