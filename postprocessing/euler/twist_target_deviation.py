#!/usr/bin/env python3
"""Deviation of the Euler span loading from the target loading (paper Section 6.7, Table 7).

Target loading (TLAR v0.2): 0.8 elliptic + 0.2 triangular, scaled to CL = 0.50 over the full span
(b = 35.0 m, S_ref = 112 m^2), in units of c_n c / c_avg with c_avg = S_ref / b.
Metric: RMS of (loading - target) over the exposed-wing strips, and mean deviation for eta < 0.4 and eta > 0.6.

Inputs
  results/organiser/twist_study_v03/T1_v03_euler_results.json   twist study, v0.3 geometry, 0.82 M-cell grid
  results/organiser/EUL_ORG/spanload_raw/spanload_EUL_{medium,fine}.csv   adopted twist, v0.3.1, 5.16 / 17.19 M cells
Output
  results/organiser/twist_study_v03/target_deviation.csv
Usage: python postprocessing/euler/twist_target_deviation.py   (run from the repository root)
"""
import csv, json
import numpy as np

B, S, MAC, CL = 35.0, 112.0, 3.584, 0.50
CAVG, SEMI = S / B, B / 2


def target(y):
    eta = np.asarray(y) / SEMI
    g = 0.8 * 4 / np.pi * np.sqrt(np.clip(1 - eta**2, 0, None)) + 0.2 * 2 * (1 - eta)
    return CL * S / B * g / CAVG


def metrics(y, load):
    y, load = np.asarray(y), np.asarray(load)
    d = load - target(y)
    eta = y / SEMI
    return np.sqrt(np.mean(d**2)), d[eta < 0.4].mean(), d[eta > 0.6].mean()


rows = []
res = json.load(open("results/organiser/twist_study_v03/T1_v03_euler_results.json"))
for name, v in res.items():
    y = np.array(v["y"])
    rows.append(("v0.3", name, "0.82M (twist study)", *metrics(y, np.array(v["cnc"]) / CAVG)))

for grid, cells in (("medium", "5.16M"), ("fine", "17.19M")):
    y, ccn = [], []
    with open(f"results/organiser/EUL_ORG/spanload_raw/spanload_EUL_{grid}.csv") as f:
        for r in csv.DictReader(f):
            if r["region"] == "wing":
                y.append(float(r["y_m"]))
                ccn.append(float(r["ccn_over_mac"]))
    load = np.array(ccn) * MAC / CAVG          # c_n c / MAC  ->  c_n c / c_avg
    rows.append(("v0.3.1", "W3 (linear), adopted", f"{cells} (Euler {grid})", *metrics(y, load)))

with open("results/organiser/twist_study_v03/target_deviation.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["geometry", "twist", "grid", "rms_dev", "mean_dev_eta_lt_0.4", "mean_dev_eta_gt_0.6"])
    for r in rows:
        w.writerow([*r[:3], *(f"{x:.4f}" for x in r[3:])])
        print(f"{r[0]:7s} {r[1]:22s} {r[2]:22s} rms {r[3]:.4f}  in {r[4]:+.4f}  out {r[5]:+.4f}")
