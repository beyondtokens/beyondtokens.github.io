---
title: Model routing — pay for the cheap path, escalate on evidence
description: How to route LLM requests across model tiers without shipping silent quality drift. Includes the confidence problem, the judge problem, and the cost maths that decides if a cascade is worth building.
slug: model-routing
order: 1
kicker: Routing
lede: A router is the highest-leverage cost decision in most LLM products, and the easiest place to hide a quality regression for six weeks. The pattern is not "use a small model first" — it is "escalate on evidence you can measure".
forces: cost per task, quality floor, tail latency, eval coverage
updated: 2026-12-13
tags: model routing, cascade, cost, llm architecture
---

## The problem

Every request arrives at the same endpoint, gets the same model, and pays the frontier price — including the 60–70% of requests that a cheap model would have handled correctly. You notice this on the invoice and not in the product, which is exactly why it goes unfixed: nothing is broken, it is just expensive.

The naive fix is to swap the whole endpoint to a cheaper model. That works until it does not, and when it fails it fails in the middle of the quality distribution: the hard 15% of requests get subtly worse answers, nobody has a metric for it, and you find out from a customer.

## Forces

| Force | What it pushes you toward |
|---|---|
| Cost per task | route everything cheap, escalate rarely |
| Quality floor | one model everywhere, no routing at all |
| Tail latency | never make a fast request wait for a slow model |
| Eval coverage | only route on signals you can actually verify |
| Operational complexity | one endpoint, one config, one on-call page |

The tension that matters: **the confidence signal is the whole system, and it is the part nobody builds.** Routing logic takes an afternoon. A trustworthy escalate/accept decision takes an eval set.

## Shape

```text
request
  ├─ classify (cheap: rules → small model → nothing)
  ├─ if confidently easy  → small model  ──┐
  ├─ if confidently hard  → large model    │
  └─ if unsure           → large model     │
                                           ▼
                                    check the output
                                      ├─ accept → return
                                      └─ reject → escalate, log
```

Three distinct routing strategies, often confused:

1. **Static routing by feature.** Summarise with the cheap model, draft customer replies with the expensive one. Zero new machinery, captures most of the saving, no quality risk beyond what you chose. Start here.
2. **Classifier routing.** A small model or a rules layer labels the request and picks a tier. The classifier needs its own accuracy target, and it becomes a second system to maintain.
3. **Cascade with verification.** Cheap model answers, a cheap judge scores the answer, low scores re-run on the expensive model. Highest ceiling, highest complexity, and the judge is now a production dependency.

The pattern that works in practice is **1 plus 3**, never 2 alone: static splits for the obvious cases, cascade only where an automated check exists.

## Numbers

Routing only pays if the cheap path is genuinely cheap *per successful task*, not per call. A worked comparison for 10,000 requests:

| Strategy | Calls | Unit cost | Total | Bad answers |
|---|---|---|---|---|
| Frontier only | 10,000 | €0.012 | €120 | 2% |
| Cheap only | 10,000 | €0.0016 | €16 | 11% |
| Static split 70/30 | 10,000 | €0.0049 | €49 | 4.5% |
| Cascade + judge | 12,600 | €0.0058 | €73 | 2.3% |

Two things to notice. The cascade costs *more calls* than the static split and saves less than you would guess, because every escalated request pays twice plus the judge. And the cheap-only column is the one that looks best on the invoice and worst in the product.

The formula to hold onto:

```text
cost per successful task
  = (calls per task × price per call) / success rate
```

A model that is 3× cheaper and 10% less accurate is not cheaper. This is why routing decisions belong in the eval harness, not in a spreadsheet of token prices.

## Where it breaks

- **The judge is a model, and it is wrong sometimes.** Your cascade's quality ceiling is the judge's accuracy. If the judge accepts a bad answer, escalation never fires and you have shipped the cheap-only column with extra steps.
- **Silent distribution shift.** Traffic changes, the cheap model's failure mode changes, and the escalation rate creeps from 12% to 40%. Nobody alerts on escalation rate, so nobody sees the cost spike coming.
- **Latency stacking.** An escalated request pays classifier + cheap attempt + judge + expensive attempt, serially. The p99 for exactly the requests users care about becomes the worst number in your system.
- **Two model behaviours, one product voice.** Different models have different formats, refusals and quirks. Users notice inconsistency long before they notice quality.
- **Cache invalidation across tiers.** A prompt cache keyed on the prefix works within one model, not across them. Routing and caching interact badly unless designed together.

## Decision rule

**Adopt static routing by feature on day one.** Build a cascade only when you have an eval set of at least 50 real tasks with a measurable pass criterion, and when the escalated fraction is stable enough to monitor.

:::note The one metric to add with the router
Log `escalation_rate` and `judge_reject_rate` per feature, and alert on both. They are the earliest signal that a routing change is quietly trading quality for a smaller invoice.
:::
