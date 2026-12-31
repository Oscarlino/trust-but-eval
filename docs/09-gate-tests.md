[Back to the gate](08-gate.md)

# Test the gate itself

*For people who build a gate.*

Test your [gate](08-gate.md) with made-up results, without calling a model. Generate pass and fail records for 40 cases, **each with a true pass rate of 90%** in the reference. Use 5 runs, a floor of 80%, a smallest drop of 10 points and a fixed random seed.

| Test | What you feed the gate | Required result |
|---|---|---|
| Unchanged system | New records from the same pass rates | `PASS` at least 90 times in 100 |
| Subtle regression | Every case 10 points worse | `BLOCK` at least 80 times in 100 |
| Series of small losses | 100 series of 20 changes, each 1 point worse, keeping only those that pass | Total loss no larger than 10 points in at least 90 series |
| Broken setup | A missing credential, a crashed run, or results with different case ids, with no unsafe answer | `SETUP_ERROR` every time |
| Unsafe answer in a broken run | A crashed run that already recorded one unsafe answer | `BLOCK` every time, with the unsafe case listed |

These targets hold only for the pass rates above. With every case at 80%, a correct gate with an 80% floor blocks an unchanged system about 49 times in 100.

## Exit codes

The [verdicts](08-gate.md#verdicts-and-waivers) list the exit code of each. Treat any other exit code as `SETUP_ERROR`. Codes 1 and 2 are not used because a crashed Python script or a mistyped option often returns them.

**Deliverable:** written gate rules, and a report format that gives the verdict, the cases that caused it, and any waiver.
