---
title: About
seo_title: About BeyondTokens — applied LLM systems, written down
description: Why this site exists, what it covers, and the working assumptions behind it. Applied LLM systems — inference, agents, and the numbers that decide what they cost.
lede: BeyondTokens is a lab notebook for one narrow question: what actually happens when an LLM product runs, and why the numbers come out the way they do.
kicker: About
---

## The name

A token is the unit everything is priced in and almost nothing is explained in. Cost per token, tokens per second, context length, throughput — the language of the industry is tokens, but the interesting decisions live one layer down: why the token costs what it does, why the second token is fast and the first is slow, why your cache is full at 40 users.

That layer is beyond the token. That is the whole thesis, and it is why every piece of work here starts with a measurement rather than an opinion.

## What I work on

Applied AI on LLMs, from the API down:

- **Closed-model APIs** — Anthropic, OpenAI, Google. Pricing structure, caching behaviour, rate limits, structured output, and the failure modes that do not appear in the docs.
- **Serving stacks** — vLLM, SGLang, and the open-weight models you run yourself. Prefill and decode, KV cache arithmetic, batching, parallelism.
- **Agent systems** — memory, identity, orchestration, and what happens when a step fails halfway.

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
