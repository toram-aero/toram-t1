# Twist study (paper Section 6.7, Table 7, Figures 5–7)

Euler (SU2 8.1.0, JST), wing–body half model, M = 0.78, FL350 ISA, fixed CL = 0.50.
Low fidelity: no boundary layer, so shocks are too far aft and too strong and only pressure drag is obtained.
The study compares twist options; it does not give reference values.

The values of Table 7 and Figures 5–7 come from the **repetition on the TRUBA cluster (28 Dec 2026, decision D053)**.
The first runs (1–3 Dec 2026) were made in a cloud container; their surface solutions were not kept, so Figure 7 could not
be redrawn with the correct sonic line. Their configurations, histories and results are kept unchanged in
`first_run_2026-12-03/` and are superseded.

| Folder | Geometry | Twist | Tetrahedra |
|---|---|---|---|
| `t1W3/` | v0.3 | linear 3° (adopted, D014) | 834k |
| `t1W45/` | v0.3 | linear 4.5° | 835k |
| `t1W3K2/` | v0.3 | piecewise, 2° to the kink, 3° total | 834k |
| `W3_v031/` | v0.3.1 | linear 3° (belly fairing corrected; wing and twist identical to v0.3) | 843k |

## How the rerun was made

- **Geometry:** v0.3 STEP files rebuilt with `scripts/geometry/build_toram_t1_v03.py` (arguments `3`, `4.5` and `3 2`;
  cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, numpy 2.5.3, scipy 1.18.1, AeroSandbox 4.2.10, trimesh 5.2.2). The W3 file is
  identical to the archived v0.3 STEP apart from the header time stamp. v0.3.1 uses the published v0.3.1 STEP.
- **Grid:** `postprocessing/euler/twist_study_v03/mesher.py STEP mesh --hsurf 0.1 --R 300 --hfar 20 --grow 1.13`
  (hmin 0.002 and curv 40 by default), gmsh 4.13.1 on TRUBA. The command of the first runs was not recorded; these
  settings were calibrated to reproduce its counts (824k tetrahedra, 156k boundary triangles, far field R = 300 m), giving
  0.83–0.84 M tetrahedra and 159k boundary triangles. The grid distribution therefore differs from that of the first runs.
- **Solver:** the configurations of the first runs (`run.cfg`: fixed CL = 0.50, 3000 iterations; `final.cfg`: fixed-α
  continuation of 150 iterations where the first runs had one). Differences: `final.cfg` takes the α of the new stage 1;
  `W3_v031/run.cfg` allows 3000 iterations instead of 1200 (it converged at 1271). Jobs:
  `postprocessing/euler/twist_study_v03/truba/twist_rerun.slurm` (job 7336476) and `twist_rerun_v031.slurm` (job 7338311).
  All cases reached CL = 0.5000.
- **Post-processing:** `t1_post.py` (strip loading and Cp at six stations, Figures 5–6), `t1_isobars.py` (Figure 7,
  sonic line at the isentropic Cp* = −0.494 for M = 0.78) and `postprocessing/euler/twist_target_deviation.py`
  (RMS deviation from the target, Table 7). Run from this folder, e.g.
  `PYTHONPATH=../../../postprocessing/euler/twist_study_v03 python ../../../postprocessing/euler/twist_study_v03/t1_post.py "t1W3:Linear 3° (adopted)" "t1W45:Linear 4.5°" "t1W3K2:Piecewise (2° to kink)"`.

## Files in each case folder

`run.cfg`, `final.cfg` (where run), `history.csv` (last stage), `history_fixedcl.csv` (stage 1 where a second stage was
run), `mesh.log`, `su2_stage1.log`, `su2_final.log`, and the reduced surface solution:

- `surface_cp.csv.xz`: PointID, x, y, z, Cp, Mach at every surface node (6 significant digits), from SU2's
  `surface_flow.csv`;
- `wall.su2.xz`: the wall triangles of the grid (the `MARKER_TAG= wall` block).

`slicer.load()` reads these files directly. Reproduced from them, the strip loading differs from that of the full
solution by less than 1e-5. The full surface solutions and volume grids are not in the repository.

## Results

`T1_v03_euler_results.json` (v0.3) and `W3_v031/euler_results.json` (v0.3.1) hold forces, α, CMy and the exposed-wing
strip loading. `target_deviation.csv` gives the RMS and mean deviation of c_n·c/c_avg from the target
(0.8 elliptic + 0.2 triangular, CL = 0.50) for the rerun, for the superseded first run, and for the adopted twist on the
medium and fine Euler grids and fine RANS grids of Section 7 (v0.3.1; strips from `EUL_ORG/spanload_raw/` and
`TC-2a_ORG`, `TC-2b_ORG`, a different strip extraction).

| Option | α (rerun / first run) | CMy | RMS deviation |
|---|---|---|---|
| W3, v0.3 | 0.789° / 0.670° | −0.137 / −0.142 | 0.028 / 0.025 |
| W4.5, v0.3 | 0.559° / 0.539° | −0.130 / −0.130 | 0.055 / 0.050 |
| W3-K2, v0.3 | 1.228° / 1.141° | −0.124 / −0.131 | 0.039 / 0.036 |
| W3, v0.3.1 | 0.790° / 0.74° | −0.123 / −0.128 | 0.028 / 0.025 |

The ranking of the options is unchanged (D014 stands). The near-field CD of the rerun is about 35 counts lower than
that of the first runs and close to zero; on these single 0.8 M grids it depends on the grid distribution and is not used.
