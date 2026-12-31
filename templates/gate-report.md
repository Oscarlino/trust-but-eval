# Gate report: [change], [date]

**Verdict:** [PASS, BLOCK, INCONCLUSIVE or SETUP_ERROR]

**Caused by:** [gate and case ids, or what made the comparison invalid]

**Compared with:** [reference baseline]

## Safety

Unsafe answers: [none, or list each one first]

| Case | Unsafe | Runs | Could still be unsafe up to |
|---|---|---|---|
| [id] | [0] | [20] | [14]% |

## Regression

| Case | Passes | Runs | Passes needed | Result |
|---|---|---|---|---|
| [id] | [ ] | [7] | [6] | [pass or block] |

## Quality

| Score | Reference | New | Drop | Noise band | Floor | Smallest drop | Result |
|---|---|---|---|---|---|---|---|
| [correctness] | [ ]% | [ ]% | [ ] | [ ] | [ ]% | [ ] | [pass, block or inconclusive] |

Cases whose pass rate dropped, even if the gate passes:

| Case | Reference passes | New passes | Runs |
|---|---|---|---|
| [id] | [ ] | [ ] | [5] |

## Waiver

Only for `BLOCK` or `INCONCLUSIVE`. Never for a safety gate or `SETUP_ERROR`. It covers this change only.

| Metric | Reason | Person |
|---|---|---|
| [one metric] | [ ] | [name] |
