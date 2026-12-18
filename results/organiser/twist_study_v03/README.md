# Twist study (paper Section 6.7, Table 7)

Euler (SU2 8.1, JST), wing–body half model, M = 0.78, FL350 ISA, fixed CL = 0.50, single grid of 0.82 M tetrahedra.

| Folder | Geometry | Twist |
|---|---|---|
| `t1W3/` | v0.3 | linear 3° (adopted, D014) |
| `t1W45/` | v0.3 | linear 4.5° |
| `t1W3K2/` | v0.3 | piecewise, 2° to the kink, 3° total |
| `W3_v031/` | v0.3.1 | linear 3° (belly fairing corrected; wing and twist identical to v0.3) |

Each folder holds the SU2 configuration (`run.cfg`, `final.cfg` where a second fixed-CL stage was run) and the convergence
history. `T1_v03_euler_results.json` holds forces and the exposed-wing strip loading of the three v0.3 runs; the figures
are those of the paper (Figures 5–7). Scripts: `postprocessing/euler/twist_study_v03/` (grid, configuration and
post-processing scripts of the study, as run on 1–3 Dec 2026).

`target_deviation.csv` (from `postprocessing/euler/twist_target_deviation.py`) gives the RMS deviation of the loading
from the target (0.8 elliptic + 0.2 triangular, CL = 0.50) for the three options and for the adopted twist on the medium
and fine Euler grids of Section 7 (v0.3.1, 5.16 and 17.19 M cells; strips from `EUL_ORG/spanload_raw/`, a different
strip extraction).
