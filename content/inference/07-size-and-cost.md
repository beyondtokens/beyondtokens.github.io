---
title: How to size and cost an LLM inference deployment
description: A six-step procedure that turns a latency target and a traffic estimate into a GPU count and a cost per million tokens — plus the hidden costs that make self-hosting lose to an API.
slug: size-and-cost-a-deployment
order: 7
video: Qjib-q36sjw
duration: 12:23
duration_min: 12
date: 2026-10-26
updated: 2026-12-13
kicker: Lesson 07 · Economics
lede: Every other lesson in this course exists to make this one possible: a defensible number for what your inference costs, derived from your workload rather than from a vendor's price list.
tags: cost per token, capacity planning, gpu cost, break-even, economics
---

## The procedure

Six steps. Do them in order; each one constrains the next.

1. **Fix the SLO.** A p95 TTFT and a p95 inter-token latency that the product actually needs. Not "as fast as possible" — a number.
2. **Characterise the traffic.** Mean and p95 prompt tokens, mean and p95 output tokens, requests per second at peak and average, and the concurrency curve over a day.
3. **Compute per-replica capacity.** Given the model, GPU and SLO, how many tokens per second can one replica sustain? Measure, do not guess.
4. **Size for peak, not average.** Replicas = peak concurrency ÷ per-replica concurrency, plus headroom for failover and bursts.
5. **Price it.** `cost per 1M output tokens = (hourly GPU cost × replicas) ÷ (output tokens per hour) × 1,000,000`.
6. **Compare against the alternatives** — a managed API, a cheaper model, a shorter context — before you commit.

## A worked example

Assumptions, all of which you should replace with your own measurements:

```text
Model           8B, bf16, GQA
GPU             1 × H100 80 GB, rented at ~$2.50/hour
Prompt          2,000 tokens mean, 6,000 p95
Output          400 tokens mean
SLO             p95 TTFT < 1.2s, p95 TPOT < 40ms
Capacity        ~50 concurrent sequences at 8k context
Throughput      ~1,600 output tokens/s at that concurrency
```

At full utilisation:

```text
tokens per hour  = 1,600 × 3,600        = 5,760,000
cost per 1M      = $2.50 / 5.76         ≈ $0.43 per 1M output tokens
```

Now the part teams skip — utilisation. Real services are not at 100% of peak concurrency all day:

| Average utilisation | Effective cost per 1M output tokens |
|---|---|
| 100% | $0.43 |
| 50% | $0.87 |
| 25% | $1.74 |
| 10% | $4.34 |
| 5% | $8.68 |

The same hardware, the same code, and an order of magnitude difference in unit cost. This table is why "self-hosting is cheaper" is neither true nor false — it is a statement about utilisation, and most teams have no idea what theirs is.

## The costs that do not appear in the formula

- **Idle capacity for peak.** You size for 2pm and pay at 3am. This is the dominant term for consumer products with diurnal traffic.
- **Engineering time.** Two engineers at half-time is more than the GPU bill at small scale. Schedulers, upgrades, kernel regressions, and the on-call rotation are real.
- **Evaluation and regression testing.** Every model or engine change needs a harness, or you will ship quality regressions quietly.
- **Retries and failures.** Client retries multiply token spend; a 5% retry rate is a 5% bill increase with no user-visible benefit.
- **Context drift.** Average prompt length grows as features ship. A 30% increase in context is a 30% increase in prefill cost and a proportional cut in concurrency.
- **Cold start.** Loading 140 GB of weights from object storage takes minutes. Autoscaling helps with the bill and hurts the first request after a scale-up.

## When a managed API wins

Be honest about the crossover:

| Situation | Cheaper option |
|---|---|
| Under ~50M output tokens/month | almost always a managed API |
| Spiky, diurnal traffic | managed API — you are buying their utilisation |
| Frontier-size model | API; the model is the product |
| Steady high volume, >500M tokens/month | self-host starts to win |
| Data residency or regulated data | self-host, regardless of cost |
| A fine-tune or an open model is the point | self-host |
| Need sub-100 ms TTFT at scale | self-host, or a dedicated deployment |

The rule of thumb: managed APIs price your usage against *their* peak utilisation. You win by self-hosting only when your own utilisation is high and predictable, or when a constraint other than price forces it.

## Comparing models, not just hosts

Unit cost per token is the wrong comparison across models, because quality differs. The useful ratio is **cost per successful task**:

```text
cost per resolved support ticket
  = (tokens per attempt × price per token) × (1 / success rate)
```

A model that is 3× cheaper per token and fails 20% more often is not cheaper. This is the argument for maintaining a small eval set with real tasks from your product — even fifty labelled examples turns model selection from an opinion into a calculation.

:::note The two-line audit anyone can run
Log prompt tokens, output tokens, model, latency and retry flag for one week. Almost every cost problem announces itself in that table before any architecture change: a long tail of 40k-token prompts, a feature quietly generating 3,000-token outputs, or 12% retries on a single endpoint. The fix is usually a product decision, not a serving optimisation.
:::

## What to remember

- Cost per token is a function of utilisation; publish the utilisation assumption or the number is meaningless.
- Size for peak concurrency and p95 context, not means.
- Hidden costs — idle capacity, engineering, evals, retries, context drift — dominate at small scale.
- Compare cost per successful task, not cost per token.
- Self-hosting wins on steady, high, predictable volume or a hard constraint. Otherwise the API is cheaper than it looks.
