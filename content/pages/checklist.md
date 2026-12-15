---
title: The LLM system design checklist
seo_title: LLM system design checklist — {{CHECK_COUNT}} checks before you ship
description: {{CHECK_COUNT}} questions to run against an LLM feature before it goes to production, covering cost, latency, context, state, permissions and release. Written for engineers, not committees.
status: draft
lede: Use this before a launch, before a scaling event, and before you accept a model upgrade. Each item is a question with a reason attached, because a checklist you cannot argue with is a checklist nobody uses.
kicker: Checklist
meta: "{{CHECK_COUNT}} checks · {{CHECK_GROUPS}} sections · updated {{UPDATED}}"
---

## How to use it

Run it twice. First alone, marking each item **yes / no / unknown**. Then with whoever owns the system, because half of these are questions only they can answer — and "unknown" is the most useful answer on the page.

Score it as: every `no` is a known risk you have accepted, and every `unknown` is a risk you have not measured. The second kind is what causes incidents.

## Cost

- **Can you state the cost per successful task, not per token?** Token prices hide retry rates, escalations and abandoned sessions; cost per resolved task is the only number a finance review will not argue with.
- **Is there a per-feature token budget, and does anything alert when it is exceeded?** Context drifts upward with every release. Without a budget and an alert, the drift is discovered on the invoice.
- **Do you know your retry rate, and does it appear in the cost model?** A 5% retry rate is a 5% bill increase with no user-visible benefit, and it is invisible unless it is logged.
- **Are you paying full price for input that never changes?** System prompts and tool schemas are identical on every call; if they are not cached, you are paying 10–20× more than necessary for that prefix.
- **Is the expensive path taken deliberately, or by default?** If every request hits the frontier model, routing is a decision you have not made yet.
- **Can you name the single largest cost contributor by feature and by intent?** If not, the next optimisation is a guess.

## Latency

- **Are TTFT and inter-token latency measured separately, with p50 and p95?** They have different causes and different fixes; a single "latency" number cannot be optimised.
- **Do you know your queue depth under peak load?** In production the dominant term in TTFT is often waiting for capacity rather than compute.
- **Is the p95 context length known, and does it explain the p95 latency?** Long prompts cost prefill linearly. One feature with 40k-token inputs can set the tail for the whole product.
- **Does any request make another request wait?** Synchronous work inside an async path, or a long call holding a connection, turns one slow user into many.
- **Are streaming and non-streaming paths measured the same way?** They are different products with different tails; benchmark whichever the user actually experiences.
- **Is there a timeout and a fallback on every model call?** A hung provider call without a timeout is an outage with a long fuse.

## Context

- **Is the context window allocated in one place, with the output reserved first?** If output is not subtracted before retrieval runs, the system will eventually truncate the thing it needed most.
- **Is the token count measured with the model's own tokenizer?** Character-based estimates are off by 20–30% on code and non-English text.
- **Is there a defined drop order when the budget is exceeded?** Degrading predictably beats failing randomly, and the order is a design decision, not a runtime accident.
- **Does retrieval respect the budget it is given?** A retriever returning `top_k=20` into a 6,000-token allocation is not a retrieval bug, it is a contract bug.
- **Is the retrieval hit rate measured, or assumed?** "It found something" is not the same as "the answer was in the context". Sample and label.
- **Do you know how much of the prompt is fixed overhead?** Tool schemas alone can be 30% of a prompt; if it has never been measured, it is larger than you think.

## State and recovery

- **What happens to an in-flight task if the process is killed?** Restart from scratch is a valid answer for stateless calls and an unacceptable one for anything with side effects.
- **Is every side-effecting call idempotent, or does it carry an idempotency key?** At-least-once execution is the only guarantee you actually have; without a key, a retry is a duplicate charge.
- **Can you reconstruct one conversation's full history of actions?** This is the difference between a twenty-minute incident review and a two-day one.
- **Is the conversation state the source of truth, or a projection of one?** If the prompt is the state, you cannot replay, migrate or audit it.
- **Do you cap fan-out, retries and total steps?** An agent that can create work which triggers itself is a fork bomb with a budget.
- **Is there a response when the budget runs out?** The graceful version — "I could not complete this, here is what I did" — has to be built, not discovered.

## Permissions and safety

- **Does the model-bearing process hold a credential broader than one tool?** If yes, scope is a suggestion and an injection is a full compromise.
- **Can the model see any credential at all?** Tokens in prompts, tool results or error strings are one prompt-injection away from exfiltration.
- **Is tool access deny-by-default, with an allowlist per agent?** Capability should be enumerated, not inherited from the platform.
- **When a tool call is denied, is that a handled state?** A denial that throws crashes the loop; a denial the agent can report is a feature.
- **Is untrusted content tagged and separated from instructions?** Retrieved documents, emails and tool output are data; if they are indistinguishable from instructions, you have no boundary.
- **Is there a human gate on irreversible actions?** Money, deletions and outbound communication need a confirmation path, and it needs to be designed rather than prompted.

## Model and release

- **Is there an eval set built from real traffic, versioned with the prompts?** Synthetic tasks test the model; production samples test the product.
- **Does a release require a pass rate, a cost ceiling and a latency ceiling?** Three numbers, written down, or every release is a negotiation.
- **Is the eval set held back in part, so tuning cannot overfit it?** A set used for tuning stops measuring quality.
- **Is the judge's agreement with humans measured?** An unvalidated judge produces confident noise, and it becomes a production dependency if you route on it.
- **Can you name which model version each feature runs on, today?** Model aliases move underneath you; "the default model" is not a version.
- **Is there a documented path to roll back a model change in under an hour?** If a rollback needs a code change and a deploy, it will not happen during an incident.
