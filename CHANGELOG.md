# Changelog

All versions v0.x are public previews open for comment; v1.0 will be frozen and never modified.

## v0.3.1 — December 2026 (release accompanying the first paper)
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
