# BeyondTokens — brand

The mark is a route: two nodes joined by an elbow, and a third node at the end
of the line — filled, and in the only accent colour on the site. Three points on
a path through a system; the end of the route is the part you designed.

## What was rejected, and why

Keep this list. Every one of these looked fine in isolation and was wrong.

| rejected | collision |
|---|---|
| 2×2 grid, one cell coloured | Emergent Labs (emergentlabs.dev) |
| monogram `BT.` | nobody's — but it says nothing and reads as a default |
| outline square + corner square | Hego Consulting (hego-consulting.de) — box-and-dot |
| amber on graphite as the palette | Emergent Labs, Hego Consulting — same dark + amber combination |

Node-and-line paths exist elsewhere too (mxops, Repo Team, Unter Transport), so
the shape is not unique — the combination of this exact shape, lime on graphite,
and Archivo/JetBrains Mono is.

## Files

| file | use |
|---|---|
| `mark.svg` | the route mark, transparent, vector |
| `avatar.svg` | mark on graphite, 1:1 master |
| `avatar-800.png` | **YouTube profile picture** — upload this |
| `avatar-400.png` | **X / Twitter profile picture** — upload this |
| `banner-2048x1152.png` | **YouTube channel banner** — upload this |
| `favicon.svg` | favicon, wired as `/assets/favicon.svg` |
| `apple-touch-icon.png` | 180×180, wired into the site |
| `lockup-1600x440.png` | mark + wordmark, for decks and README headers — **not** an avatar |
| `watermark-150.png` | 150×150 transparent PNG — YouTube "Video watermark" slot |

## Where to upload

YouTube: Studio → Customisation → Branding → **Picture** (`avatar-800.png`),
**Banner image** (`banner-2048x1152.png`). Banner content sits inside the
1235×338 centre safe area.

X: Profile → Edit profile → **Profile picture** (`avatar-400.png`).

## Colour

| token | hex | use |
|---|---|---|
| graphite | `#0B0D0F` | background — never pure black |
| paper | `#E9ECEE` | nodes, lines, wordmark |
| signal | `#C8F25E` | the end node, the superscript `si`, links, one phrase in a headline |
| ink-2 | `#A2ACB4` | secondary text, taglines |
| line | `#232A2F` | hairlines, rules, grid lines at low alpha |

In CSS this is the single custom property `--signal`. Change it there, rebuild,
and re-export the brand PNGs — it should not appear as a literal hex anywhere
else.

## Type

- **Archivo** — wordmark 700, tracking −0.04em; headings.
- **JetBrains Mono** — labels, metadata, numbers, uppercase, tracking 0.12em.
- Both are subset in `static/fonts/`; no other face is on-brand.

## Rules

- The final node is always the signal colour; the first two are always paper.
- Clear space: one node diameter on every side.
- Minimum size: 20 px on the short edge. Below that the mark becomes a dot.
- Do not rotate, outline, round the nodes, or add gradients/shadows.
- On light surfaces: invert paper/graphite, keep signal as-is.

## Geometry

100-unit box. Path `M24 76 V42 H62`, stroke 8. Nodes: (24,76) r9, (24,42) r9,
(62,42) r10 in signal. Group translated by (6.5, −8.5) to centre the ink at (50,50).
Avatar scales that group by 0.78 inside the 100-unit square; favicon by 0.84.
