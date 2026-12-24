#!/usr/bin/env python3
"""Region-wise comparison of RANS (TC-2a) and Euler surface pressure drag, TORAM-T1 v0.3.1 WB, fine grids.

Locates where the RANS pressure drag exceeds the inviscid value (paper, Section 7.6) and compares the
trailing-edge pressure recovery and the upper-surface suction peak of the two solutions at the eight
benchmark stations.

Inputs (repository, organiser solutions):
  results/organiser/RANS_force_breakdown/drag_by_region.csv   (final iterates, counts)
  results/organiser/EUL_ORG/force_breakdown/drag_by_region.csv
  results/organiser/TC-2a_ORG/sections.csv, results/organiser/EUL_ORG/sections.csv
Outputs:
  results/organiser/RANS_force_breakdown/rans_vs_euler_by_region.csv
  results/organiser/RANS_force_breakdown/rans_vs_euler_sections.csv

Notes: a region-wise split of the near-field pressure drag is not a physical drag decomposition (induced and
wave drag are distributed over the surface). The Euler leading-edge region is not grid-resolved (paper,
Section 7.3), so its difference is not meaningful. Section values are bin averages over a 0.07 m strip
(see results/organiser/README.md). Local Mach numbers use the isentropic relation at M = 0.78.

Requires Python >= 3.8, pandas, numpy.  Usage:  python postprocessing/rans_extract/drag_region_comparison.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ORG = ROOT / "results" / "organiser"
OUT = ORG / "RANS_force_breakdown"
MACH, GAMMA = 0.78, 1.4


def local_mach(cp):
    p_ratio = 1.0 + 0.5 * GAMMA * MACH**2 * np.asarray(cp)
    t0 = 1.0 + 0.5 * (GAMMA - 1.0) * MACH**2
    return np.sqrt(2.0 / (GAMMA - 1.0) * (p_ratio ** (-(GAMMA - 1.0) / GAMMA) * t0 - 1.0))


def region_table():
    rans = pd.read_csv(OUT / "drag_by_region.csv", comment="#")
    eul = pd.read_csv(ORG / "EUL_ORG" / "force_breakdown" / "drag_by_region.csv", comment="#")
    r = rans[(rans.case == "TC-2a") & (rans.grid == "fine")].iloc[0]
    e = eul[eul.grid == "fine"].iloc[0]
    rows = [
        ("wing leading edge, x/c < 0.10",
         r["cdp_wing_le_lt0.02"] + r["cdp_wing_0.02_0.10"], e["wing_le_xc_lt_0.02"] + e["wing_xc_0.02_0.10"]),
        ("wing, 0.10 <= x/c < 0.60 (shock region)", r["cdp_wing_0.10_0.60"], e["wing_xc_0.10_0.60"]),
        ("wing, 0.60 <= x/c <= 1.00 (aft 40%)", r["cdp_wing_0.60_1.00"], e["wing_xc_0.60_1.00"]),
        ("body, nose", r["cdp_body_nose"], e["body_nose"]),
        ("body, cabin fwd + aft", r["cdp_body_cabin_fwd"] + r["cdp_body_cabin_aft"],
         e["body_cabin_fwd"] + e["body_cabin_aft"]),
        ("body, fairing and wing root", r["cdp_body_fairing_root"], e["body_fairing_root"]),
        ("body, tail cone", r["cdp_body_tail_cone"], e["body_tail_cone"]),
    ]
    t = pd.DataFrame(rows, columns=["region", "rans_tc2a_fine", "euler_fine"])
    t.loc[len(t)] = ["total pressure drag", t.rans_tc2a_fine.sum(), t.euler_fine.sum()]
    t["rans_minus_euler"] = t.rans_tc2a_fine - t.euler_fine
    return t.round(2)


def section_table():
    out = []
    for label, path in (("RANS TC-2a", ORG / "TC-2a_ORG" / "sections.csv"),
                        ("Euler", ORG / "EUL_ORG" / "sections.csv")):
        s = pd.read_csv(path)
        s = s[s.grid_level == "fine"]
        for eta, g in s.groupby("eta"):
            up = g[g.surface == "upper"]
            lo = g[g.surface == "lower"]
            peak = up[(up.x_c > 0.02) & (up.x_c < 0.90)]
            i = peak.cp.idxmin()
            out.append(dict(solution=label, eta=eta,
                            cp_min_upper=peak.cp[i], x_c_cp_min=peak.x_c[i],
                            mach_local_max=float(local_mach(peak.cp[i])),
                            cp_te_upper=up[up.x_c > 0.95].cp.mean(),
                            cp_te_lower=lo[lo.x_c > 0.95].cp.mean()))
    return pd.DataFrame(out).round(3)


if __name__ == "__main__":
    reg, sec = region_table(), section_table()
    reg.to_csv(OUT / "rans_vs_euler_by_region.csv", index=False)
    sec.to_csv(OUT / "rans_vs_euler_sections.csv", index=False)
    print(reg.to_string(index=False))
    print(sec.to_string(index=False))
    gamma_term = ((2 + (GAMMA - 1) * MACH**2) / (GAMMA + 1)) ** (GAMMA / (GAMMA - 1)) - 1
    print("sonic pressure coefficient Cp* at M = 0.78:", round(2 / (GAMMA * MACH**2) * gamma_term, 3))
