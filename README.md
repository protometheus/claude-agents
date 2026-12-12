# claude-agents

Shared Claude Code agents and their helper scripts for the `job-board-*` repos.

- `agents/token-audit.md`: audits the token cost of a finished change and writes rules into a repo's CLAUDE.md. Repo-agnostic.
- `scripts/token_usage.py`: totals turns, context and tokens from a session transcript for a time window.

Each repo links its agent file here, so edits apply everywhere at once:

```bash
ln -s ../../../claude-agents/agents/token-audit.md <repo>/.claude/agents/token-audit.md
```

The repos are expected to sit side by side (`~/Documents/repos/`). A fresh clone of a single repo has a dangling link until this repo is cloned next to it.
