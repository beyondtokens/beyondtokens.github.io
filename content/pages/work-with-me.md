---
title: Work with me
seo_title: Applied LLM consulting — inference cost, latency and agent architecture
description: Fixed-fee reviews of LLM inference stacks and agent architectures. Cost per token, tail latency, memory and identity — measured on your traffic, not on a benchmark.
lede: I take a small number of engagements at a time. They are all the same shape: you have a system built on closed-model APIs, something about it is expensive or fragile, and nobody on the team has had two uninterrupted weeks to find out why.
kicker: Consulting
meta: Fixed fee · 1–3 weeks · one engineer
---

## What I do

Three engagements, in increasing order of how much of your code I touch.

<div class="offer">
  <div class="offer-head"><h3>01 · Inference cost and latency audit</h3><span class="offer-price">1–2 weeks</span></div>
  <p>For teams whose bill and p95 have both drifted and nobody knows which requests are responsible.</p>
  <ul>
    <li>Instrument the request path: prompt and output token distribution, TTFT, inter-token latency, retries, cache hit rate.</li>
    <li>Rebuild your unit economics: cost per successful task, not cost per token, at your real utilisation.</li>
    <li>Identify the decisions that actually move the number — model tier, context discipline, prompt caching, routing, batching.</li>
    <li>Deliver a ranked list with expected savings and the effort to get each one, so you can choose rather than guess.</li>
  </ul>
</div>

<div class="offer">
  <div class="offer-head"><h3>02 · Agent architecture review</h3><span class="offer-price">1–2 weeks</span></div>
  <p>For teams whose agent worked in a demo and does not survive a Tuesday.</p>
  <ul>
    <li>State and memory: what is stored, where, how it is retrieved, and what happens when it is wrong.</li>
    <li>Tool permissions and identity: whether one leaked credential can act on behalf of everything.</li>
    <li>Failure handling: retries, partial completion, idempotency, human handoff, and what the user sees when a step dies.</li>
    <li>An evaluation set built from your real traces, so the next model change is a measurement rather than a vibe.</li>
  </ul>
</div>

<div class="offer">
  <div class="offer-head"><h3>03 · Build sprint</h3><span class="offer-price">1–3 weeks</span></div>
  <p>Small, fixed-scope building. One deliverable, merged, with the reasoning written down.</p>
  <ul>
    <li>An evaluation harness with tasks drawn from production traffic.</li>
    <li>A model router, a prompt-caching layer, or a structured-output pipeline.</li>
    <li>A memory or retrieval rewrite where the current one has stopped paying for itself.</li>
  </ul>
</div>

## How an engagement runs

| Phase | What happens | Your time |
|---|---|---|
| Call | 30 minutes. You describe the system, I say whether I can help. No charge, no deck. | 30 min |
| Access | Read-only logs, a repo walkthrough, one hour with the engineer who owns it. | 2–3 hours |
| Measurement | I build the smallest harness that answers the question and run it on your traffic. | 0 |
| Report | Written findings with numbers, then a call to go through it. | 90 min |
| Follow-up | Two weeks of async questions after delivery. | as needed |

## What you get

A written document — usually 8 to 15 pages — with the measurements, the argument, and a ranked set of changes. Not a slide deck. The harness scripts stay with you, because a measurement you cannot re-run is a claim.

## What I don't do

- **Image, video or audio models.** I work on LLMs. If your problem is diffusion, I will say so on the first call.
- **"AI strategy."** If it cannot be measured in a week, I am not the right person.
- **Staff augmentation.** I do not embed in your team for a quarter. Fixed scope, fixed fee, clean exit.
- **Vendor selection on commission.** I have no referral deals and will tell you when the cheapest option is the one you already have.

## Pricing

Fixed fee, agreed before any work starts, excluding VAT.

- Cost and latency audit: **€2,500–4,500**
- Agent architecture review: **€3,000–6,000**
- Build sprint: **from €7,500**

The range depends on how much of the system I can observe and how many services are involved. If the work turns out to be smaller than quoted, the quote comes down, not the scope.

:::note Who this is not for
If you are pre-product and have not shipped anything, a call will not help — read the course instead, it is free. If you have shipped and the numbers are bad, that is exactly the right time.
:::

## Start

Email **hello@beyondtokens.si** with four things:

1. What the system does, in two sentences.
2. What is going wrong — the number that is bad, if you have one.
3. Your monthly token spend, roughly, and which models.
4. What you have already tried.

You will get a reply within two working days. If I cannot help, I will say that in the reply rather than sell you a call.
