---
title: About
seo_title: About BeyondTokens — LLM system design
description: Why this site exists, what it covers, and the working assumptions behind it. System design for LLM products — architecture, agents, and the numbers that decide what they cost.
lede: BeyondTokens is a working notebook for one narrow question: how do you design the system around a language model so that it survives contact with production?
kicker: About
---

## The name

Everything in this industry is priced in tokens and explained in none of them. Cost per token, tokens per second, context length, throughput — the vocabulary is token-shaped, but the decisions that decide whether a product works live one layer up: what routes a request, what owns state, what happens when a step fails, who is allowed to act.

That layer is *beyond* the token. And the domain suffix is not Slovenia — `.si` is for **superintelligence**, which is the thing everyone is supposedly building and almost nobody is designing for.

## What I work on

System design for LLM products. Concretely:

- **Architecture around the model** — routing, context budgets, caching, state, failure handling, and the eval harness that keeps all of it honest.
- **Agent systems** — durable loops, memory, tool permissions, orchestration, and what happens when a step dies halfway.
- **The closed-model APIs** — Anthropic, OpenAI, Google. Pricing structure, caching behaviour, rate limits, structured output, and the failure modes that do not appear in the docs.
- **The serving layer underneath** — enough to reason about cost and latency: prefill and decode, KV cache, batching, when self-hosting makes sense. That is the [foundations course](/inference/), kept deliberately separate from the design work.

I do not work on image, video or audio generation models. That is a different set of constraints — diffusion sampling, latent spaces, different hardware profiles — and I would rather be honest about the boundary than write confidently past it.

## What I believe about this layer

**Most LLM cost problems are context problems.** Long prompts, undisciplined retrieval, and features that quietly grew from 400 to 3,000 output tokens. The serving optimisation is usually the second thing to fix, not the first.

**Most agent problems are state problems.** Memory that is written more than it is read, identity that is shared because per-agent credentials were annoying, retries that double-charge the tool. The model is rarely the thing that broke.

**Benchmarks published without a latency target are marketing.** Throughput at batch 256 predicts nothing about a product with 20 concurrent users at 9am.

**Measurement beats argument, and it is cheap.** One week of logged prompt lengths, output lengths, latencies and retry flags settles most architecture debates. Almost nobody does it, which is why there is a consulting page on this site.

## How this site is built

Hand-written HTML generated from markdown by a small Python script — no framework, no build pipeline, no analytics beyond what the server sees. The written version of every video lives here because text is searchable, quotable, and still works when the video does not.

There are no tracking pixels and no cookie banner, which means there is no cookie banner to dismiss.

## Elsewhere

- Video: [@BeyondTokensLab on YouTube](https://www.youtube.com/@BeyondTokensLab)
- Short posts: [@BeyondTokensLab on X](https://x.com/BeyondTokensLab)
- Feed: [RSS](/rss.xml)

If you want to talk about a specific system, [work with me](/work-with-me/) — or just email **hello@beyondtokens.si**.
