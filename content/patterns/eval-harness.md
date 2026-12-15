---
title: Ship an eval harness before the next model upgrade
description: A minimal evaluation setup built from production traces — 50 labelled tasks, a pass criterion, a cost column — and how it turns model changes from an argument into a measurement.
slug: eval-harness
order: 5
kicker: Quality
lede: Every LLM team eventually faces the same meeting: a new model is out, someone wants to switch, and the decision is made by vibe. An eval harness is the cheapest way to make that meeting take ten minutes.
forces: coverage, cost of labels, release speed, false confidence
updated: 2026-12-13
tags: evals, testing, model upgrades, regression, llm architecture
---

## The problem

You cannot diff a model. The same prompt produces different output, a new version changes tone, format, refusal behaviour and tool-calling reliability in different proportions, and your test suite is a set of assertions written against one sample from one version.

So model upgrades get decided by anecdote. Someone tries five prompts, it feels better, it ships, and the regression surfaces three weeks later in a category of request nobody thought to try.

## Forces

| Force | What it pushes you toward |
|---|---|
| Coverage | more tasks, more cases |
| Cost of labels | fifty tasks done properly |
| Release speed | no gate at all |
| False confidence | a big number you cannot explain |

The counterintuitive part: **a small eval set you trust beats a large one you do not.** Fifty real tasks with a written pass criterion will catch most regressions and takes two days. Five thousand synthetic ones take a quarter and produce a number nobody believes.

## Shape

Four components. None of them is a platform.

**1. The task set.** 50–200 real requests, sampled from production, stratified by intent. Store the input, the expected properties, and where it came from. Not "golden answers" — for generation tasks, a rubric travels better than a reference string.

**2. The pass criterion.** Deterministic where possible, judged where not:

| Task type | Criterion | Method |
|---|---|---|
| Extract / classify | exact match or schema validity | code |
| Structured output | JSON schema + field-level checks | code |
| Tool calling | correct tool, correct args | code |
| Summarise / answer | rubric: cites source, no invented facts | rubric + judge |
| Tone / format | checklist of required properties | judge |

**3. The runner.** One command, model as a parameter, results stored per run:

```bash
python3 evals/run.py --model claude-sonnet-4.6 --set prod-sample-120
# pass 108/120  cost €0.41  p50 1.9s  p95 4.4s
# regressions vs baseline: 3   (intent: refund_status)
```

**4. The gate.** A release requires: pass rate not lower than baseline by more than 2 points, no new failures in the intents marked critical, and cost and p95 within budget. Three numbers, written down.

The design detail that makes or breaks it: **the eval set lives in the repo and is versioned with the prompts.** An eval set in a spreadsheet decays into opinion within a month.

## Numbers

A realistic build for a mid-size product:

| Component | Effort | Ongoing |
|---|---|---|
| Sample and stratify 120 tasks | 1 day | 2 hours/month (refresh) |
| Write rubrics for judged tasks | 1 day | as intents change |
| Runner + storage | 1–2 days | maintenance |
| Judge costs | — | €1–3 per full run |
| Runner costs | — | €2–8 per full run |

For less than a week of work, every future model decision — switch, upgrade, prompt change, temperature change, tool description edit — becomes a five-minute comparison instead of a debate. It is the highest ratio of leverage to effort available in LLM engineering.

## Where it breaks

- **Overfitting to the set.** Teams tune prompts against the eval set and the number stops meaning anything. Hold back a rotating 20% that is never used for tuning.
- **Judge agreement never measured.** If the judge disagrees with you on 20% of cases, its verdicts are noise. Label 30 cases yourself and measure agreement once.
- **Synthetic tasks that test the model, not the product.** Generated questions are cleaner than real traffic and much easier. They produce green boards and unhappy users.
- **Pass rate without severity.** 95% pass with the 5% concentrated in refunds is a worse release than 90% spread evenly. Weight by intent, and mark critical ones as blocking.
- **Only testing the happy path.** Real failures are empty results, malformed tool output, and the 40k-token outlier. Include them.

## Decision rule

**Build the harness before the second model change, not before the first release.** Fifty stratified production tasks, a pass criterion per task type, and a three-number gate is enough to run the decision. Expand only when a specific regression gets through.

:::note The test of a good eval set
If a new model scores 6 points higher, can you say *which tasks* changed and why? If not, the set is measuring confidence, not quality.
:::
