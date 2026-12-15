---
title: Your agents shouldn't share one API key
description: Static API keys have no subject and no scope. Once you run more than a handful of agents, that becomes an audit problem, a blast-radius problem, and eventually an incident.
slug: agents-should-not-share-api-keys
video: h-9LVW4I4nk
duration: 11:33
duration_min: 12
date: 2026-12-09
kicker: Identity
lede: An API key answers "is this allowed in?" It does not answer "who is this, acting for whom, and until when?" For a fleet of agents, that gap is the whole security model.
tags: agent identity, api keys, oauth, workload identity, security
---

## The problem nobody budgets for

The first agent is easy. You put the key in an environment variable, it calls the model, it calls three tools, it works. The tenth agent is where it stops working, and it stops quietly:

- **Every agent is the same principal.** The support agent and the billing agent hold identical credentials, so an injection in the support prompt can reach billing tools.
- **Nothing expires.** A key leaked in a log, a notebook, or a screenshot works until someone rotates it, and rotation means a deploy.
- **The audit trail is one line.** Your logs say "the service called the payments API 400 times". They cannot say which conversation caused it.
- **Delegation is invisible.** When an agent calls a sub-agent, authority silently becomes broader, not narrower.

None of that shows up as a bug. It shows up as an incident review where nobody can reconstruct what the agent was allowed to do.

## What a key cannot express

An API key is a bearer token: possession equals permission. That is a reasonable design for a service calling a service with a fixed role. It is the wrong primitive for something that takes instructions from untrusted text and then acts on external systems.

What an agent actually needs to prove, per action:

1. **Which workload is asking** — this specific agent, not "the platform".
2. **On whose behalf** — the end user or tenant the task belongs to.
3. **What it may touch** — a scope narrow enough that the blast radius of a compromise is one tool, one tenant.
4. **For how long** — minutes, not until someone rotates a secret.
5. **Who authorised the hop** — the delegation chain when agent A hands work to agent B.

## The mechanism, in one paragraph

The pattern that fits is workload identity: give each agent an identity it can prove cryptographically, issue it short-lived credentials scoped to the specific task, and have every downstream service verify scope rather than trusting the caller. Think of what made service meshes work — SPIFFE-style identities, mTLS, per-call authorisation — applied to something that also reads hostile text.

The version the video walks through (a workload authorization grant) is one concrete proposal for that handoff. Whatever you adopt, the invariants are the same:

- **Credentials are issued per task, not per deployment.** Short TTL, audience-restricted.
- **Scope is a list of tools and resources, not a role name.** "Read tickets for tenant 41" beats "support-agent".
- **The model never sees the credential.** The runtime holds it and makes the call; the token is not in the prompt, ever.
- **Delegation narrows.** A sub-agent gets a subset of the parent's authority, never a superset.
- **Every action is attributable** to an agent identity plus an end-user identity, in a log you can query.

:::note The test that finds this in ten minutes
Ask: "If this agent's prompt were replaced by an attacker's prompt right now, what could it reach?" If the answer is "everything the platform can reach", you have a shared-key architecture regardless of how many keys you think you have.
:::

## Where it breaks

- **Token sprawl.** Per-task credentials mean many short-lived tokens. Without a cache and a sane issuer, you add 80 ms to every tool call and a new availability dependency.
- **The confused deputy, reborn.** A service that exchanges tokens for agents must validate that the agent is allowed to act for that user. Skip that check and you have built a token vending machine.
- **Scope explosion.** Teams respond to authorisation errors by widening scopes. In six months every agent has `*` and you are back where you started, with more machinery.
- **Audit without retention.** Per-action logging is the point, but it is also expensive. Decide retention before you ship, not after the first incident.

## What I would ask a team

- Does any agent hold a credential that outlives its task?
- Can you list, for one conversation, every tool call it caused and under which identity?
- If a tool call is denied by policy, does the agent fail closed and tell the user, or retry with a different token?
- Who can mint an agent identity, and is that audited?

If those questions are hard to answer, the fix is not a better prompt. It is an identity layer, and it is cheaper to build at ten agents than at two hundred.
