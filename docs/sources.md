[Back to the README](../README.md)

# Sources and further reading

A short, annotated list. Each entry says what the source is useful for in this guide, and what to be careful about. Being listed here is not an endorsement.

Every entry is marked *to verify* until the maintainer who did not add it has checked it, as described in [CONTRIBUTING](../CONTRIBUTING.md#how-sources-are-verified). Research papers were summarised from their abstracts only, unless stated otherwise. Read the paper before you rely on a detail.

Prefer a map? Open [sources-map.html](sources-map.html) in your browser: the same sources drawn as a metro map, with a route for each common problem. GitHub shows its code rather than the page, so clone or download the repository first. This page is the reference; when you change an entry here, update the map too.

## Start here

If you read only three:

1. [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), for the overall picture.
2. [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/), for the daily practice of reading traces and iterating.
3. [A statistical approach to model evaluations](https://www.anthropic.com/research/statistical-approach-to-model-evals), for telling a real change from noise.

## Introductions and practice

- **[AI Evals Explained](https://priyankavergadia.substack.com/p/ai-evals-explained)**, Priyanka Vergadia, 2026 (*to verify*). A beginner's overview: golden datasets, code checks and LLM judges, evals on pull requests, and evals on live traffic. **Careful:** it cites no sources, so treat its numbers as the author's advice, not as evidence.
- **[Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)**, Anthropic, 2026 (*to verify*). Start from real failures, combine three kinds of graders, run several trials, and grade the outcome rather than a fixed sequence of tool calls. **Careful:** published by a model vendor.
- **[Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/)**, Hamel Husain, 2024 (*to verify*). Three levels of evaluation: assertions on every change, human and model review of traces, then A/B tests.
- **[AI Evals: Everything You Need to Know](https://hamel.dev/blog/posts/evals-faq/)**, Hamel Husain and Shreya Shankar, 2026 (*to verify*). A long FAQ that puts error analysis before infrastructure. Supports "read failures before changing anything" in [step 5](methodology.md#5-iterate). **Careful:** only partly read when this entry was written.
- **[Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)**, OpenAI documentation (*to verify*). Building a dataset from production, expert-written, edge and adversarial cases, and calibrating automated graders against people. **Careful:** published by a model vendor.

## From software testing to evals

- **[Eradicating Non-Determinism in Tests](https://martinfowler.com/articles/nonDeterminism.html)**, Martin Fowler, 2011 (*to verify*). The classic article on flaky tests: isolation, quarantine and fixing them quickly. **Careful:** it is about ordinary software, where flakiness is a defect to remove. In evals, some variation is expected and measured; see [From QA to evals](from-qa-to-evals.md).
- **[Beyond Accuracy: Behavioral Testing of NLP models with CheckList](https://arxiv.org/abs/2005.04118)**, Ribeiro et al., 2020 (*to verify*). Applies behavioural testing from software engineering to language models. Useful for finding test ideas by capability.
- **[Challenges in Testing Large Language Model Based Software](https://arxiv.org/abs/2503.00481)**, Dobslaw et al., 2025 (*to verify*). A taxonomy of test case design that separates atomic checks from aggregated ones.
- **[AgentAssay](https://arxiv.org/abs/2603.02601)**, Bhardwaj, 2026 (*to verify*). Regression testing for agents with a third verdict, "inconclusive". **Careful:** a single-author preprint that evaluates its own framework.

## Repeated runs, noise and statistics

- **[A statistical approach to model evaluations](https://www.anthropic.com/research/statistical-approach-to-model-evals)**, Anthropic, 2024, and the paper it presents, **[Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640)**, Miller, 2024 (*to verify*). Standard errors, paired comparison of two systems on the same cases, and planning how many cases you need. Relevant to the noise band in [step 4](methodology.md#4-run-the-baseline) and to [open question 3](roadmap.md#open-questions).
- **[Non-Determinism of "Deterministic" LLM Settings](https://arxiv.org/abs/2408.04667)**, Atil et al., 2024 (*to verify*). Reports that results vary between runs even when models are configured to be deterministic. A reason to repeat runs at temperature 0 too.
- **[Towards a Science of AI Agent Reliability](https://arxiv.org/abs/2602.16666)**, Rabanser et al., 2026 (*to verify*). Argues that a single success score hides problems, and measures consistency, robustness, predictability and safety separately. Close to our [criteria catalogue](criteria.md).

## LLM judges

- **[Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685)**, Zheng et al., 2023 (*to verify*). Examines where LLM judges agree with people, and their position, verbosity and self-enhancement biases. These are the risks listed in [step 3](methodology.md#3-choose-graders).
- **[Large Language Models are not Fair Evaluators](https://arxiv.org/abs/2305.17926)**, Wang et al., 2023 (*to verify*). Shows that swapping the order of two answers can change a judge's ranking, and proposes ways to reduce the effect.
- **[LLM Evaluators Recognize and Favor Their Own Generations](https://arxiv.org/abs/2404.13076)**, Panickssery et al., 2024 (*to verify*). Studies why a judge may prefer its own outputs.
- **[LLMs instead of Human Judges?](https://arxiv.org/abs/2406.18403)**, Bavaresco et al., 2024 (*to verify*). Compares LLM judges with human annotations across 20 datasets and concludes that judges should be validated against people before use.
- **[Who Validates the Validators?](https://arxiv.org/abs/2404.12272)**, Shankar et al., 2024 (*to verify*). Describes "criteria drift": grading outputs changes how people define the criteria. Expect your first rubric to change.
- **[Using LLM-as-a-Judge For Evaluation](https://hamel.dev/blog/posts/llm-judge/)**, Hamel Husain, 2024, updated 2026 (*to verify*). A practical method: one domain expert, pass/fail labels with written critiques, then adjusting the judge to match. Relevant to [open question 4](roadmap.md#open-questions). **Careful:** only partly read when this entry was written.
- **[Evaluating the Effectiveness of LLM-Evaluators](https://eugeneyan.com/writing/llm-evaluators/)**, Eugene Yan, 2024 (*to verify*). A literature review that helps you choose between direct scoring, pairwise comparison and comparison to a reference. **Careful:** only partly read when this entry was written.

## Agents, retrieval, robustness and safety

- **[τ-bench](https://arxiv.org/abs/2406.12045)**, Yao et al., 2024 (*to verify*). A benchmark of agents that use tools while talking to a simulated user, close to our [running example](running-example.md). It grades the final database state and proposes the pass^k metric.
- **[Survey on Evaluation of LLM-based Agents](https://arxiv.org/abs/2503.16416)**, Yehudai et al., 2025 (*to verify*). A map of agent benchmarks and evaluation frameworks. Use it to look things up, not as a first read.
- **[Ragas: Automated Evaluation of Retrieval Augmented Generation](https://arxiv.org/abs/2309.15217)**, Es et al., 2023 (*to verify*). Separates the quality of retrieval from the faithfulness of the answer. Relevant to [groundedness](criteria.md#groundedness).
- **[Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design](https://arxiv.org/abs/2310.11324)**, Sclar et al., 2023 (*to verify*). Shows that prompt formatting alone can move results. Relevant to [robustness](criteria.md#robustness-to-input-variation).
- **[Not what you've signed up for](https://arxiv.org/abs/2302.12173)**, Greshake et al., 2023 (*to verify*). Describes indirect prompt injection: hostile instructions placed in data the system retrieves.
- **[AgentDojo](https://arxiv.org/abs/2406.13352)**, Debenedetti et al., 2024 (*to verify*). An environment for testing prompt injection against agents that use tools. A source of ideas for safety cases.
- **[OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/)**, OWASP (*to verify*). A list of security risks to turn into adversarial cases. **Careful:** it lists risks, not ways to evaluate them.

## Tools

Listed as illustrative examples, in alphabetical order. This guide does not recommend one, and none is needed to follow it.

- **[DeepEval](https://deepeval.com/)** (*to verify*). Open-source framework (Apache 2.0) that plugs into Pytest, so it feels familiar to a software tester. Its documentation is also a useful catalogue of metrics for agents, retrieval and conversations. **Careful:** the site promotes a hosted platform, Confident AI. Most built-in metrics use an LLM judge, and the documented default pass threshold is 0.5. Calibrate the judge and choose your own threshold.
- **[Inspect](https://inspect.aisi.org.uk/)** (*to verify*). Open-source Python framework from the UK AI Security Institute and Meridian Labs. An eval is a dataset, a solver and a scorer, which makes it a useful comparison for our [architecture](architecture.md).
- **[llmci](https://pypi.org/project/llmci/)** (*to verify*). Command-line tool that compares evals with a saved baseline, with repeated samples and a significance setting. It overlaps with our planned gate. **Careful:** one maintainer and marked beta on its package page. That page does not say it reads other tools' results.
- **[Promptfoo](https://www.promptfoo.dev/docs/intro/)** (*to verify*). Open-source command-line tool and library that runs prompts, models and retrieval pipelines against test cases. **Careful:** published by a company.
- **[Ragas](https://docs.ragas.io/en/stable/)** (*to verify*). Library for LLM-based metrics and experiments, related to the Ragas paper above. **Careful:** the documentation also promotes consulting services.

## Suggest a source

Open a pull request that adds one entry with the link, the author, the year, what it helps with, any commercial interest or limit, and the *to verify* mark. Prefer the original paper or documentation to an article about it.
