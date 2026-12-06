#!/usr/bin/env python3
"""Export the organiser solutions of the first TORAM-T1 paper into the result templates (proposal v0.1).

Inputs are the reduced data kept in postprocessing/ (sections extracted on TRUBA from SU2 surface_flow.csv:
strip |y - eta*b/2| < 0.035 m, sweep-corrected x/c, upper/lower split at the local mid-thickness, 46 cosine bins in x/c,
bin-averaged Cp). Forces are the values reported in the paper (RANS: mean of the last 1000 iterations; Euler: last
iterate of runs converged to a density residual of about 1e-10; M6: final iterate / Cauchy stop).

Known limitations of the reduced data (documented, not corrected):
  * Encoded files store Cp = -1.5 + 2.5 q/4095, i.e. Cp is clipped to [-1.5, 1.0]; the stagnation value at M 0.78
    (about 1.16) is therefore clipped in the first bin. The TC-2a medium file stores Cp directly (not clipped).
  * Bin averaging over a 0.07 m wide strip smooths shocks slightly; isolated outliers from strip sampling may occur.
  * Skin friction and span loading of the RANS solutions are not contained in the reduced data (to be added).
Usage: python tools/export_organiser.py   (writes results/organiser/)"""
import csv, json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
PP, OUT = ROOT / "postprocessing", ROOT / "results" / "organiser"
OUT.mkdir(parents=True, exist_ok=True)
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
ETA = [0.15, 0.25, 0.35, 0.50, 0.65, 0.80, 0.90, 0.95]
NB = 46; L = NB * 2 * 16
ed = [0.5 * (1 - math.cos(math.pi * i / NB)) for i in range(NB + 1)]
xm = [0.5 * (ed[i] + ed[i + 1]) for i in range(NB)]

