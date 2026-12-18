# Handoff log

Read this at the start of every session. Add new entries at the **top**.

## In flight

| Task | Agent | Files | Since |
| --- | --- | --- | --- |
| Download and verify public data | Claude | `src/copper_ai/download.py`, `data/raw/`, `data/raw/MANIFEST.md`, `requirements.txt` | 2026-12-18 |

---

## 2026-12-18 · Codex · Freeze approved specification
Done: Ryan approved D-007 and D-008. Froze SPEC.md on 2026-12-18 before estimation with the 0.05 economic threshold and 75% placebo rule.
Files changed: docs/DECISIONS.md, docs/SPEC.md, docs/HANDOFF.md.
Checks run: Reviewed all eight decisions and the verdict boundaries. No regression run.
Open questions / for review: Any change to the main specification requires Ryan’s approval and a decision log entry.
Next: Download and verify public data. Cross-review return construction and calendar alignment before estimation.

## 2026-12-18 · Codex · Record approved design
Done: Recorded Ryan’s approval of D-001 through D-006 and updated the draft. Proposed γ = 0.05 for materiality and a positive placebo at least 75% of the positive main estimate as a timing flag.
Files changed: docs/DECISIONS.md, docs/SPEC.md, docs/HANDOFF.md.
Checks run: Checked the six choices against the draft. No estimation.
Open questions / for review: Interpretation thresholds and final freeze await Ryan’s approval.
Next: Replace the draft interpretation rule once approved and date the freeze.

## 2026-12-18 · Codex · Review six open decisions
Done: Proposed prior-session open interest, NASDAQSOX, sample-size HAC lag rule, 2020/2021 placebos and a 2025 split, the stated 30 Nov SHFE cutoff, and common-session compounding with explicit gap exclusions. All six remain open for Ryan.
Files changed: docs/HANDOFF.md only.
Checks run: Reviewed the decision log and the Linköping thesis (Fig. 8). No pipeline or estimation run.
Open questions / for review: Define economically meaningful and comparable placebo effects before freezing.
Next: Record Ryan's choices and freeze the approved specification.

## 2026-12-18 · Codex · Review Notion brief and scaffold
Done: Read the Notion research brief and compared it with the repository. The main equation and deliverables agree. The Notion main-test section names SMH/SOXX, while its source table and `AGENTS.md` propose `NASDAQSOX`; D-002 is still open. D-005 also proposes a 1 Dec alternative to the 30 Nov SHFE cutoff stated in Notion and `AGENTS.md`. The calendar test stub implies zero US return on a US holiday, while both briefs call for compounding into the next common trading day; clarify this in D-006.
Files changed: `docs/HANDOFF.md` only.
Checks run: Confirmed `data/raw/` contains only the empty manifest and the pipeline is still stubbed. The default `python3` and `python3.12` interpreters could not run tests because they lack pytest.
Open questions / for review: D-001 to D-006 remain open. No specification changes or estimation performed.
Next: Agree and record the open decisions, date the frozen specification in this log, and download and verify coverage of the public series.

## 2026-12-18 · Claude · Project scaffold
Done: Created folder layout, `AGENTS.md`, `CLAUDE.md`, draft `docs/SPEC.md`, `docs/DECISIONS.md` (D-001 to D-006 open), this log, `data/raw/MANIFEST.md`, `requirements.txt`, `.gitignore`, and stub modules in `src/copper_ai/` with a `scripts/run_all.py` entry point.
Files changed: all new.
Checks run: `pytest` with system Python 3.12 gave 2 passed (effect-size baseline = 0.0625%, matching the Notion example's ~0.06%) and 7 skipped (calendar/futures placeholders). All modules compile. No `.venv` yet.
Open questions / for review: Ryan to decide D-001 to D-006 before SPEC is frozen.
Next (Mon 21 Dec, 2 h): resolve the open decisions, freeze SPEC, create `.venv` and install requirements, download all series into `data/raw/` and confirm coverage.
