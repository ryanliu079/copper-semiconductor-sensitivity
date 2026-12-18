# Handoff log

Read this at the start of every session. Add new entries at the **top**.

## In flight

| Task | Agent | Files | Since |
| --- | --- | --- | --- |
| — | — | — | — |

---

## 2026-12-18 · Claude · Project scaffold
Done: Created folder layout, `AGENTS.md`, `CLAUDE.md`, draft `docs/SPEC.md`, `docs/DECISIONS.md` (D-001 to D-006 open), this log, `data/raw/MANIFEST.md`, `requirements.txt`, `.gitignore`, and stub modules in `src/copper_ai/` with a `scripts/run_all.py` entry point.
Files changed: all new.
Checks run: `pytest` with system Python 3.12 gave 2 passed (effect-size baseline = 0.0625%, matching the Notion example's ~0.06%) and 7 skipped (calendar/futures placeholders). All modules compile. No `.venv` yet.
Open questions / for review: Ryan to decide D-001 to D-006 before SPEC is frozen.
Next (Mon 21 Dec, 2 h): resolve the open decisions, freeze SPEC, create `.venv` and install requirements, download all series into `data/raw/` and confirm coverage.