def dec(s):
    """Decode one grid block (8 stations x upper/lower x 46 bins, 2 chars per bin, '..' = empty)."""
    rows = []
    for j in range(16):
        seg = s[j * NB * 2:(j + 1) * NB * 2]
        for i in range(NB):
            t = seg[2 * i:2 * i + 2]
            if t != "..":
                q = A.index(t[0]) * 64 + A.index(t[1])
                rows.append((ETA[j // 2], "upper" if j % 2 == 0 else "lower", round(xm[i], 5), round(-1.5 + 2.5 * q / 4095, 4)))
    return rows

def raw(path, etas):
    """Files with lines '<k><u|l>:x*1000,cp*1000 ...' (k = station index)."""
    rows = []
    for ln in open(path):
        k, v = ln.strip().split(":", 1)
        if k[0] == "g" or not v.strip(): continue
        st = etas[int(k[:-1])]
        for t in v.split():
            x, c = t.split(",")
            rows.append((st, "upper" if k[-1] == "u" else "lower", int(x) / 1000, int(c) / 1000))
    return rows

def write_sections(fname, case, config, blocks):
    with open(OUT / fname, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case", "config", "grid_level", "eta", "surface", "x_c", "cp", "cf_x"])
        for level, rows in blocks:
            for eta, s, x, cp in rows: w.writerow([case, config, level, eta, s, x, cp, ""])

# ---------------- forces
H = ["case", "config", "grid_level", "n_cells", "n_surface_faces", "mach", "re_mac", "cl_target", "alpha_deg", "cl", "cd",
     "cd_pressure", "cd_friction", "cmy", "cd_induced_farfield", "notes"]
F = []
m6 = json.load(open(PP / "m6" / "m6_gci.json"))
for lvl, n, i in (("coarse", 3.96e6, "f3"), ("medium", 12.16e6, "f2"), ("fine", 38.35e6, "f1")):
    cmy = {"coarse": -0.2104, "medium": -0.2082, "fine": -0.2048}[lvl]
    F.append(["VAL-M6", "wing", lvl, int(n), "", 0.8395, 11.72e6, "", 3.06, m6["CL"][i], round(m6["CD"][i], 6), "", "", cmy, "",
              "ONERA M6 test 2308; full-span grid; alpha fixed; RANS-SA"])
eul = [("coarse", 1579209, 217900, 0.7992, 0.000598, -0.1207, "", "Trefftz 69.4-69.9 counts (x = 45-50 m)"),
       ("medium", 5164168, 493200, 0.7677, 0.001867, -0.1203, "", "Trefftz 68.7-69.9 counts (x = 45-50 m)"),
       ("fine", 17191923, 1091000, 0.7259, 0.003143, -0.1208, 0.00725, "Trefftz lower bound extrapolated to x = 40.5 m")]
for lvl, n, ns, a, cd, cm, cdi, note in eul:
    F.append(["EUL", "WB", lvl, n, ns, 0.78, "", 0.5, a, 0.5, cd, "", "", cm, cdi,
              "Euler; near-field CD INVALID (below induced-drag bound), do not use; " + note])
for case, re, rows in (("TC-2a", 5e6, [("coarse", 7.63e6, 233700, 1.1715, 338.31, -0.08181), ("medium", 23.45e6, 519800, 1.1009, 311.90, -0.09193),
                                        ("fine", 77.83e6, 1200000, 1.1171, 298.14, -0.09126)]),
                       ("TC-2b", 21.95e6, [("coarse", 8.73e6, "", 1.0992, 317.38, -0.08590), ("medium", 27.56e6, "", 1.0145, 287.73, -0.09750),
                                            ("fine", 90.42e6, "", 1.0141, 272.51, -0.10017)])):
    for lvl, n, ns, a, cdc, cm in rows:
        F.append([case, "WB", lvl, int(n), ns, 0.78, re, 0.5, a, 0.5, round(cdc * 1e-4, 6), "", "", cm, "",
                  "RANS-SA fully turbulent; mean of last 1000 iterations"])
with open(OUT / "forces.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(H); w.writerows(F)

# ---------------- grid convergence summary (values as reported in the paper)
json.dump({
 "method": "Celik et al. (2008), J. Fluids Eng. 130, 078001; Fs = 1.25; h = N^(-1/3)",
 "VAL-M6": {"cd_counts": [224.6, 204.3, 193.1], "p": 1.64, "cd_extrapolated_counts": 180.3, "gci_fine_percent": 8.3},
 "TC-2a": {"cd_counts": [338.31, 311.90, 298.14], "p": 1.86, "cd_extrapolated_counts": 285.7, "gci_fine_percent": 5.2,
           "alpha_cmy": "oscillatory convergence; GCI not applicable"},
 "TC-2b": {"cd_counts": [317.38, 287.73, 272.51], "p": 1.80, "cd_extrapolated_counts": 257.9, "gci_fine_percent": 6.7,
           "cmy": {"p": 3.9, "extrapolated": -0.1009, "gci_fine_percent": 0.9, "note": "slow residual drift; use with caution"}},
 "EUL": {"trefftz_cdi_counts_fine": {"45": 71.7, "50": 70.2, "60": 68.5}, "trefftz_cdi_counts_medium": {"45": 69.9, "50": 68.7},
         "trefftz_cdi_counts_coarse": {"45": 69.4, "50": 69.9}, "extrapolated_x40.5_fine": 72.5, "elliptic_counts": 72.8}
}, open(OUT / "grid_convergence.json", "w"), indent=1)

# ---------------- sections
E = (PP / "euler" / "euler_sections_enc.txt").read_text()
write_sections("sections_EUL.csv", "EUL", "WB", [("coarse", dec(E[:L])), ("medium", dec(E[L:2 * L])), ("fine", dec(E[2 * L:3 * L]))])
R = (PP / "tc2a" / "sections_cf_enc_v2.txt").read_text()
write_sections("sections_TC-2a.csv", "TC-2a", "WB", [("coarse", dec(R[:L])), ("medium", raw(PP / "tc2a" / "sections_medium_v2.txt", ETA)),
                                                       ("fine", dec(R[L:2 * L]))])
write_sections("sections_TC-2b.csv", "TC-2b", "WB", [("fine", dec((PP / "tc2b" / "sections_tc2b_fine_enc.txt").read_text()))])
M6E = {1: 0.20, 2: 0.44, 3: 0.65, 4: 0.80, 5: 0.90, 6: 0.95}
blocks = []
for lvl, fn in (("coarse", "sections_binned.txt"), ("medium", "sections_binned_medium.txt"), ("fine", "sections_binned_fine.txt")):
    blocks.append((lvl, raw(PP / "m6" / fn, M6E)))
write_sections("sections_VAL-M6.csv", "VAL-M6", "wing", blocks)
print("written:", sorted(p.name for p in OUT.iterdir()))

# ---------------- split into one submission-style folder per case (checked by tools/check_submission.py)
META = {
 "VAL-M6": ("wing", "RANS", "Spalart-Allmaras (standard), fully turbulent", "Roe, MUSCL (first-order start)", "3.96M / 12.16M / 38.35M (full span)",
            "SU2 Cauchy criterion on CL and CD (500 iterations, eps 1e-6); coarse: final iterate", "final iterate"),
 "EUL": ("WB", "Euler", "none", "JST, implicit, multigrid", "1.58M / 5.16M / 17.19M tetrahedra (half model)",
         "density residual about 1e-10", "last iterate"),
 "TC-2a": ("WB", "RANS", "Spalart-Allmaras (standard), fully turbulent", "Roe, MUSCL (first-order start), fixed CL", "7.63M / 23.45M / 77.83M (full span)",
           "change of CD < 0.5 counts over 1000 iterations, constant alpha", "mean of the last 1000 iterations"),
 "TC-2b": ("WB", "RANS", "Spalart-Allmaras (standard), fully turbulent", "Roe, MUSCL (first-order start), fixed CL", "8.73M / 27.56M / 90.42M (full span)",
           "change of CD < 0.5 counts over 1000 iterations, constant alpha", "mean of the last 1000 iterations"),
}
import shutil
for case, (cfg, eq, tm, sch, cells, crit, avg) in META.items():
    d = OUT / f"{case}_ORG"; d.mkdir(exist_ok=True)
    with open(d / "forces.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(H); w.writerows([r for r in F if r[0] == case])
    shutil.move(str(OUT / f"sections_{case}.csv"), d / "sections.csv")
    (d / "metadata.yaml").write_text(
        f"# Organiser solution of the first TORAM-T1 paper (TRUBA, December 2026)\n"
        f"case: {case}\ngeometry_version: {'n/a (ONERA M6, AGARD AR-138)' if case == 'VAL-M6' else 'v0.3.1'}\nconfiguration: {cfg}\n"
        f"participant_id: ORG\norganisation: TORAM Aero organiser\ncontact: ''\nconsent_to_publish: true\n"
        f"solver:\n  name: SU2\n  version: 8.1.0\n  equations: {eq}\n  turbulence_model: {tm}\n  convective_scheme: {sch}\n"
        f"grids:\n  generator: Gmsh 4.13.1 with workflow/ scripts of this repository\n  cells: {cells}\n"
        f"convergence:\n  criterion: {crit}\n  averaging: {avg}\n"
        f"notes: sections are bin-averaged reduced data (see tools/export_organiser.py); skin friction and span loading to be added\n")
(OUT / "forces.csv").unlink()
print("case folders:", sorted(p.name for p in OUT.iterdir() if p.is_dir()))
