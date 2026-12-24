# Final paper

`final_paper.pdf` is the finished paper. Pages 1–2 are the two-page brief with its three charts, and pages 3–7 are the technical appendix. `final_paper.tex` holds the wording and can be edited freely.

Rebuild it from the project folder:

```
.venv/bin/python reports/final_paper/build.py            # check everything, then build the PDF
.venv/bin/python reports/final_paper/build.py --refresh  # first recopy the tables from both projects
```

- `data/` holds byte copies of the result tables from Copper_AI (`claude/extensions`) and Copper_AI_transmission (`codex/transmission`). `data/SOURCES.csv` records each copy's path, commit and SHA-256. The transmission worktree is only ever read.
- `build.py` writes `values.tex`, `figures/` and `tables/`. Don't edit those by hand. Every number in the text comes in through `\V{key}`, `\E{key}` (an estimate with its interval) or `\T{key}`, and an unknown key stops the build.
- The build stops in four cases:
  - a copy differs from its source;
  - one of the about 50 written conclusions in `claims()` no longer holds;
  - a number reads differently from the report where it was first published (`report_values.tex`, `supplementary_report.pdf`, `transmission.md`, `london_timing.md`, and Codex's `synthesis.md`);
  - LaTeX reports an overfull line or an undefined reference.
- No estimation happens here. To change a result, rerun the analysis that produced it, then `--refresh`.

The standalone brief.pdf contains the first two pages. After rebuilding, refresh it with pdfseparate and pdfunite if the paper changes.
