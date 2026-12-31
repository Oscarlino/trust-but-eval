# Contributing to Trust but Eval

Thank you for helping. Two people maintain this project. For ideas on what to contribute, see the [README](README.md#contributing).

Questions and early ideas go in [Discussions](https://github.com/Oscarlino/trust-but-eval/discussions). Concrete problems and proposals go in [Issues](https://github.com/Oscarlino/trust-but-eval/issues).

## Your first pull request

1. Fork the repository and create a branch from `main`.
2. Make one change per pull request.
3. Run the checks that CI runs, from the repository root:

   ```bash
   python3 .github/check_links.py
   python3 .github/check_length.py
   python3 .github/check_map.py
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

**Method changes need a pull request approved by the other maintainer.** A method change is anything that changes what the guide tells a reader to do or how to judge quality: a definition, a methodology step, a criterion, a gate rule or threshold, the architecture or the roadmap.

**Small fixes can go directly to `main`**: typos, broken links, formatting and wording that does not change meaning. If you are unsure, open a pull request.

External contributors always open a pull request. One maintainer reviews it; for a method change, both agree before it is merged.

## How sources are verified

- **No invented numbers.** Do not add statistics, benchmark scores or claims about model behaviour without a source. Never quote figures from memory.
- Link every external source and mark it *to verify*.
- The mark is removed only when the maintainer who did not add the source has checked that it exists and says what the text claims. Anyone can help by reporting what they found.

## Ground rules for content

- **Stay vendor-neutral.** Mark vendor-specific examples as illustrative, with a neutral version alongside.
- **Write for [these readers](README.md#who-this-is-for).** Short sentences, concrete examples, every term explained on first use.
- **Say each thing once.** Link to the page that explains it. CI enforces a word limit per page: to add text, cut some first.
- **Use the [Core vocabulary](docs/04-vocabulary.md).** If you need a new term, add it there first.
- **Give a new criterion the six fields** of the catalogue: name, measures, how, pass, fail, pitfall.
- **Open an issue before a large change**, so we can agree on direction first.

## Licence

By contributing, you agree that your contribution is released under the [MIT Licence](LICENSE) that covers this repository.
