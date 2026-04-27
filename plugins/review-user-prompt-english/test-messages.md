# Test messages

Paste any of these into Claude Code after installing the plugin to verify the English reviewer is firing and rendering correctly. The expected review groups are listed under each sample — the real output should cover at least those rules (wording of headers may vary slightly).

The samples progress from tiny single-mistake checks to long messages that exercise rule grouping and repeated-mistake stacking.

## 1. Clean message (no review expected)

> Could you summarize the recent changes in this file?

Expected: no review block at all. The reviewer must be invisible on a clean pass.

## 2. Single mistake — article omission

> return correct response from this function

Expected rules: `Article with countable nouns` (the → response, correct → correct response).

## 3. Single mistake — preposition

> I depend of your review before merging.

Expected rules: `Preposition with "depend"`.

## 4. Single mistake — tense with "since"

> I'm working on this bug since Monday and still can't reproduce it.

Expected rules: `Present perfect continuous with "since"`.

## 5. Two distinct mistakes

> I don't know what is the problem with informations we receive from backend.

Expected rules: `Embedded question order`, `Uncountable nouns` (**"informations"** → **"information"**), plus likely `Article with countable nouns` for **"the backend"**.

## 6. Repeated instances of the same rule (stacking test)

> When user open app, system show list of orders. Then user tap on order and system show details.

Expected rules: `Subject-verb agreement` (one header, several stacked diffs: **"user open"** → **"the user opens"**, **"system show"** × 2 → **"the system shows"**, **"user tap"** → **"the user taps"**), and `Article with countable nouns` (multiple missing **"the"**).

This sample specifically tests that the skill groups by rule instead of repeating the same explanation per phrase.

## 7. One phrase with multiple overlapping mistakes

> Skill for sessions query support this type of requests?

Expected: either several rule headers (yes/no question form, article, modifier number, "this type of" + singular) **or** a `Multiple issues in one phrase` group with the whole-phrase before/after diff and one italic line per rule. Both formats are valid per the skill.

## 8. Medium message — mixed mistakes

> Yesterday I was trying to fix the bug but test are still failing. Can you explain me what is happening? I think problem is in the cache layer because last week we add new invalidation logic and since that tests become flaky.

Expected rules include: `Subject-verb agreement` (**"test are"** → **"tests are"**), `"explain" takes no indirect object preposition gap` or `Word order: "explain to me"` (**"explain me"** → **"explain to me"**), `Embedded question order` (**"what is happening"** is actually fine here — embedded inside a direct question — skill should NOT flag), `Article with countable nouns` (**"the problem"**), tense (**"we add"** → **"we added"**, **"tests become"** → **"tests became"**), `"since then"` vs **"since that"**.

## 9. Large message — many rules, several repetitions

> Hi team, I want to share update about our migration. Last sprint we was working on new auth service and we finish most of the endpoints. There is still two issues we need to fix: first, token refresh does not works when user have multiple tabs open, second, logout endpoint return 500 if session already expired. I depend of your review to merge this PR because it touch shared middleware and I don't want to break something for other teams. Also, I have question — do you know what is the reason we still keep old session cookie? I try to remove it last week but integration tests was failing, so I revert the change. If someone have context on this, please share. Thanks in advice.

Expected rules (at minimum): `Subject-verb agreement` (**"we was"**, **"there is still two issues"**, **"does not works"**, **"user have"**, **"it touch"**, **"someone have"**, **"tests was"**), `Past simple vs present` (**"we finish"** → **"we finished"**, **"I try"** → **"I tried"**, **"I revert"** → **"I reverted"**), `Preposition with "depend"` (**"depend of"** → **"depend on"**), `Embedded question order` (**"what is the reason"** → **"what the reason is"**), `Article with countable nouns` (**"an update"**, **"a question"**), `Fixed expression` (**"thanks in advice"** → **"thanks in advance"**), `Return value agreement` or `Article` (**"logout endpoint return 500"** — **"the logout endpoint returns"**).

This sample specifically tests rule-centric grouping: `Subject-verb agreement` should appear **once** with many stacked diffs, not repeated seven times.

## How to use these

Copy a sample into a Claude Code chat and send it. Compare the resulting block against the expected rules. If a sample produces per-phrase groups instead of rule-centric grouping, or if the same rule appears as several separate headers, the output format is not being followed — check the skill's "Output format" section for drift.
