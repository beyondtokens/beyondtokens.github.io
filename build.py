#!/usr/bin/env python3
"""
BeyondTokens static site generator.

No dependencies, no node, no toolchain. Reads content/*.md (with frontmatter),
writes a complete static site into docs/ for GitHub Pages.

    python3 build.py            build the site
    python3 build.py --serve    build + serve on http://localhost:8000

Content model
-------------
content/home.md              -> /
content/pages/*.md           -> /<slug>/
content/inference/*.md       -> /inference/<slug>/   (a series, ordered)
content/notes/*.md           -> /notes/<slug>/
content/inference.md         -> /inference/  (series hub copy)
content/notes.md             -> /notes/      (hub copy)

Frontmatter keys: title, description, slug, order, video, duration, date,
updated, tags, kicker, lede, draft, image.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
TEMPLATES = ROOT / "templates"
OUT = ROOT / "docs"

SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# frontmatter
# --------------------------------------------------------------------------

def parse_front(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end].strip("\n")
    body = text[end + 4:].lstrip("\n")
    meta: dict[str, str] = {}
    for line in raw.split("\n"):
        line = line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        val = val.strip()
        if len(val) > 1 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        meta[key.strip()] = val
    return meta, body


# --------------------------------------------------------------------------
# markdown (deliberate subset: what this site actually uses)
# --------------------------------------------------------------------------

def slugify(text: str) -> str:
    s = re.sub(r"<[^>]+>", "", text)
    s = html.unescape(s).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "section"


def inline(text: str) -> str:
    """Inline markdown -> HTML. Escapes HTML first, so content is safe."""
    s = html.escape(text, quote=False)
    stash: list[str] = []

    def keep_code(m):
        stash.append(m.group(1))
        return f"\x00{len(stash) - 1}\x00"

    s = re.sub(r"`([^`]+)`", keep_code, s)

    def image(m):
        return (f'<img src="{m.group(2)}" alt="{m.group(1)}" loading="lazy" decoding="async">')

    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", image, s)

    def link(m):
        text_, href = m.group(1), m.group(2)
        if href.startswith("http") and "beyondtokens.si" not in href:
            return f'<a href="{href}" rel="noopener">{text_}</a>'
        return f'<a href="{href}">{text_}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{stash[int(m.group(1))]}</code>", s)
    return s


LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def render_md(text: str) -> dict:
    """Returns {'html': str, 'toc': [(level, id, title), ...]}"""
    lines = text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    i, n = 0, len(lines)

    def blank(idx: int) -> bool:
        return not lines[idx].strip()

    while i < n:
        line = lines[i]

        if blank(i):
            i += 1
            continue

        # template placeholder on its own line (filled in after rendering)
        if re.match(r"^\{\{[A-Z_]+\}\}$", line.strip()):
            out.append(line.strip())
            i += 1
            continue

        # fenced code -----------------------------------------------------
        fence = re.match(r"^```(\w*)\s*$", line)
        if fence:
            lang = fence.group(1)
            i += 1
            buf = []
            while i < n and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            attr = f' data-lang="{lang}"' if lang else ""
            out.append(f'<pre class="code"{attr}><code>{html.escape(chr(10).join(buf))}</code></pre>')
            continue

        # directive -------------------------------------------------------
        directive = re.match(r"^:::\s*(\w+)(?:\s+(.*))?$", line)
        if directive:
            kind = directive.group(1)
            arg = (directive.group(2) or "").strip()
            i += 1
            buf = []
            while i < n and not re.match(r"^:::\s*$", lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1
            inner = render_md("\n".join(buf))["html"]
            if kind == "note":
                out.append(
                    f'<aside class="note"><p class="note-label">{inline(arg)}</p>{inner}</aside>'
                )
            elif kind == "fig":
                cap = f"<figcaption>{inline(arg)}</figcaption>" if arg else ""
                out.append(f'<figure class="fig">{inner}{cap}</figure>')
            elif kind == "lede":
                out.append(f'<div class="lede">{inner}</div>')
            elif kind == "wide":
                out.append(f'<div class="wide">{inner}</div>')
            else:
                out.append(inner)
            continue

        # heading ---------------------------------------------------------
        heading = re.match(r"^(#{1,4})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()
            hid = slugify(title)
            toc.append((level, hid, title))
            out.append(f'<h{level} id="{hid}">{inline(title)}</h{level}>')
            i += 1
            continue

        # horizontal rule -------------------------------------------------
        if re.match(r"^(\-{3,}|\*{3,})$", line.strip()):
            out.append('<hr class="rule">')
            i += 1
            continue

        # table -----------------------------------------------------------
        if "|" in line and i + 1 < n and re.match(r"^\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1].strip()):
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f"<th>{inline(c)}</th>" for c in header)
            body = "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in rows
            )
            out.append(f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{body}</tbody></table></div>')
            continue

        # blockquote ------------------------------------------------------
        if line.startswith(">"):
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(lines[i].lstrip(">").strip())
                i += 1
            out.append(f'<blockquote><p>{inline(" ".join(buf))}</p></blockquote>')
            continue

        # list ------------------------------------------------------------
        if LIST_RE.match(line):
            items: list[dict] = []
            ordered = bool(re.match(r"^\s*\d+\.", line))
            while i < n:
                m = LIST_RE.match(lines[i])
                if m:
                    items.append({"indent": len(m.group(1)), "text": m.group(3), "sub": []})
                    i += 1
                    continue
                if blank(i):
                    # allow a single blank line inside a list if next line is an item
                    if i + 1 < n and LIST_RE.match(lines[i + 1]):
                        i += 1
                        continue
                    break
                if items and lines[i].startswith("  ") and not LIST_RE.match(lines[i]):
                    items[-1]["text"] += " " + lines[i].strip()
                    i += 1
                    continue
                break
            tag = "ol" if ordered else "ul"
            base = min(it["indent"] for it in items)
            buf_html = []
            nested = []
            for it in items:
                if it["indent"] > base:
                    nested.append(it["text"])
                else:
                    if nested:
                        buf_html.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in nested) + "</ul>")
                        nested = []
                    buf_html.append(f"<li>{inline(it['text'])}")
                    # close later
            if nested:
                buf_html.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in nested) + "</ul>")
            # rebuild properly: cleaner two-pass
            buf_html = []
            for it in items:
                if it["indent"] > base:
                    buf_html.append("<li>" + inline(it["text"]) + "</li>")
                else:
                    buf_html.append("<li>" + inline(it["text"]) + "</li>")
            # nested items wrapped
            rendered = []
            depth_open = False
            for it in items:
                if it["indent"] > base:
                    if not depth_open:
                        rendered.append("<ul class=\"sub\">")
                        depth_open = True
                    rendered.append("<li>" + inline(it["text"]) + "</li>")
                else:
                    if depth_open:
                        rendered.append("</ul>")
                        depth_open = False
                    rendered.append("<li>" + inline(it["text"]) + "</li>")
            if depth_open:
                rendered.append("</ul>")
            out.append(f'<{tag} class="list">' + "".join(rendered) + f"</{tag}>")
            continue

        # raw html block ---------------------------------------------------
        if line.lstrip().startswith("<"):
            buf = []
            while i < n and lines[i].strip():
                buf.append(lines[i])
                i += 1
            out.append("\n".join(buf))
            continue

        # paragraph --------------------------------------------------------
        buf = []
        while i < n and lines[i].strip() and not re.match(
            r"^(#{1,4}\s|```|:::|>|\-{3,}$|\*{3,}$)", lines[i].strip()
        ) and not LIST_RE.match(lines[i]) and not lines[i].lstrip().startswith("<"):
            buf.append(lines[i].strip())
            i += 1
        if buf:
            out.append(f"<p>{inline(' '.join(buf))}</p>")
        else:
            i += 1

    return {"html": "\n".join(out), "toc": toc}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def read_template(name: str) -> str:
    return (TEMPLATES / name).read_text(encoding="utf-8")


BASE = read_template("base.html")
ARTICLE = read_template("article.html")
HUB = read_template("hub.html")
PAGE = read_template("page.html")


def fill(template: str, values: dict) -> str:
    out = template
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", str(v))
    return out


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def nav_html(current: str) -> str:
    parts = []
    for item in SITE["nav"]:
        cls = []
        if item.get("cls"):
            cls.append(item["cls"])
        if item["href"].rstrip("/") == current.rstrip("/"):
            cls.append("is-current")
        attr = f' class="{" ".join(cls)}"' if cls else ""
        parts.append(f'<a href="{item["href"]}"{attr}>{item["label"]}</a>')
    return "\n      ".join(parts)


def video_thumb(vid: str) -> str:
    return f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg"


def video_embed(vid: str, title: str) -> str:
    """Click-to-load facade: no third-party JS or cookies until the reader asks."""
    return f"""<div class="player" data-video="{vid}" data-title="{esc(title)}">
  <a class="player-poster" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener" aria-label="Play: {esc(title)}">
    <img src="{video_thumb(vid)}" alt="" loading="lazy" decoding="async">
    <span class="player-play" aria-hidden="true"></span>
    <span class="player-meta">{SITE["youtube"]["handle"]} · watch on YouTube</span>
  </a>
