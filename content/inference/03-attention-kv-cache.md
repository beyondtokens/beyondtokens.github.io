---
title: Attention and the KV cache at inference time
description: The exact KV cache formula, what grouped-query attention does to it, how paged allocation fixes fragmentation, and why your context window is really a memory budget.
slug: attention-and-kv-cache
order: 3
video: U1IpGR69HLY
duration: 12:56
duration_min: 13
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 03 · Memory
lede: The KV cache is the single most important data structure in LLM serving. It is why generation is fast, why concurrency is limited, and why almost every optimisation you have read about exists.
tags: kv cache, attention, gqa, pagedattention, context window
---

## What attention needs at each step

To produce token *n*, attention needs a query vector for that token and the key and value vectors of every token before it. The query is new. The keys and values are not — they were computed when each earlier token was processed, and they never change.

So an engine has two choices:

- **Recompute** the keys and values for the whole prefix at every step. Cost per step grows with sequence length, total cost grows quadratically, and a 2,000-token answer becomes thousands of times more expensive than necessary.
- **Cache** them. Cost per step becomes constant, and total cost becomes linear in sequence length.

Every production engine caches. The cache is what "KV cache" means, and it is why the first token costs more compute than the rest.

## The formula

For a model with `L` layers, `H_kv` key/value heads, head dimension `d`, and `b` bytes per element:

```text
KV bytes per token  =  2 × L × H_kv × d × b
```

The `2` is for both keys and values. This number is per token — multiply by context length for a single sequence, and by concurrency for the card.

For Llama-3-8B in fp16: 32 layers, 8 KV heads (grouped-query attention), head dim 128, 2 bytes.

```text
2 × 32 × 8 × 128 × 2  =  131,072 bytes  =  128 KiB per token
```

A 10,000-token conversation holds 1.25 GB of cache for one user. Multiply by 50 concurrent users and it is 62 GB — more than the model's own weights.

| Model class | KV per token (fp16) | 8k context | 32k context |
|---|---|---|---|
| 8B, GQA, 32 layers | 128 KiB | 1.0 GB | 4.0 GB |
| 70B, GQA, 80 layers | 320 KiB | 2.5 GB | 10.0 GB |
| 8B, full MHA, 32 layers | 512 KiB | 4.0 GB | 16.0 GB |

## Grouped-query attention is a memory technology

Attention with `H_q` query heads and `H_kv` = `H_q` key/value heads is multi-head attention, and its cache is enormous. Grouped-query attention keeps all the query heads but shares a smaller number of key/value heads among them.

Llama-3-8B has 32 query heads and 8 KV heads. That is a **4× reduction in cache size** for a small quality cost — the single highest-leverage change in modern transformer design for serving. Multi-query attention goes further (one KV head), and latent-attention schemes compress the cache into a low-rank vector rather than storing per-head keys and values at all.

When you compare two models of the same size, compare their `H_kv` and layer count. A model with a quarter of the cache is four times cheaper to serve at the same context length, and almost nobody puts that in the marketing table.

## Paged allocation: the fix for fragmentation

The naive approach reserves a contiguous block of memory for the maximum context length of each sequence at admission time. Two problems follow immediately:

- A request that uses 900 tokens still reserves 8,000 — up to 90% of the reservation is dead weight.
- Sequences grow, so allocators over-provision, and reserved-but-unused memory accumulates into fragmentation that cannot be handed to a new request.

Paged attention borrows virtual memory from operating systems. The cache is split into fixed-size blocks (commonly 16 tokens). Each sequence gets a block table mapping its logical positions to physical blocks, which need not be contiguous. Blocks are allocated as tokens arrive and can be freed the moment a sequence finishes.

The reported effect in the vLLM paper is stark: naive allocators waste 60–80% of KV memory, while paged allocation wastes under 4%. In practice this is the difference between serving 12 users and 60 on the same card.

The block table also unlocks two things that would otherwise be hard:

- **Prefix sharing.** Two requests with the same system prompt can point at the same physical blocks, copy-on-write when they diverge. Agent workloads with a 3,000-token tool schema get a large, free win.
- **Recomputation instead of eviction.** Under memory pressure, a sequence's blocks can be dropped and rebuilt later rather than failing the request.

## Quantizing and evicting

Two more levers, both with trade-offs worth understanding before you enable them:

| Technique | What it saves | What it costs |
|---|---|---|
| **FP8 KV cache** | half the bytes, ~2× concurrency | small quality drift, kernel support required |
| **Sliding window** | caps memory at window size | model forgets beyond the window |
| **Eviction / attention sinks** | keeps recent + a few early tokens | retrieval-style recall degrades unpredictably |
| **Prefix caching** | avoids recompute of shared prefixes | hit rate depends entirely on your workload |

FP8 KV is now a reasonable default on Hopper and newer hardware. Eviction policies are the risky one: they look free in a benchmark and fail on the query that needed page 3 of a 40-page document.

:::note The question to ask about any context-length claim
"128k context" is a capability, not a capacity. Ask what concurrency is achievable at 128k context, on what hardware, at what latency. For most deployments the honest answer is a single-digit number of simultaneous users, and the pricing reflects that.
:::

## What to remember

- Cache size per token = `2 × layers × kv_heads × head_dim × bytes`.
- GQA cuts the cache by the ratio of query heads to KV heads — often 4–8×.
- Paged allocation removes most fragmentation and enables prefix sharing.
- Context window is a memory budget divided by concurrency, not a free product feature.
