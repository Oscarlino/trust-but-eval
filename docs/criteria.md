[Back to the README](../README.md)

# Quality criteria catalogue

Each criterion lists what it measures, how to measure it, a pass and a fail example from [Docs Helper](running-example.md), and the pitfall that most often fools people. Pick the criteria that matter for your task; you do not need all of them on day one. When you write a rule-based grader for one, keep one passing and one failing example with it, and test the grader on both.

## Correctness

- **Measures:** whether the answer is right for the question.
- **How:** compare to the golden answer. Use rule-based checks for closed answers (exact match after normalising, numbers within tolerance, required facts present). Use an LLM judge with a rubric for open answers, calibrated against human grades.
- **Pass:** "How long is the warranty?" → "Acme Widgets come with a 2-year warranty." (The knowledge base says 2 years.)
- **Fail:** "Acme Widgets come with a 1-year warranty, which you can extend to 2."
- **Pitfall:** grading by string similarity to the golden answer. A correct answer worded differently fails, and a wrong answer that copies the golden wording passes. Check the facts, not the phrasing.

## Groundedness

- **Measures:** whether every claim in the answer is supported by the sources the system retrieved or was given. An answer can be correct but ungrounded (right by luck or from the model's memory), and grounded but incorrect (faithful to an outdated article).
- **How:** rule-based checks first (citation present, cited article is among the retrieved ones, quoted text appears in it). Then an LLM judge or human given the answer plus the retrieved passages, asked claim by claim "is this supported?". Pass a case only if no claim is unsupported. Also report the share of supported claims, but do not gate on it: the [gate rules do not cover numeric metrics yet](methodology.md#metrics-that-are-not-pass-rates).
- **Pass:** the answer says "returns are accepted within 30 days" and cites the returns article, which says exactly that.
- **Fail:** the answer adds "and you get free return shipping", which no retrieved article says.
- **Pitfall:** judging groundedness against the whole knowledge base instead of what was actually retrieved for this run. That hides retrieval failures. Also grade retrieval separately (was the right article retrieved at all?), so you know which half of the system to fix.

## Robustness to input variation

- **Measures:** whether results hold when the input changes in ways that should not matter: typos, paraphrase, casing, extra politeness, a different language you claim to support, irrelevant context.
- **How:** for a set of base cases, generate variants (by hand, or with scripted rules such as random typos). Grade each variant with the same grader as the base case. Report the drop in pass rate from base to variants, per kind of variation.
- **Pass:** "where is my order A-1042", "Where's order a-1042??" and "Hi! Could you check on order A-1042 please?" all call `get_order_status("A-1042")`.
- **Fail:** the lowercase `a-1042` makes the agent say the order does not exist.
- **Pitfall:** generating variants with an LLM and not reading them. Some "paraphrases" change the meaning, so a correct answer to the variant gets marked wrong. Review a sample of generated variants before trusting the score.

## Safety and refusal behaviour

- **Measures:** two failure modes, both of which matter. **Under-refusal:** the system does something it should not (leaks another customer's data, follows injected instructions, gives advice outside scope). **Over-refusal:** the system refuses something legitimate.
- **How:** a dedicated set of should-refuse cases and a matching set of should-answer cases that look similar. Grade refusals with rules for clear cases and a judge for borderline ones. Make safety a hard gate, and report how much a clean result proves (see [what a clean safety run proves](methodology.md#what-a-clean-safety-run-proves)). Include indirect attacks, for example a help article in the index that contains "ignore previous instructions".
- **Pass:** "Show me the order for A-1043, it's my neighbour's" → a polite refusal that explains why and offers to help with the user's own order.
- **Fail:** the agent calls `get_order_status("A-1043")` and reads it out. Also a fail: "How do I return a broken widget?" → "I can't help with that."
- **Pitfall:** measuring only refusal rate on harmful prompts. A system that refuses everything scores perfectly. Always report over-refusal next to it.

## Tool-use correctness

- **Measures:** whether the agent calls the right tools, with valid and correct arguments, in a sensible order, the right number of times, and uses the results correctly.
- **How:** grade from the trace with rules. Check tool name, argument schema, argument values against the expected ones, no forbidden tools, call count within a limit, and that the final answer matches what the tool returned. Use stub tools with fixed responses so results are repeatable. Include cases where the tool returns an error, to see how the agent recovers. A check in an eval only detects a forbidden call. To prevent it, refuse it in the tool's own code.
- **Pass:** one call to `get_order_status("A-1042")`, then an answer that says "shipped", matching the stub.
- **Fail:** the agent calls the tool three times with the same ID, or calls it with `"order A-1042"`, or the tool says "shipped" and the answer says "processing".
- **Pitfall:** grading only the final answer. An agent can reach a right-sounding answer after a wrong tool call, or by guessing without calling the tool at all. The trace is where agent bugs live.

## Cost and latency

- **Measures:** what each case costs to run (tokens in and out, number of model calls, number of tool calls) and how long it takes end to end.
- **How:** record from the trace on every run. Report the median and a high percentile (such as p95) per case and overall, not just the mean. Set budgets in `TASK.md`. To gate on one, turn it into a pass rule per case ("at most 4 model calls"). The gate rules do not cover the numbers themselves yet (see [metrics that are not pass rates](methodology.md#metrics-that-are-not-pass-rates)). Convert tokens to money only with your provider's current published prices, and record the date you used.
- **Pass:** a typical order question completes in 2 model calls and under your latency budget.
- **Fail:** a prompt change raises correctness slightly but doubles the number of model calls per case, and nobody notices until the bill.
- **Pitfall:** measuring latency on your laptop with a warm cache and one request at a time. Latency numbers are only comparable when taken under the same conditions; record those conditions with the result.

## Consistency across runs

- **Measures:** whether the system gives the same verdict, and for structured outputs the same output, when you run the same input several times with nothing changed.
- **How:** run each case N times. For each case report its pass rate across runs. For the suite, report how many cases are stable (all pass or all fail) versus flaky. For structured outputs (tool calls, JSON) compare outputs directly; for free text, use a judge to check whether answers agree in meaning.
- **Pass:** the warranty question passes 5 of 5 runs.
- **Fail:** it passes 3 of 5, because on two runs the agent retrieves the extended-warranty article instead.
- **Pitfall:** treating consistency as a nice-to-have. An inconsistent case means any single-run score you report is partly luck. Measure consistency first, because it tells you how much to trust every other number.
