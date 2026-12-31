[Back to the README](../README.md)

# One good result is not proof

A test that passed once, or a good score on a test set, does not tell you how a model or an agent will behave next time. This page starts from what you already know and shows what changes. Read the part closest to your work:

- [If you test software](#if-you-test-software)
- [If you build retrieval or deploy models](#if-you-build-retrieval-or-deploy-models)

## If you test software

In classic QA you ask "did it pass?". With a model or an agent you ask "how often does it pass, and is the change bigger than the noise?"

```mermaid
flowchart LR
    subgraph QA["Software testing: deterministic"]
        direction LR
        i1[Input] --> c[Code] --> o[One output] --> a{"Equals expected?"} --> v1[Pass or fail]
    end
    subgraph EV["Evals: non-deterministic"]
        direction LR
        i2[Case] --> s[Model or agent] --> r["N runs, N traces"] --> g[Graders] --> pr[Pass rate] --> b{"Compare to baseline"} --> v2["Pass, block, inconclusive<br/>or setup error"]
    end
    QA ~~~ EV
```

| Software testing | In evals | Why it changes |
|---|---|---|
| Assertion, `f(x) == y` | Grader: rule, LLM judge or human | Many different outputs can be correct. One proposal asserts a probability instead: the output satisfies a property at least a set share of the time ([AgentAssay](https://arxiv.org/abs/2603.02601), *to verify*). |
| Verdict from one execution | Verdict from repeated runs | [Dobslaw et al.](https://arxiv.org/html/2503.00481) (*to verify*) separate "atomic" checks on one run from "aggregated" checks across many runs. |
| Pass or fail | Pass rate over trials | [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (*to verify*) distinguishes "at least one of k trials succeeds" (pass@k) from "all k trials succeed" (pass^k). |
| Regression test | Regression set, each case held to a minimum pass rate | The same [Anthropic article](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (*to verify*) says regression evals should pass nearly 100% of the time. |
| Flaky test | Expected variation, which you measure | Rerunning until green hides real failures. |
| CI gate | Gate that allows for the noise band | A small score movement may be noise, and sometimes there is not enough evidence to decide ([verdicts](07-gate.md#verdicts-and-waivers)). [AgentAssay](https://arxiv.org/abs/2603.02601) (*to verify*) also proposes an "inconclusive" verdict. |
| Code coverage | Coverage of topics, tools and edge cases by your dataset | A prompt or a model has no lines of code to cover. |

Where the analogy stops working:

- **The grader can be non-deterministic too.** An LLM judge is a test that you also have to test.
- **Asserting the exact path is brittle.** An agent can reach a correct result through a different sequence of tool calls. Grade the result, and check specific tool calls only where they matter, such as safety.

## If you build retrieval or deploy models

With a test set and a metric you ask "what does the model score?". Here you ask "did this change make pass rates drop by more than luck explains?"

```mermaid
flowchart LR
    ch[Change to index, prompt<br/>or model] --> r["Each case run N times"] --> g[Graders] --> pr[Pass rates] --> b{"Compare to<br/>reference baseline"} --> v["Pass, block, inconclusive<br/>or setup error"]
```

| You know | Here | What differs |
|---|---|---|
| Test set | [Held-out set](03-vocabulary.md), run before a release | Daily changes are gated on the dev set. |
| Metric such as accuracy | Pass rate per case, over repeated runs | The same input can pass on one run and fail on the next. |
| Permutation test | [Noise band](03-vocabulary.md), shuffled within each case | It covers randomness between runs, not inputs you did not include. |
| Model in production | [Reference baseline](07-gate.md#compare-with-a-fixed-reference) | It moves only on purpose, in a reviewed pull request. |
| Retrieval quality versus answer quality | Grade retrieval separately from [groundedness](06-criteria.md#groundedness) | An answer can be grounded and still wrong. |

Where the guide stops:

- **No retrieval metrics.** Recall@k, MRR and nDCG are not covered. See [further reading](10-sources.md#agents-retrieval-robustness-and-safety).
- **No gate on raw numbers.** Latency and cost are [recorded and reported](06-criteria.md#cost-and-latency), not gated ([open question 10](09-roadmap.md#open-questions)). You can gate a [pass rule per case](07-gate.md#metrics-that-are-not-pass-rates), such as "at most 4 model calls".
- **No serving or operations.** Load testing, rollout and production monitoring are not covered.
- **No tool to install yet.** See the [roadmap](09-roadmap.md).

Then read [step 6, the gate](07-gate.md).
