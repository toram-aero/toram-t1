#!/usr/bin/env python3
"""Check a TORAM-T1 result folder against the templates (proposal v0.1). Standard library only.
Usage: python check_submission.py <folder>   -> prints problems; exit code 1 if any error."""
import csv, sys, pathlib
TPL = pathlib.Path(__file__).resolve().parents[1] / "templates"
ETA = {0.15, 0.25, 0.35, 0.50, 0.65, 0.80, 0.90, 0.95}
REQ_META = ["case", "geometry_version", "configuration", "solver", "grids", "convergence"]

def header(p): return next(csv.reader(open(p, encoding="utf-8")))

def num(v):
    try: float(v); return True
    except ValueError: return False

def check(folder):
    d = pathlib.Path(folder); err, warn = [], []
    for name, need in (("metadata.yaml", True), ("forces.csv", True), ("sections.csv", True), ("spanload.csv", False)):
        p = d / name
        if not p.exists():
            (err if need else warn).append(f"missing {name}"); continue
        if name == "metadata.yaml":
            keys = {ln.split(":")[0].strip() for ln in open(p, encoding="utf-8") if ln.strip() and not ln.startswith((" ", "#"))}
            err += [f"metadata.yaml: missing key '{k}'" for k in REQ_META if k not in keys]
            continue
        h, ht = header(p), header(TPL / name)
        if h != ht:
            err.append(f"{name}: header differs from template\n   got      {h}\n   expected {ht}"); continue
        rows = list(csv.DictReader(open(p, encoding="utf-8")))
        if not rows: err.append(f"{name}: no data rows")
        for i, r in enumerate(rows, 2):
            if name == "forces.csv":
                for k in ("alpha_deg", "cl", "cd", "cmy"):
                    if r[k] and not num(r[k]): err.append(f"{name} line {i}: {k} not numeric")
                if r["cd"] and num(r["cd"]) and float(r["cd"]) > 1: warn.append(f"{name} line {i}: cd > 1 (counts instead of coefficient?)")
            if name == "sections.csv":
                if r["surface"] not in ("upper", "lower"): err.append(f"{name} line {i}: surface must be upper/lower")
                if num(r["eta"]) and round(float(r["eta"]), 2) not in ETA and r["case"] != "VAL-M6":
                    warn.append(f"{name} line {i}: eta {r['eta']} is not a benchmark station")
                if num(r["x_c"]) and not -0.01 <= float(r["x_c"]) <= 1.01: err.append(f"{name} line {i}: x_c outside [0, 1]")
    return err, warn

if __name__ == "__main__":
    e, w = check(sys.argv[1])
    for m in w: print("WARNING:", m)
    for m in e: print("ERROR:", m)
    print("OK" if not e else f"{len(e)} error(s)"); sys.exit(1 if e else 0)
