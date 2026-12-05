# Changelog

All notable changes to this project will be documented in this file.
Format based on Keep a Changelog; this project adheres to SemVer.

## [Unreleased]
### Added
- **2026-12-06**: Repository switched to GitHub public visibility (to enable branch protection; licensing posture unchanged — still `UNLICENSED`). `main` branch protection configured: required `gate` status check, strict mode, linear history, no force push/deletion. Added `tests/ci_soft_gate.py` CI compensation layer (PR title CC validation / gate-critical path warnings / direct-push trace) and wired into `commit-gate.yml`. Merged via PR #1.
- Repository skeleton, asset migration and concept/compliance docs.
- Publishing-ready reserves (structure/docs/config) for a deferred license decision.
- INSTANCE blueprint, docs/INDEX.md (K2), P0 closeout evidence pack, ADR-001 publishing runbook.
- Four compliance gap-fill templates: filing / privacy / ai-category / submission.
- P3: README directory tree + 21 in-repo links, engine/README.md pointer, D-class provenance notes.
- Filing gap-fill from official WeChat Open Docs (S1-S5); conflicting third-party figures rejected.
- **v0.7.0 (2026-11-10)**: ADR-002 (PC skill asset placement), `pc-grid/1.0` contract spec, full asset-pointer inventory, and `tests/` verification assets. **Superseded by v0.8.0**; these assets now live in `_archive/20261110-pc-grid-v070/`.
- **Skill rebuild (2026-11-10, out-of-repo)**: retired `gficp-grid` v0.1.0 in full to `~/.workbuddy/skills/_archive/20261110-gficp-grid-retired/` (6 originals, 61,302 B) and rebuilt the skill from the in-repo PC UI fixtures. Skill name unchanged (D6 = keep-shell) so external consumers keep loading.
- **v1.1.0 (2026-11-11, M-11)**: `pc-ui/1.0` spec gains **`content_form`** (cell/fallback/diagnosis/risk/raw-input shape rules) as the single source for renderer pre-validation; skill-side `render.py` rejects non-compliant data with RC=2, `verify.py` S12 carries negative evidence, template fixes h1/title identity, fallback/risk line wrapping and primary-lane footer. Sample data and negative fixtures rewritten to comply; audit U-01/U-02/U-04/U-05/U-06/U-08/U-09 closed by design + machine checks.
- **v1.0.0 (2026-11-11, M-10)**: platform skill renamed `gficp-grid` -> **`foggy-requirement-disambiguator`** (Chinese **模糊需求消歧器** / English **Foggy Requirement Disambiguator**); **no legacy alias kept**. In-repo pointers, the 3 out-of-repo consumers (`work-mgmt` / `work-mgmt-create-task` / `prompt-workbench`) and the skill-governance registry (`find-skills-local`) all repoint to the new name; historical statements unchanged. Pre-rename snapshot archived to `~/.workbuddy/skills/_archive/20261111-gficp-grid-renamed/` (9 files / 57,814 B).
- **v0.9.0 (2026-11-11, M-09)**: grid restructured to **3 columns × N rows** (N=2/3/4 → 6/9/12 cells) — **primary lane = column 2** (one complete scheme), **secondary lanes = columns 1+3**; axis-orientation rules R1–R3 (focus axis on rows, stance axis on columns, column order by anchor) added; quantization criterion gains a lower tier (mean ≤4 → 6 cells); the six 4th-column keys (`COL_4`/`COL_4_VISIBLE`/`C_A4`/`C_B4`/`C_C4`/`C_D4`) are **deleted outright** (38 → 32 keys, **no reserved compatibility shims**); generation now emits only the current size's visible rows; the 12-cell bug (rendered 4×4=16) is fixed. New `docs/design/pc-ui-primary-scheme.md` (primary-lane & scheme-group spec); contract `pc-ui/1.0` → v1.1.0; acceptance gains U8.
- **v0.8.0 (2026-11-10)**: single-source contract `pc-ui/1.0` (`docs/design/pc-ui-contract.md`, 38 keys, 5 sections, 9/12 grid, `trusted_html` safety rules); skill `contract.json` derives from it. ADR-002 §V supplement records D6 and the contract change; A-class 6 pointers annotated. New `tests/verify_pc_ui.py` runs A1–A7 dual-track (legacy-track FAILs qualified as "criterion needs revision", current track 7/7 PASS) with evidence in `tests/evidence-*.md`. Three external consumers compared semantically; platform lint discrepancy documented by scope.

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
