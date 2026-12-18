# Changelog

All versions v0.x are public previews open for comment; v1.0 will be frozen and never modified.

## Unreleased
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
