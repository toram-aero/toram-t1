# Changelog

All versions v0.x are public previews open for comment; v1.0 will be frozen and never modified.

## Unreleased

- Comments only, no change to geometry or results (decisions D056, D057): `build_toram_t1.py`, `build_toram_t1_v03.py` and `wb_v03.py` no longer cite Raymer as the source of the tail volume coefficients and mass fractions. They now name the values as selected values or assumptions, give the typical jet-transport values of the paper's reference [30] (V_H 1.00, V_V 0.08), and state that the E195-E2 Airport Planning Manual gives no operating empty weight.

## v0.3.4 — 29 December 2026 (data package of the final first paper; geometry identical to v0.3.1)
- Zenodo DOI: 10.5281/zenodo.25753020 (all versions: 10.5281/zenodo.24917873).
- Geometry, reference quantities, grids and solver configurations of Section 7 are unchanged from v0.3.1; this release
  archives the material behind the final version of the defining paper (decisions D037–D054), above all the twist study
  of Section 6.7 repeated on TRUBA with its reduced surface solutions, so that Table 7 and Figures 5–7 can be reproduced.

### Added
- `scripts/geometry/build_toram_t1_v03.py`: the v0.3 geometry build script (previously only in the v0.3 package), used for the twist-study rerun; `postprocessing/euler/twist_study_v03/truba/`: the TRUBA job scripts of the rerun.
- `postprocessing/euler/twist_target_deviation.py`: also evaluates the fine RANS span loadings of TC-2a and TC-2b; `results/organiser/twist_study_v03/target_deviation.csv` updated (RMS deviation 0.042 / 0.041, paper Section 6.7).
- `postprocessing/rans_extract/drag_region_comparison.py`: region-wise comparison of RANS (TC-2a) and Euler surface pressure drag on the fine grids, with trailing-edge pressure and peak local Mach number at the eight stations; outputs `results/organiser/RANS_force_breakdown/rans_vs_euler_by_region.csv` and `rans_vs_euler_sections.csv` (paper, Section 7.6).

### Changed
- Twist study of Section 6.7 repeated on TRUBA (D053, 28 Dec 2026), because the surface solutions of the first runs (1–3 Dec, cloud) had not been kept: rebuilt v0.3 geometries, the original SU2 configurations, grids of 0.83–0.84 M tetrahedra calibrated to the original counts. `results/organiser/twist_study_v03/` now holds the rerun (configurations, histories, logs, reduced surface solutions `surface_cp.csv.xz` and `wall.su2.xz`, `T1_v03_euler_results.json`, `W3_v031/euler_results.json`, Figures 5–7); the first runs are kept unchanged in `first_run_2026-12-03/`. Table 7 changes to α 0.79° / 0.56° / 1.23°, CMy −0.137 / −0.130 / −0.124, RMS deviation 0.028 / 0.055 / 0.039 (v0.3.1: 0.79°, −0.123, 0.028); the ranking is unchanged (D014 stands). See the folder's README.
- Figure 7 script (`postprocessing/euler/twist_study_v03/t1_isobars.py`): the sonic line is drawn at the isentropic Cp* = −0.494 for M = 0.78, computed in the script, instead of the fixed level −0.435 (Cp* at M = 0.80; local Mach 0.97 at M = 0.78) (D052); solid line (matplotlib draws negative single-level contours dashed by default) and the paper's layout.
- Figures 5 and 6 of the paper (`T1_v03_spanload.png`, `T1_v03_cp.png`) redrawn in the paper's style by `t1_post.py`: no in-figure titles, the option names of Table 7, marked lines, page-width size and 9/8/7 pt text; `T1_v03_euler_results.json` keyed by the same names (values unchanged) (D054).
- `t1_post.py`: Figure 5 shows the v0.2 target loading and no longer prints the near-field CD in the legend (not grid-independent on these grids). `slicer.load()` also reads the reduced surface files. `twist_target_deviation.py` evaluates the rerun, the v0.3.1 rerun and the superseded first run.
- `docs/class_selection/mcda_class_selection.py`: docstring states the default-seed result quoted in the revised paper (class B first for 91.6 % of 10^6 weight sets).
- `results/organiser/grid_convergence.json`: the TC-2b pitching moment is no longer extrapolated (apparent order 3.8, above the formal order); the medium-fine difference (2.7%) is given instead, as in the revised paper.
- Wording: the ONERA M6 comparison with experiment is called validation (not verification) in README.md, postprocessing/README.md and testcases/TEST_CASES.md, as in the revised paper.

## v0.3.3 — 19 December 2026 (data package of the revised first paper; geometry identical to v0.3.1)
- Zenodo DOI: 10.5281/zenodo.25409391 (all versions: 10.5281/zenodo.24917873).
- Adds the material of reviewer issues 7–9 to the archived package (entries below); geometry, reference quantities,
  grids and solver configurations are unchanged from v0.3.1.
- 18 Dec 2026: `GOVERNANCE.md` added (scope, versions, RFC process, organisation, data and licences, roadmap), collecting
  the rules summarised in the paper (Sections 1 and 9); no new rules.
- 18 Dec 2026: complementary OpenAlex search for national reference configurations (paper Section 3, Table 2):
  `docs/literature_search/openalex_search.py`, raw records `openalex_results_2026-12-18.csv` (14 queries, 132 records,
  118 distinct), screening added to `docs/literature_search_log.md`; no Turkish reference configuration found.
