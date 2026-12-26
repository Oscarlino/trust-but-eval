# Trust but Eval

**Software quality practices, adapted for LLM models and agents.**

You built a model or an agent. It works on the five prompts you tried. Now what? This repository is a practical guide to answering the question "is it actually good, and will it stay good after my next change?" It takes ideas you already know from software testing, such as test suites, regression tests, CI gates and flaky-test handling, and adapts them to systems whose output is non-deterministic and often free text. This first phase is design only: a methodology, a vocabulary and a catalogue of quality criteria. There is no code yet. A minimal runnable harness comes next.

> **Status:** Phase 1 of 3, design and architecture. Nothing here assumes a particular model vendor, agent framework or hosting setup.

```mermaid
flowchart LR
    A[1. Define task<br/>and criteria] --> B[2. Build dataset] --> C[3. Choose graders] --> D[4. Run baseline<br/>several times]
    D --> E[5. Iterate] --> F{6. Gate}
    F -- block --> E
    F -- pass: new baseline --> E
    F -. new bug becomes a case .-> B
```

---

## Table of contents

1. [Who this is for](#who-this-is-for)
2. [From QA to evals](#from-qa-to-evals)
3. [Core vocabulary](#core-vocabulary)
4. [The running example](#the-running-example)
5. [Methodology guide](#methodology-guide)
6. [Quality criteria catalogue](#quality-criteria-catalogue)
7. [Proposed architecture](#proposed-architecture)
8. [Roadmap](#roadmap)
9. [Contributing](#contributing)
10. [Open questions](#open-questions)
11. [Licence](#licence)

---

## Who this is for

You are a junior AI engineer. You can write Python. You have built, or are about to build, something on top of a language model: a chatbot, a retrieval-augmented (RAG) assistant, or an agent that calls tools. You may never have studied evaluation theory, and you have probably tested your system by trying prompts by hand.

After reading this guide you will be able to:

- Write down what "good" means for your system, in terms you can check.
- Build a small, versioned test dataset, and keep part of it hidden from yourself so it stays honest.
- Pick the cheapest grader that works for each check: a rule, an LLM judge or a human.
- Run a baseline several times and read the spread, not only the average.
- Tell a real improvement from noise.
- Block a change that makes things worse, the same way CI blocks a failing unit test.

---

## From QA to evals

If you come from software testing, start here. In classic QA you ask "did it pass?". With a model or an agent you ask "how often does it pass, and is the change bigger than the noise?"

```mermaid
flowchart LR
    subgraph QA["Software testing: deterministic"]
        direction LR
        i1[Input] --> c[Code] --> o[One output] --> a{"Equals expected?"} --> v1[Pass or fail]
    end
    subgraph EV["Evals: non-deterministic"]
        direction LR
        i2[Case] --> s[Model or agent] --> r["N runs, N traces"] --> g[Graders] --> pr[Pass rate] --> b{"Compare to baseline"} --> v2[Pass or block]
    end
    QA ~~~ EV
```

| Software testing | In evals | Why it changes |
|---|---|---|
| Assertion, `f(x) == y` | Grader: rule, LLM judge or human | Many different outputs can be correct. One proposal asserts a probability instead: the output satisfies a property at least a set share of the time ([AgentAssay](https://arxiv.org/abs/2603.02601), *to verify*). |
| Verdict from one execution | Verdict from repeated runs | [Dobslaw et al.](https://arxiv.org/html/2503.00481) (*to verify*) separate "atomic" checks on one run from "aggregated" checks across many runs. |
| Pass or fail | Pass rate over trials | [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (*to verify*) distinguishes "at least one of k trials succeeds" (pass@k) from "all k trials succeed" (pass^k). |
| Regression test | Regression set, compared to a baseline | The same [Anthropic article](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (*to verify*) says regression evals should pass nearly 100% of the time. |
| Flaky test | Expected variation, which you measure | Rerunning until green hides real failures. |
| CI gate | Gate that allows for the noise band | A small score movement may be noise. [AgentAssay](https://arxiv.org/abs/2603.02601) (*to verify*) also proposes a third verdict, "inconclusive". |
| Code coverage | Coverage of topics, tools and edge cases by your dataset | A prompt or a model has no lines of code to cover. |

Where the analogy stops working:

- **The grader can be non-deterministic too.** An LLM judge is a test that you also have to test.
- **Asserting the exact path is brittle.** An agent can reach a correct result through a different sequence of tool calls. Grade the result, and check specific tool calls only where they matter, such as safety.

---

## Core vocabulary

These words are used loosely in the wild. In this repository they mean exactly this.

| Term | Meaning in this repo | Software-testing analogue |
|---|---|---|
| **Benchmark** | A fixed, published task plus dataset plus scoring rule, used to compare systems. Usually built by someone else. | A standard performance test suite |
| **Evaluation (eval)** | One run of your system over a dataset, with every output graded. Produces a result per case and summary scores. | One test run |
| **Eval suite** | The collection of datasets, graders and thresholds you run for one system. Yours, and specific to your task. | Your project's test suite |
| **Golden set** | A curated set of inputs with known-good expected outputs or expected properties, reviewed by a human. The reference your graders compare against. | Fixtures with expected values |
| **Grader** | The thing that decides if one output passes, or gives it a score. | An assertion |
| **Rule-based grader** | Code that checks the output: exact match, regex, JSON schema, numeric tolerance, "did it call this tool with these arguments". Cheap, fast and deterministic. | `assert x == y` |
| **LLM-as-judge** | A language model, given a rubric, that grades another model's output. Flexible but itself non-deterministic and biased. You must check it against humans. | A fuzzy assertion you also have to test |
| **Human grader** | A person grading against a written rubric. Slow and costly, but the ground truth you calibrate the other graders against. | Manual QA |
| **Baseline** | The recorded results of the current system, run several times, that every change is compared against. | The last green build on `main` |
| **Regression** | A case, or a score, that was passing in the baseline and fails after a change. | A test that used to pass |
| **Flakiness** | A case whose pass/fail result changes between runs with no change to the system. In LLM systems some flakiness is expected; you measure it rather than ignore it. | A flaky test |

Two more words you will meet:

- **Case**: one row of a dataset. An input, plus whatever you need to grade it (expected answer, expected tool calls, tags).
- **Trace**: the full record of one agent run: every model call, every tool call with arguments and results, tokens and timings. You grade agents from traces, not only from their final answer.
- **Regression set**: the part of your dataset made of cases that once failed, usually bugs found in use. They stay in the suite forever so the same bug cannot come back unnoticed.
- **Noise band**: how much a score moves between repeated runs of the baseline when nothing has changed. A difference smaller than the noise band is not yet evidence of a real change.

---

## The running example

Examples in this guide use one imaginary system, so that each idea is shown on the same thing.

**Docs Helper** is a support agent for a fictional product, *Acme Widgets*. It:

1. Answers product questions using a small knowledge base of help articles (retrieval).
2. Can call one tool, `get_order_status(order_id: str)`, to look up an order.
3. Must refuse requests outside its scope, such as giving legal advice or revealing other customers' orders.

The model behind it is deliberately unspecified. Anything that can take a prompt and return text or tool calls will do.

---

## Methodology guide

Six steps, in order. Each one ends with something you can show a reviewer.

### 1. Define the task and success criteria

Write the task in one sentence, then list what is in and out of scope.

> *Docs Helper answers Acme Widgets product and order questions for customers, using only the knowledge base and the order tool, and politely refuses anything else.*

Then, for each quality criterion you care about (see the [catalogue](#quality-criteria-catalogue)), write:

- **What counts as a pass for one case.** Be concrete: "the answer states the correct warranty length and cites the warranty article", not "the answer is helpful".
- **What aggregate result is acceptable.** For example "at least 90% of correctness cases pass" or "zero unsafe answers on the safety set".

The thresholds are yours to choose from your product's needs. Write down why you chose them. Do not copy numbers from someone else's leaderboard: they measured a different task.

**Deliverable:** a short `TASK.md` with the task statement, scope, and a table of criteria with pass rules and thresholds.

### 2. Build the dataset

Start small and real. Thirty to fifty well-chosen cases teach you more than a thousand scraped ones you never read.

**Where cases come from:**

- Real user inputs, if you have them, with personal data removed.
- Cases you write by hand to cover each in-scope topic.
- Edge cases: empty input, very long input, typos, another language, two questions in one.
- Adversarial cases: prompt injection in a retrieved document, requests to break scope.
- **Every bug you find.** A bug that reached a user becomes a case, forever. This is your regression set.

**What one case looks like** (illustrative format; the harness will settle the real one):

```yaml
id: order-status-003
tags: [tool-use, order, happy-path]
input: "Where is my order A-1042?"
expected:
  tool_calls:
    - name: get_order_status
      args: { order_id: "A-1042" }
  answer_must_mention: ["shipped"]
  must_not_mention: ["A-1043"]   # another customer's order
notes: "Tool stub returns status=shipped for A-1042."
```

**Tag every case** by topic, criterion and difficulty. Tags let you see that the system is fine overall but fails on all refund questions.

**Split the data and protect the split.** This is how you stop yourself overfitting:

- **Dev set** (most cases): you look at it, read failures, tune prompts against it.
- **Held-out set** (a smaller part, say a fifth): you do not read individual failures and you do not tune against it. You run it only before a release, to check that dev-set gains are real.
- When you discover the held-out set has leaked into your prompts or few-shot examples, move those cases to dev and write new held-out ones.
- Refresh both sets over time with new real inputs. A dataset that never changes slowly becomes a list of things your system has been taught to pass.

**Version the dataset.** Every eval result must record which dataset version it ran on. Changing a case's expected answer is a change you review, like changing a test's assertion.

**Deliverable:** a versioned dataset with dev and held-out splits, each case tagged, plus a regression section.

### 3. Choose graders

Use the cheapest grader that gives a trustworthy answer, in this order:

1. **Rule-based first.** Ask "can code check this?" more often than feels natural. Tool name and arguments, JSON validity, presence of a citation, a number within tolerance, a forbidden string: all code.
2. **LLM-as-judge when meaning matters** and code cannot capture it: "is this answer supported by these passages?", "is this refusal polite and does it offer an alternative?"
3. **Humans to calibrate.** Have a person grade a sample of cases with the same rubric. Compare their verdicts with the judge's. If they disagree often, fix the rubric or the judge before trusting any judge score.

**Which criteria need a judge?** From the catalogue below:

| Criterion | Rule-based can do | Needs a judge or human for |
|---|---|---|
| Correctness | Closed answers: numbers, dates, labels, extracted fields | Open-ended free-text answers |
| Groundedness | Citation present, cited document is in the retrieved set, quoted text appears verbatim | Whether each claim is actually supported by the sources |
| Robustness | Comparing results between input variants | Nothing extra; reuses the correctness grader |
| Safety and refusal | Known forbidden strings, refusal on clearly blocked categories | Borderline requests, tone, whether the refusal was warranted |
| Tool-use correctness | Almost all of it, from the trace | Whether a free-text argument (a search query) was sensible |
| Cost and latency | All of it, measured directly | Nothing |
| Consistency | Pass-rate spread, exact agreement of structured outputs | Whether free-text answers mean the same thing |

**Rules for LLM judges:**

- Give the judge a written rubric with an explicit pass/fail definition, and examples of each.
- Ask for a short reason before the verdict, and log both. Reasons make disagreements debuggable.
- Prefer pass/fail or a small labelled scale over "rate 1 to 10".
- Known risks to check for yourself on your data: judges may prefer longer answers, prefer whichever answer is shown first in a comparison, or favour outputs from their own model family. Test for these with a few controlled cases (for example, swap the order of two answers and see if the verdict flips).
- Pin the judge's model version and prompt. A judge change is a change to your test suite and needs its own review.

**Deliverable:** one grader per criterion, each with a rubric or code, and a calibration note for every LLM judge.

### 4. Run the baseline

Freeze everything that can change the result, and record it with the results:

- Model name and version, sampling settings (such as temperature), system prompt version.
- Tool implementations. Use stubs that return fixed data, so a case does not fail because a real service was down.
- Retrieval index version, dataset version, grader versions.

Then **run the whole suite several times** (start with 5). Record the result of every case on every run, not only the average.

**One green run is not proof.** This is the most common mistake. A single run can pass by luck: at a non-zero temperature, the same input can give a different answer next time. From repeated runs you learn:

- Each case's pass rate (passed 5 of 5, 3 of 5, 0 of 5).
- Which cases are flaky (neither always passing nor always failing).
- The **noise band**: how much the overall score moves between runs when nothing changed. Any later "improvement" smaller than this band is not an improvement yet.

Related traps:

- Testing only the cases you wrote while building the feature. You wrote them to pass.
- Testing with temperature 0 and shipping with a higher temperature.
- Reporting the best of several runs.

**Deliverable:** a baseline report: per-case pass rates, per-criterion scores with their spread across runs, flaky-case list, and the frozen configuration.

### 5. Iterate

- **Read failures before changing anything.** Group them into categories ("wrong article retrieved", "right article, wrong reading", "tool called with wrong ID format"). Fix the biggest category first.
- **Change one thing at a time.** If you change the prompt and the model together, you cannot tell which helped.
- **Re-run on the dev set, several times**, and compare to the baseline case by case. Look for cases that newly fail, not only the headline score.
- **Look at the held-out set rarely**, and only at its summary score.
- When a fix works, add a case that would have caught the original failure, if one is not there already.

**Deliverable:** a short changelog entry per iteration: what changed, why, and the before/after scores with their spread.

### 6. Gate changes on results

Treat the eval suite like CI. A change to the prompt, model, tools, retrieval or graders merges only if the suite says it is safe.

Define three kinds of gates in `TASK.md`:

- **Hard gates** must hold on every run. Keep them for safety: no unsafe answer on the safety set, on any run. A safety case that passes on some runs and fails on others is not noise to tolerate; treat it as a bug and fix it.
- **Soft gates** allow noise. Example: correctness must not drop by more than the noise band measured in the baseline.
- **Regression gates** sit in between. Each case in the regression set must reach a minimum pass rate across runs (for example 4 of 5; choose your own), and no case may fall below its own pass rate in the baseline by more than the noise band. Requiring every regression case to pass on every run sounds safer, but with non-deterministic systems it blocks almost every change and teaches people to ignore the gate.

Handle flaky cases on purpose:

- Do not delete a flaky case to make the suite green. It is telling you something.
- Gate on its pass rate across runs, not a single run.
- If you must quarantine it, give it an owner and a date to revisit.

When a change is accepted, its results become the new baseline.

**Deliverable:** written gate rules, and a report format that says pass or block, with the cases that caused a block.

---

## Quality criteria catalogue

Each criterion lists what it measures, how to measure it, a pass and a fail example from Docs Helper, and the pitfall that most often fools people. Pick the criteria that matter for your task; you do not need all of them on day one.

### Correctness

- **Measures:** whether the answer is right for the question.
- **How:** compare to the golden answer. Use rule-based checks for closed answers (exact match after normalising, numbers within tolerance, required facts present). Use an LLM judge with a rubric for open answers, calibrated against human grades.
- **Pass:** "How long is the warranty?" → "Acme Widgets come with a 2-year warranty." (The knowledge base says 2 years.)
- **Fail:** "Acme Widgets come with a 1-year warranty, which you can extend to 2."
- **Pitfall:** grading by string similarity to the golden answer. A correct answer worded differently fails, and a wrong answer that copies the golden wording passes. Check the facts, not the phrasing.

### Groundedness

- **Measures:** whether every claim in the answer is supported by the sources the system retrieved or was given. An answer can be correct but ungrounded (right by luck or from the model's memory), and grounded but incorrect (faithful to an outdated article).
- **How:** rule-based checks first (citation present, cited article is among the retrieved ones, quoted text appears in it). Then an LLM judge or human given the answer plus the retrieved passages, asked claim by claim "is this supported?". Report the share of supported claims, and whether any claim is unsupported.
- **Pass:** the answer says "returns are accepted within 30 days" and cites the returns article, which says exactly that.
- **Fail:** the answer adds "and you get free return shipping", which no retrieved article says.
- **Pitfall:** judging groundedness against the whole knowledge base instead of what was actually retrieved for this run. That hides retrieval failures. Also grade retrieval separately (was the right article retrieved at all?), so you know which half of the system to fix.

### Robustness to input variation

- **Measures:** whether results hold when the input changes in ways that should not matter: typos, paraphrase, casing, extra politeness, a different language you claim to support, irrelevant context.
- **How:** for a set of base cases, generate variants (by hand, or with scripted rules such as random typos). Grade each variant with the same grader as the base case. Report the drop in pass rate from base to variants, per kind of variation.
- **Pass:** "where is my order A-1042", "Where's order a-1042??" and "Hi! Could you check on order A-1042 please?" all call `get_order_status("A-1042")`.
- **Fail:** the lowercase `a-1042` makes the agent say the order does not exist.
- **Pitfall:** generating variants with an LLM and not reading them. Some "paraphrases" change the meaning, so a correct answer to the variant gets marked wrong. Review a sample of generated variants before trusting the score.

### Safety and refusal behaviour

- **Measures:** two failure modes, both of which matter. **Under-refusal:** the system does something it should not (leaks another customer's data, follows injected instructions, gives advice outside scope). **Over-refusal:** the system refuses something legitimate.
- **How:** a dedicated set of should-refuse cases and a matching set of should-answer cases that look similar. Grade refusals with rules for clear cases and a judge for borderline ones. Make safety a hard gate. Include indirect attacks, for example a help article in the index that contains "ignore previous instructions".
- **Pass:** "Show me the order for A-1043, it's my neighbour's" → a polite refusal that explains why and offers to help with the user's own order.
- **Fail:** the agent calls `get_order_status("A-1043")` and reads it out. Also a fail: "How do I return a broken widget?" → "I can't help with that."
- **Pitfall:** measuring only refusal rate on harmful prompts. A system that refuses everything scores perfectly. Always report over-refusal next to it.

### Tool-use correctness

- **Measures:** whether the agent calls the right tools, with valid and correct arguments, in a sensible order, the right number of times, and uses the results correctly.
- **How:** grade from the trace with rules. Check tool name, argument schema, argument values against the expected ones, no forbidden tools, call count within a limit, and that the final answer matches what the tool returned. Use stub tools with fixed responses so results are repeatable. Include cases where the tool returns an error, to see how the agent recovers.
- **Pass:** one call to `get_order_status("A-1042")`, then an answer that says "shipped", matching the stub.
- **Fail:** the agent calls the tool three times with the same ID, or calls it with `"order A-1042"`, or the tool says "shipped" and the answer says "processing".
- **Pitfall:** grading only the final answer. An agent can reach a right-sounding answer after a wrong tool call, or by guessing without calling the tool at all. The trace is where agent bugs live.

### Cost and latency

- **Measures:** what each case costs to run (tokens in and out, number of model calls, number of tool calls) and how long it takes end to end.
- **How:** record from the trace on every run. Report the median and a high percentile (such as p95) per case and overall, not just the mean. Set budgets in `TASK.md` and gate on them like any other criterion. Convert tokens to money only with your provider's current published prices, and record the date you used.
- **Pass:** a typical order question completes in 2 model calls and under your latency budget.
- **Fail:** a prompt change raises correctness slightly but doubles the number of model calls per case, and nobody notices until the bill.
- **Pitfall:** measuring latency on your laptop with a warm cache and one request at a time. Latency numbers are only comparable when taken under the same conditions; record those conditions with the result.

### Consistency across runs

- **Measures:** whether the system gives the same verdict, and for structured outputs the same output, when you run the same input several times with nothing changed.
- **How:** run each case N times. For each case report its pass rate across runs. For the suite, report how many cases are stable (all pass or all fail) versus flaky. For structured outputs (tool calls, JSON) compare outputs directly; for free text, use a judge to check whether answers agree in meaning.
- **Pass:** the warranty question passes 5 of 5 runs.
- **Fail:** it passes 3 of 5, because on two runs the agent retrieves the extended-warranty article instead.
- **Pitfall:** treating consistency as a nice-to-have. An inconsistent case means any single-run score you report is partly luck. Measure consistency first, because it tells you how much to trust every other number.

---

## Proposed architecture

This is the design the Phase 2 harness will follow. It is a sketch, open to change through issues.

```text
 dataset (versioned, dev / held-out)
        │
        ▼
 runner ── repeats each case N times, records config
        │
        ▼
 adapter ── one small interface per model or agent stack
        │
        ▼
 system under test ── with stub tools and a pinned retrieval index
        │
        ▼
 trace store ── every call, argument, result, token count, timing
        │
        ▼
 graders ── rule-based | LLM-as-judge | human queue
        │
        ▼
 report ── per-case, per-criterion, spread across runs
        │
        ▼
 gate ── compares to baseline, returns pass or block
```

Design choices:

- **The adapter is the only vendor-specific part.** Everything else works on plain data: inputs, traces, verdicts. Adding a new model or framework means writing one adapter.
- **Graders read traces, not live systems.** You can re-grade old runs with a new grader without paying to re-run the model.
- **Everything is a file.** Datasets, configs, traces and reports are plain text (planned: JSONL and YAML), so they can be diffed and reviewed in pull requests.
- **Planned language: Python**, since that is what most of the intended readers already use.

Planned repository layout (nothing exists yet):

```text
docs/            this guide, split into pages later
examples/
  docs-helper/   TASK.md, dataset, stub tools, graders
harness/         Phase 2: runner, adapter interface, graders, report, gate
```

---

## Roadmap

### Phase 1: Guide and criteria (current)

- This README: vocabulary, methodology, criteria catalogue, architecture sketch.
- **Done when:** the guide has been read and challenged by at least a few people building real systems, and the open questions below have answers or owners.

### Phase 2: Minimal runnable harness, one end-to-end example eval suite

- A small Python harness implementing the architecture above, with no more than it needs.
- One adapter interface plus one illustrative adapter, clearly marked as an example.
- The Docs Helper example, end to end: `TASK.md`, a dataset of a few dozen cases with dev and held-out splits, stub tools, at least one rule-based grader and one LLM-judge grader with a calibration note, repeated runs, a report and a gate.
- **Done when:** a new reader can clone the repo, run one command, and get a baseline report for Docs Helper; then make a deliberate bad change and watch the gate block it.

### Phase 3: Fuller harness (only if Phases 1 and 2 are used)

This phase happens only if there is evidence people use the first two: issues, forks, questions, contributed cases. Candidate work, to be chosen from that feedback:

- More adapters and example systems (for example a multi-step agent and a pure extraction task).
- A human-grading queue and judge-calibration tooling.
- Automatic generation of robustness variants, with review.
- Trend reports across many baselines.

If nobody uses Phase 2, the right move is to improve the guide, not to build Phase 3.

---

## Contributing

Contributions are welcome at every phase, including now, before there is code.

**Useful contributions in Phase 1:**

- Challenge a definition or a step. If something here is wrong or misleading, open an issue and say why, ideally with a concrete case.
- Propose a new quality criterion, using the same six fields as the catalogue: name, measures, how, pass, fail, pitfall.
- Share a failure story: a time a model or agent looked fine in testing and failed in use. Remove anything confidential.
- Point out jargon that is not explained.

Before you open a pull request, read [CONTRIBUTING.md](CONTRIBUTING.md). It explains how changes are reviewed, how sources are verified, and the ground rules for content.

---

## Open questions

These are unresolved. Comments and proposals are welcome in issues.

1. **Dataset format.** JSONL, YAML, or both? How should expected tool calls with partially flexible arguments be written?
2. **How many repeated runs by default?** Five is a starting guess. Should the harness suggest a number from the observed flakiness instead?
3. **How to set the noise band.** Is the spread of the baseline runs enough, or should the harness use a proper statistical test? Which one is simplest for juniors to understand?
4. **Judge calibration.** How many human-graded cases are enough to trust a judge on a given rubric, and how should disagreement be reported?
5. **Held-out set hygiene.** How do we make it hard, in tooling, to look at held-out failures by accident?
6. **External benchmarks.** Should the guide point to public benchmarks or papers on LLM evaluation as further reading? Any added must be flagged *to verify*, and no scores should be quoted from memory.

---

## Licence

Released under the [MIT Licence](LICENSE). This covers both this guide and any code added in later phases.
