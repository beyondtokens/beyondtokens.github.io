---
title: Should an AI manage its own memory?
description: Letting the model decide what to remember is the most seductive idea in agent design and the hardest to evaluate. Here is the design space, and the part that scares me.
slug: should-ai-manage-its-own-memory
video: TQvW3kWhtYo
duration: 15:12
duration_min: 15
date: 2026-11-27
kicker: Memory
lede: A model that decides what to keep sounds like compression. In practice it is an unsupervised write into a store you will be judged on later, and the failure is silent.
tags: agent memory, context management, evals, autonomous agents
---

## The appeal

Context is expensive and finite. If the model could decide what to keep — summarise the important parts, drop the rest, note a fact for later — you would get unbounded conversation at bounded cost. That is a genuinely attractive trade, and it is why the idea keeps coming back in new packaging.

The NVIDIA experiment in the video is one attempt at making the model an active participant in its own context management rather than a passive consumer of whatever the application assembled.

## Three ways to manage context, in order of how much you trust the model

**1. Deterministic policy.** The application decides: keep the last N turns verbatim, keep a rolling summary, pin the system prompt, retrieve by query. Predictable, testable, boring. You can write a unit test for it.

**2. Model-assisted compression.** The model summarises at a boundary you choose — after every 10 turns, when context exceeds 60% of the window. Still one call, still triggered by your code, but the content decision is the model's.

**3. Model-driven memory.** The model decides when to write, what to write, and when to retrieve. Maximum flexibility, minimum predictability, and the option that produces the strangest production failures.

Most teams should be at 1, moving to 2 for long conversations. Level 3 is worth it when the agent genuinely runs long-lived work with many interleaved threads — and even then, only with heavy instrumentation.

## Why model-driven memory is hard

**The write is unsupervised.** At write time, the model thinks a fact matters. At read time, three weeks later, you discover it kept the wrong thing and dropped the constraint that made the task solvable. There is no error at write time, which means no alert.

**The decision is invisible.** A deterministic policy that drops turn 4 is inspectable. A model that decided your customer's timezone was not worth remembering left no trace of the decision — only its consequence, much later, as a wrong answer.

**Compression is lossy in ways evals miss.** If your eval set is single-session, it cannot detect that the memory layer was the problem. You need multi-session evaluations with a known ground truth about what must survive, and almost nobody builds those.

**Cost hides in the wrong place.** Self-managed memory saves input tokens and spends them on extraction calls. Whether it is cheaper depends on turn count, not on token price — so the savings claim is workload-specific and rarely measured.

## What a defensible design looks like

If you are going to let the model participate, constrain it:

- **Separate the decision from the write.** The model proposes a memory operation; your code applies it, with schema validation and a record of what changed. Never let the model write unstructured text into a store you later retrieve from.
- **Make it deletable.** Every memory row needs a subject, a timestamp, and a way to expire. "Forget user X" must be one query, not an archaeology project.
- **Retrieve, then verify.** When a memory is used to answer, keep the retrieved fact visible in the trace so a bad answer is attributable.
- **Pin what must never be dropped.** Identity, constraints, and safety instructions stay in a fixed block. Summarisation is for narrative, not for rules.

:::note The eval you need before shipping this
Write 30 multi-session scenarios where a specific fact must survive to session 3, and 30 where a fact must be *forgotten* after it is superseded. Run them after every change to the memory policy. Without this, you are shipping an unsupervised learner into a system where correctness is the product.
:::

## Where it breaks

- **Hallucinated memory.** The model writes a summary that contains a fact nobody said, and later treats it as ground truth. This is worse than forgetting, because it is confident.
- **Recursive summarisation drift.** Summary of a summary of a summary. Each pass is reasonable; after five passes the conversation is a plausible fiction.
- **Memory as an attack surface.** Anything that can put text into the context can try to get it written into long-term memory. That is prompt injection with persistence, and it outlives the session.
- **Unbounded growth.** The model decides to remember everything, because remembering is locally safe — which is exactly the failure mode memory was supposed to fix.

## What I would ask a team

- What triggered this write, and can you see the decision in the trace?
- If the store were emptied tonight, what would break tomorrow?
- How do you delete a fact about a specific person?
- What happens when a memory contradicts the current conversation?

Self-managing memory is a reasonable research direction and a risky product default. The teams that get it right tend to have one thing in common: they can measure what was remembered, and prove it.
