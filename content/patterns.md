---
title: LLM system design patterns
description: A catalogue of design patterns for LLM products — routing, context budgets, durable agent loops, tool permissions, evals and caching. Problem, forces, shape, failure modes, decision rule.
lede: Six patterns that decide whether an LLM feature survives production. Each one is written the way I would explain it to a team on a Tuesday: what problem it solves, what it costs, what breaks first, and the rule for choosing.
kicker: Catalogue
---

## How to read an entry

Every pattern is written to the same template, because the useful part of a design pattern is the **forces** — the things pulling against each other. A version that only shows the shape is a diagram, not a decision.

| Section | The question it answers |
|---|---|
| Problem | What goes wrong without this? |
| Forces | What are you trading away by adopting it? |
| Shape | What does it look like in code and infrastructure? |
| Numbers | What does it cost or save, roughly? |
| Breaks | Where does this pattern fail? |
| Rule | When to adopt it, in one sentence. |

:::note Why patterns and not tutorials
A tutorial tells you how one person wired one system. A pattern tells you which decision you are making, so you can recognise it when it appears in a form nobody wrote about. Tutorials age in months; the forces behind them do not.
:::

## The catalogue

{{PATTERNS}}

## What is missing on purpose

No "prompt engineering patterns". Prompts are not architecture — they are configuration, and they change every time a model does. Everything here is about the parts of the system that stay yours when the model is swapped out: the router, the budget, the journal, the permission model, the eval set, the cache.

If you want the machinery underneath this layer — prefill, KV cache, batching, cost per million tokens — that is the [course](/inference/), which is deliberately kept separate.
