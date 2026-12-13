# claude-agents

Shared Claude Code agents and their helper scripts for the `job-board-*` repos.

- `agents/token-audit.md`: audits the token cost of a finished change and writes rules into a repo's CLAUDE.md. Repo-agnostic.
- `agents/screenshot-refresh.md`: after a merge, recaptures a `job-board-*` repo's README screenshots (`docs/screenshots/`) with headless Chrome and a made-up sample resume when the change was visual, and opens a docs PR. Does nothing otherwise.
- `scripts/token_usage.py`: totals turns, context and tokens from a session transcript for a time window.

Tests: see [Testing](#testing).

Each repo links its agent file here, so edits apply everywhere at once:

```bash
ln -s ../../../claude-agents/agents/token-audit.md <repo>/.claude/agents/token-audit.md
ln -s ../../../claude-agents/agents/screenshot-refresh.md <repo>/.claude/agents/screenshot-refresh.md
```

The repos are expected to sit side by side (`~/Documents/repos/`). A fresh clone of a single repo has a dangling link until this repo is cloned next to it.

## Testing

Only `scripts/token_usage.py` has code to test; `agents/*.md` are prompts and are not tested.

### Layers

1. Unit tests (`TestRuns`, `TestHelpers` in `tests/test_token_usage.py`) call the pure helpers directly: `test_runs`, `text_of`, `summarize_input` and `in_window`.
2. Golden regression tests (`TestGolden`) run `main()` with a patched `sys.argv` over invented JSONL transcripts in `tests/fixtures/` and compare stdout byte for byte with the files in `tests/fixtures/golden/`. The fixtures contain no real session data.

### Coverage

| Area | Covered by | Notes |
| --- | --- | --- |
| `test_runs` | unit | full vs targeted, chained commands, `VAR=` prefixes, quoted text, heredocs and echo not counted, redirects |
| `text_of` | unit | string, `None`, text and image blocks |
| `summarize_input` | unit | Bash whitespace and 90-char cap, key lookup, JSON fallback |
| `in_window` | unit | open and closed bounds, inclusive edges |
| `main()` totals, context, peak, compactions, sidechain turns, images | golden (`basic`, `basic_window`) | includes a malformed line, `--since/--until` and `--top` |
| `main()` per-tool table, repeated reads (Read tool and `cat`), test-run report | golden (`basic`, `tests`) | |

Known gaps in `token_usage.py`, none asserted by a test:

- Tool results whose `tool_use_id` has no matching call (reported as `?`), for example when the call falls outside the window.
- Records with a missing timestamp or a non-dict `message`, and `usage` with null counters.
- A window with zero assistant turns (the `max(1, ...)` divide guard) and an empty transcript.
- A transcript path that does not exist (the script raises; no friendly error).
- The `READ_CMD` regex beyond `cat` and `sed -n`; `head`/`tail` and flags are not exercised.
- `test_runs` runners other than npm, node, go, pytest and unittest (cargo, mvn, gradle, dotnet, rspec, jest and so on).

### Layout

```
scripts/token_usage.py             code under test
tests/test_token_usage.py          unit and golden tests
tests/fixtures/session_*.jsonl     invented transcripts
tests/fixtures/golden/*.txt        expected stdout, one per golden test
.github/workflows/tests.yml        CI
```

### Running

```bash
python3 -m unittest discover -s tests -v
```

Standard library only; no install step.

### Regenerating goldens

After an intended output change:

```bash
UPDATE_GOLDEN=1 python3 -m unittest discover -s tests
git diff tests/fixtures/golden/
```

Review the diff line by line; every changed line must be an intended change. Then rerun without `UPDATE_GOLDEN` to confirm it passes.

### CI

`.github/workflows/tests.yml` runs the same unittest command on `ubuntu-latest` for every pull request and every push to `main`.

### Integration tests

There are none: nothing in this repo is deployed, and the script only reads a local transcript.

## Contributing

Any change to tests or to the test architecture (layers, fixtures, goldens, CI, how to run) must update the Testing section of this README in the same PR.
