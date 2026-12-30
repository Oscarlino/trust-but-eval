# Trust but Eval

**Know whether your AI system is good, and whether your next change makes it worse.**

A practical, vendor-neutral guide to testing LLM models and agents, built on ideas borrowed from software testing.

> **Status:** Phase 1 of 3. This is a written guide; there is nothing to install yet. The only code is [a script](scripts/gate_numbers.py) in `scripts/` that reproduces the gate figures. A small runnable harness comes next. See the [roadmap](docs/roadmap.md).

## The problem

You ask your support bot "How long is the warranty?" and it answers correctly. You ship it.

Run the same question five times and it might be right only three times. Nothing changed between runs: a language model can give a different answer to the same input. One good answer proves little, and after you edit a prompt, one good answer cannot tell you whether you helped or got lucky.

An **evaluation** (or **eval**) replaces "it looked fine" with a repeatable check: a fixed list of test cases, a clear rule for passing each one, and several runs instead of one.

## Try it on your own system

You can start before the harness exists, with a text file and the system you already have:

1. Write one sentence saying what your system should do, and what it should refuse.
2. Write ten real inputs. For each, write what a passing answer must contain.
3. Run each input five times and count the passes.
4. Look at any case that passes only sometimes. A single manual test could have missed it.
5. Change one thing, repeat, and compare case by case.

Ten cases are enough to learn the habit, not to justify a release. The [methodology](docs/methodology.md#2-build-the-dataset) explains how to grow from there.

## What it is and is not

| It helps you | It does not |
|---|---|
| Test an LLM model or agent on your own task | Train or fine-tune models |
| Measure pass rates over repeated runs | Give you a tool to install yet |
| Block a change that makes pass rates worse | Gate on numbers such as latency, cost or recall@k |
| Check answers, tool calls, safety and more ([seven criteria](docs/criteria.md)) | Monitor a system in production |
| Bound a risk you have tested | Prove that a system is safe |

Working on retrieval or model deployment? [This page](docs/rag-and-deployment.md) says what applies to you.

## How it works

```mermaid
flowchart LR
    A[1. Define task<br/>and criteria] --> B[2. Build dataset] --> C[3. Choose graders] --> D[4. Run baseline<br/>several times]
    D --> E[5. Iterate] --> F{6. Gate}
    F -- block or setup error --> E
    F -- pass --> E
    F -- inconclusive: a person decides --> E
    F -. new model failure becomes a case .-> B
```

| Step | Question it answers |
|---|---|
| 1. Define task and criteria | What does "good" mean for us? |
| 2. Build dataset | What really goes wrong, and which situations must it handle? |
| 3. Choose graders | Who or what decides if an answer passes: code, another model or a person? |
| 4. Run baseline | How good is it today, and how much does the score move by itself? |
| 5. Iterate | Did this one change really help? |
| 6. Gate | Is this change safe to ship? |

The [methodology](docs/methodology.md) covers each step in detail.

## Who this is for

Find the row closest to your profession and experience. The detailed pages assume no background in evaluation.

| Your profession | Experience you bring | Your question | Start with |
|---|---|---|---|
| **AI engineer** | Building with LLMs | How do I test what I built? | [Methodology](docs/methodology.md) |
| **RAG or model deployment engineer** | Retrieval, serving, ML metrics | What can this do for my work, and what not? | [From ML engineering to evals](docs/rag-and-deployment.md) |
| **QA or software engineer** | Software testing | How does this differ from the testing I know? | [From QA to evals](docs/from-qa-to-evals.md) |
| **Product manager or domain expert** | Your product and its sector | How do I say what "good" means? | [Define the task and success criteria](docs/methodology.md#1-define-the-task-and-success-criteria), then the [criteria catalogue](docs/criteria.md) |
| **Tech lead** | Release decisions | How do we stop bad changes from shipping? | [Gate changes on results](docs/gate.md) |
| **Tool builder or contributor** | Developer tooling | What will be built, and where can I help? | [Architecture](docs/architecture.md) and [roadmap](docs/roadmap.md) |

## All pages

| Page | What you will find |
|---|---|
| [From ML engineering to evals](docs/rag-and-deployment.md) | ML concepts mapped to evals, for retrieval and deployment work |
| [From QA to evals](docs/from-qa-to-evals.md) | Testing concepts mapped to evals, and where the analogy breaks |
| [Core vocabulary](docs/vocabulary.md) | What each term means in this repository |
| [Running example](docs/running-example.md) | Docs Helper, the imaginary support agent used in every example |
| [Methodology](docs/methodology.md) | The six steps, each with a deliverable |
| [Gate rules](docs/gate.md) | Step 6 in full: rules, run counts, verdicts and tests of the gate |
| [Criteria catalogue](docs/criteria.md) | Seven quality criteria, each with pass and fail examples and a common pitfall |
| [Architecture](docs/architecture.md) | The design of the planned harness |
| [Roadmap](docs/roadmap.md) | The three phases and the open questions |
| [Sources](docs/sources.md) | Annotated further reading: articles, papers and tools. Also as an [interactive map](https://oscarlino.github.io/trust-but-eval/docs/sources-map.html) |
| [Gate figures script](scripts/gate_numbers.py) | Python script in `scripts/` that reproduces the figures in the gate rules |

## Contributing

Contributions are welcome now, before the harness exists. The most useful ones:

- **Challenge the guide.** If a definition or a step is wrong or misleading, open an issue and say why, ideally with a concrete case.
- **Share a failure story**: a time a model or agent looked fine in testing and failed in use. Remove anything confidential.
- **Propose a quality criterion**, using the same six fields as the [catalogue](docs/criteria.md): name, measures, how, pass, fail, pitfall.
- **Point out jargon** that is not explained.

Questions go in [Discussions](https://github.com/Oscarlino/trust-but-eval/discussions). Read [CONTRIBUTING.md](CONTRIBUTING.md) before you open a pull request. It explains the steps, how changes are reviewed and how sources are verified.

## Licence

Released under the [MIT Licence](LICENSE). This covers both this guide and any code added in later phases.