</div>"""


def video_object(item: dict) -> dict:
    return {
        "@type": "VideoObject",
        "name": item["title"],
        "description": item["description"],
        "thumbnailUrl": [video_thumb(item["video"])],
        "uploadDate": item["date"] + "T00:00:00-08:00",
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{item['video']}",
        "url": f"https://www.youtube.com/watch?v={item['video']}",
        "publisher": {"@type": "Organization", "name": SITE["name"]},
    }


def breadcrumb(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": idx + 1, "name": name, "item": SITE["url"] + href}
            for idx, (name, href) in enumerate(items)
        ],
    }


def pretty_date(iso: str) -> str:
    try:
        d = dt.date.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{d.day} {d.strftime('%B %Y')}"


# --------------------------------------------------------------------------
# load content
# --------------------------------------------------------------------------

def load_dir(sub: str, kind: str) -> list[dict]:
    items = []
    for path in sorted((CONTENT / sub).glob("*.md")):
        meta, body = parse_front(path.read_text(encoding="utf-8"))
        if meta.get("draft", "").lower() in ("true", "yes"):
            continue
        item = dict(meta)
        item.setdefault("slug", path.stem)
        item["kind"] = kind
        item["body"] = body
        item["order"] = int(meta.get("order", 999))
        rendered = render_md(body)
        item["html"] = rendered["html"]
        item["toc"] = rendered["toc"]
        item["wordcount"] = len(re.findall(r"\w+", re.sub(r"[#*`>|-]", " ", body)))
        items.append(item)
    items.sort(key=lambda x: (x["order"], x.get("date", "")))
    return items


SERIES = load_dir("inference", "course")
NOTES = load_dir("notes", "note")
PAGES = load_dir("pages", "page")
PATTERNS = load_dir("patterns", "pattern")


# --------------------------------------------------------------------------
# page writers
# --------------------------------------------------------------------------

def write_page(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def shell(*, title, description, canonical, body, jsonld=None, og_type="website",
          og_image=None, extra_head="", body_class="", wide=False, noindex=False):
    ld = ""
    if jsonld:
        payload = jsonld if isinstance(jsonld, list) else [jsonld]
        ld = ('<script type="application/ld+json">'
              + json.dumps({"@context": "https://schema.org", "@graph": payload},
                           ensure_ascii=False, separators=(",", ":"))
              + "</script>")
    robots = ('noindex,nofollow' if noindex
              else 'index,follow,max-image-preview:large')
    out = fill(BASE, {
        "TITLE": esc(title),
        "DESC": esc(description),
        "CANON": SITE["url"] + canonical,
        "SITE": SITE["name"],
        "NAV": nav_html(canonical),
        "BODY": body,
        "JSONLD": ld,
        "OG_TYPE": og_type,
        "OG_IMAGE": og_image or (SITE["url"] + "/assets/og.png"),
        "EXTRA_HEAD": extra_head,
        "BODY_CLASS": body_class,
        "ROBOTS": robots,
        "YEAR": str(dt.date.today().year),
        "YOUTUBE": SITE["youtube"]["url"],
        "X": SITE["x"]["url"],
        "RSS": SITE["url"] + "/rss.xml",
        "DESC_SHORT": esc(SITE["tagline"]),
        "FOOT_CHECK": ('<a href="/checklist/">Design checklist</a>'
                       if any(p["slug"] == "checklist" and not is_draft(p) for p in PAGES)
                       else ""),
    })
    return expand(out)


DRAFT_BANNER = (
    '<div class="draft-banner">'
    '<b>Draft</b> <span>Not reviewed by the author yet. Excluded from the index, '
    'the sitemap and the feed.</span>'
    '</div>'
)

RAIL_CHECK_CARD = (
    '<div class="rail-card"><p class="rail-label">Checklist</p>'
    '<p class="rail-text">{{CHECK_COUNT}} questions to run against an LLM feature before it ships.</p>'
    '<a class="rail-link" href="/checklist/">Open it →</a></div>'
)


def is_draft(item: dict) -> bool:
    return str(item.get("status", "")).lower() == "draft"


def published(items: list[dict]) -> list[dict]:
    return [i for i in items if not is_draft(i)]


def _checklist_stats() -> tuple[int, int]:
    """(checks, sections with checks) — counted from the source, never typed by hand."""
    for page in PAGES:
        if page["slug"] == "checklist":
            checks = len(re.findall(r"^- ", page["body"], re.M))
            sections = sum(
                1 for part in re.split(r"^## ", page["body"], flags=re.M)[1:]
                if re.search(r"^- ", part, re.M)
            )
            return checks, sections
    return 0, 0


_TOKEN_CACHE: dict | None = None


def site_tokens() -> dict:
    """Counts and dates that every page can reference. Recomputed on every build."""
    global _TOKEN_CACHE
    if _TOKEN_CACHE is None:
        _TOKEN_CACHE = _compute_tokens()
    return _TOKEN_CACHE


def _compute_tokens() -> dict:
    checks, groups = _checklist_stats()
    everything = [*published(PATTERNS), *published(NOTES), *published(SERIES), *published(PAGES)]
    dates = [i.get("updated") or i.get("date") for i in everything if i.get("updated") or i.get("date")]
    latest = max(dates) if dates else dt.date.today().isoformat()
    try:
        latest_fmt = dt.date.fromisoformat(latest).strftime("%B %Y")
    except ValueError:
        latest_fmt = latest
    today = dt.date.today()
    return {
        "{{CHECK_COUNT}}": str(checks),
        "{{CHECK_GROUPS}}": str(groups),
        "{{PATTERN_COUNT}}": str(len(published(PATTERNS))),
        "{{NOTE_COUNT}}": str(len(published(NOTES))),
        "{{LESSON_COUNT}}": str(len(published(SERIES))),
        "{{PAGE_COUNT}}": str(len(published(PAGES))),
        "{{VIDEO_COUNT}}": str(len([i for i in everything if i.get("video")])),
        "{{WORD_COUNT}}": f"{sum(i['wordcount'] for i in everything):,}",
        "{{UPDATED}}": latest_fmt,
        "{{REV}}": f"{today.year}.{today.month:02d}",
    }


def expand(text: str) -> str:
    for token, value in site_tokens().items():
        text = text.replace(token, value)
    return text


def build_home() -> None:
    meta, body = parse_front((CONTENT / "home.md").read_text(encoding="utf-8"))
    rendered = render_md(body)
    course = published(SERIES)
    patterns = published(PATTERNS)
    notes = sorted(published(NOTES), key=lambda x: x.get("date", ""), reverse=True)[:4]
    total_min = sum(int(i.get("duration_min", 0)) for i in course)

    note_rows = "".join(
        f'<a class="row" href="/notes/{n["slug"]}/">'
        f'<span class="row-date">{pretty_date(n["date"])[:11]}</span>'
        f'<span class="row-title">{inline(n["title"])}</span>'
        f'<span class="row-tag">{n.get("kicker","")}</span>'
        f"</a>"
        for n in notes
    )
    pattern_cards = "".join(
        f'<div class="track">'
        f'<p class="track-num">{p["order"]:02d} / {p.get("kicker","")}</p>'
        f'<h3><a href="/patterns/{p["slug"]}/">{inline(p["title"])}</a></h3>'
        f'<p>{inline(p.get("description",""))}</p>'
        f'</div>'
        for p in patterns
    )

    content = rendered["html"]
    content = content.replace("{{PATTERNS}}", pattern_cards)
    content = content.replace("{{NOTES}}", note_rows)
    content = content.replace("{{COURSE_COUNT}}", str(len(course)))
    content = content.replace("{{COURSE_MINUTES}}", str(total_min))
    content = content.replace("{{NOTE_COUNT}}", str(len(published(NOTES))))
    content = content.replace("{{PATTERN_COUNT}}", str(len(patterns)))

    jsonld = [
        {
            "@type": "Person",
            "@id": SITE["url"] + "/#person",
            "name": SITE["author"]["name"],
            "url": SITE["url"],
            "jobTitle": SITE["author"]["role"],
            "knowsAbout": ["LLM system design", "AI agents", "LLM inference", "API design", "evaluation"],
            "sameAs": [SITE["youtube"]["url"], SITE["x"]["url"]],
        },
        {
            "@type": "WebSite",
            "@id": SITE["url"] + "/#site",
            "url": SITE["url"],
            "name": SITE["name"],
            "description": SITE["description"],
            "publisher": {"@id": SITE["url"] + "/#person"},
        },
    ]

    write_page(OUT / "index.html", shell(
        title=SITE["title"],
        description=SITE["description"],
        canonical="/",
        body=content,
        jsonld=jsonld,
        body_class="home",
    ))


def build_patterns_hub() -> None:
    meta, body = parse_front((CONTENT / "patterns.md").read_text(encoding="utf-8"))
    rendered = render_md(body)
    notes = sorted(published(PATTERNS), key=lambda x: x["order"])

    cards = "".join(
        f'<a class="note-card" href="/patterns/{p["slug"]}/">'
        f'<span class="note-card-date">P{p["order"]:02d} / {p.get("kicker","")}</span>'
        f'<span class="note-card-title">{inline(p["title"])}</span>'
        f'<span class="note-card-desc">{inline(p.get("description",""))}</span>'
        f'<span class="note-card-tags">{" · ".join(t.strip() for t in p.get("forces","").split(","))}</span>'
        f"</a>"
        for p in notes
    )

    body_html = rendered["html"].replace("{{PATTERNS}}", cards)
    jsonld = [
        {
            "@type": "CollectionPage",
            "name": meta["title"],
            "description": meta["description"],
            "url": SITE["url"] + "/patterns/",
            "hasPart": [
                {
                    "@type": "TechArticle",
                    "name": p["title"],
                    "url": SITE["url"] + f"/patterns/{p['slug']}/",
                }
                for p in notes
            ],
        },
        breadcrumb([("Home", "/"), ("Patterns", "/patterns/")]),
    ]

    write_page(OUT / "patterns" / "index.html", shell(
        title=meta["title"] + " · " + SITE["name"],
        description=meta["description"],
        canonical="/patterns/",
        body=fill(HUB, {
            "KICKER": f"Pattern catalogue · {len(notes)} entries",
            "H1": inline(meta["title"]),
            "LEDE": inline(meta.get("lede", "")),
            "META": "Problem · forces · shape · failure modes · decision rule",
            "BODY": body_html,
            "TOC": "",
        }),
        jsonld=jsonld,
        body_class="hub",
    ))


def build_series() -> None:
    meta, body = parse_front((CONTENT / "inference.md").read_text(encoding="utf-8"))
    rendered = render_md(body)
    total_min = sum(int(i.get("duration_min", 0)) for i in SERIES)

    rows = ""
    for m in published(SERIES):
        rows += f"""<a class="lesson" href="/inference/{m['slug']}/">
  <span class="lesson-num">{m['order']:02d}</span>
  <span class="lesson-body">
    <span class="lesson-title">{inline(m['title'])}</span>
    <span class="lesson-desc">{inline(m.get('description',''))}</span>
  </span>
  <span class="lesson-meta">{m.get('duration','')}</span>
