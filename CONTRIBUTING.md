# Contributing to Trust but Eval

Thank you for helping. This project is maintained by two people, and contributions are welcome at every phase, including now, before the harness exists (the only code so far is in [`scripts/`](scripts/)). For ideas on what to contribute, see the [Contributing section of the README](README.md#contributing).

Questions and early ideas go in [Discussions](https://github.com/Oscarlino/trust-but-eval/discussions). Concrete problems and proposals go in [Issues](https://github.com/Oscarlino/trust-but-eval/issues).

## Your first pull request

1. Fork the repository and create a branch from `main`.
2. Make one change per pull request.
3. Run the checks that CI runs, from the repository root:

   ```bash
   python3 .github/check_links.py
   python3 scripts/gate_numbers.py
   ```

4. Open the pull request and fill in the template.

For a small edit, you can also use the pencil button on GitHub, which creates the fork and branch for you.

## When is a contribution done?

| Contribution | Done when |
|---|---|
| Challenge to the guide | It names the page and section, and says what is wrong and why |
| Failure story | It says what the system was meant to do, how it was tested and what failed in use, with nothing confidential |
| Quality criterion | All six fields are filled in |
| Source verification | You opened the source and reported whether it says what the text claims, quoting or locating the passage |
| Pull request | The checks pass and every box in the template that applies is ticked |

## How changes are reviewed

We apply to this guide the same rule the guide recommends: changes that affect results get a second pair of eyes.

**Method changes need a pull request approved by the other maintainer.** A method change is anything that changes what the guide tells a reader to do or how to judge quality, for example:

- a definition in the vocabulary;
- a step in the methodology;
- a quality criterion, its measurement, its examples or its pitfall;
- a gate rule or threshold advice;
- the architecture or the roadmap.

**Small fixes can go directly to `main`.** This covers typos, broken links, formatting and wording that does not change meaning. If you are unsure whether a change is small, open a pull request.

External contributors always open a pull request. One maintainer reviews it; for a method change, both maintainers agree before it is merged.

## How sources are verified

- **No invented numbers.** Do not add statistics, benchmark scores or claims about model behaviour without a source.
- When you reference a paper, public benchmark or other external source, link it and mark it *to verify*.
- A source stays *to verify* until the maintainer who did not add it has checked that it exists and says what the text claims. Anyone can help by reporting what they found. Only then is the *to verify* mark removed.
- Never quote figures from memory, even if you are confident.

## Ground rules for content

- **Stay vendor-neutral.** Vendor-specific examples are welcome only when clearly marked as illustrative, with a neutral version alongside.
- **Write for the reader in the [Who this is for](README.md#who-this-is-for) section.** Short sentences, concrete examples, every term explained on first use.
- **Use the guide's own vocabulary.** If a word is defined in [Core vocabulary](docs/vocabulary.md), use it with that meaning. If you need a new term, add it there first.
- **Propose new quality criteria with the same six fields** as the catalogue: name, what it measures, how to measure it, a pass example, a fail example, the common pitfall.
- **Open an issue before a large change**, so we can agree on direction first.

## Licence

By contributing, you agree that your contribution is released under the [MIT Licence](LICENSE) that covers this repository.
