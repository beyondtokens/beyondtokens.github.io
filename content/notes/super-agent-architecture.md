---
title: Why single-agent loops plateau — and what replaces them
description: One agent with a long tool loop hits three walls at once: context, error accumulation and serial latency. Planner-and-subagent architectures are a workaround for all three — with their own bill.
slug: super-agent-architecture
video: XkvbpjUwR84
duration: 14:16
duration_min: 14
date: 2026-11-02
kicker: Architecture
lede: The architecture in the video — a planner that decomposes work and sub-agents that execute it — is the field's answer to a real limit. It is worth understanding which limit, because it decides whether you need it.
---

## The wall a loop hits

A single agent loop — think, call tool, observe, repeat — works impressively for a while and then stops improving. Three things degrade at once, and they are worth separating because they have different fixes.

**Context saturation.** Every step appends to the transcript. Tool outputs are verbose. By step 40 the context is dominated by history, the cost per step has tripled, and the model's attention is spread across hundreds of irrelevant observations. Its accuracy falls, not because it is a worse model, but because the prompt is now mostly noise.

**Error accumulation.** Each step conditions on the last. A misread tool output at step 6 is load-bearing by step 15. There is no mechanism that says "that earlier conclusion was wrong" — the loop only moves forward.

**Serial latency.** Steps run one after another. Ten tool calls is ten round trips. For tasks that are genuinely parallel, the loop wastes wall-clock time that no amount of prompt engineering recovers.

## What the planner/sub-agent split changes

Decompose the task into a plan, then run sub-agents on independent sub-tasks with **their own context windows**, returning compressed results to the planner.

That single change addresses all three:

- **Context:** each sub-agent sees only what it needs. The planner holds a summary, not the full transcript of every tool output.
- **Errors:** a failed sub-task is a bounded, retryable unit that produces a failure message instead of corrupting shared state. Isolation contains the blast radius.
- **Latency:** independent sub-tasks run concurrently, and the wall clock becomes the max of the branches instead of the sum.

The cost is equally clear: you have added a coordination layer, and coordination is where multi-agent systems fail. A planner with a bad decomposition will run five sub-agents confidently in the wrong direction.

## The economics

| | Single loop | Planner + sub-agents |
|---|---|---|
| Tokens per task | lower | higher (duplicated instructions, summaries) |
| Latency | sum of steps | max of parallel branches |
| Cost predictability | high | lower — planning can fan out |
| Failure mode | slow drift, context rot | confident wrong decomposition |
| Debuggability | one transcript | need per-agent traces |

If your tasks are short and serial, the split is pure overhead. If your tasks are broad — research, multi-file changes, parallel data gathering — it is the only way to get past a certain size.

## The decomposition is the product

The part people underinvest in is the plan. A good decomposition has three properties:

1. **Sub-tasks are genuinely independent.** If B needs A's output, running them in parallel is wrong. Sequencing is a plan decision, not a scheduling detail.
2. **Each has a contract.** What goes in, what comes out, what "done" means. Without a contract, the planner cannot verify the result and the sub-agent cannot know when to stop.
3. **Each is small enough to fit comfortably in one context.** The whole point is context isolation; a sub-agent that ingests everything has thrown away the benefit.

The architecture that works is closer to a compiler than to a conversation: decompose, dispatch with explicit interfaces, and validate the returned artefact — not free-form agents chatting with each other.

:::note The failure I would test for first
Give the system a task with one impossible sub-task. A good decomposition surfaces "this part failed, here is why" and completes the rest. A bad one either loops on the impossible part until the budget dies, or hallucinates a result and builds on it. That single test tells you more about the architecture than any benchmark.
:::

## Where it breaks

- **Token multiplication.** Every sub-agent needs the task statement, the constraints, and the tools. Five sub-agents can be 3–5× the tokens of a single loop on a task that did not need splitting.
- **Summary loss.** The planner only sees compressed returns. Facts that mattered get dropped in the compression, and the planner then makes a decision on an incomplete picture — with full confidence.
- **Lost global state.** Sub-agents that each mutate their own state produce an inconsistent world. Someone has to own the write path.
- **Plan rigidity.** The plan is produced before execution. When reality diverges — and it does — either the planner replans (expensive) or the sub-agents improvise (uncontrolled).
- **Observability collapse.** Six agents, six traces, one user-visible bug. Without correlation IDs across the hierarchy, you cannot reconstruct what happened.

## What I would ask a team

- What is the p95 number of steps in a single loop today? (If it is under 10, you probably do not need this.)
- Does the plan get validated before dispatch, or executed blindly?
- What is the contract for a sub-agent's return value, and what happens when it is empty?
- Can you attribute a final answer to the sub-agents that produced it?

Multi-agent architectures are not a smarter model. They are a context and concurrency strategy with a coordination cost. Choose them for the strategy, and budget for the cost.
