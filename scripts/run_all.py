"""Rerun the whole analysis from data/raw/. The 'done' criterion is that this works.

Usage: python scripts/run_all.py [--download]
"""
import argparse

from copper_ai import download, model, panel, plots  # noqa: F401


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="refresh data/raw first")
    args = parser.parse_args()

    if args.download:
        download.download_all()
    # TODO: build panel -> main regression -> robustness -> figures/tables
    raise NotImplementedError("Pipeline not built yet; see docs/HANDOFF.md")


if __name__ == "__main__":
    main()
