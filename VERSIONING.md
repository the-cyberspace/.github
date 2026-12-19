# Versioning and releases

Every project of the-cyberspace uses the same version numbers, changelog and release flow.

## Version numbers

[Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

| Part | Raise it when | Examples |
|---|---|---|
| MAJOR | a change can break an existing setup | renamed entity IDs or options, removed features, a higher minimum Home Assistant version that drops users |
| MINOR | something new is added and existing setups keep working | a new sensor, option, card setting or language |
| PATCH | something is fixed | bug fixes, translations, documentation that users see |

While a project is at `0.x`, a MINOR release may still contain a breaking change; the changelog then says so in bold.
Test builds use a pre-release suffix: `1.2.0-beta.1`.

## One place for the number

| Kind | Source of the version |
|---|---|
| Integration | `custom_components/<domain>/manifest.json` → `version` |
| Card | `package.json` → `version` (if present) and the `VERSION` constant in `src/*.js` |
| Other project | a `VERSION` file in the root |

Tags are `v` + the version (`v1.2.0`) and always match the source. The release workflow refuses a tag that does not match.

## Changelog

`CHANGELOG.md`, newest first. Work in progress goes under `## Unreleased`; a release renames that heading to
`## 1.2.0 (2026-12-19)`. The release notes on GitHub are taken from that section.

## Release flow

1. Work on `main`; every change gets a line under **Unreleased**.
2. Tests and CI are green (validate, tests, house style).
3. Raise the version in the source and rename **Unreleased** to the new version with today's date.
4. Install or upgrade the new version in a clean test Home Assistant (through the Marketplace path) and use it for a while.
5. Push the tag `vX.Y.Z`; the release workflow builds the zip and publishes the release.
6. Update the installed copies.
