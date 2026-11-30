# Awesome AECO Brand Kit

Official logos, color tokens, OpenGraph social preview assets, and embeddable badges for **Awesome AECO**.

> **Important:** All assets in this directory are governed by [TRADEMARK.md](../TRADEMARK.md) and are **excluded** from the CC0 1.0 dedication that applies to `readme.md`.

---

## Color Palette — "Maker Blueprint"

The brand reads like a drafting table: blueprint-blue sheets, a red drafting compass, maker-yellow highlights, thick black outlines, hard offset shadows and a light drafting grid.

| Token | Hex | Role |
| --- | --- | --- |
| **Blueprint Blue** | `#1E88E5` | Primary brand surface (logo sheet), large accents |
| **Blueprint Blue Deep** | `#1565C0` | Link and accent text on light backgrounds (passes WCAG AA) |
| **Blueprint Cyan** | `#4FC3F7` | Sheet grid lines, dark-mode accent and links |
| **Signal Red** | `#E53935` | The compass; sponsor/commercial accents only |
| **Maker Yellow** | `#FFD600` | Highlights: wordmark shadow, eyebrow labels, primary buttons |
| **Ink Black** | `#111111` | Outlines and text in light mode |
| **Graphite** | `#4A4A4A` | Secondary text |
| **Paper White** | `#FCFCFA` | Page background |
| **Grid Blue** | `#CFE3F6` | Drafting-grid lines |
| **Blueprint Navy** | `#0C1729` | Dark-mode page background |
| **Verified Green** | `#15803D` | `Awesome AECO: verified` badge accent |

**Type:** Archivo 800–900 (display, uppercase wordmark), Inter (body), JetBrains Mono (labels, tags, stats). Logo and social-card text is converted to outlines, so the SVGs need no fonts installed.

**Shape:** 3px black outlines on cards, buttons and panels (2px on chips, inputs and small labels), hard offset shadows (no blur), 4–8px corners. In dark mode the outlines are Slate and the shadows are Blueprint Blue Deep, because black does not show on navy.

The same tokens ship as CSS in the website repository (`design-system/tokens.css`).

### Supporting UI tokens (website)

These support the palette in the website UI. They are not logo or marketing colors.

| Token | Light | Dark | Role |
| --- | --- | --- | --- |
| `--bg-paper` | `#FFFFFF` | `#13233D` | Cards and panels |
| `--bg-surface` | `#F4F8FC` | `#182C4B` | Subtle filled areas |
| `--ink-primary` | `#111111` | `#F5F7FA` | Body text |
| `--ink-muted` | `#4A4A4A` | `#B6C2D4` | Secondary text |
| `--accent-hover` | `#0D47A1` | `#81D4FA` | Link hover |
| `--border-color` | `#111111` | `#8EA3C4` (Slate) | Outlines |
| `--divider` | `#D6DDE6` | `#243B5E` | Hairline dividers |
| `--verified` | `#15803D` | `#4ADE80` | Verified status text |
| `--warn` | `#B45309` | `#FBBF24` | Warning status text |
| `--sponsor-tint` | `#FFF8D6` | `#2B2A17` | Background of labeled sponsor blocks |
| `--maker-yellow-deep` | `#F2B800` | `#F2B800` | Yellow hover state |
| `--signal-red-deep` | `#C62828` | `#C62828` | Red hover state |
| `--code-bg` | `#111111` | `#050B16` | Code blocks |
| `--scrollbar-track` | `#E4E4E4` | `#0C1729` | Scrollbar track |

---

## Logos & Social Assets

| Asset | File | Intended Use |
| --- | --- | --- |
| Square Icon (SVG) | [`icon.svg`](icon.svg) | Editable vector icon, favicons (`512×512`) |
| Square Icon (PNG) | [`icon.png`](icon.png) | GitHub Organization avatar and raster app icons (`512×512`) |
| Favicon | [`favicon.ico`](favicon.ico) | Legacy browser favicon with 16, 32 and 48 px frames |
| Apple Touch Icon | [`apple-touch-icon.png`](apple-touch-icon.png) | iOS/iPadOS home-screen icon (`180×180`) |
| App Icon 192 | [`icon-192.png`](icon-192.png) | Web app manifest icon (`192×192`) |
| Maskable App Icon | [`icon-maskable-512.png`](icon-maskable-512.png) | Web app manifest `maskable` icon: the tile sits inside the central safe zone on Paper White (`512×512`) |
| Light Logo | [`logo-light.svg`](logo-light.svg) | Compass mark + stacked wordmark for light backgrounds, documentation headers, slides |
| Dark Logo | [`logo-dark.svg`](logo-dark.svg) | Same lockup with a paper-white wordmark for dark backgrounds |
| OpenGraph Card (SVG) | [`og-card.svg`](og-card.svg) | Editable vector source (`1200×630`) |
| OpenGraph Card (PNG) | [`og-card.png`](og-card.png) | GitHub social preview, LinkedIn/X/Slack OpenGraph meta tag (`1200×630`) |
| LinkedIn Banner (SVG) | [`linkedin-banner.svg`](linkedin-banner.svg) | Editable vector source for LinkedIn Company Page banner (`2256×382`) |
| LinkedIn Banner (PNG) | [`linkedin-banner.png`](linkedin-banner.png) | Ready-to-upload 2× retina LinkedIn Company Page banner (`2256×382`) |
| Social Banner (SVG) | [`social-banner.svg`](social-banner.svg) | Editable vector source for X and Bluesky profile banners (`1500×500`) |
| Social Banner (PNG) | [`social-banner.png`](social-banner.png) | Ready-to-upload X and Bluesky profile banner (`1500×500`) |
| YouTube Banner (SVG) | [`youtube-banner.svg`](youtube-banner.svg) | Editable vector source for YouTube channel banner (`2560×1440`, `1546×423` safe zone) |
| YouTube Banner (PNG) | [`youtube-banner.png`](youtube-banner.png) | Ready-to-upload YouTube channel banner (`2560×1440`) |

---

## Embeddable Badges

### Featured in Awesome AECO *(Open to any listed project)*

![Featured in Awesome AECO](badges/featured.svg)

```markdown
[![Featured in Awesome AECO](https://raw.githubusercontent.com/awesome-aeco/Awesome-AECO/main/badges/featured-in-awesome-aeco.svg)](https://github.com/awesome-aeco/Awesome-AECO)
```

*(Note: `badges/featured-in-awesome-aeco.svg` is retained at its original path for backward compatibility alongside `brand/badges/featured.svg`.)*

### Awesome AECO Verified *(Requires maintainer approval)*

![Awesome AECO Verified](badges/verified.svg)

### Awesome AECO Partner *(Requires maintainer approval)*

![Awesome AECO Partner](badges/partner.svg)
