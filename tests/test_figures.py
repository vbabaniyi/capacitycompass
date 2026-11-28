"""Visualisation integrity: every saved chart carries the mandatory synthetic-data footer (brief RULE)."""
import json
from pathlib import Path

from healthtrack.config import FIGURES, FOOTER


def test_every_saved_figure_has_footer():
    specs = sorted(Path(FIGURES).glob("*.json"))
    assert len(specs) >= 14
    for p in specs:
        layout = json.loads(p.read_text(encoding="utf-8"))["layout"]
        texts = [a.get("text", "") for a in layout.get("annotations", [])]
        assert any(FOOTER in t for t in texts), f"{p.name} is missing the footer"
        assert "$" not in layout["title"]["text"], f"{p.name} title contains '$' (LaTeX hazard)"


def test_every_figure_has_png():
    for p in Path(FIGURES).glob("*.json"):
        assert p.with_suffix(".png").exists()
