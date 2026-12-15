---
title: Prefill vs decode — the two halves of every LLM request
description: Why the first token is slow and the rest are slow for an entirely different reason, plus the latency metrics (TTFT, TPOT, goodput) that actually describe your user's experience.
slug: prefill-vs-decode-latency-throughput
order: 1
video: 8dnK5Sn0Rpo
duration: 10:42
duration_min: 11
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 01 · Mechanics
lede: One request, two workloads. Prefill saturates arithmetic units; decode starves them waiting on memory. If you measure one number called "latency" you will optimise the wrong half.
tags: prefill, decode, ttft, tpot, latency, throughput, roofline
---

## Four numbers, not one

"Latency" is useless as a single figure. A served model has at least four measurements that move independently, and product teams routinely pick the wrong one to optimise.

| Metric | What it measures | Felt by the user as |
|---|---|---|
| **TTFT** — time to first token | Queueing + prefill of the whole prompt | "did it even start?" |
| **TPOT / ITL** — time per output token | One decode step | "is it typing fast enough to read?" |
| **E2E latency** | Total wall clock for the full response | "how long do I wait?" |
| **Throughput** | Tokens per second across all requests | your GPU bill |

The relationships are simple and worth memorising:

```text
E2E  ≈  TTFT  +  (output_tokens − 1) × TPOT
goodput  =  requests that meet both your TTFT and TPOT targets, per second
```

Goodput is the metric to put on a dashboard. Throughput without a latency target measures how efficiently you can ruin the experience.

## Prefill: parallelism the GPU likes

During prefill, every prompt token is independent, so the GPU processes them as one matrix multiplication with a large batch dimension. Arithmetic intensity is high and the workload sits comfortably on the compute side of the roofline.

The cost is straightforward: FLOPs ≈ `2 × params × prompt_tokens`. For an 8B model and a 2,000-token prompt:

```text
FLOPs  = 2 × 8e9 × 2000      = 3.2e13
time   = 3.2e13 / 4e14       ≈ 80 ms     (at ~40% of H100 bf16 peak)
```

Two consequences follow. First, prompt length is a linear cost, and a 30,000-token RAG context is roughly fifteen times the prefill of a 2,000-token one. Second, a *faster* GPU genuinely helps here — prefill is the one phase that rewards FLOPS.

There is a quadratic term too, from attention over the prompt, which only becomes dominant at very long contexts. At 2k tokens it is noise; at 100k it is not.

## Decode: a bandwidth problem wearing a compute costume

Decode produces one token at a time. Each step must read the model's weights and the growing KV cache, and performs only `2 × params` FLOPs per sequence with them. The ratio of arithmetic to bytes read — arithmetic intensity — is roughly the batch size.

At batch size 1, an 8B fp16 model reads 16 GB to produce one token. On an H100 (3.35 TB/s) that is a floor of about 4.8 ms per token, or 209 tokens/s. Nothing about the tensor cores is the limit; the memory bus is.

:::note The number that decides everything
Arithmetic intensity needed to saturate an H100 in bf16 is about **295 FLOP/byte** (989 TFLOPS ÷ 3.35 TB/s). Decode has an intensity of roughly *batch size*. Below a batch of ~300, you are memory-bound and paying for compute you cannot use — which is why every serious serving engine is obsessed with batching, and why a bigger batch is nearly free throughput until the KV cache fills memory.
:::

## The queue is usually the problem

In production, the dominant term in TTFT is often not prefill at all — it is waiting for a slot. A request that arrives when all sequences are occupied sits in a queue, and the scheduler decides how long.

This creates the central tension of serving:

- **Bigger batches** → more tokens/s per GPU → lower cost per token, but each request waits longer.
- **Smaller batches** → better tail latency, but you pay for idle silicon.

There is no setting that optimises both. There is only a choice of which one your product needs, made explicit. Interactive chat wants tight TPOT and moderate batch. Offline summarisation wants maximum throughput and does not care if a job waits four seconds.

## Why published tokens/s numbers are almost meaningless

A benchmark that says "3,000 tokens/s" has told you nothing until it also tells you batch size, input length, output length, model precision, and which latency SLO was met. The same GPU can produce 200 tokens/s at batch 1 and 4,000 tokens/s at batch 256. If a vendor quotes throughput without a latency target, they are quoting their best case and your worst.

The correct comparison is a curve, not a number: for your prompt and output length distribution, plot achievable tokens/s against p95 TPOT. Every engine has that curve; the interesting question is where it sits and how sharply it falls off.

## What to remember

- TTFT is queueing plus prefill; TPOT is decode. They respond to different fixes.
- Prefill is compute-bound and scales with prompt length; decode is bandwidth-bound and scales with model size.
- Goodput — throughput under a latency SLO — is the only throughput number worth reporting.
- Published tokens/s figures are uninterpretable without batch size and latency targets.
