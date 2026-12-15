---
title: Run thousands of agents on Kubernetes — what actually gets hard
description: Kubernetes already schedules containers well. The interesting problem with agent fleets is not compute, it is state, identity, cold start and the cost of being idle.
slug: agent-substrate-on-kubernetes
video: O3226OytbEg
duration: 10:58
duration_min: 11
date: 2026-11-29
kicker: Runtime
lede: "Run thousands of agents" sounds like a scheduling problem. It is mostly a state problem wearing a scheduling costume — and the cluster is the easy part.
tags: kubernetes, agent runtime, cold start, state, sandboxing
---

## The pitch vs the problem

The pitch is appealing: an agent is a process, a process is a pod, Kubernetes already runs pods, therefore Kubernetes runs agents. Every part of that is true, and none of it is the hard part.

The hard part is that an agent is not a stateless web request. It has a conversation, a memory, a set of credentials, a sandbox it may have written files into, and a task that may take minutes and survive two restarts. Scheduling that is a runtime design problem, and the cluster is downstream of it.

## What is genuinely solved by Kubernetes

Be fair to it — several things fall out for free:

- **Placement and bin-packing** across a pool of machines, including GPU nodes.
- **Resource limits** so one runaway agent cannot take a node down.
- **Rolling deploys** and health checks for the runtime itself.
- **Network policy** for egress control, which matters more than people think when the agent can call arbitrary URLs.

If your agents are already containerised and you need isolation between tenants, a cluster is a reasonable substrate. The mistakes come from assuming that is sufficient.

## The four things that actually get hard

**1. Cold start.** A pod that loads a runtime, warms a tokenizer and establishes model connections takes seconds, not milliseconds. For an agent that idles between messages, "scale to zero" means every conversation starts with a pause the user notices. The realistic options are warm pools (expensive), snapshot/restore of a pre-warmed process (fast, fiddly), or accepting idle cost (honest).

**2. State that must outlive the pod.** Conversation history, scratch files, and memory cannot live in the container's filesystem if the container is disposable. You need an external store with clear semantics per type of state — and the decision of *what* to persist is harder than the decision of *where*. Persist too much and you have a storage bill and a privacy problem; persist too little and the agent loses the thread on every restart.

**3. Identity.** Every agent needs its own credential, scoped and short-lived — the same problem as the last note, complicated by the fact that pods are ephemeral and their identities churn. Mounting one long-lived secret into a thousand pods re-creates the shared-key architecture at cluster scale.

**4. The sandbox boundary.** If the agent executes code or writes files, the container is the security boundary, which means you now care about seccomp profiles, read-only root filesystems, network egress rules and per-tenant isolation. This is real infrastructure work, and it is where most "we'll just run it in a pod" plans die.

## The economics nobody models

An agent fleet is bursty in a way web traffic is not: a thousand agents may all be waiting on the same upstream API, or all awake at the top of the hour because a cron fired. You end up paying for peak capacity that sits idle most of the day, or you accept queueing and variable latency.

Two designs, both defensible, and they are not compatible:

| Design | Optimises for | Pays for |
|---|---|---|
| Always-warm pool | predictable latency, instant wake | idle capacity |
| Scale-to-zero + durable state | low cost at low traffic | cold-start latency, more state machinery |

Picking neither — a warm pool that is too small, plus cold starts under load — is the default outcome when nobody decides.

:::note The question that sizes the whole system
How long does a typical agent task run, and how many are running at the 99th percentile hour? If p50 is 4 seconds and p99 is 20 minutes, you have two different workloads and one scheduler will serve both badly. Split them before you split the cluster.
:::

## Where it breaks

- **Per-agent pods at 10k scale** means 10k objects to reconcile, 10k health checks, and a control plane doing real work. Namespace-per-tenant plus a shared worker pool usually beats pod-per-agent.
- **Ephemeral pods plus long tasks** means work is lost on eviction. Durable execution — checkpointing the task, not just the conversation — is the fix, and it changes your code shape.
- **Autoscaling on CPU** is meaningless for agents blocked on model calls. Scale on queue depth.

## What I would ask a team

- What happens to an in-flight task when its pod is evicted?
- Where does conversation state live, and what is the recovery story after a lost write?
- How does an agent get a credential, and what is its TTL?
- What is the p99 task duration, and is it scheduled differently from the p50?

If the answers are "it restarts", "we're not sure", "env var" and "no", the cluster is not your bottleneck. The runtime is.
