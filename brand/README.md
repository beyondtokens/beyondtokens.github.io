# BeyondTokens — brand

The mark is a 2×2 grid of squares — three paper-white cells, one amber. Read it
as a context window: most of it is tokens, the cell that matters is the one you
design around. It is the same grid the site is laid out on, so the logo, the
favicon and the page furniture are one system rather than three.

## Files

| file | use |
|---|---|
| `mark.svg` | the mark alone, transparent background, vector |
| `avatar.svg` | mark on graphite, square 1:1 — master for social avatars |
| `avatar-800.png` | **YouTube profile picture** (upload this) |
| `avatar-400.png` | **X / Twitter profile picture** (upload this) |
| `banner-2048x1152.png` | **YouTube channel banner** (upload this) |
| `favicon.svg` | favicon, already wired into the site as `/assets/favicon.svg` |
| `apple-touch-icon.png` | 180×180, already wired into the site |
| `lockup-1600x440.png` | horizontal lockup for decks, README headers, press |

## Where to upload

YouTube: Studio → Customisation → Branding → **Picture** (`avatar-800.png`) and
**Banner image** (`banner-2048x1152.png`). The banner's content sits inside the
1235×338 centre safe area, so nothing important is cropped on any device.

X: Profile → Edit profile → **Profile picture** (`avatar-400.png`).

## Colour

| token | hex | use |
|---|---|---|
| graphite | `#0B0D0F` | page and avatar background — never pure black |
| paper | `#E9ECEE` | the three ink cells, wordmark on dark |
| amber | `#FFB224` | the fourth cell; the only accent colour |
| ink-2 | `#A2ACB4` | secondary text, taglines |
| line | `#232A2F` | hairlines, rules, grid lines at low alpha |

One accent. Amber is a pointer, not a background: it marks the cell, the live
status dot, the single phrase in a headline. If two things on a screen are
amber, one of them is wrong.

## Type

- Wordmark: **Archivo**, weight 700, tracking −0.04em, sentence-case `BeyondTokens`
  with a superscript `si` in JetBrains Mono, amber.
- Labels, metadata, numbers: **JetBrains Mono**, uppercase, tracking 0.12em.
- Both are already subsets in `static/fonts/` — no other face is on-brand.

## Rules

- Clear space around the mark: one cell width on every side, minimum.
- Minimum sizes: mark 16 px, lockup 120 px wide. Below that, use the mark alone.
- Do not recolour the amber cell, outline the squares, round the corners, add
  gradients or shadows, or set the wordmark in a different weight.
- On light surfaces, swap paper for graphite and keep amber as-is.

## Geometry

Cells are 13×13 with a 4-unit gap in a 40-unit box, mark centred. The amber cell
is the top-right cell of the grid. Everything in this folder derives from those
numbers — change them in one place and re-export, don't nudge individual files.