</a>"""

    body_html = rendered["html"].replace("{{LESSONS}}", rows).replace("{{TOTAL_MIN}}", str(total_min))

    jsonld = [
        {
            "@type": "Course",
            "name": meta["title"],
            "description": meta["description"],
            "url": SITE["url"] + "/inference/",
            "provider": {"@type": "Person", "name": SITE["author"]["name"], "url": SITE["url"]},
            "isAccessibleForFree": True,
            "numberOfCredits": 0,
            "hasPart": [
                {
                    "@type": "LearningResource",
                    "name": m["title"],
                    "url": SITE["url"] + f"/inference/{m['slug']}/",
                    "timeRequired": f"PT{int(m.get('duration_min', 12))}M",
                }
                for m in SERIES
            ],
        },
        breadcrumb([("Home", "/"), ("Inference course", "/inference/")]),
    ]

    write_page(OUT / "inference" / "index.html", shell(
        title=meta["title"] + " · " + SITE["name"],
        description=meta["description"],
        canonical="/inference/",
        body=fill(HUB, {
            "KICKER": "Course · free · no signup",
            "H1": inline(meta["title"]),
            "LEDE": inline(meta.get("lede", "")),
            "META": f"{len(SERIES)} lessons · {total_min} minutes of video · written versions included",
            "BODY": body_html,
            "TOC": "",
        }),
        jsonld=jsonld,
        body_class="hub",
    ))


def build_notes_hub() -> None:
    meta, body = parse_front((CONTENT / "notes.md").read_text(encoding="utf-8"))
    rendered = render_md(body)
    notes = sorted(published(NOTES), key=lambda x: x.get("date", ""), reverse=True)

    cards = ""
    for n in notes:
        cards += f"""<a class="note-card" href="/notes/{n['slug']}/">
  <span class="note-card-date">{pretty_date(n['date'])}</span>
  <span class="note-card-title">{inline(n['title'])}</span>
  <span class="note-card-desc">{inline(n.get('description',''))}</span>
  <span class="note-card-tags">{' · '.join(t.strip() for t in n.get('tags','').split(','))}</span>
