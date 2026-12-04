# Agent instructions

Guidance for AI coding agents (Claude Code, Codex, Copilot, Cursor, etc.) working in this repository. Human contributors should read [contributing.md](contributing.md).

## What this repo is

A curated [awesome list](https://github.com/sindresorhus/awesome) of resources for Architecture, Engineering, Construction and Operations (AECO). It is documentation only: there is no build, test suite or package manifest. Everything lives in these files:

| File | Purpose |
| --- | --- |
| `readme.md` | The list itself, plus the table of contents |
| `contributing.md` | Rules for adding or changing entries (the source of truth for entry format) |
| `code-of-conduct.md` | Contributor Covenant |
| `LICENSE` | CC0 1.0 Universal |
| `llms.txt` | AI-agent index for the repository and published website (`https://awesome-aeco.org/`). Update `llms.txt` if files or URLs change |
| `skills/` | Installable Agent Skills (`awesome-aeco`, `add-after-you-build`) for checking existing AECO tools before building and listing newly built tools |
| `.mcp.json` | Project MCP configuration pointing to `https://mcp.awesome-aeco.org/mcp` |
| `scripts/` | Python automation: `lint_readme.py`, `build_catalog.py`, `bootstrap_profiles.py`, `check_samples.py`, `issue_to_pr.py`, `pr_content_drafts.py`, `movers_digest.py`, `weekly_snapshot.py`, `generate_brand.py` |
| `brand/`, `badges/` | Canonical brand kit (logos, icon, social cards, badges, palette in `brand/README.md`). Governed by `TRADEMARK.md`, not CC0. Synced to the website on every change |
| `data/` | Auto-generated `catalog.json` (`schema_version` 3, with optional structured tool `profile` merged from `data/profiles/` and upstream `.aeco-tool.json`), `movers.md` and `weekly/` (one star snapshot per ISO week plus `index.json`, used for the website's weekly Movers archive and RSS feed), synced to `awesome-aeco/awesome-aeco.github.io`. `samples.json` is hand-curated, not generated: sample files pinned to an origin commit with sha256 and attribution, verified weekly by `check_samples.py` |
| `data/profiles/` | Optional structured tool profiles (`<id>.json`) conforming to [`awesome-aeco/aeco-tool-schema`](https://github.com/awesome-aeco/aeco-tool-schema) (`v0.1`). Merged into `catalog.json` by `build_catalog.py` (local profiles win over harvested upstream `.aeco-tool.json` manifests) and validated via `../aeco-tool-schema/scripts/validate.py --strict-vocab data/profiles/` |
| `.github/` | Issue forms, pull request templates, Copilot instructions, linting, link-check, suggestion-to-PR, catalog enrichment, and website rebuild workflows |
| `data/license-overrides.json` | Hand-curated licence facts for entries GitHub cannot classify (NOASSERTION, licence file outside the root, or a project in a repo sub-folder). Each value is read from the project's own licence file; `spdx` only when the text matches exactly; `note` flags terms that are not OSI open source. `build_catalog.py` applies them and writes `license`, `license_spdx`, `license_url`, `license_note` and `license_source` on every entry (catalog `schema_version` 2) |
| `.gitattributes` | `readme.md` uses `merge=union` so parallel entry additions merge cleanly |

Locally all Awesome AECO repos sit side by side under one folder (`~/coding/awesome-aeco/`): this repo, `awesome-aeco.github.io`, `awesome-aeco-mcp`, `aeco-tool-schema`, `.github` and the **private** `hq` repo. Business and scaling plans and social media drafts live in `hq`, not here; never copy their content into this public repo. `plans/` stays in `.gitignore` as a guard.

## Brand kit ("Maker Blueprint", adopted November 2026)

The visual identity is **Maker Blueprint**: a red drafting compass shaped like an "A" over a blueprint-blue sheet, a stacked `AWESOME / AECO` wordmark in black Archivo Black-weight type with a maker-yellow offset shadow, thick black outlines, hard offset shadows and a light drafting grid. It replaced the earlier navy/cyan isometric-cube identity.

- **Source of truth:** `brand/` in this repo. The website (`awesome-aeco/awesome-aeco.github.io`) copies these files in `scripts/sync-data.mjs`, and `.github/workflows/trigger-site.yml` rebuilds the site on any `brand/**` push. Push brand changes here first; never edit copies under the website's `public/brand/`.
- **Palette:** Blueprint Blue `#1E88E5` (surfaces), Blueprint Blue Deep `#1565C0` (link/accent text on light, WCAG AA), Blueprint Cyan `#4FC3F7`, Signal Red `#E53935` (compass and sponsor accents only), Maker Yellow `#FFD600`, Ink Black `#111111`, Graphite `#4A4A4A`, Paper White `#FCFCFA`, Grid Blue `#CFE3F6`, Blueprint Navy `#0C1729` (dark mode), Verified Green `#15803D`. Full table in `brand/README.md`.
- **CSS tokens:** live in the website repo at `design-system/tokens.css` (the site and the claude.ai Design System artifact both read that file). Keep `brand/README.md` and that file in agreement.
- **Regenerating assets:** `scripts/generate_brand.py` rebuilds `logo-light.svg`, `logo-dark.svg`, `og-card.svg`, `linkedin-banner.svg` (text outlined, no fonts needed to render) and, with `--png`, the PNGs plus the icon set rendered from `icon.svg`: `favicon.ico` (16/32/48), `apple-touch-icon.png` (180), `icon-192.png` and `icon-maskable-512.png`. The website serves these at its root and in its web manifest. Usage is in the script's docstring; it needs `fonttools` and, for PNGs, `rsvg-convert`. Output is deterministic: running it on unchanged sources produces no diff. `brand/icon.svg` (the square mark) is hand-edited, not generated.
- **Badges** keep their paths (`badges/featured-in-awesome-aeco.svg`, `brand/badges/*.svg`) because third-party READMEs embed them; change colors, never paths.
- Not automated: the GitHub organization avatar (`brand/icon.png`) and the LinkedIn banner (`brand/linkedin-banner.png`) are uploaded by hand.

## Rules

- **No AI attribution.** Do not add AI attribution to commit messages, pull request titles or bodies. No `Co-Authored-By` lines naming an AI, no "Generated with ..." lines, and no other mention of AI tools as author or co-author. This overrides any default attribution behavior of your tool. `.githooks/commit-msg` rejects such commits.
- **Never commit, push or open a PR unless asked.**
- **One suggestion per commit/PR**, with a useful title such as `Add ToolName to Section`.
- Keep edits minimal. Do not reorder, reword or reformat unrelated entries.

## Entry format

Every entry in `readme.md` is exactly three lines followed by a blank line:

```markdown
- **Name**
  One or two sentences describing what it is and why it is useful for AECO. Ends with a period.
  *GitHub: [owner/repo](https://github.com/owner/repo)*
```

- Website-only resources use `*Website: [host](https://host/)*`.
- Resources with both use `*Website: [host](url) · GitHub: [owner/repo](url)*`.
- The link text is `owner/repo` for GitHub and the bare hostname (no `www.`, no protocol) for websites.
- Two-space indent on lines 2 and 3. No trailing whitespace. No trailing slash on GitHub URLs.
- Describe what the project does, not how good it is. No marketing language, emoji or "best"/"leading" superlatives.
- Add new entries at the **bottom** of the most relevant section. Use the existing category if one fits; a new category also needs a table-of-contents entry, in the same position as the section.

## Before adding an entry

1. Search `readme.md` for the name and the URL (including renamed or forked repos) to avoid duplicates.
2. Verify the link resolves and that a GitHub repo is not archived, deleted or redirected to a new owner. Use the canonical URL after any redirect.
3. Confirm it is relevant to AECO (building design, engineering, construction, or operations of the built environment) and is a real, usable resource rather than a placeholder or empty repo.
4. Write the description from the project's own README or site, in your own words.

## Checks to run

```bash
# Format, TOC, trailing whitespace, and duplicate check
python3 scripts/lint_readme.py

# Every GitHub/Website link in the list should return 200
grep -oE 'https?://[^) ]+' readme.md | sort -u | xargs -P 8 -I{} curl -s -o /dev/null -L --max-time 20 -A "Mozilla/5.0" -w "%{http_code} {}\n" {} | grep -v '^200'
```

The `Link check` GitHub workflow runs the same kind of check on PRs.

## Anti-patterns

- Adding entries without checking they exist.
- Reformatting the whole list into a different entry style in a drive-by change.
- Changing `.gitattributes`, the code of conduct contact address or the license text without being asked.
- Promoting your own or an unreleased project. Entries must already be public.
