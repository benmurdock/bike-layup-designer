"""Read load-case records from library/standards/load-cases.yaml by ID.

Every magnitude is a provenance record with a unique `id`. Records whose
`status` is `missing` have no value; asking for one raises MissingValue so a
missing standard value can never silently become zero.
"""
from __future__ import annotations

import yaml


class MissingValue(KeyError):
    pass


class LoadLibrary:
    def __init__(self, path):
        with open(path) as fh:
            self.doc = yaml.safe_load(fh)
        self.records: dict[str, dict] = {}
        self.cases: dict[str, dict] = {}
        for lc in self.doc["load_cases"]:
            if lc["id"] in self.cases:
                raise ValueError(f"duplicate load case {lc['id']}")
            self.cases[lc["id"]] = lc
            for rec in lc.get("parameters", []):
                if rec["id"] in self.records:
                    raise ValueError(f"duplicate record id {rec['id']}")
                self.records[rec["id"]] = rec

    def record(self, rid: str) -> dict:
        return self.records[rid]

    def value(self, rid: str, which: str = "value") -> float:
        rec = self.records[rid]
        if rec.get("status") == "missing":
            raise MissingValue(f"{rid} is recorded as missing (no public source)")
        if which == "value" and "value" in rec:
            return float(rec["value"])
        for key in ([which] if which != "value" else ["nominal", "high"]):
            if key in rec and rec[key] is not None:
                return float(rec[key])
        raise KeyError(f"{rid} has no '{which}'")

    def units(self, rid: str) -> str:
        return self.records[rid]["units"]
