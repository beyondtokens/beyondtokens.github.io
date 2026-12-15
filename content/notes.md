---
title: Field notes
description: Engineering notes on agent systems — memory, identity, orchestration and always-on runtimes. What the new infrastructure solves, what it costs, and where it breaks in a real stack.
lede: A new agent framework or paper lands every week, and most coverage tells you what it claims rather than what it changes. These are the notes I write after reading the thing: the problem it is actually solving, the cost it moves, and the failure mode it introduces.
kicker: Field notes
---

## What these notes are

Each note is written to answer three questions, in this order:

1. **What was the actual problem?** Not the marketing framing — the engineering constraint that made someone build this.
2. **What is the mechanism?** Short enough to hold in your head, specific enough to argue with.
3. **Where does it break?** Every design that solves concurrency, memory or identity creates a new failure surface. That is the part that matters when you are choosing.

:::note Why not just watch the video
Because you cannot search a video. Each note links to the video walkthrough for the same material — the video gives you the moving diagram, the note gives you the paragraph you can send to a colleague at 11pm.
:::

## The bias in the selection

I pick things that touch the parts of an LLM product that are expensive to get wrong: how state is stored and retrieved, how agents are identified and authorised, how work is scheduled, and what happens when the model is not the bottleneck. I am not covering image, video or speech models here — that is a different set of constraints and I do not work on them.

<hr class="rule">

{{NOTES}}
