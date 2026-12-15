---
title: Multi-GPU inference — tensor, pipeline and expert parallelism
description: What each parallelism strategy splits, what it costs in communication, and the rules for combining them without building a cluster that talks more than it computes.
slug: multi-gpu-parallelism
order: 6
video: NREqZhzG35c
duration: 12:41
duration_min: 13
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 06 · Scaling
lede: Past one GPU, every design question becomes a communication question. The four axes of parallelism fail in different ways, and most bad clusters come from reaching for tensor parallelism when replication would do.
tags: tensor parallelism, pipeline parallelism, expert parallelism, nvlink, scaling
---

## Why one GPU stops being enough

Two reasons, and they call for different solutions:

- **The model does not fit.** A 70B model in bf16 is 140 GB; no single card holds it with room for a KV cache. You need the weights split.
- **One card cannot produce enough tokens.** You are memory-bandwidth-bound at batch 1 and need more aggregate throughput. You need more replicas, which is a different fix.

Confusing these two is the most common architectural error in LLM infrastructure. Splitting a model that already fits does not make it faster per token in the way people expect, and replicating a model that does not fit is not possible.

## Data parallelism: the default you should exhaust first

Run N independent copies of the whole model, put a load balancer in front of them. No communication between GPUs during inference, near-linear throughput scaling, and failure of one replica costs you 1/N of capacity.

The only real caveat: each replica needs the weights *and* its own KV cache, so you must size memory per replica. If one 80 GB card comfortably holds the model and expected concurrency, data parallelism is almost always the right answer, and it is what managed inference providers do underneath.

## Tensor parallelism: split every layer

TP shards each weight matrix across GPUs — attention heads in one dimension, the MLP in another. Each GPU computes partial results and they are combined with an all-reduce per layer.

The attraction: **latency per token improves**, because each GPU does less work per step. The cost: an all-reduce per layer, on every token, for the whole run.

```text
per-layer all-reduce volume ≈ 2 × hidden_dim × batch × bytes_per_element
```

For a 4,096-hidden model at batch 8 in fp16, that is roughly 130 KB per layer per step. With 32 layers and several collectives each, you are moving gigabytes per second of pure overhead — which is fine on NVLink and fatal on PCIe.

| Interconnect | Bandwidth per GPU | Verdict for TP |
|---|---|---|
| NVLink 4 (H100) | 900 GB/s | designed for this; scale to 8 GPUs in a node |
| PCIe Gen5 x16 | ~128 GB/s | TP works but loses most of the win |
| Cross-node ethernet / IB | 25–100 GB/s | do not put TP across it |

Practical rule: **TP within a node, never across nodes.** Eight GPUs on an NVLink baseboard is the sweet spot; beyond eight, communication overhead grows faster than the per-token gain.

## Pipeline parallelism: split by layer depth

PP puts layers 0–19 on GPU 0 and 20–39 on GPU 1, passing activations forward. Communication is tiny — one activation tensor per stage boundary — so it tolerates slower links across nodes.

The cost is the **pipeline bubble**: while stage 2 is busy, stage 1 is idle unless you feed it more microbatches. Bubbles are tolerable for throughput-oriented batch jobs and painful for interactive latency, because a single request's total time is the sum of all stages plus the handoffs.

Use PP when the model is too deep to fit even with TP, or when you are crossing node boundaries and need capacity rather than speed.

## Expert parallelism: the MoE case

Mixture-of-experts models activate a small subset of parameters per token. EP distributes experts across GPUs and routes tokens with an all-to-all.

This is the only strategy where a 400B-class model can be served economically, but it introduces a failure mode that the other three do not have: **load imbalance**. If routing sends 40% of tokens to two experts, those GPUs become the bottleneck while the rest idle, and your carefully computed capacity number is wrong by a large factor. Capacity planning for MoE requires measuring the actual expert-load distribution, not assuming uniform routing.

## Combining them

Real deployments stack the axes:

```text
8 nodes × 8 GPUs
├── TP = 8   (inside each node, on NVLink)
└── PP = 8   (across nodes, cheap communication)
```

Or, for a model that fits on one card but needs throughput:

```text
TP = 1, PP = 1, DP = 64
```

Four rules that hold up in practice:

1. **Exhaust DP before anything else.** It has no communication cost and the best failure properties.
2. **Use TP only when a single card cannot meet the latency target**, and keep it inside a node.
3. **Use PP when the model must span nodes.** Accept the bubble.
4. **Treat EP as a separate engineering problem** with its own load-balancing work.

:::note The number that predicts regret
Compute your aggregate interconnect bandwidth against your per-token communication volume before you rent anything. If a step's communication time exceeds its compute time, adding GPUs makes latency *worse* — the classic scaling curve that turns over and heads back down. Teams usually discover this after the invoice, not before.
:::

## What to remember

- Not fitting and not being fast enough are different problems with different fixes.
- DP first: no communication, near-linear throughput, clean failure modes.
- TP lowers per-token latency but needs NVLink; keep it within a node.
- PP moves capacity across nodes at the cost of pipeline bubbles.
- EP is the only way to serve large MoE models, and it lives or dies on routing balance.
