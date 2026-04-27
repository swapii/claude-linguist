# Claude Linguist

A Claude Code plugin marketplace with plugins for improving English, Spanish, or any of your other languages.



## Installation

In Claude Code, add this marketplace and install a plugin:

```
/plugin marketplace add swapii/claude-linguist
/plugin install review-user-prompt-english@claude-linguist
```



## Plugins

### [`review-user-prompt-english`](plugins/review-user-prompt-english)

![Demo](plugins/review-user-prompt-english/skills/review-user-prompt-english/demo.gif)

Reviews every user message for English correctness.

When Claude detects grammar, spelling, punctuation, article, preposition, tense, or word-choice mistakes, it returns a structured review that highlights each mistake, shows the corrected version, and explains the underlying rule with surrounding context.

The reviewer stays silent on a clean message — it only speaks up when there is something to learn.

The plugin is aimed at non-native English speakers who want continuous, low-friction feedback on their writing as they work with Claude.

Example review block:
````
───────── English review ─────────

#### Present perfect continuous with "since"

_for an action that started in the past and continues now, use **"have been + -ing"**, not the simple present_
```diff
- I'm working since Monday
+ I've been working since Monday
```

```diff
- she is studying Spanish since last year
+ she has been studying Spanish since last year
```

#### Preposition with "depend"

_the fixed collocation is **"depend on"** — never **"depend of"** or **"depend from"**_
```diff
- I depend of your answer
+ I depend on your answer
```

──────────────────────────────────
````
