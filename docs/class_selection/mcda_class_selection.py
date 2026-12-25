#!/usr/bin/env python3
"""TORAM-T1 reference-class selection: weighted-sum MCDA and robustness checks (supporting analysis for paper Section 4; not tabulated in the paper, which quotes the default-seed result: class B first for 91.6 % of the weight sets).
Scores 1-5 per criterion; weights fixed before scoring. Monte Carlo: 1e6 weight vectors (default seed: class B first for 91.61 %; with 2e7 samples 91.68 %) uniform on the simplex
(Dirichlet alpha = 1). Usage: python mcda_class_selection.py [seed]"""
import sys, numpy as np
crit = ["(1) relevance to Türkiye", "(2) gap among open benchmarks", "(3) use for national CFD/tunnel community",
        "(4) wind-tunnel model feasibility", "(5) public data for calibration"]
w = np.array([0.25, 0.25, 0.20, 0.15, 0.15])
S = {"A: 70-100": [3, 3, 4, 4, 3], "B: 100-130": [5, 5, 4, 4, 4], "C: 150-180": [3, 2, 4, 4, 5]}
M = np.array(list(S.values()), float)
print("weighted scores:", dict(zip(S, np.round(M @ w, 2))))
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 20261201)
W = rng.dirichlet(np.ones(5), 1_000_000)
win = np.argmax(W @ M.T, axis=1)
print("Monte Carlo first-rank shares:", {k: f"{100*np.mean(win == i):.2f} %" for i, k in enumerate(S)})
for lab, mod in (("B crit.1 5->4", {0: 4}), ("B crit.2 5->4", {1: 4}), ("both", {0: 4, 1: 4})):
    Mb = M.copy(); [Mb.__setitem__((1, j), v) for j, v in mod.items()]
    print(lab, dict(zip(S, np.round(Mb @ w, 2))))
