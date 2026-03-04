# Changelog

All notable changes to this project will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-03-04

### Added

- **`epic-backlog-analyzer`** — Scores backlog health across four weighted dimensions
  (epic structure quality 30%, story categorization 25%, sizing balance 20%, theme uniformity 25%)
  using Jaccard keyword similarity for theme drift detection. Outputs per-epic scorecards,
  an overall health score with band (Healthy / Needs Attention / Significant Issues / Critical),
  and a prioritized findings report with severity and effort ratings.

- Plugin manifest at `.claude-plugin/plugin.json` for Claude Code marketplace compatibility.
- Agent definition at `agents/epic-backlog-analyzer.md` with frontmatter for auto-invocation.
- Distribution bundle `dist/po-tpm-skills-bundle/` with `install.sh` for direct installation.
- MIT License.
