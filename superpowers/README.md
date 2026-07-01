# Superpowers

Superpowers is a complete software development methodology for your coding agents, built on top of a set of composable skills and some initial instructions that make sure your agent uses them.

## Source

- **Repository**: https://github.com/obra/superpowers
- **Version**: 6.1.0
- **License**: MIT

## Included Skills

14 skills are included in this plugin:

| Skill | Description |
|-------|-------------|
| **brainstorming** | Socratic design refinement before any creative work |
| **dispatching-parallel-agents** | Concurrent subagent workflows |
| **executing-plans** | Batch execution with checkpoints |
| **finishing-a-development-branch** | Merge/PR decision workflow |
| **receiving-code-review** | Responding to code review feedback |
| **requesting-code-review** | Pre-review checklist |
| **subagent-driven-development** | Fast iteration with two-stage review |
| **systematic-debugging** | 4-phase root cause debugging process |
| **test-driven-development** | RED-GREEN-REFACTOR cycle |
| **using-git-worktrees** | Parallel development branches |
| **using-superpowers** | Introduction to the skills system |
| **verification-before-completion** | Ensure fixes actually work |
| **writing-plans** | Detailed implementation plans |
| **writing-skills** | Create new skills following best practices |

## Copied Support Files

- **brainstorming**: `scripts/` (frame-template.html, helper.js, server.cjs, start-server.sh, stop-server.sh), `visual-companion.md`, `spec-document-reviewer-prompt.md`
- **test-driven-development**: `testing-anti-patterns.md`
- **writing-skills**: `anthropic-best-practices.md`, `examples/`, `graphviz-conventions.dot`, `persuasion-principles.md`, `render-graphs.js`, `testing-skills-with-subagents.md`
- **using-superpowers**: `references/` (antigravity-tools.md, codex-tools.md, pi-tools.md)
- **subagent-driven-development**: `scripts/` (review-package, sdd-workspace, task-brief), `implementer-prompt.md`, `task-reviewer-prompt.md`
- **requesting-code-review**: `code-reviewer.md`
- **systematic-debugging**: `condition-based-waiting.md`, `condition-based-waiting-example.ts`, `defense-in-depth.md`, `root-cause-tracing.md`, `find-polluter.sh`, `CREATION-LOG.md`, test files
- **writing-plans**: `plan-document-reviewer-prompt.md`

## Omitted Files

- `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.kimi-plugin/`, `.opencode/`, `.pi/`, `.agents/` — platform-specific harness configurations (preserved as upstream metadata only)
- `hooks/` — Claude Code specific hooks (not compatible with Qoder runtime)
- `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` — platform-specific instructions files
- `.github/` — repository contribution templates
- `docs/` — extensive documentation and planning docs (available in the source repository)
- `scripts/` — version bump and lint scripts (repo maintenance)
- `.pre-commit-config.yaml`, `.version-bump.json` — development tooling
- `.gitattributes`, `.gitignore` — git configuration
- `package.json` — npm package metadata for Pi harness

## Installation

### Local Install

```bash
qodercli plugin install --scope local /path/to/superpowers
```

### Uninstall

```bash
qodercli plugin uninstall --scope local superpowers
```
