# Trust but Eval

[![checks](https://github.com/Oscarlino/trust-but-eval/actions/workflows/checks.yml/badge.svg)](https://github.com/Oscarlino/trust-but-eval/actions/workflows/checks.yml)
![guide: ready](https://img.shields.io/badge/guide-ready-brightgreen)

**Know whether your AI system is good, and whether your next change makes it worse.**

A practical, vendor-neutral guide to testing LLM models and deployed agents, built on ideas borrowed from software testing.

> **Status:** Phase 1 of 3. This is a written guide; there is nothing to install yet. A small runnable harness comes next. See the [roadmap](docs/08-roadmap.md).

## The problem

Say you ask your support bot "How long is the warranty?" and it answers correctly. You ship it!

Run the same question five times and it might be right only three times: because it is non-deterministic, a language model can give a different answer to the same input. Once you edit a prompt, one good answer cannot tell you whether you helped or got lucky.

An **evaluation** (or **eval**) replaces "it looked fine" with a repeatable check: a fixed list of test cases, a clear rule for passing each one, and several runs instead of one.

## Try it on your own system

All you need is a text file and the system you already have:

1. Write one sentence saying what your system should do, and what it should refuse.
2. Write ten real inputs. For each, write what a passing answer must contain. Short of inputs? [Draft them with a model](docs/04-generate-inputs.md).
3. Run each input five times and count the passes.
4. Look at any case that passes only sometimes. A single manual test could have missed it.
5. Change one thing, repeat, and compare case by case.

Ten cases are enough to learn the habit, not to justify a release. The [methodology](docs/03-methodology.md#2-build-the-dataset) explains how to grow from there.

## What it is and is not

| It helps you | It does not |
|---|---|
| Test an LLM model or agent on your own task | Train or fine-tune models |
| Measure pass rates over repeated runs | Give you a tool to install yet |
| Block a change that makes pass rates worse | Gate on numbers such as latency, cost or recall@k |
| Check answers, tool calls, safety and more ([seven criteria](docs/05-criteria.md)) | Monitor a system in production |
| Bound a risk you have tested | Prove that a system is safe |

Working on retrieval or model deployment? [This page](docs/01-one-good-result-is-not-proof.md#if-you-build-retrieval-or-deploy-models) says what applies to you.

## How it works

```mermaid
flowchart TB
    A(["1. Define task and criteria"]) --> B["2. Build dataset"]
    B --> C["3. Choose graders"]
    C --> D["4. Run baseline several times"]
    D --> E["5. Iterate"]
    E --> F{"6. Gate"}
    F -- "pass, block or setup error" --> E
    F -- "inconclusive: a person decides" --> E
    F -. "new model failure becomes a case" .-> B

    classDef step fill:#eef2ff,stroke:#6366f1,stroke-width:1.5px,color:#1e1b4b
    classDef gate fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#451a03
    class A,B,C,D,E step
    class F gate
```

The [methodology](docs/03-methodology.md) covers each step, and ends each one with something you can show a reviewer.

## Who this is for

You don't need any background in evaluation. Start with the row closest to your work.

| You are | Your question | Start with |
|---|---|---|
| **AI engineer** | How do I test what I built? | [Methodology](docs/03-methodology.md) |
| **RAG or model deployment engineer** | How can this help my work, and where does it stop? | [If you build retrieval or deploy models](docs/01-one-good-result-is-not-proof.md#if-you-build-retrieval-or-deploy-models) |
| **QA or software engineer** | How does this differ from the testing I know? | [If you test software](docs/01-one-good-result-is-not-proof.md#if-you-test-software) |
| **Product manager or domain expert** | How do I describe what "good" looks like? | [Define the task and success criteria](docs/03-methodology.md#1-define-the-task-and-success-criteria), then the [criteria catalogue](docs/05-criteria.md) |
| **Tech lead** | How do we catch a worse version before we ship it? | [Gate changes on results](docs/06-gate.md) |
| **Tool builder or contributor** | What will be built, and where can I help? | [Architecture](docs/07-architecture.md) and [roadmap](docs/08-roadmap.md) |

## Reference pages

- [Core vocabulary](docs/02-vocabulary.md): what each term means here.
- [Running example](examples/docs-helper/README.md): Docs Helper, the imaginary support agent used in every example.
- [Templates](templates/README.md): blank files to copy, such as `TASK.md` and the gate report.
- [Sources](docs/09-sources.md): annotated further reading, also as an [interactive map](https://oscarlino.github.io/trust-but-eval/docs/09bis-sources-map.html).
- [Gate figures script](scripts/gate_numbers.py): reproduces the figures in the gate rules.

## Contributing

Contributions are welcome now, before the harness exists. The most useful ones:

- **Challenge the guide.** If a definition or a step is wrong or misleading, open an issue with a concrete case.
- **Share a failure story**: a time a model or agent looked fine in testing and failed in use. Remove anything confidential.
- **Propose a quality criterion**, using the same six fields as the [catalogue](docs/05-criteria.md).
- **Point out jargon** that is not explained.

Read [CONTRIBUTING.md](CONTRIBUTING.md) before you open a pull request.

## Licence

[MIT Licence](LICENSE), for this guide and any code added later.