- 18 Dec 2026: twist study of Section 6.7 archived (`results/organiser/twist_study_v03/`, SU2 configurations,
  histories, strip loadings, figures; scripts in `postprocessing/euler/twist_study_v03/`).
  `postprocessing/euler/twist_target_deviation.py` reproduces the RMS deviations of Table 7 (0.025 / 0.050 / 0.036)
  and gives 0.032 and 0.031 for the adopted twist on the medium and fine Euler grids of v0.3.1 (same sign pattern).

## v0.3.2 — 18 December 2026 (data package of the revised first paper; geometry identical to v0.3.1)
- Zenodo DOI: 10.5281/zenodo.25392784 (all versions: 10.5281/zenodo.24917873).
- Geometry, reference quantities, grids and solver configurations are unchanged from v0.3.1; this release adds the
  post-processing and reduced data behind the revised paper (span efficiency, drag breakdown, iterative convergence).
- The weighted multi-criteria class selection (`docs/class_selection/`) is now supporting material only; the paper
  gives a qualitative rationale (Section 4).
- 18 Dec 2026: iterative convergence of the RANS runs. `workflow/rans/convergence_stats.py` (full SU2 histories, all
  continuation jobs) gives `results/organiser/rans_iterative_convergence.csv`: over the last 1000 iterations the drag
  half-window means differ by at most 0.27 counts (max-min 0.70 counts), alpha is still adjusted by the fixed-lift
  controller (by at most 0.0024 deg), the density residual has fallen by 3.1-3.3 orders on the medium and fine grids,
  and the pitching moment drifts by up to -0.0019 (fine TC-2a), i.e. an iterative uncertainty of about +-0.002.
- 18 Dec 2026: RANS drag breakdown. `workflow/farfield/force_breakdown.py` (Euler and RANS; integrates pressure and
  skin friction of `surface_flow.vtu` face by face) applied to TC-2a and TC-2b on all grids
  (`results/organiser/RANS_force_breakdown/drag_by_region.csv`, final iterates). The friction drag is grid-independent
  within 1.5 counts; 81-82 % of the decrease of the drag from the coarse to the fine grid comes from the pressure drag
  of the wing leading-edge region (x/c < 0.10), the region that also limits the Euler near-field drag.
- 18 Dec 2026: diagnosis of the Euler near-field drag deficit. `workflow/farfield/euler_force_breakdown.py` integrates
  the surface pressure of `surface_flow.vtu` face by face (reproduces the SU2 coefficients exactly) and splits the drag
  by region (`results/organiser/EUL_ORG/force_breakdown/drag_by_region.csv`). The wing leading edge (x/c < 0.10)
  accounts for 22.2 of the 25.5 counts by which the near-field drag rises from the coarse to the fine grid and is not
  yet resolved; the net axial force of the fuselage nose and tail cone tends to zero (-10.2, -5.1, -3.2 counts).
- 18 Dec 2026: span efficiency from the computed span loading. `workflow/farfield/extract_euler_spanload.py` (run on
  TRUBA, job 7245027) extracts the span loading of the Euler solutions including the fuselage strips
  (`results/organiser/EUL_ORG/spanload_raw/`, medium and fine grids; CL from the fine-grid loading 0.497).
  `postprocessing/euler/span_efficiency.py` (Fourier lifting-line analysis, planar wake) gives e = 0.93–0.95 for the
  fine Euler loading (C_Di = 76.5–78.0 counts) and e = 0.93 for the fine RANS loading of TC-2a and TC-2b. The
  Trefftz-plane value of 72.5 counts remains a lower bound; e ≈ 1.00 is only an upper bound and is no longer quoted.

## v0.3.1 — December 2026 (release accompanying the first paper)
- 7 Dec 2026: RANS organiser data completed with `workflow/rans/extract_rans.py` (run on TRUBA): fine-grid C_f,x at
  the eight stations, span loading and convergence histories for TC-2a and TC-2b on all grids, y+ statistics and a
  reversed-flow check (no C_f,x < 0 on the upper surface between 2 % and 98 % chord at any station);
  `postprocessing/rans_extract/`, figure `docs/figures/RANS_spanload_Cf_history.png`.
- Geometry: belly fairing re-centred on the wing lower surface so that the wing meets the fairing at its widest
  section (removes a grazing intersection found by the boundary-layer grid generator in v0.3). Wing, twist and tails
  unchanged. WB 303.16 m³ / 578.1 m², WBT 312.14 m³ / 654.5 m² (B-rep).
- STL files of WB and WBT triangulated from the STEP files (`scripts/geometry/step_to_stl.py`).
- Open-source workflow: Gmsh-based Euler and hybrid RANS grid generators, SU2 8.1.0 configuration generators,
  TRUBA batch scripts, Trefftz-plane induced-drag and flow-field slice tools.
- Organiser solutions (reduced data): ONERA M6 RANS verification (3 grids), Euler at the design point (3 grids),
  TC-2a and TC-2b RANS (3 grids each), in the result templates.
- Result templates (proposal v0.1), submission checker, GCI calculator, test-case definitions.

## v0.3 — 3 December 2026
- New wing sections (SC(2)-based camber/thickness blending), 3° linear wash-out selected by Euler analysis,
  Class I weight and balance, tail sizing by volume coefficients.

## v0.1–v0.2 — 1–2 December 2026
- First public previews (planform, fuselage, vortex-lattice twist); superseded.
