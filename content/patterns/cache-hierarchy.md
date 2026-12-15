---
title: Three caches, and when each one pays for itself
description: Prompt caching, exact-match result caching and semantic caching are different systems with different failure modes. Here is the key design, the hit-rate maths, and the one cache that will silently serve the wrong answer.
slug: cache-hierarchy
order: 6
kicker: Caching
lede: Caching is the only optimisation that reduces cost and latency at the same time, which is why it gets adopted too eagerly and designed too late. Prefix, result and semantic caches fail in completely different ways.
forces: hit rate, staleness, correctness, privacy, invalidation
updated: 2026-12-13
tags: prompt caching, semantic cache, cost, latency, llm architecture
---

## The problem

Three caches get called "caching" and they are not the same thing:

| Cache | Keys on | Saves | Fails by |
|---|---|---|---|
| **Prompt (prefix) cache** | exact token prefix | input cost, prefill time | a single changed byte at the top |
| **Result cache** | exact request hash | the whole call | staleness |
| **Semantic cache** | embedding similarity | the whole call | returning a confidently wrong answer |

The first is nearly free to adopt and almost always worth it. The second is a normal engineering decision. The third is a product risk with a cost saving attached, and it is the one teams adopt because the demo is impressive.

## Forces

| Force | What it pushes you toward |
|---|---|
| Hit rate | longer TTLs, looser keys, lower similarity thresholds |
| Correctness | shorter TTLs, exact keys, no semantic layer |
| Privacy | per-tenant key salting |
| Latency | cache everything, in front of everything |
| Invalidation effort | never cache anything that changes |

The central tension is the third row. A cache is a correctness decision disguised as a performance decision, and the looser the key, the more of your correctness you have handed to it.

## Shape

**1. Prefix cache — structural, adopt first.**

Put everything that never changes at the very start of the prompt, byte-identical on every call: system policy, tool schemas, few-shot examples, the static part of the instructions. Nothing dynamic — no timestamps, no user names, no request ids — above the dynamic section.

```text
[ static prefix: policy + tools + examples ]  ← cached, identical every call
[ dynamic: retrieved evidence, history, turn ] ← changes
```

Cached input typically bills at 10–50% of the normal input price depending on provider and TTL, and it removes most of the prefill time for that prefix. The failure mode is brutal and silent: one interpolated date at the top and your hit rate is zero while the code still looks correct.

**2. Result cache — for pure functions.**

Key on `(model, prompt, params, prompt_version, tenant)`. Only for requests with no conversational dependency: classification, extraction, translation of a fixed string, deterministic summaries. TTL by content volatility, not by convention — a product description cache is not the same as an FX rate cache.

**3. Semantic cache — only with a conservative threshold.**

Embed the request, look for a near neighbour, return the stored answer. It works for FAQ-shaped traffic and fails for anything with a number, a name or a date in it: "what is the refund window for order 8841" and "…for order 8842" are 0.98 similar and the answer is different.

```text
if similarity > 0.97 and intent is FAQ:
    return cached
else:
    call the model
```

If you cannot name the set of intents where semantic caching is safe, you do not have a safe semantic cache.

## Numbers

Assume 200,000 calls a month, a 4,000-token static prefix, and €3 per million input tokens.

| Configuration | Prefix hit rate | Input cost / month | p95 prefill saved |
|---|---|---|---|
| No prefix cache | — | €2,400 (prefix alone) | — |
| Prefix cache, 95% hit | 95% | ~€300 | 0.6–1.4 s |
| + result cache, 20% of calls | 95% | ~€250 | whole call on hits |
| + semantic cache, 10% more | 95% | ~€215 | whole call on hits |

The prefix cache delivers roughly 85% of the available saving for about two hours of work. The semantic layer delivers another 10% and carries all of the correctness risk. That ratio is why the ordering in this pattern is not a matter of taste.

## Where it breaks

- **Cross-tenant leakage.** A result cache keyed without the tenant will, eventually, serve one customer's data to another. This is the single most common serious bug in LLM caching, and it is not a performance bug.
- **Cache poisoning.** If retrieved or user-supplied content can influence a cached artefact, an injected instruction can be cached and served to everyone who hits that key.
- **Prompt version not in the key.** You change the system prompt, the cache still returns answers from the old one, and you spend a day debugging a "model regression" that is your own cache.
- **Hit rate that looks fine in aggregate.** A 40% overall hit rate can be 0% on the expensive long-context requests and 90% on the trivial ones. Measure hit rate per intent and per cost bucket.
- **Semantic cache on the wrong intent.** Support deflections love it; refunds, medical and legal answers must never use it. Gate by intent, not by similarity alone.

## Decision rule

**Adopt the prefix cache today, add a tenant-salted result cache for pure functions next, and treat semantic caching as a product decision that needs an intent allowlist and a sampled audit.**
