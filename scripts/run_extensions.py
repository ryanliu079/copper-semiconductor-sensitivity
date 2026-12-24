"""Run every test in docs/EXTENSION_SPEC.md from data/raw/.

Usage: python scripts/run_extensions.py [--download] [--report]

Uses the original archive for the SHFE, FRED and CSI 300 series and data/raw/extension/ for
the rest, and data/raw/extension_fx/ for the yuan. --report also builds reports/supplementary_report.pdf (needs pdflatex).
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
os.environ.setdefault("COPPER_AI_SNAPSHOT", "original")

from copper_ai import ext_download  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="fetch the extension series first")
    parser.add_argument("--report", action="store_true", help="also build the supplementary PDF")
    args = parser.parse_args()
    if args.download:
        ext_download.download_all()
        ext_download.download_fx()

    from copper_ai import (ext_breaks, ext_exploratory, ext_horizons, ext_longrun, ext_nasdaq, ext_summary, ext_zinc,
                           ext_zinc_parts)

    for module in (ext_horizons, ext_nasdaq, ext_longrun, ext_breaks, ext_zinc, ext_exploratory, ext_zinc_parts):
        print(f"running {module.__name__}", flush=True)
        module.run()
    table, verdict = ext_summary.run()
    print(table.to_string(), verdict, sep="\n\n")
    if args.report:
        from copper_ai import ext_report

        ext_report.build_pdf()


if __name__ == "__main__":
    main()
