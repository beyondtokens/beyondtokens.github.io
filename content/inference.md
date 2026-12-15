---
title: How LLM Inference Actually Works
description: A free written course on the inference stack behind every LLM API — prefill and decode, KV cache arithmetic, GPU memory ceilings, continuous batching, vLLM vs SGLang, multi-GPU parallelism, and the cost per million tokens.
lede: The foundations section. If you design LLM systems, you can ship for a year without knowing any of this — and then one day the bill, the p95 or the capacity plan stops making sense. Lessons on the machinery underneath the API, written from the outside in.
kicker: Foundations · {{LESSON_COUNT}} lessons
---

Every LLM product eventually hits the same wall: the model is fine, but the thing serving it is slow, expensive, or falling over under load. The people who can reason about that wall get to make different decisions than the people who can't.

This course is the version I wish existed when I started pulling apart serving stacks. It is deliberately narrow. No transformers-from-scratch, no training, no fine-tuning. Only the machinery that runs after a model is trained and before a user sees a word.

:::note How to use it
Read the written lesson first — it is the part you can search, quote and skim. Then watch the video if you want the diagrams moving. Each lesson stands alone, but 01, 02 and 03 build the vocabulary the rest of the course assumes.
:::

## What you need to know already

You should be comfortable with what a neural network layer does, what a token is, and roughly what a GPU is good at. You do not need linear algebra beyond matrix multiplication meaning "a lot of multiply-adds", and you do not need to have served a model before.

<hr class="rule">

## The lessons

{{LESSONS}}

<hr class="rule">

## What you will be able to do afterwards

- Read a GPU spec sheet and say what it implies for your model, instead of comparing TFLOPS.
- Estimate KV cache size, context limits and concurrent user count on the back of an envelope.
- Explain why your first token takes 900 ms and the rest arrive at 40 tokens per second — and which of the two you can actually fix.
- Choose between a managed API, a self-hosted engine, and a bigger GPU with an argument that survives a finance review.
- Compute cost per million tokens from first principles, including the capacity you pay for and never use.

## What this course does not cover

Training, fine-tuning, RLHF, and anything to do with diffusion or image models. It also does not cover the vendor-specific quirks of any single cloud. The numbers use H100 SXM as the reference GPU because it is the most documented, and the arithmetic transfers to whatever you are actually renting.
