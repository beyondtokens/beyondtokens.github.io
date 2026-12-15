---
title: GPU memory, FLOPs, and the real limits of LLM inference
description: The memory budget equation that decides how many users fit on a GPU, why TFLOPS comparisons mislead, and how to size a model to hardware without guessing.
slug: gpu-memory-flops-limits
order: 2
video: zaWCarOcM0U
duration: 12:28
duration_min: 12
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 02 · Hardware
lede: Two resources govern every inference deployment: bytes of GPU memory and bytes per second of memory bandwidth. Compute is almost never the constraint, which is why spec-sheet FLOPS comparisons predict so little.
tags: gpu memory, flops, hbm, roofline, vram, quantization
---

## The budget equation

Every serving decision starts from one inequality. Get it wrong and the deployment fails at load; get it right and the rest is tuning.

```text
weights  +  KV cache  +  activations  +  framework overhead  ≤  GPU memory
```

Most teams plan for the first term, forget the second, and are surprised by the third and fourth.

## Term 1: weights

Weights are fixed and easy to compute: parameters × bytes per parameter.

| Precision | Bytes/param | 8B model | 70B model | 405B model |
|---|---|---|---|---|
| FP32 | 4 | 32 GB | 280 GB | 1.6 TB |
| BF16 / FP16 | 2 | 16 GB | 140 GB | 810 GB |
| FP8 / INT8 | 1 | 8 GB | 70 GB | 405 GB |
| INT4 | ~0.5 | 4 GB | 35 GB | 203 GB |

The 70B row is the one that reorganises people's mental model: at bf16 it does not fit on a single 80 GB card, no matter how much you optimise the request path. That is why tensor parallelism exists, and why quantization is often a hardware decision before it is a quality decision.

## Term 2: the KV cache

This grows with context length *and* with concurrency, which makes it the term that actually runs out. The full arithmetic is in the next lesson; the working figure for a Llama-3-8B-class model in fp16 is **~128 KiB per token**.

| Context per request | KV cache per request | Requests on ~60 GB of free memory |
|---|---|---|
| 2,000 tokens | 0.25 GB | ~240 |
| 8,000 tokens | 1.0 GB | ~60 |
| 32,000 tokens | 4.0 GB | ~15 |
| 128,000 tokens | 16.0 GB | ~3 |

Note what the table says: long context is not free concurrency-wise. A product with a 128k context window and 200 concurrent users cannot be served from one GPU under any batching scheme — not because of compute, but because of the cache.

## Term 3 and 4: activations and overhead

Smaller, but they are what turns "it fits" into "it crashed at 3am":

- **Activations** scale with batch size and the largest intermediate tensor. Usually hundreds of MB at large batch.
- **CUDA context and framework** are a fixed tax of roughly 0.5–1.5 GB per process, plus workspace for kernels and graph capture.
- **Fragmentation** is the quiet one. Reservations that cannot be reused can waste 10–30% of the card; paged allocation exists to fix this.
- **Headroom.** Leave 10% unused. A GPU at 99% memory utilization has no room for a longer-than-usual request, and one such request becomes an OOM for the whole batch.

## Worked example: 8B on one 80 GB card

```text
80 GB total
−16 GB  weights (bf16)
− 1.5 GB CUDA context / workspace
− 6 GB  headroom (10%) and activations
= 56.5 GB for KV cache

56.5 GB ÷ 1.0 GB per 8k-token sequence  ≈  56 concurrent sequences
```

That is your real concurrency ceiling at 8k context, before any latency target. Serving 500 concurrent chats on this card requires either shorter contexts, a smaller cache (GQA, fp8 KV), prefix sharing, or more GPUs.

## Why FLOPs mislead

An H100 SXM does about 989 TFLOPS of dense bf16 and moves 3.35 TB/s. The ratio — around **295 FLOP per byte** — is the arithmetic intensity a workload needs before compute becomes its limit.

Decode at batch size *B* has an arithmetic intensity of roughly *B* FLOP/byte, because it reads the model once and does one token's worth of work per sequence. So:

- At batch 1, you use about 0.3% of the compute and 100% of the memory bandwidth.
- At batch 32, still memory-bound, but 32× more useful work per byte read.
- At batch ~300, you finally saturate the tensor cores — if the KV cache for 300 sequences fits, which for long contexts it usually does not.

This is why buying a GPU with more FLOPS for a decode-heavy workload changes nothing, and why a card with more bandwidth (H200 at 4.8 TB/s, or an MI300-class part) can beat it. Bandwidth is the spec that matters for generation; FLOPS matter for prefill and for training.

:::note How to read a spec sheet for inference
Rank GPUs by **memory capacity** first (does the model plus cache fit?), then **memory bandwidth** (what is the per-token floor?), then NVLink bandwidth if you need more than one GPU, and only then FLOPS. The published TFLOPS number is usually quoted with 2:4 sparsity, which most inference workloads do not use — halve it for reality.
:::

## The sizing heuristics

- **Smallest GPU that fits the model with 4× headroom** beats the biggest GPU you can afford, most of the time. Two mid-range GPUs at 60% utilization cost less than one flagship at 15%.
- **Quantize for fit, not for speed.** INT4 often buys you the ability to run a bigger model on the same card; it does not reliably raise tokens/s, because decode is bandwidth-bound and quantized kernels add dequantization work.
- **Context length is your real capacity knob.** Halving average context doubles concurrency at identical hardware cost. Most cost problems are context problems.

## What to remember

- Memory is the binding constraint: weights + KV cache + activations + overhead + headroom.
- The KV cache, not the weights, dictates concurrency at long context.
- Decode is bandwidth-bound; FLOPS are close to irrelevant unless you batch heavily.
- 295 FLOP/byte is the ridge point. Decode's intensity is roughly your batch size.
