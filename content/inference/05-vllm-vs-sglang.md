---
title: vLLM vs SGLang — what actually differs inside an inference engine
description: PagedAttention versus RadixAttention, prefix reuse, structured output, and how to choose a serving engine on evidence instead of take-home benchmarks.
slug: vllm-vs-sglang
order: 5
video: FOXI9DDWpCw
duration: 12:10
duration_min: 12
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 05 · Engines
lede: Both engines will serve your model correctly and quickly. The differences that matter are in how they reuse work across requests, and that depends on your traffic shape far more than on which one won someone's benchmark last quarter.
tags: vllm, sglang, serving engine, prefix caching, radix attention, structured output
---

## What a serving engine actually is

Between your HTTP request and the GPU there is a surprising amount of software:

- a scheduler that decides what runs in each step,
- a memory allocator for the KV cache,
- attention and matmul kernels tuned per GPU generation,
- CUDA graph capture to remove launch overhead,
- a tokenizer, a detokenizer and a sampling loop,
- prefix caching, admission control, metrics and an OpenAI-compatible API.

vLLM and SGLang are two mature implementations of that stack. Comparing them on "tokens per second" is like comparing two databases on inserts per second without saying anything about the schema. The interesting differences are structural.

## vLLM: paged memory as the organising idea

vLLM introduced PagedAttention, and the whole engine is built around block-level KV management.

- The KV cache is a pool of fixed-size blocks; sequences hold block tables rather than contiguous buffers.
- **Continuous batching** and **chunked prefill** are first-class scheduling primitives.
- **Prefix caching** is hash-based over block contents: two requests sharing an identical prefix hit the same physical blocks.
- Broad model coverage. If a new architecture ships, vLLM usually supports it within days, which matters more than it sounds when your roadmap depends on a model released last month.
- Strong ecosystem: quantization formats, speculative decoding, tensor/pipeline parallelism, and every cloud's managed deployment template.

The strength is generality plus a memory model that degrades gracefully. The weakness is that generality costs you kernel specialisation in some paths.

## SGLang: the prefix tree as the organising idea

SGLang's core idea is RadixAttention: keep every cached sequence in a radix tree keyed by token IDs, so any two requests that share a prefix — not just an aligned block — reuse each other's KV automatically.

That changes what is cheap:

- **Multi-turn chat** with a large shared system prompt reuses nearly all of it after the first turn.
- **Agent loops** that append to a growing conversation re-use the whole prior context on every step.
- **Best-of-N sampling** and beam search share the common prefix instead of duplicating it.
- **Structured output** is fast because constrained decoding runs against a compressed finite-state machine rather than walking a token trie per step.

SGLang also ships a frontend language for expressing multi-step generation programs — fork, join, select — which is genuinely different from an OpenAI-compatible endpoint and is aimed at people building agent loops rather than chat products.

## The comparison that matters

| Dimension | vLLM | SGLang |
|---|---|---|
| KV reuse unit | fixed blocks, hashed | radix tree over prefixes |
| Best-case workload | broad, mixed, OpenAI-compatible | shared-prefix heavy: agents, chat, structured output |
| Model coverage | fastest to adopt new architectures | strong, but narrower |
| Structured output | supported | a core design goal, usually faster |
| Scheduling | continuous batching + chunked prefill | continuous batching + chunked prefill |
| Ecosystem | the default everywhere | growing, excellent for programmatic generation |

Notice how much is identical. Both have continuous batching, both do chunked prefill, both run FlashAttention-class kernels, both do CUDA graphs and FP8. The real fork is **how much of your traffic shares prefixes.**

## How to choose without arguing

Replay your own traffic. Capture a day of requests — prompt lengths, output lengths, and the actual prompt text — then measure both engines against that trace at a fixed latency target. The procedure is boring and it settles the question:

1. Fix a p95 inter-token latency target your product can live with.
2. Sweep concurrency from 1 to your peak.
3. Record goodput (requests meeting the target per second) and TTFT percentiles.
4. Compare cost per million output tokens at that goodput.

Do this and one of three things happens: one engine clearly wins, they tie (pick on ecosystem), or your workload is prefix-heavy and the radix tree wins by a margin that no amount of kernel tuning closes.

:::note The hidden variable
Measure your **prefix hit rate** before choosing. If 70% of your prompt tokens are a shared system prompt and tool schema, prefix caching is worth more than every other optimisation combined — and it is worth more in SGLang than in vLLM for irregular prefixes. If your traffic is one-shot with unique prompts, neither engine's cache does anything and you should choose on model support and stability instead.
:::

## Where people get this wrong

- **Benchmarking at batch 256 and deploying at batch 4.** Throughput curves look impressive and predict nothing about a low-traffic product.
- **Comparing different quantization.** An fp8 run against an fp16 run is a comparison of precisions, not engines.
- **Ignoring the tail.** Mean latency hides the prefill stalls and preemptions that users actually complain about.
- **Switching engines to fix a cost problem** that is really a context-length problem. If average context is 30k tokens, no scheduler will save you.

## What to remember

- Both engines share the same modern machinery; the structural difference is block caching versus radix-tree prefix reuse.
- Shared prefixes — agents, chat, structured output — favour SGLang's design.
- Broad model coverage and ecosystem favour vLLM.
- Measure on a replayed trace with a latency target, or you are guessing.
