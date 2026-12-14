"""Make the generator readers available to standalone regression scripts."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ffpa_script import ROOT, definitions, entries, fields, journal_outcome, one, parse

__all__ = ["ROOT", "definitions", "entries", "fields", "journal_outcome", "one", "parse"]
