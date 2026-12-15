---
title: Durable agent loops — make every step resumable
description: Why a while-loop agent loses work, double-charges tools and cannot be replayed — and the journal, lease and idempotency-key design that fixes it without adopting a workflow platform.
slug: durable-agent-loop
order: 3
kicker: State
lede: An agent is a distributed system with a language model in the middle of it. The moment a task has side effects and runs longer than a request, "just retry" stops being a recovery strategy and becomes a way to send the same email twice.
forces: simplicity, recoverability, latency, exactly-once side effects
updated: 2026-12-13
tags: agent architecture, durable execution, idempotency, state machine
---

## The problem

The demo agent is a loop:

```python
while not done:
    step = model.next_action(history)
    result = run_tool(step)
    history.append(result)
```

It is also, unintentionally, a system with no durable state. The conversation history *is* the state, it lives in memory, and it is lost on:

- deploy, restart, or pod eviction,
- a provider timeout halfway through a step,
- a function timeout in your serverless runtime,
- an exception in tool parsing.

What happens next is worse than losing work. The task is retried from the beginning, and the tools run again. The customer gets two refunds, the ticket gets two comments, the email goes out twice. If the tool is not idempotent, the second run corrupts state.

## Forces

| Force | What it pushes you toward |
|---|---|
| Simplicity | one loop, no persistence, ship it |
| Recoverability | journal every step |
| Latency | do not write to a database between steps |
| Exactly-once effects | idempotency keys on every side effect |
| Operability | something you can inspect at 3am |

The real trade is not "durable vs simple". It is **where the state lives** — in a process you are going to lose, or in a table you can query.

## Shape

Three pieces, none of them a framework:

**1. A journal.** Append-only, one row per step, with the input, the output, and a status.

```sql
create table agent_journal (
  task_id      uuid not null,
  step_no      int  not null,
  kind         text not null,      -- plan | tool_call | observation | final
  payload      jsonb not null,
  status       text not null,      -- running | ok | failed | compensated
  idem_key     text,               -- set for any step with a side effect
  lease_until  timestamptz,
  created_at   timestamptz default now(),
  primary key (task_id, step_no)
);
```

**2. A step function.** The unit of work is a step, not a task. A step reads its input from the journal, performs one action, writes the result, and returns. The runner claims a task with a lease, executes exactly one step, and releases it.

**3. Idempotency keys.** Every tool call that mutates the world carries a key derived from `(task_id, step_no, tool_name)`. The downstream service — or a local table if it has none — drops duplicates. This is the only thing that makes at-least-once execution safe.

```text
runner:
  claim task (set lease_until = now() + 60s)
  if journal has a running step → resume it, not the task
  execute one step
  write result, clear lease
  if not done → enqueue immediately
```

The consequence worth internalising: **a task is a state machine, and the conversation is a projection of the journal, not the source of truth.** Rebuilding the prompt from the journal is what makes replay possible — and replay is what turns a production bug into a reproducible test case.

## Numbers

The overhead is smaller than people assume:

| Cost | Per step | Per 40-step task |
|---|---|---|
| Journal write (same region) | 1–3 ms | 40–120 ms |
| Lease acquire/release | 2 × 1 ms | 80 ms |
| Prompt rebuilt from journal | 0 (same work as before) | — |
| Duplicate tool calls avoided | 1 per failure | 1 per failure |

Against that, the cost of *not* journaling one failed task, for typical tool side effects:

- duplicate email: trust damage, unbounded,
- duplicate refund: money, direct,
- duplicate ticket comment: support time,
- lost 20-minute task: user re-runs it, or churns,
- unanswerable incident review: operational risk.

Two writes per step is a rounding error next to a single duplicate charge.

## Where it breaks

- **Non-idempotent downstream tools.** If you cannot pass a key, you need a compensation action (cancel, refund, delete) or a dry-run gate. Journaling alone does not make a side effect safe; it makes it visible.
- **The journal becomes the prompt.** Replaying the whole journal into the context reintroduces the context budget problem at scale. Keep the journal complete and the prompt summarised — they are different artefacts.
- **Schema churn.** Six months of journals, and the payload shape has changed three times. Version the payload or accept that old tasks cannot be replayed — decide which, deliberately.
- **Replay divergence.** Model calls are non-deterministic. Replaying a task re-decides, it does not reproduce. Record the model's chosen action, not just the tool result, or replay means "run it again and see".
- **Leases that expire mid-step.** A 90-second tool call with a 60-second lease gets executed concurrently by two workers. Lease longer than your slowest step, or heartbeat.

## Decision rule

**Journal when a task has more than two external side effects, or runs longer than 30 seconds, or must survive a deploy.** Below that, a `try/except` plus a retry budget is honest engineering, and a workflow platform is overkill.
