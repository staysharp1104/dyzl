# Skill Creator

A skill for creating new skills and iteratively improving them through testing, evaluation, and description optimization.

## Source

This plugin was converted from [Anthropic's skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) (Apache 2.0 license).

## Included Skills

- **skill-creator**: Create new skills, modify existing ones, run evals, and optimize descriptions for better triggering.

## Included Support Files

All support files from the original source are included:

- `agents/` — Subagent instructions for grading, blind comparison, and analysis
- `assets/` — HTML template for eval set review
- `eval-viewer/` — Viewer for reviewing eval results (Python server + HTML template)
- `references/` — JSON schema documentation
- `scripts/` — Utility scripts for benchmarking, eval, description optimization, packaging, and validation

## Setup

No additional setup required. The skill and all support files are self-contained.

## Notes

- This skill requires subagent support for full functionality (parallel test execution, grading, blind comparison).
- Python 3.12+ is recommended for running the supporting scripts.