</a>"""

    body_html = rendered["html"].replace("{{NOTES}}", cards)
    jsonld = breadcrumb([("Home", "/"), ("Field notes", "/notes/")])

    write_page(OUT / "notes" / "index.html", shell(
        title=meta["title"] + " · " + SITE["name"],
        description=meta["description"],
        canonical="/notes/",
        body=fill(HUB, {
            "KICKER": f"Field notes · {len(notes)} entries",
            "H1": inline(meta["title"]),
            "LEDE": inline(meta.get("lede", "")),
            "META": "Teardowns of agent systems, memory, identity and orchestration",
            "BODY": body_html,
            "TOC": "",
        }),
        jsonld=jsonld,
        body_class="hub",
    ))


def build_article(item: dict, siblings: list[dict], hub_path: str, hub_title: str) -> None:
    idx = siblings.index(item)
    prev_item = siblings[idx - 1] if idx > 0 else None
    next_item = siblings[idx + 1] if idx + 1 < len(siblings) else None

    def pager(entry, direction: str, label: str) -> str:
        if not entry:
            return ""
        return (f'<a class="pager-link pager-{direction}" href="{hub_path}{entry["slug"]}/">'
                f'<span class="pager-label">{label}</span>'
                f'<span class="pager-title">{inline(entry["title"])}</span></a>')

    toc_html = "".join(
        f'<a class="toc-item toc-l{level}" href="#{hid}">{inline(title)}</a>'
        for level, hid, title in item["toc"] if level == 2
    )
    toc_block = f'<nav class="toc" aria-label="On this page"><p class="toc-label">Contents</p>{toc_html}</nav>' if toc_html else ""

    embed = video_embed(item["video"], item["title"]) if item.get("video") else ""

    meta_bits = [pretty_date(item["date"]) if item.get("date") else ""]
    if item.get("duration"):
        meta_bits.append(item["duration"])
    meta_bits.append(f"{item['wordcount']} words")
    if item["kind"] == "pattern":
        meta_bits = [f"P{item['order']:02d}", f"{item['wordcount']} words",
                     f"updated {pretty_date(item.get('updated', ''))}"]
    meta_line = " ".join(f"<span>{b}</span>" for b in meta_bits if b)

    page = fill(ARTICLE, {
        "KICKER": item.get("kicker", ""),
        "H1": inline(item["title"]),
        "LEDE": inline(item.get("lede", "")),
        "META": meta_line,
        "EMBED": embed,
        "BODY": item["html"],
        "TOC": toc_block,
        "RAIL_CHECK": (RAIL_CHECK_CARD if any(
            p["slug"] == "checklist" and not is_draft(p) for p in PAGES) else ""),
        "PREV": pager(prev_item, "prev", "Previous"),
        "NEXT": pager(next_item, "next", "Next"),
        "HUB_PATH": hub_path,
        "HUB_TITLE": hub_title,
    })

    crumbs = [("Home", "/"), (hub_title, hub_path), (item["title"], f"{hub_path}{item['slug']}/")]
    jsonld = [
        {
            "@type": "TechArticle" if item["kind"] == "pattern" else ("Article" if item["kind"] == "note" else "LearningResource"),
            "headline": item["title"],
            "description": item.get("description", ""),
            "datePublished": item.get("date", ""),
            "dateModified": item.get("updated", item.get("date", "")),
            "url": SITE["url"] + f"{hub_path}{item['slug']}/",
            "author": {"@type": "Person", "name": SITE["author"]["name"], "url": SITE["url"]},
            "publisher": {"@type": "Organization", "name": SITE["name"]},
            "wordCount": item["wordcount"],
            "keywords": item.get("tags", ""),
            "isPartOf": {"@type": "Course" if item["kind"] == "course" else "CollectionPage",
                         "name": hub_title, "url": SITE["url"] + hub_path},
        },
        breadcrumb(crumbs),
    ]
    if item.get("video"):
        jsonld.append(video_object(item))

    write_page(OUT / hub_path.strip("/") / item["slug"] / "index.html", shell(
        title=item["title"] + " · " + SITE["name"],
        description=item.get("description", ""),
        canonical=f"{hub_path}{item['slug']}/",
        body=(DRAFT_BANNER + page) if is_draft(item) else page,
        jsonld=jsonld,
        og_type="article",
        og_image=video_thumb(item["video"]) if item.get("video") else None,
        body_class="article",
        noindex=is_draft(item),
    ))


def build_plain_page(page: dict) -> None:
    path = "/" if page["slug"] == "index" else f"/{page['slug']}/"
    jsonld = breadcrumb([("Home", "/"), (page["title"], path)]) if path != "/" else None

    toc_html = "".join(
        f'<a class="toc-item toc-l{level}" href="#{hid}">{inline(title)}</a>'
        for level, hid, title in page["toc"] if level == 2
    )
    if toc_html:
        rail = ('<div class="article-rail"><nav class="toc" aria-label="On this page">'
                f'<p class="toc-label">Contents</p>{toc_html}</nav>'
                '<div class="rail-card"><p class="rail-label">Contact</p>'
                f'<p class="rail-text">{SITE["consulting"]["email"]}</p>'
                '<a class="rail-link" href="mailto:' + SITE["consulting"]["email"] + '">Send a note →</a>'
                "</div></div>")
    else:
        rail = ""

    page_html = fill(PAGE, {
        "KICKER": page.get("kicker", ""),
        "H1": inline(page["title"]),
        "LEDE": inline(page.get("lede", "")),
        "META": (f'<p class="article-meta"><span>{page["meta"]}</span></p>'
                 if page.get("meta") else ""),
        "BODY": page["html"],
        "TOC": toc_html,
        "RAIL": rail,
        "GRID_CLASS": "" if rail else " no-rail",
    })
    if is_draft(page):
        page_html = DRAFT_BANNER + page_html

    write_page(OUT / (page["slug"] if page["slug"] != "index" else "") / "index.html", shell(
        title=page.get("seo_title", page["title"]) + " · " + SITE["name"],
        description=page.get("description", ""),
        canonical=path,
        body=page_html,
        jsonld=jsonld,
        body_class=f"page page-{page['slug']}",
        noindex=is_draft(page),
    ))


def build_sitemap() -> None:
    urls = [("/", dt.date.today().isoformat(), "1.0")]
    urls.append(("/patterns/", dt.date.today().isoformat(), "0.9"))
    urls.append(("/inference/", dt.date.today().isoformat(), "0.7"))
    urls.append(("/notes/", dt.date.today().isoformat(), "0.8"))
    for p in published(PAGES):
        urls.append((f"/{p['slug']}/", p.get("updated", dt.date.today().isoformat()), "0.6"))
    for p in published(PATTERNS):
        urls.append((f"/patterns/{p['slug']}/", p.get("updated", dt.date.today().isoformat()), "0.9"))
    for m in published(SERIES):
        urls.append((f"/inference/{m['slug']}/", m.get("updated", m.get("date")), "0.7"))
    for n in published(NOTES):
        urls.append((f"/notes/{n['slug']}/", n.get("updated", n.get("date")), "0.8"))

    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for href, lastmod, prio in urls:
        parts.append(f"  <url><loc>{SITE['url']}{href}</loc>"
                     f"<lastmod>{lastmod}</lastmod><priority>{prio}</priority></url>")
    parts.append("</urlset>")
    write_page(OUT / "sitemap.xml", "\n".join(parts))

    write_page(OUT / "robots.txt", "\n".join([
        "User-agent: *",
        "Allow: /",
        "Disallow: /404.html",
        "",
        f"Sitemap: {SITE['url']}/sitemap.xml",
        "",
    ]))

    write_page(OUT / "llms.txt", "\n".join([
        f"# {SITE['name']}",
        "",
        f"> {SITE['description']}",
        "",
        "## Patterns",
        *[f"- [{p['title']}]({SITE['url']}/patterns/{p['slug']}/): {p.get('description','')}" for p in published(PATTERNS)],
        "",
        "## Course",
        *[f"- [{m['title']}]({SITE['url']}/inference/{m['slug']}/): {m.get('description','')}" for m in published(SERIES)],
        "",
        "## Field notes",
        *[f"- [{n['title']}]({SITE['url']}/notes/{n['slug']}/): {n.get('description','')}" for n in published(NOTES)],
        "",
        f"## Contact\n- Email: {SITE['consulting']['email']}",
        "",
    ]))


def build_rss() -> None:
    items = sorted([*published(NOTES), *published(SERIES), *published(PATTERNS)],
                   key=lambda x: x.get("date", ""), reverse=True)[:25]
    entries = []
    for it in items:
        if it["kind"] == "note":
            path = f"/notes/{it['slug']}/"
        elif it["kind"] == "pattern":
            path = f"/patterns/{it['slug']}/"
        else:
            path = f"/inference/{it['slug']}/"
        entries.append(f"""  <item>
    <title>{esc(it['title'])}</title>
    <link>{SITE['url']}{path}</link>
    <guid>{SITE['url']}{path}</guid>
    <pubDate>{it.get('date','')}T09:00:00+00:00</pubDate>
    <description>{esc(it.get('description',''))}</description>
  </item>""")
    write_page(OUT / "rss.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{esc(SITE['name'])}</title>
  <link>{SITE['url']}</link>
  <description>{esc(SITE['description'])}</description>
  <language>en</language>
  <atom:link href="{SITE['url']}/rss.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(entries)}
</channel>
</rss>
""")


