"""R-003 rework-2: ratio of De Lorenzo & Hull (1999) peak wheel loads to the paper's
normalising load (rider + equipment). Reads values by ID from the library.
Usage (repo root): python runs/R-003/scripts/delorenzo_ratios.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "calcs"))
from frame.loadlib import LoadLibrary  # noqa: E402

lib = LoadLibrary(os.path.join(os.path.dirname(__file__), "..", "..", "..",
                               "library", "standards", "load-cases.yaml"))
w = lib.value("LC-RIDE-OFFROAD-WEIGHT-NORM")
for rid in ("LC-RIDE-OFFROAD-FRONT", "LC-RIDE-OFFROAD-REAR"):
    print(f"{rid}: {lib.value(rid):g} N / {w:g} N = {lib.value(rid) / w:.2f}")
