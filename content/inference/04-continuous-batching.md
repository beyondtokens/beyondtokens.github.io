---
title: Serving many users on one GPU — how batching actually works
description: Static batching, continuous batching, prefill-decode interference and chunked prefill — the scheduler decisions that turn one GPU into a service and set your tail latency.
slug: continuous-batching-many-users
order: 4
video: TLKjzYFTIo0
duration: 12:02
duration_min: 12
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 04 · Scheduling
lede: A GPU serving one request is a toy. Everything interesting happens when requests overlap, and the scheduler that decides how is the difference between 200 and 2,000 tokens per second on the same hardware.
tags: continuous batching, scheduling, chunked prefill, goodput, paged attention
---

## Why batch at all

Decode at batch size 1 reads the entire model to produce one token. That is the definition of wasted bandwidth. If you process several sequences at once, the same weight read produces several tokens, and the arithmetic intensity — and therefore the useful work per byte — rises with the batch.

The limit is memory, not compute. From lesson 02: an 8B model on an 80 GB card leaves room for roughly 56 concurrent 8k-token sequences. Everything below is about how to use that room well.

## Static batching and its two wastes

The obvious implementation: collect N requests, pad them to the same length, run the whole batch until *every* sequence finishes.

Both halves of that are wasteful.

**Padding waste.** Sequences finish at different times. If one request in a batch of 32 finishes after 40 tokens and the rest finish after 8, the GPU has been doing nothing useful for those 32 slots for 32 tokens each.

**Head-of-line blocking.** A new request arriving one millisecond into a 30-second batch waits for the entire batch, even though there is free capacity as soon as one sequence finishes.

:::fig Static batching holds slots open until the slowest sequence ends. Continuous batching makes an admission decision every single step, so a freed slot is refilled immediately.
<svg viewBox="0 0 720 210" role="img" aria-label="Static versus continuous batching timelines">
  <text x="0" y="14" font-family="monospace" font-size="9" fill="#6F6957">STATIC</text>
  <g>
    <rect x="80" y="24" width="300" height="14" fill="#17150F" opacity=".55"/>
    <rect x="80" y="44" width="180" height="14" fill="#17150F" opacity=".55"/>
    <rect x="80" y="64" width="420" height="14" fill="#17150F" opacity=".55"/>
    <rect x="80" y="84" width="120" height="14" fill="#17150F" opacity=".55"/>
    <rect x="380" y="24" width="120" height="14" fill="#C2452D" opacity=".18"/>
    <rect x="260" y="44" width="240" height="14" fill="#C2452D" opacity=".18"/>
    <rect x="200" y="84" width="300" height="14" fill="#C2452D" opacity=".18"/>
    <text x="440" y="35" font-family="monospace" font-size="8" fill="#C2452D">WAITING</text>
    <text x="510" y="107" font-family="monospace" font-size="8" fill="#6F6957">batch ends at slowest</text>
  </g>
  <text x="0" y="130" font-family="monospace" font-size="9" fill="#6F6957">CONTINUOUS</text>
  <g>
    <rect x="80" y="140" width="300" height="14" fill="#17150F" opacity=".55"/>
    <rect x="80" y="160" width="180" height="14" fill="#17150F" opacity=".55"/>
    <rect x="80" y="180" width="420" height="14" fill="#17150F" opacity=".55"/>
    <rect x="260" y="140" width="70" height="14" fill="#2C4A5A" opacity=".65"/>
    <rect x="330" y="140" width="50" height="14" fill="#2C4A5A" opacity=".65"/>
    <rect x="500" y="140" width="120" height="14" fill="#2C4A5A" opacity=".65"/>
    <rect x="260" y="160" width="250" height="14" fill="#2C4A5A" opacity=".65"/>
    <rect x="500" y="180" width="90" height="14" fill="#2C4A5A" opacity=".65"/>
    <text x="575" y="132" font-family="monospace" font-size="8" fill="#2C4A5A">SLOTS REFILLED</text>
  </g>
</svg>
:::

## Continuous batching

Iteration-level scheduling fixes both. The scheduler makes a decision at every decode step rather than once per batch:

1. Any sequence that emitted its stop token leaves and frees its KV blocks.
2. Any queued request that fits in the free blocks is admitted and prefilled.
3. All resident sequences run one decode step together.

The batch composition changes every few milliseconds. This is what people mean by "continuous batching" (or "in-flight batching"), and it is the single most important reason modern engines are 10–20× faster than a naive loop. It is not a clever kernel; it is a scheduler sitting in the right loop.

## Prefill and decode interfere

Now a second problem. Prefill is compute-heavy and takes time proportional to prompt length. Decode steps are short. If a 30,000-token prefill is scheduled as a normal batch member, every other request in the batch waits for it — a visible stall in the middle of a stream.

You can feel this in production as **inter-token latency outliers**: smooth 30 ms gaps, then a 400 ms gap when a new user pastes a document.

**Chunked prefill** solves it by splitting long prompts into chunks (often 512–2,048 tokens) and interleaving one chunk with decode steps. Each step stays bounded, so decode latency stays flat. The cost is that the new user's TTFT rises slightly — a good trade, because it protects everyone else's stream.

| Scheduling choice | Effect on TTFT | Effect on inter-token latency |
|---|---|---|
| Prefill prioritised as a whole | low for the new user | spikes for everyone resident |
| Chunked prefill, interleaved | slightly higher | flat |
| Decode prioritised, prefill starved | very high | flat |

## When memory runs out

If a step needs more KV blocks than exist, the scheduler must do something. The options, in order of how much they hurt:

- **Preempt and recompute.** Drop a sequence's cache, re-prefill it later. Costs compute, preserves correctness.
- **Preempt and swap.** Copy blocks to host memory and back. Costs PCIe bandwidth, which is slow but predictable.
- **Reject or queue.** Honest, but the user sees an error or an unbounded wait.

This is the mechanism behind the classic production symptom "the API got slow at peak". Nothing in the model changed; the scheduler ran out of blocks and started recomputing.

## The numbers that matter

Take the 8B model on one 80 GB card, 8k context, ~56 resident sequences, 30 ms per decode step. Aggregate output throughput is bounded by:

```text
56 sequences × (1 token / 0.030 s)  ≈  1,870 tokens/s
```

That is the ceiling, and it holds only if every sequence stays resident and nothing is preempted. At 32 sequences, ~1,070 tokens/s. At batch 1, 33 tokens/s — the 209 tokens/s bandwidth ceiling divided by real-world inefficiency.

The shape of the curve is what matters: throughput rises almost linearly with batch size until memory pressure, then flattens, then degrades as preemption begins. Every engine has this knee, and finding it on your workload is a day of measurement that will beat any amount of blog-post benchmarking.

:::note The tuning question, restated
Do not ask "what batch size is best?" Ask "what p95 inter-token latency does the product need, and what batch size maximises throughput without breaching it?" The answer is a number you measure on your prompt distribution, not a default you copy from a config file.
:::

## What to remember

- Static batching wastes capacity through padding and head-of-line blocking.
- Continuous batching re-decides every step; it is the main reason modern serving is fast.
- Long prefills destroy inter-token latency for everyone else — chunk them.
- Under memory pressure the scheduler preempts, and that is what "getting slow at peak" means.
