# Changelog

All notable changes to this project will be documented in this file.
Format based on Keep a Changelog; this project adheres to SemVer.

## [Unreleased]
### Added
- Repository skeleton, asset migration and concept/compliance docs.
- Publishing-ready reserves (structure/docs/config) for a deferred license decision.
- INSTANCE blueprint, docs/INDEX.md (K2), P0 closeout evidence pack, ADR-001 publishing runbook.
- Four compliance gap-fill templates: filing / privacy / ai-category / submission.
- P3: README directory tree + 21 in-repo links, engine/README.md pointer, D-class provenance notes.
- Filing gap-fill from official WeChat Open Docs (S1-S5); conflicting third-party figures rejected.
- **v0.7.0 (2026-11-10)**: ADR-002 (PC skill asset placement), `pc-grid/1.0` contract spec, full asset-pointer inventory, and `tests/` verification assets (19 assertions, lint, golden outputs, snapshot).

### Changed
- Repointed section 3.8 references to the in-repo ADR-001; corrected stale plan-path claims.
- Adopted conditional-close (milestone 1.1) status in INSTANCE.md.
- P3: four D-class history docs gained a one-line provenance pointer; body text unchanged.
- **UI spec v0.6.0 → v0.7.0 (breaking for form ①)**: P1/P2 priority replaces the serial gate; new template replaces old-template refactor; §2.1 scope qualifier added; fixture count corrected to 6 HTML + 1 JSON; §1.8.1/§1.9.2 renderer boundary unified; A1-A7 acceptance criteria rewritten. `gfig-ui/2.0` contract unchanged.

### Removed
- "push / remote URL" as a pending action: no remote exists (git remote -v is empty); local-only is the standing design.

### Deferred
- License selection: currently no LICENSE file / `UNLICENSED` (SPDX); public release
  will add a LICENSE and flip `package.json` — see ADR-001.
- GFICP acronym full name: `{{GFICP_FULL_NAME_TBD}}` placeholder in README.

## [0.1.0] - 2026-11-07
- Initial baseline (aligned with gficp-grid SKILL.md v0.1.0).
