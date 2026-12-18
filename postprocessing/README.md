# Post-processing (reproduces the figures and numbers of the first paper)

Each folder contains the scripts and the reduced data they read. Run a script inside its folder, e.g.
`cd tc2a && python tc2a_3grid_plots.py`. The reduced data were extracted on TRUBA from the SU2 outputs
(`surface_flow.csv`, `history.csv`, binary restart files) with the tools in `workflow/` and transferred in encoded
form; the encoding is documented in each script header.

| Folder | Paper content |
|---|---|
| `geometry/` | cross-sections, area distribution and wing sections of v0.3.1 (Figures 2–4) |
| `m6/` | ONERA M6 RANS three-grid verification and GCI (requires the experimental data file via `M6_EXP`) |
| `euler/` | Euler three-grid forces, Trefftz induced drag, span efficiency from the span loading (`span_efficiency.py`), Euler vs RANS sections, flow-field slices |
| `tc2a/`, `tc2b/` | RANS three-grid results, GCI and Reynolds-number effect |
| `rans_extract/` | RANS fine-grid skin friction, span loading, convergence histories and reversed-flow check (extracted on TRUBA, packed, checksum-verified) |
