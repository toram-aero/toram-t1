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
for TC-2a and TC-2b the fine-grid sections contain C_p and C_f,x from `workflow/rans/extract_rans.py`
(leading edge and chord from the planform definition); `spanload.csv` gives the pressure normal-force coefficient
c_n (column `cl_local`, axial force neglected) and c_n c/MAC — coarse and medium span loading is affected by
strip-sampling noise; `history_<grid>.csv` holds every 100th iteration of stage 2 (column `part` = job number).

Reversed-flow check (fine grids, `postprocessing/rans_extract/summaries_all.txt`): no point with C_f,x < 0 on the
upper surface between 2 % and 98 % chord at any of the eight stations. The few wing points with C_f,x < 0
(< 0.1 %) lie at the leading-edge attachment line (x/c ≈ 0.01–0.04), at the wing tip (η > 0.9) and at the
wing–fairing junction (η < 0.2); there is no shock-induced or trailing-edge separation at the design point.
