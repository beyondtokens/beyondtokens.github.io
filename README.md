# beyondtokens.si

Static site for **BeyondTokens** — the inference course, the field notes, and the consulting page.
No framework, no node, no build service. One Python file generates `docs/`, which GitHub Pages serves.

```
.                          source
├── build.py               generator (stdlib only)
├── content/
│   ├── site.json          name, url, nav, author, contact
│   ├── home.md            the home page
│   ├── inference.md       course hub copy
│   ├── notes.md           field-notes hub copy
│   ├── pages/             about, work-with-me
│   ├── inference/         8 lessons (order: 0–7)
│   └── notes/             field notes
├── templates/             base, article, hub, page
├── static/                css, fonts, favicon, og image
└── docs/                  GENERATED — this is what Pages serves
```

## Build and preview

```bash
python3 build.py            # writes docs/
python3 build.py --serve    # writes docs/ and serves http://localhost:8000
```

Requires Python 3.9+. No dependencies to install.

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

Then run the build. The note appears on `/notes/`, on the home page if it is among the four newest, in `rss.xml`, in `sitemap.xml` and in `llms.txt` — all generated.

**Writing rules that keep the SEO honest:** put the searched phrase in the title, not in the subtitle. One idea per `##`. Use tables for anything with numbers, because people copy tables. Never publish a lesson page without the written version — a video-only page is invisible to a search engine.

## Writing a new lesson

Same frontmatter plus `order: 8`, and put it in `content/inference/`. The course hub, the prev/next pager and the `Course` schema all pick it up from `order`.

## Supported markdown

Deliberately small: headings, paragraphs, bold/italic/inline code, fenced code blocks, lists (one nesting level), tables, blockquotes, links, images, `---` rules, and raw HTML passthrough. Plus three directives:

```markdown
:::note Label for the margin
Body text.
:::

:::fig Caption that appears under the figure
<svg …>…</svg>
:::
```



## Notes on the design

Paper, ink, one signal colour, hairlines instead of shadows. Serif for voice (`Newsreader`), mono for anything measured (`Space Mono`). Both self-hosted, subset to latin, so there is no third-party font request. Dark mode follows the OS, and it is deliberately not neon.

The recurring device is the **token ruler**: a measured bar used for dividers and for figures. It is the one visual motif; everything else is typography and rules.
