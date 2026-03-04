# Epic Backlog Analyzer — Claude Plugin Bundle

Version: 1.0.0
Release date: 2026-03-04

## Included Skills (1)

- epic-backlog-analyzer

## Bundle Structure

```
po-tpm-skills-bundle/
├── .claude-plugin/
│   └── plugin.json          ← Claude Code plugin manifest
├── agents/
│   └── epic-backlog-analyzer.md  ← Agent definition
├── skills/
│   └── epic-backlog-analyzer/
│       ├── SKILL.md
│       ├── assets/
│       ├── references/
│       └── scripts/
├── install.sh
└── MANIFEST.md
```

## Contents Per Skill

- `SKILL.md` — full skill prompt and usage guidance
- `references/` — curated reference files used by the skill
- `assets/` — supplementary assets (templates, examples, carousel PDF)
- `scripts/` — `backlog_health_score.py` automation script

## Install

Installs the plugin to `~/.claude/plugins/epic-backlog-analyzer` by default:

```bash
./install.sh
```

Optional custom install path:

```bash
./install.sh /path/to/custom/plugin-root
```

The installer backs up any existing installation before copying new files.
