# BeyondTokens — brand

The mark is a monogram: **BT.** set in Archivo ExtraBold (800), where the full
stop is not a dot but a solid amber square — a token. It reads at 32 px, it is
one colour, and it belongs to no one else.

*Previous mark: a 2×2 grid of squares with one amber cell. That is Emergent
Labs' logo (emergentlabs.dev) almost exactly — same grid, same amber, same dark
palette — so it was replaced. Do not reintroduce it.*

## The system

Three pieces, used in different places, never stacked twice:

| piece | what it is | where it goes |
|---|---|---|
| **wordmark** | `BeyondTokens` + superscript `si` | site header, banner, lockup, decks — standalone, no symbol beside it |
| **monogram** | `BT.` | avatars, OG card corner, anywhere square |
| **favicon cut** | `B.` (drops the T) | favicon and anything under 32 px |

## Files

| file | use |
|---|---|
| `mark.svg` | the monogram, transparent, vector paths (no font needed) |
| `avatar.svg` | monogram on graphite, 1:1 master |
| `avatar-800.png` | **YouTube profile picture** — upload this |
| `avatar-400.png` | **X / Twitter profile picture** — upload this |
| `banner-2048x1152.png` | **YouTube channel banner** — upload this |
| `favicon.svg` | `B.` cut, already wired as `/assets/favicon.svg` |
| `apple-touch-icon.png` | 180×180, already wired |
| `lockup-1600x440.png` | wordmark alone, for decks and README headers |

## Where to upload

YouTube: Studio → Customisation → Branding → **Picture** (`avatar-800.png`),
**Banner image** (`banner-2048x1152.png`). Banner content sits inside the
1235×338 centre safe area.

X: Profile → Edit profile → **Profile picture** (`avatar-400.png`).

## Colour

| token | hex | use |
|---|---|---|
| graphite | `#0B0D0F` | background — never pure black |
| paper | `#E9ECEE` | letters, wordmark on dark |
| amber | `#FFB224` | the full stop, the one accent |
| ink-2 | `#A2ACB4` | secondary text, taglines |
| line | `#232A2F` | hairlines, rules, grid lines at low alpha |

One accent. Amber is a pointer, not a background: the full stop, the live status
dot, one phrase in a headline. If two things on a screen are amber, one is wrong.

## Type

- **Archivo** — wordmark 700, tracking −0.04em; monogram 800, tracking −0.055em.
- **JetBrains Mono** — labels, metadata, numbers, uppercase, tracking 0.12em.
- Both are subset in `static/fonts/`; no other face is on-brand.

## Rules

- Clear space: one full-stop square on every side of the monogram.
- Minimum sizes: monogram 24 px tall; below that switch to `B.`.
- The full stop is always square, always amber, always on the baseline.
- Do not outline, round, gradient, shadow, or re-space the letters.
- On light surfaces invert paper/graphite and keep amber as-is.
