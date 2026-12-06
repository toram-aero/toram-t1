#!/usr/bin/env python3
"""RANS fine grids, TC-2a vs TC-2b: span loading, upper-surface skin friction at the eight stations, and force histories.
Reads results/organiser/TC-2a_ORG and TC-2b_ORG (written by tools/export_organiser.py). Output: RANS_spanload_Cf_history.png"""
import csv, pathlib, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = pathlib.Path(__file__).resolve().parents[2] / "results" / "organiser"
ETA = [0.15, 0.25, 0.35, 0.50, 0.65, 0.80, 0.90, 0.95]
C = {"TC-2a": ("C0", "TC-2a, Re 5×10⁶"), "TC-2b": ("C3", "TC-2b, Re 21.95×10⁶")}
rd = lambda f: list(csv.DictReader(open(f)))
fig = plt.figure(figsize=(15, 9.5)); gs = fig.add_gridspec(3, 4, height_ratios=[1.1, 1, 1])
a0 = fig.add_subplot(gs[0, :2]); a1 = fig.add_subplot(gs[0, 2:]); ax = [fig.add_subplot(gs[1 + i // 4, i % 4]) for i in range(8)]
eta = np.linspace(0, 1, 201)
for case, (col, lab) in C.items():
    s = [r for r in rd(R / f"{case}_ORG/spanload.csv") if r["grid_level"] == "fine"]
    a0.plot([float(r["eta"]) for r in s], [float(r["cl_c_over_cref"]) for r in s], "-o", ms=3, c=col, label=lab)
    for g, ls in (("medium", "--"), ("fine", "-")):
        h = rd(R / f"{case}_ORG/history_{g}.csv")
        a1.plot([int(r["iteration"]) for r in h], [1e4 * float(r["cd"]) for r in h], ls, c=col, lw=1, label=f"{lab}, {g}")
    sec = [r for r in rd(R / f"{case}_ORG/sections.csv") if r["grid_level"] == "fine" and r["surface"] == "upper"]
    for i, e in enumerate(ETA):
        p = sorted((float(r["x_c"]), float(r["cf_x"])) for r in sec if abs(float(r["eta"]) - e) < 1e-6)
        p = [q for q in p if 0.01 < q[0] < 0.975]
        ax[i].plot([q[0] for q in p], [1e3 * q[1] for q in p], c=col, lw=1.2, label=lab if i == 0 else None)
a0.set_xlabel("η"); a0.set_ylabel("c_n c / MAC (pressure)"); a0.grid(alpha=.3); a0.legend(fontsize=8)
a0.set_title("Span loading, fine grids (pressure normal force; η 0.11–0.97)", fontsize=9)
a1.set_ylim(260, 360); a1.set_xlabel("iteration (stage 2, all jobs)"); a1.set_ylabel("C_D [counts]"); a1.grid(alpha=.3); a1.legend(fontsize=7)
a1.set_title("Drag convergence histories (every 100th iteration)", fontsize=9)
for i, e in enumerate(ETA):
    ax[i].axhline(0, c="k", lw=.6); ax[i].set_title(f"upper surface C_f,x × 10³, η = {e:g}", fontsize=8.5); ax[i].grid(alpha=.3)
    ax[i].set_ylim(-0.5, 7)
for a in ax[4:]: a.set_xlabel("x/c")
ax[0].legend(fontsize=7)
fig.suptitle("TORAM-T1 WB, RANS-SA, M 0.78, C_L 0.500: span loading, skin friction and convergence (organiser solutions)", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.96]); fig.savefig("RANS_spanload_Cf_history.png", dpi=130)
