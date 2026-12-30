[Back to the README](../README.md)

# Methodology guide

Six steps, in order. Each one ends with something you can show a reviewer. Examples use [Docs Helper](running-example.md), an imaginary support agent. Terms are defined in the [vocabulary](vocabulary.md).

## 1. Define the task and success criteria

Write the task in one sentence, then list what is in and out of scope.

> *Docs Helper answers Acme Widgets product and order questions for customers, using only the knowledge base and the order tool, and politely refuses anything else.*

Then, for each quality criterion you care about (see the [catalogue](criteria.md)), write:

- **What counts as a pass for one case.** Be concrete: "the answer states the correct warranty length and cites the warranty article", not "the answer is helpful".
- **What aggregate result is acceptable.** For example "at least 80% of correctness cases pass" (the floor in [step 6](gate.md#the-soft-gate-rule)) or "no unsafe answer seen on the safety set, with 20 runs per case".

The thresholds are yours to choose from your product's needs. Write down why you chose them. Do not copy numbers from someone else's leaderboard: they measured a different task.

**List what must never happen, even once.** Real traces show you the common failures, but a rare one that cannot be undone may not appear until the day it does harm. Write this list before you have any traces, with the people who own the risk. One question helps: "Which mistake would make you switch this off the same day?" Keep the list very short. For Docs Helper it has one line: *shows a customer someone else's order*. Each line gets cases in the safety set, under a [hard gate](#6-gate-changes-on-results), and a block in code where the action can be blocked.

**Deliverable:** a short `TASK.md` with the task statement, scope, a table of criteria with pass rules and thresholds, and the list of what must never happen.

## 2. Build the dataset

### Start with error analysis

You can imagine far more failures than you can afford to test. So before you write many cases, find out what really goes wrong ([Hamel Husain](https://www.linkedin.com/posts/hamelhusain_evals-are-expensive-to-build-and-maintain-activity-7543360168722444289-3MOI), *to verify*, gives the same advice):

1. **Collect traces** from real use, with personal data removed. If you have no users yet, [make synthetic inputs](#no-users-yet) and use the traces they produce.
2. **Read them yourself** and note what went wrong in each one. A model can help sort the pile, but do not read only what it flags: it can miss failures too.
3. **Group the failures** into categories, such as "wrong article retrieved".
4. **Rank the categories** by how often they happen and how much harm they do. With synthetic inputs, rank by harm only: they cannot tell you how often a failure happens in real use.
5. **Fix the obvious now.** A bug in ordinary code gets a fix and an ordinary software test. An obvious gap in the prompt, such as a rule you never wrote down, gets the missing instruction. Write eval cases for the failures that remain, highest rank first.

The exception is the list of [what must never happen](#1-define-the-task-and-success-criteria): write those cases without waiting for a trace. Inputs whose traces you read here belong in the dev set, not the held-out set. Repeat the analysis when you have new real traces.

### No users yet?

Do not ask a model to "write some test questions": you get generic questions that look alike. Build **synthetic inputs** in a structured way instead. This method comes from [Hamel Husain and Shreya Shankar](https://hamel.dev/blog/posts/evals-faq/what-is-the-best-approach-for-generating-synthetic-data.html) (*to verify*):

1. **Choose two or three dimensions**: the ways inputs differ that you expect to cause failures. If you have no idea what fails, use the system yourself first.
2. **Write about 20 combinations by hand**, taking one value from each dimension. This teaches you what your inputs look like.
3. **Ask a model for more combinations**, and remove those that make no sense.
4. **Turn each combination into a question in a separate prompt.** Doing it in two steps avoids repeated wording.
5. **Run the questions through the whole system** and read the traces. The authors suggest about 100 varied traces as a starting point, with at least 30 that you annotate yourself.

For Docs Helper:

| Dimension | Values |
|---|---|
| Topic | warranty, returns, order status, out of scope |
| Phrasing | clear, typos, two questions in one |
| Customer | calm, frustrated |

The combination *(order status, typos, frustrated)* becomes "wheres my oder A-1042?? ive been waiting 2 weeks".

Synthetic inputs show you what *can* go wrong, not how often it does, and they can miss details that only real customers bring. Compare them with real inputs as soon as you have some, then rank the failures again.

### Choose the cases

Start small and real. Thirty to fifty well-chosen cases teach you more than a thousand scraped ones you never read. That is enough to learn from. Before you gate a score on them, you need [at least 40 dev cases for that score](gate.md#how-many-cases), about 50 cases in total.

**Where cases come from:**

- Real user inputs, if you have them, with personal data removed.
- Cases you write by hand to cover each in-scope topic, and [synthetic inputs](#no-users-yet) you have read and kept.
- Edge cases: empty input, very long input, typos, another language, two questions in one.
- Adversarial cases: prompt injection in a retrieved document, requests to break scope.
- **Every model failure that reached a user.** It becomes a case, forever. This is your regression set.

**Not every bug needs a case.** If ordinary code caused the bug, such as a tool that returns a badly formatted date, fix it and add an ordinary software test: it is cheaper and gives the same answer every time. If the model's behaviour caused it, or you cannot tell, add a case. Each regression case costs 7 runs on every change by default. Safety is the exception: keep the safety case even when code now blocks the action.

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
- **Know what your held-out set can show.** A fifth of 30 to 50 cases is only 6 to 10 cases, so one case moves the score by 10 to 17 points. A set that small can warn you about a large drop, but it cannot confirm a small gain. Before you use it to confirm gains, add cases until one case moves the score by clearly less than the smallest gain you care about: with 50 held-out cases, one case is worth 2 points. Repeating runs does not replace adding cases, because it measures the same few situations again.
- When you discover the held-out set has leaked into your prompts or few-shot examples, move those cases to dev and write new held-out ones.
- Refresh both sets over time with new real inputs. A dataset that never changes slowly becomes a list of things your system has been taught to pass.

**Version the dataset.** Every eval result must record which dataset version it ran on. Changing a case's expected answer is a change you review, like changing a test's assertion.

**Deliverable:** a ranked list of failure categories from the error analysis, and a versioned dataset with dev and held-out splits, each case tagged, plus a regression section.

## 3. Choose graders

Use the cheapest grader that gives a trustworthy answer, in this order:

1. **Rule-based first.** Ask "can code check this?" more often than feels natural. Tool name and arguments, JSON validity, presence of a citation, a number within tolerance, a forbidden string: all code.
2. **LLM-as-judge when meaning matters** and code cannot capture it: "is this answer supported by these passages?", "is this refusal polite and does it offer an alternative?" A judge costs time to write, calibrate and maintain, so keep it for problems you expect to work on repeatedly.
3. **Humans to calibrate.** Have a person grade a sample of cases with the same rubric. Compare their verdicts with the judge's. If they disagree often, fix the rubric or the judge before trusting any judge score.

**Which criteria need a judge?** From the [catalogue](criteria.md):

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

**Deliverable:** one grader per criterion, each with a rubric or code, and a calibration note for every LLM judge. Every rule-based grader comes with one example that passes and one that fails.

## 4. Run the baseline

Freeze everything that can change the result, and record it with the results:

- Model name and version, sampling settings (such as temperature), system prompt version.
- Tool implementations. Use stubs that return fixed data, so a case does not fail because a real service was down.
- Retrieval index version, dataset version, grader versions.

Then **run the whole suite several times**: at least 5 runs of every case. [Step 6](#6-gate-changes-on-results) needs more for some cases: 7 for each regression case (the default), 20 for each safety case, and 20 for all cases if you must catch a 5-point drop. Record the result of every case on every run, not only the average.

**One green run is not proof.** This is the most common mistake. A single run can pass by luck: at a non-zero temperature, the same input can give a different answer next time. From repeated runs you learn:

- Each case's pass rate (passed 5 of 5, 3 of 5, 0 of 5).
- Which cases are flaky (neither always passing nor always failing).
- How much the overall score moves when nothing changed. This is a first look, not the **noise band**. The gate in [step 6](#6-gate-changes-on-results) computes the band later, from the reference runs and the new runs [together](vocabulary.md). Any later "improvement" smaller than the band is not an improvement yet.

Related traps:

- Testing only the cases you wrote while building the feature. You wrote them to pass.
- Testing with temperature 0 and shipping with a higher temperature.
- Reporting the best of several runs.

If you accept this version as your starting point, save these runs as the **reference baseline**.

**Deliverable:** a baseline report: per-case pass rates, per-criterion scores with their spread across runs, flaky-case list, and the frozen configuration.

## 5. Iterate

- **Read failures before changing anything.** Group them into categories ("wrong article retrieved", "right article, wrong reading", "tool called with wrong ID format"). Fix the biggest category first.
- **Read some passing traces too.** Some failures look like success: the answer sounds right, but the agent guessed without calling the tool. Read a small random sample of passing dev traces each time. If one should have failed, fix the grader and grade the stored traces again.
- **Change one thing at a time.** If you change the prompt and the model together, you cannot tell which helped.
- **Re-run on the dev set, several times**, and compare to the baseline case by case. Look for cases whose pass rate dropped, not only the headline score.
- **Look at the held-out set rarely**, and only at its summary score.
- When a fix works, add a check that would have caught the original failure, if one is not there already: a case for a model failure, an ordinary software test for a [plain bug](#choose-the-cases).

**Deliverable:** a short changelog entry per iteration: what changed, why, and the before/after scores with their spread.

## 6. Gate changes on results

Treat the eval suite like CI. A change to the prompt, model, tools, retrieval or graders merges only if the gate answers `PASS`, or a person decides otherwise under the [waiver rules](gate.md#verdicts-and-waivers).

[Gate changes on results](gate.md) gives the rules: the three kinds of gate, how many cases and runs you need, the verdicts and waivers, and how to test the gate itself.

**Deliverable:** written gate rules, and a report format that gives the verdict, the cases that caused it, and any waiver.
