---
title: BeyondTokens
---

<section class="bench">
  <div class="bench-inner">
    <div class="bench-main">
      <p class="kicker">Applied LLM systems · inference &amp; agents</p>
      <h1>The layer <em>under</em> the model.</h1>
      <p class="bench-lede">Every LLM product is a thin application on top of two things nobody documents well: the inference stack that serves the tokens, and the agent runtime that decides what to do with them. That layer sets your latency, sets your bill, and causes most of your weird bugs. I read it, measure it, and write the manual that should have shipped with it.</p>
      <div class="bench-actions">
        <a class="btn" href="/inference/">Start the inference course</a>
        <a class="btn btn-ghost" href="/notes/">Read the field notes</a>
      </div>
    </div>
    <aside class="plate" aria-label="Course status">
      <div class="plate-head"><span>Series 01</span><span>Open</span></div>
      <p class="plate-title">How LLM inference actually works</p>
      <dl style="margin:0">
        <div class="plate-row"><dt>Lessons</dt><dd>{{COURSE_COUNT}}</dd></div>
        <div class="plate-row"><dt>Runtime</dt><dd>{{COURSE_MINUTES}} min</dd></div>
        <div class="plate-row"><dt>Format</dt><dd>written + video</dd></div>
        <div class="plate-row"><dt>Access</dt><dd class="sig">free, no signup</dd></div>
        <div class="plate-row"><dt>Field notes</dt><dd>{{NOTE_COUNT}} entries</dd></div>
      </dl>
    </aside>
  </div>
</section>

<section class="section">
  <div class="section-inner">
    <div class="section-head">
      <p class="section-num">§01</p>
      <div>
        <h2 class="section-title">Two things, both about the same layer</h2>
        <p class="section-sub">Everything here is one of these. There is no news roundup, no tool directory, no "top 10 prompts".</p>
      </div>
    </div>
    <div class="tracks">
      <div class="track">
        <p class="track-label">Track A · Evergreen</p>
        <h3>How LLM inference actually works</h3>
        <p>A written course on what happens between your HTTP request and the first streamed token: prefill, decode, the KV cache, GPU memory ceilings, batching, and the arithmetic that turns a GPU-hour into a price per million tokens.</p>
        <p class="track-meta">{{COURSE_COUNT}} lessons · {{COURSE_MINUTES}} min · written version of every lesson</p>
        <a class="track-link" href="/inference/">Open the course</a>
      </div>
      <div class="track">
        <p class="track-label">Track B · Current</p>
        <h3>Field notes on agent systems</h3>
        <p>Teardowns of new agent infrastructure — memory, identity, orchestration, always-on runtimes — written as engineering notes rather than summaries: what problem it solves, what it costs, and where it will break in your stack.</p>
        <p class="track-meta">Updated most weeks · {{NOTE_COUNT}} entries so far</p>
        <a class="track-link" href="/notes/">Read the notes</a>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="section-inner">
    <div class="section-head">
      <p class="section-num">§02</p>
      <div>
        <h2 class="section-title">Latest field notes</h2>
        <p class="section-sub">Each note has a video walkthrough attached. The writing is here because text is searchable and skimmable; the video is for the parts that need a diagram moving.</p>
      </div>
    </div>
    <div class="rows">
      {{NOTES}}
    </div>
    <p style="margin-top:22px"><a class="rail-link" href="/notes/">All field notes →</a></p>
  </div>
</section>

<section class="section">
  <div class="section-inner">
    <div class="section-head">
      <p class="section-num">§03</p>
      <div>
        <h2 class="section-title">Who this is for — and the work I take</h2>
        <p class="section-sub">The writing is free and always will be. If you need someone to look at your specific stack, that is a different, paid thing.</p>
      </div>
    </div>
    <div class="band">
      <div>
        <p class="band-lead">You are paying too much per token, or your p95 is embarrassing, or your agent forgets things it shouldn't.</p>
        <ul>
          <li><span>01</span><span><strong>Inference cost and latency audit.</strong> We map your request path, measure TTFT and inter-token latency against your SLO, and find the four decisions that actually move the bill: model tier, context discipline, caching, and routing.</span></li>
          <li><span>02</span><span><strong>Agent architecture review.</strong> Memory, tool permissions, state, retries and failure handling. Reviewed against how these systems fail in production, not against a demo.</span></li>
          <li><span>03</span><span><strong>Build sprints.</strong> Small, fixed-scope work: an eval harness, a router, a retrieval rewrite, an agent that survives restarts. One to three weeks, one engineer, no staff augmentation.</span></li>
        </ul>
        <a class="btn" href="/work-with-me/">How the engagement works</a>
      </div>
      <div class="band-side">
        <p>Working style</p>
        <p>I work on closed-model APIs — Anthropic, OpenAI, Google, and the open-weight models you serve yourself. I build the small measurement harness before I recommend anything, because most LLM cost and quality arguments are settled by one afternoon of logging.</p>
        <p>No decks. Findings arrive as a written report with numbers, and a call to walk through it.</p>
      </div>
    </div>
  </div>
</section>

<section class="section" style="border-bottom:0">
  <div class="section-inner">
    <div class="band">
      <div>
        <p class="kicker">About</p>
        <h2 style="font-size:1.5rem">I'm Anukriti. I read API docs and GPU spec sheets for fun, which is a strange thing to admit in public.</h2>
        <p>My background is applied AI on LLMs: the closed-model APIs, the serving stacks underneath them, and the systems thinking that keeps a product standing when the model changes underneath it. I don't work on image or video generation models — everything here is text, tokens and the machinery around them.</p>
        <p><a href="/about/">More about the work and why it's called BeyondTokens</a></p>
      </div>
      <div class="band-side">
        <p>Elsewhere</p>
        <p>The same material as video: <a href="https://www.youtube.com/@BeyondTokensLab" rel="noopener">@BeyondTokensLab</a> on YouTube.</p>
        <p>Short notes and arguments in progress on <a href="https://x.com/BeyondTokensLab" rel="noopener">X</a>.</p>
        <p>The whole site is on <a href="/rss.xml">RSS</a>.</p>
      </div>
    </div>
  </div>
</section>
