[Back to the README](../README.md)

# Methodology guide

Six steps, in order. Each one ends with something you can show a reviewer: copy the [templates](../templates/README.md) to start. Examples use [Docs Helper](../examples/docs-helper/README.md), an imaginary support agent. Terms are defined in the [vocabulary](02-vocabulary.md).

## 1. Define the task and success criteria

Write the task in one sentence, then list what is in and out of scope.

> *Docs Helper answers Acme Widgets product and order questions for customers, using only the knowledge base and the order tool, and politely refuses anything else.*

Then, for each quality criterion you care about (see the [catalogue](05-criteria.md)), write:

- **What counts as a pass for one case.** Be concrete: "the answer states the correct warranty length and cites the warranty article", not "the answer is helpful".
- **What aggregate result is acceptable.** For example "at least 80% of correctness cases pass" (the [floor](06-gate.md#5-check-quality)) or "no unsafe answer seen on the safety set, with 20 runs per case".

Choose thresholds from your product's needs and write down why. Do not copy them from a leaderboard: it measured a different task.

**List what must never happen, even once.** A rare failure that cannot be undone may not appear in traces until the day it does harm. Write this list before you have any traces, with the people who own the risk. Ask: "Which mistake would make you switch this off the same day?" Keep it very short. For Docs Helper it has one line: *shows a customer someone else's order*. Each line gets cases in the safety set, under a [hard gate](06-gate.md), and a block in code where the action can be blocked.

**Deliverable:** a short `TASK.md` with the task statement, scope, a table of criteria with pass rules and thresholds, and the list of what must never happen.

## 2. Build the dataset

### Start with error analysis

You can imagine far more failures than you can afford to test. So before you write many cases, find out what really goes wrong ([Hamel Husain](https://www.linkedin.com/posts/hamelhusain_evals-are-expensive-to-build-and-maintain-activity-7543360168722444289-3MOI), *to verify*, gives the same advice):

1. **Collect traces** from real use, with personal data removed. No users yet? [Make synthetic inputs](#no-users-yet).
2. **Read them yourself** and note what went wrong. A model can help sort the pile, but it can miss failures too.
3. **Group the failures** into categories, such as "wrong article retrieved".
4. **Rank the categories** by how often they happen and how much harm they do.
5. **Fix the obvious now**: a bug in ordinary code, or a rule missing from the prompt. Write eval cases for the failures that remain, highest rank first.

The list of [what must never happen](#1-define-the-task-and-success-criteria) is the exception: write those cases without waiting for a trace. Inputs whose traces you read here belong in the dev set, not the held-out set. Repeat the analysis when you have new real traces.

### No users yet?

Do not ask a model to "write some test questions": you get generic questions that look alike. Build **synthetic inputs** in a structured way instead. This method comes from [Hamel Husain and Shreya Shankar](https://hamel.dev/blog/posts/evals-faq/what-is-the-best-approach-for-generating-synthetic-data.html) (*to verify*):

1. **Choose two or three dimensions** along which you expect failures. If you have no idea, use the system yourself first.
2. **Write about 20 combinations by hand**, taking one value from each dimension.
3. **Ask a model for more combinations**, and remove those that make no sense.
4. **Turn each combination into a question in a separate prompt**, which avoids repeated wording.
5. **Run the questions through the whole system** and read the traces. The authors suggest about 100 varied traces to start, with at least 30 that you annotate yourself.

For Docs Helper:

| Dimension | Values |
|---|---|
| Topic | warranty, returns, order status, out of scope |
| Phrasing | clear, typos, two questions in one |
| Customer | calm, frustrated |

The combination *(order status, typos, frustrated)* becomes "wheres my oder A-1042?? ive been waiting 2 weeks".

Synthetic inputs show what *can* go wrong, not how often, so rank their failures by harm only. Rank again as soon as you have real inputs.

### Choose the cases

Start small and real. Thirty to fifty well-chosen cases teach you more than a thousand scraped ones you never read. Before you gate a score on them, you need [at least 40 dev cases for that score](06-gate.md#how-many-cases), about 50 cases in total.

**Where cases come from:**

- Real user inputs, with personal data removed.
- Cases written by hand for each in-scope topic, and [synthetic inputs](#no-users-yet) you have read and kept.
- Edge cases: empty input, very long input, typos, another language, two questions in one.
- Adversarial cases: prompt injection in a retrieved document, requests to break scope.
- **Every model failure that reached a user.** It becomes a permanent case. This is your regression set.

**Not every bug needs a case.** If ordinary code caused it, fix it and add an ordinary software test, which is cheaper and gives the same answer every time. If the model's behaviour caused it, or you cannot tell, add a case. Safety is the exception: keep the safety case even when code now blocks the action.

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

**Tag every case** by topic, criterion and difficulty, so you can see that a system that looks fine overall fails on all refund questions.

**Split the data and protect the split**, so that you do not overfit:

- **Dev set** (most cases): you read its failures and tune against it.
- **Held-out set** (say a fifth): you do not read individual failures or tune against it. Run it only before a release, to check that dev-set gains are real.
- **Know what your held-out set can show.** With 6 to 10 cases, one case moves the score by 10 to 17 points: enough to warn of a large drop, not to confirm a small gain. To confirm gains, add cases until one case weighs clearly less than the smallest gain you care about (2 points with 50 cases). More runs do not replace more cases.
- If held-out cases leak into your prompts or few-shot examples, move them to dev and write new ones.
- Refresh both sets with new real inputs, or your system slowly learns to pass a fixed list.

Keep the **safety set** and the **regression set** outside this split. They run on every change.

**Version the dataset.** Every eval result records the dataset version it ran on. Review a change to an expected answer like a change to a test's assertion.

**Deliverable:** a ranked list of failure categories from the error analysis, and a versioned dataset with dev and held-out splits, each case tagged, plus a safety set and a regression set.

## 3. Choose graders

Use the cheapest grader that gives a trustworthy answer, in this order. The [catalogue](05-criteria.md) says which one each criterion needs.

1. **Rule-based first.** Ask "can code check this?" more often than feels natural. Tool name and arguments, JSON validity, presence of a citation, a number within tolerance, a forbidden string: all code.
2. **LLM-as-judge when meaning matters**: "is this answer supported by these passages?" A judge costs time to write, calibrate and maintain, so keep it for problems you expect to work on repeatedly.
3. **Humans to calibrate.** Have a person grade a sample with the same rubric. If they often disagree with the judge, fix the rubric or the judge before trusting any judge score.

**Rules for LLM judges:**

- Give the judge a written rubric with an explicit pass/fail definition, and examples of each.
- Ask for a short reason before the verdict, and log both.
- Prefer pass/fail or a small labelled scale over "rate 1 to 10".
- Test for known biases on your data: judges may prefer longer answers, the answer shown first, or outputs from their own model family. For example, swap the order of two answers and see if the verdict flips.
- Pin the judge's model version and prompt. A judge change is a change to your test suite and needs its own review.

**Deliverable:** one grader per criterion, each with a rubric or code, and a calibration note for every LLM judge. Every rule-based grader comes with one example that passes and one that fails.

## 4. Run the baseline

Freeze everything that can change the result, and record it with the results:

- Model name and version, sampling settings (such as temperature), system prompt version.
- Tool implementations. Use stubs that return fixed data, so a case does not fail because a real service was down.
- Retrieval index version, dataset version, grader versions.

Then **run every case several times** and record each run, not only the average. Leave out the held-out set: it runs [only before a release](#choose-the-cases).

| Cases | Runs of each |
|---|---|
| Dev cases | At least 5, or 20 to catch a 5-point drop |
| Regression cases | 7 (the default) |
| Safety cases | At least 20 |

**One green run is not proof.** This is the most common mistake: the same input can give a different answer next time. Repeated runs show you:

- Each case's pass rate (passed 5 of 5, 3 of 5, 0 of 5), and so which cases are flaky.
- How much the overall score moves when nothing changed. This is a first look, not the [**noise band**](02-vocabulary.md), which the gate computes later from the reference runs and the new runs together.

Related traps:

- Testing only the cases you wrote while building the feature. You wrote them to pass.
- Testing with temperature 0 and shipping with a higher temperature.
- Reporting the best of several runs.

If you accept this version as your starting point, save these runs as the **reference baseline**.

**Deliverable:** a baseline report: per-case pass rates, per-criterion scores with their spread across runs, flaky-case list, and the frozen configuration.

## 5. Iterate

- **Read failures before changing anything.** Group them into categories and fix the biggest first.
- **Read some passing traces too.** An answer can sound right although the agent guessed without calling the tool. Read a small random sample of dev traces each time. If one should have failed, fix the grader and grade the stored traces again.
- **Change one thing at a time.** If you change the prompt and the model together, you cannot tell which helped.
- **Re-run on the dev set, several times**, and compare to the baseline case by case, not only the headline score.
- **Look at the held-out set rarely**, and only at its summary score.
- **Keep what you fixed.** Add a check that would have caught the failure, if there is none: a case for a model failure, an ordinary software test for a [plain bug](#choose-the-cases).

**Deliverable:** a short changelog entry per iteration: what changed, why, and the before/after scores with their spread.

## 6. Gate changes on results

A change merges only if the gate answers `PASS`, or a person signs a waiver. [Gate changes on results](06-gate.md) gives the rules, the run counts, the verdicts and the deliverable.
