# House style for the-cyberspace repositories

One look for every repository. Cards follow STYLE.md in each card repository for the card itself; this file covers the repository around it.

## 1. Kinds of repository
| Kind | Repos | Pattern |
|---|---|---|
| A. Marketplace project (card or integration) | every card and integration | full (§2–§6) |
| B. Documentation / configuration | for example open-koppelingen and configuration repositories | light (§7) |
| C. Profile | the-cyberspace | own layout, same icons and badge colours |

## 2. README order (kind A)
1. `# Name` (sentence case, no emoji)
2. Icon: `<picture>` (dark + light PNG from the icon family: `docs/images/icon-*.png` for cards, `brand/dark_icon.png` / `icon.png` for integrations), width 96, with alt text
3. Badge row 1: Marketplace · release · minimum Home Assistant · validate · licence (+ live demo if there is one)
4. Empty line, badge row 2: stars · downloads · last commit · open issues
5. One hero `<picture>` (light/dark) + italic caption `*Example dashboard: …*`
6. `**See it in action.** Screenshots from a clean Home Assistant <version> test instance …` + 1–4 `<picture>`s
7. One short paragraph: what it does and for whom
8. Sections, in this order (leave out what does not apply, never rename):
   `## Installation` (with `### Requirements` first when needed) · `## What you can do with it` · `## What you get` ·
   `## Configuration` (cards) or `## Setup` (integrations) · `## How the data is updated` · `## Privacy and data use` ·
   `## Data sources and attribution` · `## Known limitations` · `## Troubleshooting` · `## Removal` ·
   `## Languages` (with `### Nederlands`) · `## Development` · `## Support this project` · `## Trademarks` (only when needed) · `## Contributing` · `## Licence`
   Project-specific sections (for example `## Actions`, `## Look and theming`, `## Examples`) are allowed; they stay next to the
   fixed section they belong to. Synonyms are not allowed: Privacy / Data usage → Privacy and data use, Data and licences /
   Data and attribution / Credits → Data sources and attribution, Entities → What you get, Demo and development → Development,
   Not affiliated → Trademarks, Translations → Languages, a separate `## Nederlands` → `### Nederlands` under Languages,
   `## Screenshots` / `## See it in action` / `## How it looks…` → the `**See it in action.**` paragraph at the top.
9. British spelling for headings: **Licence** (not License).
10. `## Contributing` always says that new ideas and extensions are welcome, with a link to the feature request form:
    `New ideas and extensions are always welcome. Open a [feature request](https://github.com/the-cyberspace/<repo>/issues/new?template=feature_request.yml) and describe what you would like to see.`
    This sentence is in **every** README (public and private, every kind); the profile says it in its own words.

## 3. Badges (shields.io, flat style)
- Marketplace: `Marketplace-available-41BDF5`, `Marketplace-custom repository-41BDF5` or `Marketplace-pending approval-orange` — exactly one. An archived repository whose content moved elsewhere uses `Marketplace-moved to <repository>-lightgrey`, linked to the new repository.
- Order and labels as in §2; same colours in every repo; no badges for things that do not exist (no CI badge without CI).

## 4. Images
- `docs/images/<name>-light.png` / `-dark.png`, 1200 CSS px at DPR 2, default theme, made by `scripts/screenshots.py` in a clean test HA.
- Never own domains, names, places, IPs or account IDs (example.com / .org / .net). Check every image before committing.

## 5. Community files (identical in every kind-A repo)
- `.github/ISSUE_TEMPLATE/bug_report.yml`, `feature_request.yml`, `config.yml` (blank issues off, link to Discussions/README)
- `.github/PULL_REQUEST_TEMPLATE.md`, `CONTRIBUTING.md`, `SECURITY.md` (private vulnerability reporting)
- `.github/dependabot.yml` for github-actions (weekly), `CHANGELOG.md` (Keep a Changelog), `LICENSE`
- The issue forms, PR template, CONTRIBUTING and SECURITY live once in the public `the-cyberspace/.github` repository; GitHub uses them
  for every repository without its own copy. `dependabot.yml`, `CHANGELOG.md` and `LICENSE` stay in every repository.

## 6. Description and topics
- Description: `Home Assistant card: …` or `Home Assistant integration: …`, one sentence, no emoji.
- Topics always: `home-assistant`, `marketplace` + `homeassistant-integration` (integrations) or `lovelace-card` + `dashboard-card` (cards), then 2–6 subject topics.

## 7. Light pattern (kind B)
`# Name` → one-line tagline in bold → badges (licence, last commit) → `## What's inside` → content sections → `## Contributing` (with the sentence from §2.10) → `## Licence` (if licensed). No "Hi there! :wave:", no emoji in title or description.

## 8. Check
- `scripts/house_style_check.py` in `the-cyberspace/.github` checks a repository against this file.
  It also checks that the README says that new ideas and extensions are welcome (§2.10).
- Every kind-A repository runs it in `.github/workflows/house-style.yml`, which calls the reusable workflow
  `the-cyberspace/.github/.github/workflows/house-style.yml@main` (separate from `validate`, so a style issue never turns the validate badge red).

## 9. Secrets and private data
- The house-style workflow also runs `.github/workflows/secret-scan.yml`: gitleaks (default rules plus a LAN-address rule)
  on the pushed commits or the commits of a pull request, and a check against hashed private IDs (`.github/secret-scan/`).
  A repository without the house-style check calls `secret-scan.yml` directly.
- Use placeholders in code, tests, documentation and screenshots: `example.com`, `192.0.2.x` (RFC 5737), made-up tokens.
- An accepted finding (a test fixture, a documented example) goes into `.gitleaksignore` with its fingerprint.
- GitHub secret scanning and push protection are on for every repository where GitHub offers them.

