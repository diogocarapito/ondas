# ondas — brand kit (Chromatic ring)

The ring is the 12 notes of the chromatic scale, starting at C at the top and going clockwise. The C, E and G segments are lit (a C major triad). Inside it is a 3:2 Lissajous figure, the scope trace. In the wordmark the mark stands in for the "o" of **ondas**.

## Colours
| Token | Hex | Use |
|---|---|---|
| night | `#0d0b17` | App/icon background |
| panel | `#16131f` | Panels |
| line | `#29233a` | Borders, grid |
| dim-note | `#4b3f78` | Unlit ring segments |
| violet (accent) | `#a78bfa` | Active controls, held white keys, meters |
| trace | `#c4b5fd` | Scope trace In 1 / logo figure on dark |
| pink (lit) | `#f472b6` | Lit notes, In 2, held black keys, cursors |
| mist (text) | `#ece8f5` | Text on dark |
| muted text | `#a39bb9` | Secondary text on dark |
| clip | `#ff4d4d` | Clip LEDs only |

On light backgrounds: figure `#7c5cf0`, unlit segments `#c9bff0`, text `#0d0b17`.

## Type
- Wordmark: **Space Grotesk Bold**. In the SVGs here the letters are converted to outlines, so the font doesn't need to be installed.
- App UI: IBM Plex Sans (labels) + IBM Plex Mono (numbers and readouts).

## Files
- `svg/ondas-icon.svg`: app icon with the rounded tile. `svg/ondas-icon-small.svg`: thicker strokes, for 32 px and below.
- `svg/ondas-mark.svg`: the mark alone, transparent background.
- `svg/ondas-wordmark-on-dark.svg`, `svg/ondas-wordmark-on-light.svg`
- `png/`: icon from 16 to 1024 px, plus wordmark PNGs.
- `app-icons/`: ready for Briefcase (`icon = "resources/ondas"` → copy these into `resources/`): `ondas.icns` (macOS), `ondas.ico` (Windows), `ondas-16…512.png` (Linux). `favicon.ico` is for the GitHub Pages site.
