# beyondtokens.si

Static site for **BeyondTokens** — system design patterns for LLM products, field
notes, a foundations course, and the consulting page. No framework, no node, no
build service. One Python file generates `docs/`, which GitHub Pages serves.

```
.
├── build.py               generator (stdlib only)
├── content/
│   ├── site.json          name, url, nav, author, contact
│   ├── home.md            the home page
│   ├── patterns.md        pattern catalogue hub copy
│   ├── notes.md           field-notes hub copy
│   ├── inference.md       course hub copy
│   ├── pages/             about, work-with-me, checklist
│   ├── patterns/          design patterns (order: 1–6)
│   ├── notes/             field notes
│   └── inference/         lessons (order: 0–7)
├── templates/             base, article, hub, page
├── static/                css, fonts, favicon, og image
├── brand/                 logo mark, avatars, banner, palette
└── docs/                  GENERATED — this is what Pages serves
```

## Build and preview

```bash
python3 build.py                     # writes docs/
python3 build.py --serve             # writes docs/, serves it, opens a browser
python3 build.py --serve --port 8123 # if 8000-8010 are taken
python3 build.py --review            # also writes REVIEW.md (local, gitignored)
```

Requires Python 3.8+. No dependencies to install.

## Draft pages

Add `status: draft` to any page's frontmatter and it is:

- built and viewable, so you can read it locally,
- marked with a visible "Draft" banner,
- `noindex,nofollow` so Google never sees it,
- excluded from `sitemap.xml`, `rss.xml`, `llms.txt`, the home page and the footer.

Delete the line to publish. The build prints which pages are still drafts.

**Why this exists:** every page here was drafted by an AI assistant. A page should
only carry your name once you have read it and edited it. `python3 build.py --review`
writes `REVIEW.md` — every page in reading order, with word count and status — so the
sign-off is a finite job rather than a vibe.

## Publishing an update

1. Add or edit a `.md` file in `content/`.
2. Run `python3 build.py`.
3. `git add -A && git commit -m "new note: ..." && git push`.

GitHub Pages serves `docs/` from `main`. Nothing else runs.

## Writing a new field note

Create `content/notes/my-slug.md`:

```markdown
---
title: The headline, written the way someone would search for it
description: One sentence, 150–160 characters, used as the meta description.
slug: my-slug
video: dQw4w9WgXcQ          # YouTube video id, enables the player + VideoObject schema
duration: 12:34
duration_min: 13
date: 2026-12-20
updated: 2026-12-20
kicker: Memory               # one word: Memory, Identity, Runtime, Architecture
lede: The standfirst. Two sentences. This is what appears under the title.
tags: agent memory, retrieval, vector search
---

Body in markdown. `##` headings become the margin contents list.
```

Then run the build. The note appears on `/notes/`, on the home page if it is among
the four newest, in `rss.xml`, in `sitemap.xml` and in `llms.txt` — all generated.

**Writing rules that keep the SEO honest:** put the searched phrase in the title, not
in the subtitle. One idea per `##`. Use tables for anything with numbers, because
people copy tables. Never publish a lesson page without the written version — a
video-only page is invisible to a search engine.

## Writing a new lesson

Same frontmatter plus `order: 8`, and put it in `content/inference/`. The course hub,
the prev/next pager and the `Course` schema all pick it up from `order`.

## Writing a new pattern

The catalogue is the core asset, so new entries go there first. `content/patterns/my-pattern.md`:

```markdown
---
title: The claim, phrased the way an engineer would say it
description: One sentence. Used as the meta description and the card body.
slug: my-pattern
order: 7
kicker: Routing            # one word: Routing, Context, State, Permissions, Quality, Caching
lede: The standfirst, two sentences.
forces: cost per task, quality floor, tail latency
updated: 2026-12-20
tags: ...
---

## The problem
## Forces          (a table: force → what it pushes you toward)
## Shape
## Numbers
## Where it breaks
## Decision rule
```

The fixed section order is the point: the **forces** section is what makes it a
pattern rather than a tutorial. Keep it.

## Supported markdown

Deliberately small: headings, paragraphs, bold/italic/inline code, fenced code blocks,
lists (one nesting level), tables, blockquotes, links, images, `---` rules, and raw HTML
passthrough. Plus two directives:

```markdown
:::note Label for the margin
Body text.
:::

:::fig Caption that appears under the figure
<svg …>…</svg>
:::
```

## Design notes

Graphite sheet (`#0B0D0F`), hairline rules, one signal amber (`#FFB224`), no rounded
corners anywhere. `Archivo` for voice, `JetBrains Mono` for every number, label and
table header — both self-hosted and subset to latin, so no third-party font request.

The recurring device is the **spec plate** and the **rule-and-number** pairing: values
sit in mono, right-aligned, joined to their label by dotted leaders, the way a datasheet
does it. Prose headings auto-number via CSS counters, so nothing has to be renumbered by
hand.

Dark only, by choice. There is no theme toggle to maintain and no flash of the wrong
theme.

## Not in this repo

Hosting, DNS, mailbox and account details are kept in `OPS.md` on the author's machine.
That file is gitignored on purpose — ops notes do not belong in a public repository.
