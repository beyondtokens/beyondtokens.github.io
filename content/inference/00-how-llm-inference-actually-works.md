---
title: How LLM inference actually works
description: The full path from HTTP request to streamed token — tokenization, prefill, decode, the KV cache, and the two different bottlenecks that set your latency and your bill.
slug: how-llm-inference-actually-works
order: 0
video: Fjz_uErD1CA
duration: 11:08
duration_min: 11
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 00 · Foundations
lede: A request arrives, tokens come back. In between, two phases with completely different bottlenecks run in sequence, and one data structure — the KV cache — decides how many users you can serve at once.
tags: llm inference, prefill, decode, kv cache, gpu serving
---

## The one-sentence version

An LLM generates text by running the entire model once per output token, and the only reason that is affordable is that it caches the intermediate attention state from every previous token so it never has to recompute them.

Everything else in this course is a consequence of that sentence.

## The path a request takes

A request to a served model goes through more steps than most people assume, and each one has its own failure mode.

1. **Tokenize.** Text becomes integer token IDs. A short prompt is tens of tokens; a pasted document is tens of thousands. Subword tokenizers average roughly 3.5–4 characters per token in English, which is why "1,000 words" is about 1,300 tokens, not 1,000.
2. **Prefill.** All prompt tokens are pushed through the network in one batch of parallel matrix multiplications. This also writes the KV cache for every prompt token.
3. **Decode.** The model produces one token, appends it to the sequence, and runs again with a sequence length of one new token, reusing the cache. This repeats until the stop condition.
4. **Detokenize and stream.** IDs become text and go out over SSE. Streaming is not a performance trick, it is a perceived-latency trick: the user sees the first token as soon as it exists.

Steps 2 and 3 are where all the engineering lives, and they are not the same workload.

## Two phases, two bottlenecks

:::fig Prefill is one big parallel matmul. Decode is a long chain of tiny ones, each of which must read the entire model. Same GPU, opposite constraints.
<svg viewBox="0 0 720 190" role="img" aria-label="Timeline comparing prefill and decode phases">
  <line x1="70" y1="118" x2="700" y2="118" stroke="#6F6957" stroke-width="1"/>
  <rect x="70" y="86" width="74" height="32" fill="#C2452D" opacity="0.14" stroke="#C2452D"/>
  <text x="107" y="106" font-family="monospace" font-size="10" fill="#C2452D" text-anchor="middle">PREFILL</text>
  <g fill="#17150F">
    <rect x="160" y="96" width="10" height="22" opacity="0.75"/><rect x="185" y="96" width="10" height="22" opacity="0.75"/>
    <rect x="210" y="96" width="10" height="22" opacity="0.75"/><rect x="235" y="96" width="10" height="22" opacity="0.75"/>
    <rect x="260" y="96" width="10" height="22" opacity="0.75"/><rect x="285" y="96" width="10" height="22" opacity="0.75"/>
    <rect x="310" y="96" width="10" height="22" opacity="0.75"/><rect x="335" y="96" width="10" height="22" opacity="0.75"/>
    <rect x="360" y="96" width="10" height="22" opacity="0.75"/><rect x="385" y="96" width="10" height="22" opacity="0.75"/>
  </g>
  <text x="290" y="82" font-family="monospace" font-size="9" fill="#6F6957" text-anchor="middle">ONE TOKEN PER STEP — SEQUENTIAL</text>
  <line x1="70" y1="60" x2="144" y2="60" stroke="#C2452D" stroke-width="1"/>
  <text x="70" y="52" font-family="monospace" font-size="9" fill="#C2452D">TTFT</text>
  <line x1="160" y1="60" x2="395" y2="60" stroke="#6F6957" stroke-width="1" stroke-dasharray="3 3"/>
  <text x="170" y="52" font-family="monospace" font-size="9" fill="#6F6957">TPOT / INTER-TOKEN LATENCY</text>
  <text x="70" y="140" font-family="monospace" font-size="9" fill="#6F6957">COMPUTE-BOUND</text>
  <text x="160" y="140" font-family="monospace" font-size="9" fill="#6F6957">MEMORY-BANDWIDTH-BOUND</text>
  <text x="70" y="160" font-family="monospace" font-size="9" fill="#6F6957">cost scales with prompt length</text>
  <text x="160" y="160" font-family="monospace" font-size="9" fill="#6F6957">cost scales with output length</text>
</svg>
:::

**Prefill is compute-bound.** The prompt's thousands of tokens are independent, so the GPU can multiply them all at once. The GPU spends its time doing arithmetic, not waiting for memory. Long prompts cost real compute — this is why "input tokens" are cheap but not free.

**Decode is memory-bandwidth-bound.** To produce a single token, the GPU must read every model weight in the active path, plus the KV cache, and do very little arithmetic with them. On an H100 with 3.35 TB/s of memory bandwidth, an 8B model in fp16 (16 GB of weights) has a hard per-token floor of:

```text
16 GB / 3.35 TB/s  ≈  4.8 ms per token  ≈  209 tokens/s  (batch of one)
```

That is the ceiling for one sequence. Real throughput lands at 50–70% of it. Notice that this number has nothing to do with the model's theoretical TFLOPS — a faster compute unit does not help a workload whose problem is reading 16 GB of weights every 5 ms.

The fix, which is the entire subject of the batching lesson, is to make the arithmetic-per-byte ratio larger by processing several sequences at once. Decode with batch size 32 reads the weights once and uses them 32 times.

## The KV cache is the whole trick

Attention needs, for each new token, the keys and values of every token before it. Without a cache you would recompute those on every step: the cost of generating *n* tokens would be *O(n²)* attention work, and a 4,000-token answer would be slower than the model's own weights allow.

So the engine stores them. For every layer, for every previous token, it keeps a key vector and a value vector — and that storage grows linearly with context length and with concurrency. Lesson 03 does the arithmetic properly, but here is the headline: for a Llama-3-8B-class model in fp16, the KV cache is about **128 KiB per token**. An 8,000-token conversation occupies roughly 1 GB of GPU memory before the model itself is even fully resident.

:::note The trade you are actually making
Fast generation, bounded concurrency. The KV cache is why inference is fast and why your GPU runs out of memory at 40 concurrent users instead of 400. Almost every serving optimisation — paged allocation, GQA, fp8 KV, prefix sharing, sliding windows — is an attempt to make that cache smaller or better shared.
:::

## Why this matters for the products you build

Once you can separate prefill from decode, a pile of confusing production behaviour becomes ordinary:

| Symptom | Actual cause |
|---|---|
| RAG feels slow on big documents | prefill of a long retrieved context is compute-bound |
| Latency spikes at peak hours | KV cache pressure forces smaller batches or eviction |
| Streaming helps perceived speed a lot | TTFT is short, TPOT is the bottleneck |
| Cost jumped with no traffic change | output length or context length grew, not request count |
| Cheap model got slower, not faster | batching or quantization change, not the model itself |

## What to remember

- Inference is prefill then decode. They have different bottlenecks and different cost drivers.
- Decode's floor is set by memory bandwidth and model size, not by FLOPS.
- The KV cache turns *O(n²)* into *O(n)*, and it is the reason concurrency is memory-limited.
- Batched decode is the main lever that makes GPUs economic — and the main source of latency variance.

The next lesson takes the prefill/decode split apart in detail and defines the latency metrics you will use for the rest of the course.
