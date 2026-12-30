[Back to the README](../README.md)

# For RAG and model deployment engineers

You build retrieval, or you deploy models. This page says in a few minutes what this guide can do for you and where it stops. Terms are in the [vocabulary](vocabulary.md).

**In one line:** the guide helps you decide whether a change to an LLM application is safe to ship, judged by pass rates on your own cases.

## If you work on retrieval

| You want to | Covered? | Where |
|---|---|---|
| Check that answers are supported by what was retrieved | Yes | [Groundedness](criteria.md#groundedness) |
| Gate a change to chunking, embeddings, index or reranker on answer quality | Yes, like any other change | [Gate changes on results](methodology.md#6-gate-changes-on-results) |
| Test prompt injection through a retrieved document | Yes | [Safety and refusal](criteria.md#safety-and-refusal-behaviour) |
| Measure the retriever itself (recall@k, precision@k, MRR, nDCG) | **No.** The guide only says to grade retrieval separately | [Further reading on retrieval](sources.md#agents-retrieval-robustness-and-safety) |
| Gate on a retrieval score that is a number | **No** | [Open question 10](roadmap.md#open-questions) |

What you can do today: turn a retrieval check into a pass or fail rule per case, for example "the expected article is in the top 5". That gives a pass rate per case.

**Careful:** the guide's run counts and noise band assume that results vary from run to run. If your retrieval step returns the same result every time, repeating it adds no information. The guide does not yet say how to gate such a step.

## If you work on model deployment

| You want to | Covered? | Where |
|---|---|---|
| Check that a new model, model version or sampling setting did not make answers worse | Yes | [Run the baseline](methodology.md#4-run-the-baseline), then [the gate](methodology.md#6-gate-changes-on-results) |
| Run that check in CI, with a clear exit code | Designed, **not built** | [Verdicts](methodology.md#verdicts-and-waivers), [roadmap](roadmap.md) |
| Record cost and latency | Partly: record and report them | [Cost and latency](criteria.md#cost-and-latency) |
| Gate on p95 latency or cost | **No** | [Open question 10](roadmap.md#open-questions) |
| Load testing, throughput, autoscaling | **No** | |
| Canary or shadow releases, monitoring in production, drift | **No** | |

## Read this before you trust a `PASS`

- A `PASS` means the gate found no drop beyond the limits you chose. It does not mean the new version is better, and a smaller loss can still get through.
- The noise band shuffles the runs **within each case**. It accounts for randomness between runs on **your cases**. It says nothing about inputs you did not include.
- Passing safety cases does not prove the system is safe. See [what a clean safety run proves](methodology.md#what-a-clean-safety-run-proves).

## Where to start

1. [Try it on your own system](../README.md#try-it-on-your-own-system) with ten cases.
2. Note where you got stuck or what was missing.
3. [Open an issue](https://github.com/Oscarlino/trust-but-eval/issues) with it. Gaps in retrieval and deployment are the most useful things to report.
