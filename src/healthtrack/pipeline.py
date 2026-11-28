"""One command to regenerate every artifact from data/raw (read-only):  python -m healthtrack.pipeline
Order matters: each step reads the previous step's outputs."""
from __future__ import annotations

import importlib
import time

STEPS = [
    ("forensics", "Mission 2: integrity checks"),
    ("forensics_probes", "Mission 2: noise, persistence, outliers"),
    ("manifest", "Mission 1: dataset manifest"),
    ("prep", "Mission 4: processed tables"),
    ("discovery", "Mission 3: exploratory probes"),
    ("strategy_checks", "Mission 3: corrected checks, variance components"),
    ("required", "Mission 5: the 14 required analyses + charts"),
    ("report_required", "Mission 5: report"),
    ("models", "Mission 11: strain, recovery, efficiency"),
    ("drivers", "Mission 6: drivers"),
    ("impact", "Mission 10: SDG 12 impact"),
    ("report_impact", "Mission 10: report + chart"),
    ("supply", "Mission 13: supply availability figures"),
    ("board", "Mission 14: per-region board table"),
    ("figures", "Mission 13: signature and model charts"),
]


def main():
    t0 = time.time()
    for mod, desc in STEPS:
        t = time.time()
        print(f"-> {mod:18s} {desc}", flush=True)
        importlib.import_module(f"healthtrack.{mod}").main()
        print(f"   done in {time.time() - t:.1f}s", flush=True)
    print(f"Pipeline complete in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
