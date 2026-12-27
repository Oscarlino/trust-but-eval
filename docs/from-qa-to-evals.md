[Back to the README](../README.md)

# From QA to evals

If you come from software testing, start here. In classic QA you ask "did it pass?". With a model or an agent you ask "how often does it pass, and is the change bigger than the noise?"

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
| CI gate | Gate that allows for the noise band | A small score movement may be noise, and sometimes there is not enough evidence to decide ([verdicts](methodology.md#verdicts-and-waivers)). [AgentAssay](https://arxiv.org/abs/2603.02601) (*to verify*) also proposes an "inconclusive" verdict. |
| Code coverage | Coverage of topics, tools and edge cases by your dataset | A prompt or a model has no lines of code to cover. |

Where the analogy stops working:

- **The grader can be non-deterministic too.** An LLM judge is a test that you also have to test.
- **Asserting the exact path is brittle.** An agent can reach a correct result through a different sequence of tool calls. Grade the result, and check specific tool calls only where they matter, such as safety.
