# copper-and-code-enclosures

Parametric enclosures for Copper and Code boards: the library `cc_enclosures` on build123d.
Plan: `docs/plan.md`. Decisions: `docs/decisions.md`.

## Rules

- Talk to the owner in Italian; code, comments and documents in English.
- No commit, push, tag or release without an explicit request. Work on a branch
  `work/<topic>` made from `origin/main`.
- **No invented dimension.** Every number in a part file is measured by the owner (date,
  instrument) or taken from a datasheet (reference). Unknown values stay `None`; the build
  refuses and names the field. Photos explain a part, they never give a dimension. This
  overrides the "calibrated image evidence" advice of the `b123d-modeling` skill.
  A reading the owner gives as approximate is accepted as long as the part file says so
  (owner, 2026-12-04).
- Geometry lives in `cc_enclosures/`, not in `scripts/<part>.py` as the skill suggests.
- No vendor drawing, STEP or STL is committed (see `.gitignore`).
- `# SPDX-License-Identifier: MIT` on every code file.

## Commands

```bash
uv sync
uv run pytest
uv run python -m cc_enclosures build <layout> --out build/
```

## MCP server

`.mcp.json` starts `build123d-mcp` from the project's venv (`uv run`), with the same pinned
build123d. Because of that, `cc_enclosures` imports inside `execute()` without
`--allow-all-imports` (tested 2026-12-03), **as long as a module's whole import closure stays in
the sandbox's allowlist**. So geometry modules (`model`, `profile`, `checks`, `printed`, `parts`,
`layouts`, `shells`, `features`, `jigs`) never import `os`, `pathlib`, `importlib` or `export`;
only `export` and `__main__` touch files. The server's
`export` writes a single-body 3MF only: multi-body 3MF goes through build123d's `Mesher` in the
library. The server's worker keeps imported modules for its whole life (`reset()` does not drop
them; `destroy_session` works only over HTTP): after changing the library, restart Claude Code
or run a fresh server from a script. `install_skill` (claude, modeling) writes `.claude/skills/b123d-modeling/`, kept local.

For every geometry change: build, run the checks, render front, back, side and a section,
measure what changed, show the renders to the owner.
