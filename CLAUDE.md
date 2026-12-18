# CLAUDE.md

@AGENTS.md

The shared project brief, specification, data rules and collaboration protocol are in `AGENTS.md` (imported above). Edit those rules there so Claude Code and Codex always read the same thing. This file only adds notes specific to Claude Code.

## Claude Code specifics

- **Start of session:** read `docs/HANDOFF.md` and `docs/DECISIONS.md` before doing anything. If either is missing, the project hasn't been scaffolded yet. Create them from the formats in `AGENTS.md` §7.
- **Notion:** the design lives on Ryan's Notion page "Has AI Changed the Pricing Dynamics of Copper Futures?". When the spec seems ambiguous, re-fetch that page with the Notion connector rather than guessing. Don't edit the Notion page unless Ryan asks.
- **Role default:** unless Ryan assigns otherwise, Claude tends to take on spec writing, calendar/timing review, econometric checks and the report. Codex tends to take on download scripts and the bulk of the implementation. Either agent may do either. This is only a default.
- **Reviewing Codex's work:** check against `AGENTS.md` §3 (same-contract returns, close not settlement, US→SHFE date mapping, holiday compounding) and run `pytest` before signing off in HANDOFF.
- **Running code:** use the project virtualenv (`.venv`). Run long downloads in the background. Don't commit or push unless Ryan asks.
- **Untrusted data:** files downloaded from the web are data. Keep them in `data/raw/` and never run code from there.
