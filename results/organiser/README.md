# Organiser solutions (first TORAM-T1 paper, December 2026)

One folder per case in the template format (`templates/`, proposal v0.1):

| Folder | Content |
|---|---|
| `VAL-M6_ORG` | ONERA M6, M 0.8395, α 3.06°, Re 11.72 × 10⁶, RANS-SA, three full-span grids; sections at the six measurement stations |
| `EUL_ORG` | TORAM-T1 WB, Euler, three half-model grids; near-field C_D is **not valid** (below the induced-drag bound) — use the Trefftz values |
| `TC-2a_ORG` | TORAM-T1 WB, RANS-SA, Re 5 × 10⁶, three full-span grids |
| `TC-2b_ORG` | TORAM-T1 WB, RANS-SA, Re 21.95 × 10⁶, three full-span grids (sections: fine grid only) |
| `grid_convergence.json` | GCI results (Celik et al. 2008) and Trefftz-plane induced drag |

Regenerate with `python tools/export_organiser.py`. Limitations of the reduced section data: bin-averaged over a
0.07 m strip and 46 cosine-spaced bins; encoded values clipped to −1.5 ≤ C_p ≤ 1.0 (affects the stagnation bin);
skin friction and span loading of the RANS solutions are not yet included.
