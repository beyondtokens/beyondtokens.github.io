---
title: Give every tool call its own credential
description: Why one API key for a whole agent fleet is an audit problem and a blast-radius problem — and how to scope, shorten and attribute tool permissions without building an identity provider.
slug: least-privilege-tools
order: 4
kicker: Permissions
lede: Your agent reads hostile text for a living. If that agent also holds a credential that can reach everything the platform can reach, then the prompt injection is not the vulnerability — the credential is.
forces: blast radius, operational friction, auditability, latency
updated: 2026-12-13
tags: tool permissions, agent identity, prompt injection, least privilege
---

## The problem

Tool access is usually granted once, at the service level, because it is convenient:

```text
AGENT_API_KEY=sk_live_...        # read/write, all tenants, no expiry
```

That single line produces four failures at once, and none of them look like a bug:

1. **No subject.** Logs say "the agent" did it. Nobody can say which conversation, which user, which tenant.
2. **No scope.** The summarise-this-document agent can call refund. It will not, until something in the document tells it to.
3. **No expiry.** A key leaked into a log, a trace or a screenshot works until someone rotates it — which means a deploy.
4. **No delegation.** When agent A calls agent B, authority silently widens instead of narrowing.

The threat model is not a malicious agent. It is a normal agent processing untrusted input — a customer email, a retrieved web page, a PDF — that happens to contain instructions.

## Forces

| Force | What it pushes you toward |
|---|---|
| Blast radius | one scoped credential per call |
| Operational friction | one long-lived key |
| Auditability | identity on every action |
| Latency | no token exchange round trip |
| Engineering time | whatever the SDK does by default |

The honest tension: per-call scoping costs latency and integration work, and the benefit is invisible until the incident. That is why it never gets prioritised — and why it is worth a fixed design rather than an aspiration.

## Shape

Three layers, adoptable in order:

**1. Scoped static credentials (a day of work).** One credential per tool, per environment, with the narrowest scope the API offers. The agent runtime holds them; the model never sees them. This alone removes the "summarise agent can refund" failure.

**2. Short-lived tokens per task (a week).** The runtime exchanges its own workload identity for a token scoped to one task and one tenant, TTL measured in minutes. Downstream services verify the scope, not the caller's name.

```text
agent runtime ──(task_id, tenant, tool)──▶ issuer
                                            │
                          short-lived token │ aud: tool, sub: task, exp: +5m
                                            ▼
                            tool service validates aud + tenant
```

**3. Per-call grants (a month).** The grant names the exact resource and operation: `read:ticket:8841` rather than `support:read`. This is what makes an allowlist possible at all, and it is the only layer that meaningfully contains a successful injection.

Invariants that hold at every layer:

- **The credential is never in the prompt.** Not in the system message, not in a tool result, not in an error string. If the model can print it, it can leak it.
- **Delegation narrows.** A sub-agent receives a subset of the parent's grants. Never the parent's token.
- **Every action is attributable** to `(agent_id, task_id, end_user, tenant)` in a queryable log.
- **Deny is the default**, and a denial is a handled state the agent can report — not an exception that crashes the loop.

## Numbers

The friction is measurable, and smaller than the objections suggest:

| Approach | Added latency per tool call | Blast radius of one injection |
|---|---|---|
| Shared key | 0 ms | every tool, every tenant |
| Per-tool static key | 0 ms | one tool, every tenant |
| Per-task token | 3–15 ms (cached issuer) | one task, one tenant |
| Per-call grant | 3–15 ms | one resource, one operation |

The cost that actually matters is the audit one. For a support agent that runs 40 tool calls per task, "which calls did this conversation cause" is a single query with per-task tokens and a multi-day forensic exercise with a shared key.

## Where it breaks

- **Token sprawl.** Per-task tokens mean many short-lived credentials. Without an issuer cache, you have added a network hop to every tool call and a new availability dependency to your critical path.
- **The confused deputy.** A service that mints tokens for agents must check that the agent may act for that user. Skip the check and you have built a token vending machine.
- **Scope creep by incident.** Teams widen scopes to make authorisation errors go away. In six months everything is `*`, with more machinery than before. Track denied calls as a product metric, not a bug queue.
- **Tool schemas leak capability.** A tool named `admin_delete_user` in the schema tells an injected prompt exactly what to ask for. Names are part of the attack surface.
- **Audit without retention.** Per-action logging is the point, and it is also expensive. Decide retention before launch, not after the first incident.

## Decision rule

**Never let a model-bearing process hold a credential broader than one tool's scope.** Start with per-tool static keys, move to per-task tokens the first time you have more than one tenant, and reserve per-call grants for anything that moves money or data.

:::note The ten-minute test
Ask: "if this agent's prompt were replaced by an attacker's prompt right now, what could it reach?" If the answer is "everything the platform can reach", you have a shared-key architecture regardless of how many keys you think you have.
:::
