---
title: Budget the context window before the model eats it
description: An explicit token allocation for system prompt, tools, retrieval, history and output — with the drop order, the failure modes, and the arithmetic that shows why unbounded retrieval quietly doubles your bill.
slug: context-budget
order: 2
kicker: Context
lede: The context window is the only capacity in your system that grows by itself. Every feature adds a tool description, every release adds a retrieved document, and six months later the prompt is 14,000 tokens and nobody decided that.
forces: completeness, cost per call, attention quality, latency
updated: 2026-12-13
tags: context window, prompt budget, retrieval, token cost, llm architecture
---

## The problem

Context is treated as free capacity because it is not billed as a resource you provision. It is billed per token, per call, forever, and it degrades quality as it fills. The failure is silent in both directions: the invoice is bigger and the answers are slightly worse, and neither has an owner.

Three ways it goes wrong, in order of frequency:

1. **Accumulation.** Retrieval returns `top_k=20` because 20 felt generous. Each document is 700 tokens. Nothing in the code says the prompt now costs 14k tokens before the user says anything.
2. **Truncation.** The prompt silently exceeds the window, the provider truncates or the call fails, and the system prompt — the one thing that must never be dropped — is the oldest tokens, so it goes first.
3. **Attention dilution.** The answer is in the context, but it is item 19 of 20 in the middle of a 30k-token prompt. Retrieval succeeded; generation did not use it.

## Forces

| Force | What it pushes you toward |
|---|---|
| Completeness | add more context, always |
| Cost per call | add less context, always |
| Attention quality | put everything important early and short |
| Latency | fewer input tokens, less prefill |
| Engineering effort | one `top_k`, one number, done |

The reason a budget works and "be careful" does not: a budget turns an aesthetic argument into an arithmetic one. You cannot disagree with a sum.

## Shape

Allocate the window explicitly, in a single place in the code, before any retrieval runs.

```text
window: 32,000 tokens
├─ output reserve        4,000   # never negotiated, always subtracted first
├─ headroom (safety)     2,000
├─ system + policy       1,200
├─ tool schemas          3,500   # measured, not estimated
├─ retrieved evidence   14,000   # the elastic section
├─ conversation history  6,000   # the elastic section
└─ current turn          1,300
```

The rule that matters: **reserve the output first, then pin the fixed sections, then give the remainder to retrieval.** Most implementations do it backwards — fill the context with documents, then hope the model has room to answer.

Then define a drop order, so that when the budget is exceeded the system degrades predictably rather than randomly:

```text
1. oldest conversation turns       (summarise into a fixed 400-token block)
2. lowest-scoring retrieved chunks (by rerank score, not by order)
3. tool schemas not used in the last N turns
4. never: system prompt, current turn, user constraints
```

That list is the design. Without it, "context management" is whatever the framework does when it runs out.

## Numbers

Take a 32k window, an input price of €3 per million tokens, and 100,000 calls a month. The elastic sections are where the money is.

| Retrieved docs | Prompt tokens | Input cost / month | p95 TTFT (approx) |
|---|---|---|---|
| 4 × 700 | 6,000 | €1,800 | 0.9 s |
| 10 × 700 | 10,200 | €3,060 | 1.4 s |
| 20 × 700 | 17,200 | €5,160 | 2.3 s |
| 40 × 700 | 31,200 | €9,360 | 3.9 s |

The second column is the one to put in a review. Doubling `top_k` does not double quality — retrieval curves flatten long before that — and it does not just double cost, it doubles the p95 a user waits through before the first token appears.

A cheaper version of the same effect, in order of preference:

- **Rerank, then cut.** Retrieve 40, send 5. Reranking is a small model call at a fraction of the input cost it saves.
- **Chunk for the question, not the document.** 200-token semantic chunks with the parent section available on demand beat 1,000-token blocks.
- **Cache the fixed prefix.** System prompt and tool schemas are identical on every call; provider prompt caching turns that 4,700-token constant into a small fraction of its price, if the prefix is byte-identical and comes first.

## Where it breaks

- **Budgets that live in code comments.** The allocation has to be one function that everything calls, or it becomes six numbers in six files.
- **Measuring tokens with the wrong tokenizer.** Estimates from character counts are off by 20–30% on code and non-English text. Count with the model's own tokenizer, at write time, and store it.
- **Summaries that grow.** Rolling summaries that are allowed to expand defeat the budget. Pin the summary to a token count and drop detail, not length.
- **Retrieval that ignores the budget.** A retriever that returns 20 chunks because `top_k=20` will overflow a 6,000-token allocation and the caller will not notice.
- **Prompt caching broken by a timestamp.** A single dynamic token at the top of the system prompt — a date, a request id, a user name — invalidates the cache for every call and silently restores the full price.

## Decision rule

**Allocate the window in one function, reserve the output first, and give retrieval only the remainder.** If you cannot state your prompt's token composition from memory, you do not have a budget — you have a bill.
