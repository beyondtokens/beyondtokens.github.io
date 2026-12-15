---
title: BeyondTokens
---

<section class="bench">
  <div class="bench-inner">
    <div class="bench-main">
      <p class="kicker">System design · LLM products</p>
      <h1>Your prompt is not the <em>architecture</em>.</h1>
      <p class="bench-lede">Anyone can get a demo out of a model. The design work is everything around it: what routes a request, what owns state, what happens when step four of nine fails, and what the expensive path costs when 5% of traffic takes it. This is a catalogue of those decisions — the ones that survive a model swap.</p>
      <div class="bench-actions">
        <a class="btn" href="/patterns/">Read the patterns</a>
        <a class="btn btn-ghost" href="/checklist/">The 36-check review</a>
      </div>
    </div>
    <aside class="plate" aria-label="Site contents">
      <div class="plate-head"><span>Catalogue</span><span>live</span></div>
      <p class="plate-title">System design for LLM products</p>
      <dl style="margin:0">
        <div class="plate-row"><dt>Patterns</dt><dd>{{PATTERN_COUNT}}</dd></div>
        <div class="plate-row"><dt>Review checks</dt><dd>36</dd></div>
        <div class="plate-row"><dt>Field notes</dt><dd>{{NOTE_COUNT}}</dd></div>
        <div class="plate-row"><dt>Course</dt><dd>{{COURSE_COUNT}} lessons</dd></div>
        <div class="plate-row"><dt>Access</dt><dd class="sig">free, no signup</dd></div>
      </dl>
    </aside>
  </div>
</section>

<section class="section">
  <div class="section-inner">
    <div class="section-head">
      <p class="section-num">01</p>
      <div>
        <h2 class="section-title">Six patterns that decide whether it survives production</h2>
        <p class="section-sub">Each entry is: problem, forces, shape, numbers, where it breaks, and the rule for choosing. No tutorials — the forces are the part that transfers.</p>
      </div>
    </div>
    <div class="tracks">
      {{PATTERNS}}
    </div>
    <p style="margin-top:20px"><a class="rail-link" href="/patterns/">The full catalogue →</a></p>
  </div>
</section>

<section class="section">
  <div class="section-inner">
    <div class="band">
      <div>
        <p class="kicker">Free · no email</p>
        <p class="band-lead">36 questions to run against an LLM feature before it ships.</p>
        <p style="margin-bottom:22px">Cost, latency, context, state, permissions, release. Each one is a question with the reason attached, so it can be argued with rather than ticked. Written for the engineer who has to answer them, not for a review committee.</p>
        <a class="btn" href="/checklist/">Open the checklist</a>
      </div>
      <div class="band-side">
        <p>What it catches</p>
        <p>Shared credentials across agents. Retry rates missing from the cost model. Prompts that grow until they truncate. Tasks that lose work on a deploy. Releases decided by vibe.</p>
        <p>Each section takes about ten minutes. Run it alone first, then with whoever owns the system.</p>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="section-inner">
    <div class="section-head">
      <p class="section-num">02</p>
      <div>
        <h2 class="section-title">Field notes</h2>
        <p class="section-sub">Teardowns of specific systems — memory, identity, orchestration, always-on runtimes. Written as engineering notes: what problem it solves, what it costs, where it breaks. Each one has a video walkthrough attached.</p>
      </div>
    </div>
    <div class="rows">
      {{NOTES}}
    </div>
    <p style="margin-top:20px"><a class="rail-link" href="/notes/">All field notes →</a></p>
  </div>
</section>

<section class="section">
  <div class="section-inner">
    <div class="section-head">
      <p class="section-num">03</p>
      <div>
        <h2 class="section-title">When you need a second pair of eyes</h2>
        <p class="section-sub">The writing is free and stays free. If you want someone to look at your specific system, that is a different, paid thing.</p>
      </div>
    </div>
    <div class="band">
      <div>
        <p class="band-lead">You are paying too much per task, or your p95 is embarrassing, or the agent forgets things it shouldn't.</p>
        <ul>
          <li><span>01</span><span><strong>Architecture review.</strong> The six sections of the checklist, applied to your system by someone who has read the code and the traces. Findings arrive as a written report with numbers.</span></li>
          <li><span>02</span><span><strong>Cost and latency audit.</strong> Request-path instrumentation, cost per successful task, and the four decisions that actually move the bill: routing, context discipline, caching, evals.</span></li>
          <li><span>03</span><span><strong>Build sprint.</strong> One deliverable, fixed scope, one to three weeks: an eval harness, a router, a durable agent loop, a retrieval rewrite.</span></li>
        </ul>
        <a class="btn" href="/work-with-me/">How the engagement works</a>
      </div>
      <div class="band-side">
        <p>Working style</p>
        <p>I work on closed-model APIs — Anthropic, OpenAI, Google — and on the open-weight models you serve yourself. I build the small measurement harness before recommending anything, because most LLM architecture arguments are settled by one afternoon of logging.</p>
        <p>No decks. A written document, numbers, and a call to argue with it.</p>
      </div>
    </div>
  </div>
</section>

<section class="section" style="border-bottom:0">
  <div class="section-inner">
    <div class="band">
      <div>
        <p class="kicker">About</p>
        <h2 style="font-size:1.35rem;letter-spacing:-.02em;margin:0 0 14px;max-width:30ch">I design these systems for a living, and write down the parts that generalise.</h2>
        <p>Applied AI on LLMs: the architecture around the model, the closed APIs underneath it, and the systems thinking that keeps a product standing when the model changes. I don't work on image or video models — everything here is text, tools and orchestration.</p>
        <p><a href="/about/">More about the work and the name →</a></p>
      </div>
      <div class="band-side">
        <p>Elsewhere</p>
        <p>Video: <a href="https://www.youtube.com/@BeyondTokensLab" rel="noopener">@BeyondTokensLab</a> on YouTube.</p>
        <p>Short arguments in progress on <a href="https://x.com/BeyondTokensLab" rel="noopener">X</a>.</p>
        <p>Everything on <a href="/rss.xml">RSS</a>.</p>
      </div>
    </div>
  </div>
</section>
