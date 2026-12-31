[Back to the README](../README.md)

# From ML engineering to evals

If you build retrieval or deploy models, start here. With a test set and a metric you ask "what does the model score?". Here you ask "did this change make pass rates drop by more than luck explains?"

```mermaid
flowchart LR
    ch[Change to index, prompt<br/>or model] --> r["Each case run N times"] --> g[Graders] --> pr[Pass rates] --> b{"Compare to<br/>reference baseline"} --> v["Pass, block, inconclusive<br/>or setup error"]
```

| You know | Here | What differs |
|---|---|---|
| Test set | [Held-out set](04-vocabulary.md), run before a release | Daily changes are gated on the dev set. |
| Metric such as accuracy | Pass rate per case, over repeated runs | The same input can pass on one run and fail on the next. |
| Permutation test | [Noise band](04-vocabulary.md), shuffled within each case | It covers randomness between runs, not inputs you did not include. |
| Model in production | [Reference baseline](08-gate.md#compare-with-a-fixed-reference) | It moves only on purpose, in a reviewed pull request. |
| Retrieval quality versus answer quality | Grade retrieval separately from [groundedness](07-criteria.md#groundedness) | An answer can be grounded and still wrong. |

Where the guide stops:

- **No retrieval metrics.** Recall@k, MRR and nDCG are not covered. See [further reading](12-sources.md#agents-retrieval-robustness-and-safety).
- **No gate on raw numbers.** Latency and cost are [recorded and reported](07-criteria.md#cost-and-latency), not gated ([open question 10](11-roadmap.md#open-questions)). You can gate a [pass rule per case](08-gate.md#metrics-that-are-not-pass-rates), such as "at most 4 model calls".
- **No serving or operations.** Load testing, rollout and production monitoring are not covered.
- **No tool to install yet.** See the [roadmap](11-roadmap.md).

Then read [step 6, the gate](08-gate.md).
