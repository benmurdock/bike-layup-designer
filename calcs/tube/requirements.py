"""Read a build's per-tube requirements file into a plain structure.

Frame-agnostic: tube names, load cases, factors and limits are all discovered from
the file (`builds/<build-id>/requirements/tube-requirements.yaml`). Record naming
follows the R-007 schema: REQ-<B>-<TUBE>-EI / -GJ / -EA / -STIFFNESS-FLOOR /
-MASS-REF / -LENGTH / -LOAD-<case> / -WALL and global REQ-<B>-FOS-*, -KDAM, -KFAT,
-STRAIN-CAP, -BUCKLING-KNOCKDOWN, -STRAIN-<scenario>-<TW|UD>.

Where the schema carries information only in prose (load-case kind, 'pair of
stays', buckling-knockdown coefficients, scenario definitions) this module parses
the prose and raises RequirementsGap if it cannot; see docs/tube-evaluator.md.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

try:
    _Loader = yaml.CSafeLoader
except AttributeError:  # pragma: no cover
    _Loader = yaml.SafeLoader

REPO_ROOT = Path(__file__).resolve().parents[2]


class RequirementsGap(ValueError):
    pass


@dataclass
class TubeReq:
    name: str
    ids: dict
    EI: dict
    GJ: float
    EA: float
    floor: dict
    mass_ref: float | None
    mass_ref_pair: bool
    length: float
    loads: dict                  # case -> {kind, N_tension, N_compression, T, M, ...}
    wall: dict
    benchmark_ids: list
    benchmark_note: str


@dataclass
class Requirements:
    path: Path
    prefix: str
    records: dict
    scenarios: dict
    tubes: dict = field(default_factory=dict)

    def value(self, suffix: str):
        rid = self.prefix + suffix
        if rid not in self.records:
            raise RequirementsGap(f"missing record {rid}")
        return self.records[rid].get("value")

    def rid(self, suffix: str) -> str:
        return self.prefix + suffix

    def strain_record(self, scenario: str, plytype: str):
        r = self.records.get(f"{self.prefix}STRAIN-{scenario}-{plytype}")
        return None if r is None else r.get("value")

    def buckling_knockdown(self) -> dict:
        txt = str(self.value("BUCKLING-KNOCKDOWN"))
        pats = {"axial_c": r"axial gamma\s*=\s*1\s*-\s*([\d.]+)",
                "bending_c": r"bending gamma\s*=\s*1\s*-\s*([\d.]+)",
                "phi_div": r"sqrt\(R/t\)\s*/\s*([\d.]+)",
                "torsion": r"torsion gamma\s*=\s*([\d.]+)"}
        out = {}
        for k, p in pats.items():
            m = re.search(p, txt)
            if not m:
                raise RequirementsGap(f"cannot parse '{k}' from {self.rid('BUCKLING-KNOCKDOWN')}: {txt!r}")
            out[k] = float(m.group(1).rstrip("."))
        return out


def requirements_path(build_id: str, root: Path = REPO_ROOT) -> Path:
    return Path(root) / "builds" / build_id / "requirements" / "tube-requirements.yaml"


_KIND_RE = re.compile(r"^\s*'?(static|impact|fatigue) case", re.I)


def load(build_id: str, root: Path = REPO_ROOT, path: Path | None = None) -> Requirements:
    p = Path(path) if path else requirements_path(build_id, root)
    data = yaml.load(p.read_text(), Loader=_Loader)
    recs = {r["id"]: r for r in data["records"]}
    fos = [i for i in recs if i.endswith("-FOS-STATIC")]
    if len(fos) != 1:
        raise RequirementsGap("cannot find a unique REQ-<build>-FOS-STATIC record")
    prefix = fos[0][: -len("FOS-STATIC")]
    req = Requirements(path=p, prefix=prefix, records=recs, scenarios=data.get("scenarios", {}) or {})
    tube_re = re.compile("^" + re.escape(prefix) + r"([A-Z0-9]+)-EI$")
    for rid in recs:
        m = tube_re.match(rid)
        if m:
            name = m.group(1)
            req.tubes[name] = _tube(req, name)
    if not req.tubes:
        raise RequirementsGap("no per-tube records found")
    return req


def _tube(req: Requirements, name: str) -> TubeReq:
    P = f"{req.prefix}{name}-"
    recs = req.records

    def need(s):
        if P + s not in recs:
            raise RequirementsGap(f"missing {P + s}")
        return recs[P + s]

    ei = need("EI")["value"]
    if not isinstance(ei, dict):
        ei = {"in_plane": ei, "lateral": ei}
    floor = need("STIFFNESS-FLOOR")["value"]
    mref = recs.get(P + "MASS-REF")
    loads = {}
    for rid, r in recs.items():
        if rid.startswith(P + "LOAD-") and rid != P + "LOAD-GOVERNING":
            case = rid[len(P + "LOAD-"):]
            v = dict(r["value"])
            m = _KIND_RE.match(str(r.get("notes", "")))
            if m:
                kind = m.group(1).lower()
            elif "cycles" in v:
                kind = "fatigue"
            else:
                raise RequirementsGap(f"{rid}: load kind (static/impact/fatigue) not stated")
            v["kind"] = kind
            v["id"] = rid
            loads[case] = v
    src = " ".join(str(need(s).get("source", "")) for s in ("EI",))
    bms = sorted(set(re.findall(r"BM-[A-Z0-9-]*[A-Z0-9]", src)))
    note = str(need("EI").get("notes", ""))
    mb = re.match(r"Benchmark:\s*(.*?)\s*\(", note)
    return TubeReq(
        name=name,
        ids={k: P + k for k in ("EI", "GJ", "EA", "STIFFNESS-FLOOR", "MASS-REF", "LENGTH", "STRENGTH", "BUCKLING", "WALL")},
        EI=ei, GJ=need("GJ")["value"], EA=need("EA")["value"], floor=floor,
        mass_ref=None if mref is None else mref["value"],
        mass_ref_pair=bool(mref and "pair" in str(mref.get("notes", "")).lower()),
        length=need("LENGTH")["value"], loads=loads, wall=need("WALL")["value"],
        benchmark_ids=bms, benchmark_note=mb.group(1) if mb else "")
