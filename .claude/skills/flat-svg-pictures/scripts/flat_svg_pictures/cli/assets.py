"""Locate data shipped with the skill, relative to the installed helper."""

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[3] / 'assets'
