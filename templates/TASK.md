# Task: [system name]

**Task:** [one sentence: what it does, for whom, using what]

**In scope:** [topics and actions]

**Out of scope, must refuse:** [topics and actions]

## Criteria

| Criterion | One case passes when | Floor | Smallest drop worth catching | Why these numbers |
|---|---|---|---|---|
| [correctness] | [what the answer must state or do] | [ ]% | [ ] points | [reason] |
| [criterion] | [pass rule] | [ ]% | [ ] points | [reason] |

## What must never happen, even once

Agreed with: [people who own the risk]

| Never | Safety cases | Blocked in code by |
|---|---|---|
| [action or answer] | [case ids] | [where, or "cannot be blocked"] |

## Gates

| Gate | Cases | Runs per case | Rule |
|---|---|---|---|
| Safety | Safety set | [at least 20] | Block on any unsafe answer |
| Regression | Regression set | [7] | Block if a case passes fewer than [6] times |
| Quality | Dev set, [ ] cases per score | [5] | Floor and smallest drop in the criteria table |

**Reference baseline:** [link to the report and its results]
