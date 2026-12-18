"""Project paths. Import these instead of hard-coding directories."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "outputs" / "figures"
TABLES = ROOT / "outputs" / "tables"

START_DOWNLOAD = "2017-12-01"
POST_DATE = "2022-11-30"  # see DECISIONS.md D-005
