[Back to the README](../README.md)

# Draft test inputs with a model

Use this page to get your first ten cases when you have few real inputs. A case is one input plus what a passing answer must contain. A model drafts, and you decide what to keep.

**Real inputs come first.** If you have some, remove personal data, use them, and draft only what is missing. Paste nothing confidential into a model you are not allowed to share it with.

A bare "write some test questions" gives generic questions that look alike. The four prompts below follow the structured method in [No users yet?](04-methodology.md#no-users-yet) instead. Replace the text in `<angle brackets>`, and use any model you like.

## 1. Choose dimensions

A dimension is one way inputs differ, such as topic or phrasing.

```text
My system should do this, and refuse this: <one sentence>
Propose three dimensions along which it is likely to fail.
For each, give three or four values and say why it matters.
Include "out of scope" as a value of one dimension.
Do not write any test inputs yet.
```

Keep two or three dimensions. Change any value that does not match what you know about your users.

## 2. Combine them

```text
My system should do this, and refuse this: <one sentence>
Dimensions and values: <your edited list>
List 20 different combinations, one value from each dimension.
Do not write any test inputs yet.
```

Remove combinations that could not happen. Keep ten that differ from each other, including at least one the system should refuse.

## 3. Write the inputs, one at a time

Start a new conversation for each combination, so that the wording does not repeat.

```text
My system should do this, and refuse this: <one sentence>
Write one message a real user might send, matching: <one combination>
Return only the message.
```

Read each one. Rewrite any that no user would type.

## 4. Write what passes

Do this part from your own documents and rules. A model that does not have them will guess, and a wrong expected answer makes a wrong test. It may help with the wording:

```text
Input: <the input>
Facts and rules that apply: <paste them from your documents>
In one to three bullets, say what a passing answer must contain.
Use only the facts and rules above. If they do not settle it, say so.
```

Check every bullet against the source before you keep it.

## What you have now

Ten cases to [run on your own system](../README.md#try-it-on-your-own-system). Mark them as synthetic. They show what *can* go wrong, not how often. Replace or add to them as real inputs arrive, and see [Choose the cases](04-methodology.md#choose-the-cases) before you rely on a score.