def build_404() -> None:
    write_page(OUT / "404.html", shell(
        title="Not found · " + SITE["name"],
        description="That page isn't here.",
        canonical="/404.html",
        body="""<section class="narrow">
  <p class="kicker">404</p>
  <h1 class="page-title">Nothing measured here.</h1>
  <p class="lede">That URL doesn't exist. The useful things are below.</p>
  <p><a class="btn" href="/inference/">The inference course</a> <a class="btn btn-ghost" href="/">Home</a></p>
</section>""",
        body_class="page",
    ))


def copy_static() -> None:
    target = OUT / "assets"
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(STATIC, target)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "CNAME").write_text(SITE["domain"] + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for page in PAGES:
        build_plain_page(page)
    build_home()
    build_series()
    build_notes_hub()
    build_patterns_hub()
    for p in PATTERNS:
        build_article(p, PATTERNS, "/patterns/", "Pattern catalogue")
    for m in SERIES:
        build_article(m, SERIES, "/inference/", "Inference course")
    for nt in sorted(NOTES, key=lambda x: x.get("date", ""), reverse=True):
        build_article(nt, sorted(NOTES, key=lambda x: x.get("date", ""), reverse=True),
                      "/notes/", "Field notes")
    build_404()
    build_sitemap()
    build_rss()
    copy_static()

    pages = list(OUT.rglob("*.html"))
    words = sum(p.get("wordcount", 0) for p in [*SERIES, *NOTES, *PAGES, *PATTERNS])
    drafts = [p for p in [*SERIES, *NOTES, *PAGES, *PATTERNS] if is_draft(p)]
    print(f"built {len(pages)} pages · {words} words · {len(PATTERNS)} patterns · "
          f"{len(SERIES)} lessons · {len(NOTES)} notes")
    if drafts:
        print(f"drafts (noindex, excluded from sitemap/feed): "
              f"{', '.join(d['slug'] for d in drafts)}")
    print(f"output: {OUT}")

    if "--review" in sys.argv:
        write_review()

    if "--serve" in sys.argv:
        serve()


def write_review() -> None:
    """REVIEW.md — the author's checklist for signing off AI-drafted pages."""
    groups = [
        ("Pattern catalogue", "/patterns/", PATTERNS),
        ("Field notes", "/notes/", NOTES),
        ("Course lessons", "/inference/", SERIES),
        ("Pages", "/", PAGES),
    ]
    lines = [
        "# Review queue",
        "",
        "Every page on this site was drafted by an AI assistant. Nothing should carry your",
        "name until you have read it and edited it — that is the whole point of this file.",
        "",
        "Work top to bottom. For each page: read it, change what you disagree with, then",
        "either delete `status: draft` from its frontmatter to publish it, or leave it.",
        "",
        "```",
        "published  = in the sitemap, indexed, listed on the home page",
        "draft      = built and viewable, but noindex + banner + excluded from sitemap/feed",
        "```",
        "",
        "Highest risk first: pages that make claims about how systems behave, and anything",
        "that reads as a personal opinion in your voice.",
        "",
    ]
    total = 0
    for label, base, items in groups:
        if not items:
            continue
        lines += [f"## {label}", "", "| | page | words | status |", "|---|---|---|---|"]
        for it in items:
            total += it["wordcount"]
            status = "draft" if is_draft(it) else "published"
            path = base.rstrip("/") + f"/{it['slug']}/"
            lines.append(f"| [ ] | `{path}` — {it['title']} | {it['wordcount']} | {status} |")
        lines.append("")
    lines += [
        "---",
        "",
        f"{total} words across {sum(len(i) for _, _, i in groups)} pages. "
        "At 250 words a minute that is a bit over "
        f"{round(total / 250 / 60, 1)} hours of reading, plus editing time.",
        "",
        "Regenerate this file any time with `python3 build.py --review`.",
        "",
    ]
    (ROOT / "REVIEW.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {ROOT / 'REVIEW.md'}")


def serve() -> None:
    import functools
    import http.server
    import socketserver
    import webbrowser

    requested = None
    if "--port" in sys.argv:
        try:
            requested = int(sys.argv[sys.argv.index("--port") + 1])
        except (IndexError, ValueError):
            print("--port needs a number, e.g. --port 8100")
            return

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    socketserver.TCPServer.allow_reuse_address = True
    ports = [requested] if requested else list(range(8000, 8011))
    httpd = None
    for port in ports:
        try:
            httpd = socketserver.TCPServer(("", port), handler)
            break
        except OSError:
            continue
    if httpd is None:
        print(f"no free port in {ports[0]}–{ports[-1]}. Run: python3 build.py --serve --port 8123")
        return

    url = f"http://localhost:{httpd.server_address[1]}/"
    print(f"serving docs/ on {url}    (ctrl-c to stop)", flush=True)
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
