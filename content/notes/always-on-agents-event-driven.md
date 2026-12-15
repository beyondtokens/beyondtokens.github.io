---
title: The agent that's never really on — event-driven runtimes
description: Always-on agents are mostly off. The design question is what wakes them, what they forget between wakes, and why durable execution is the part that decides whether they work.
slug: always-on-agents-event-driven
video: IDeXBdc-dlY
duration: 13:35
duration_min: 14
date: 2026-11-16
kicker: Runtime
lede: An agent that runs continuously is an agent that burns money continuously. The useful version of "always on" is event-driven — asleep, with state, until something happens that it must handle.
tags: agent runtime, event driven, durable execution, scheduling, cost
---

## What "always on" actually means

Nobody wants a process consuming tokens for eighteen hours a day. What people want from an always-on agent is:

- it reacts to things without being asked (an email, a webhook, a threshold, a schedule),
- it remembers what it was doing last time,
- it does not lose work when it restarts,
- and it does not cost anything while it waits.

Those four requirements are compatible. The naive implementation — a loop that keeps calling the model — satisfies only the first, badly.

## The mechanism: events, not loops

The design that works separates three concerns that beginners fuse together:

1. **A trigger** decides when there is work. Webhook, cron, queue message, database change.
2. **A durable execution engine** owns the task: it records the step, the inputs, the result, and can resume mid-way.
3. **A model call** happens inside a step, and only when the step needs judgment.

The model is called at the moments judgment is required, not on a heartbeat. Between those moments the agent is a row in a database and a subscription on a queue, and it costs approximately nothing.

Polling is the anti-pattern: it converts "nothing happened" into a token bill and a rate limit. The tell is an agent whose cost is proportional to uptime rather than to events.

## Why durable execution is the real subject

Once an agent runs for minutes or hours, the failure model changes. A web request that dies loses nothing; an agent that dies mid-task has usually already made three side effects.

Durable execution gives you:

- **Checkpoints** after each step, so a restart resumes instead of repeating.
- **Explicit retries** with idempotency keys, so a duplicated tool call does not double-charge or double-email.
- **Long waits without holding a process** — "wait three days for the customer to reply" stops being a parked thread.
- **Replay**, which turns a production bug into a reproducible test case.

That is a meaningful change in how you write the code. The version of an agent that is a `while` loop with a `try/except` cannot survive eviction, deploy or timeout. The version that is a state machine can.

:::note The cheap version of this
You do not need a durable-execution platform on day one. A table with `task_id, step, status, payload, attempts` and a worker that claims rows with a lease gets you most of the resilience. Upgrade when you need replay and timers, not before.
:::

## The cost model nobody puts in the pitch

| Traffic shape | Naive always-on | Event-driven with state |
|---|---|---|
| Agent used 10 minutes a day | 24h of polling cost | ~10 minutes of cost |
| 500 idle agents | 500 loops, rate limits | 500 rows, negligible |
| Burst at 9am | queue collapse | queue depth scales workers |
| Pod eviction mid-task | work lost | resumes at last checkpoint |

The always-on framing sells autonomy. The event-driven implementation is what makes it affordable, and it is the difference between a demo and a product.

## Where it breaks

- **State drift.** If state lives partly in the runtime and partly in a prompt, a restart produces an agent that is subtly a different agent. One source of truth per fact.
- **The re-entrancy trap.** An event fires while the task from the previous event is still running. Without per-key serialisation you get two agents editing the same thing.
- **Unbounded wake-ups.** An agent that can create events which trigger itself is a fork bomb with a budget. Cap the fan-out explicitly.
- **Invisible latency.** "Asynchronous" hides the fact that a user is waiting. Every event-driven agent needs a visible status, or users assume it is broken.

## What I would ask a team

- What triggers this agent, and how often does that trigger fire with nothing to do?
- If the process is killed at step 4 of 9, what happens on restart?
- Are side effects idempotent, and what is the idempotency key?
- What does the user see during the 40 seconds it is working?

An agent is a system with a lifecycle. Treating it as a prompt plus a loop is the reason so many of them work in staging and collapse in production.
