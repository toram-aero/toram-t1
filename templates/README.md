# Result templates — proposal v0.1

These templates are a **proposal**. Any participating institution may propose to change, add or remove
columns, files or quantities through the Request-for-Comments process (open an issue in this repository).
The templates will be revised after community feedback and frozen with TORAM-T1 v1.0.

A submission for one test case consists of one folder:

```
<case>_<participant-id>/
  metadata.yaml          # solver, model, grids, convergence (template: metadata.yaml)
  forces.csv             # one row per grid (template: forces.csv)
  sections.csv           # Cp (and Cf if available) at the eight benchmark stations (template: sections.csv)
  spanload.csv           # optional: span loading (template: spanload.csv)
  history_<grid>.csv     # optional: convergence history per grid (template: history.csv)
```

Check a submission with `python tools/check_submission.py <folder>`.

## Conventions

| Item | Convention |
|---|---|
| Coordinates | origin at the fuselage nose, x aft, y starboard, z up; metres; full-scale geometry |
| Reference quantities | S_ref = 112.0 m² (full configuration), MAC = 3.584 m, b_ref = 35.0 m, moment reference point x = 18.870 m, y = 0, z = 0 |
| Half models | report coefficients of the **full** configuration (S_ref = 112 m²) |
| Drag unit | `cd` as a coefficient (1 count = 0.0001) |
| Pitching moment | `cmy`, nose up positive, about the moment reference point |
| Stations | η = 2y/b_ref = 0.15, 0.25, 0.35, 0.50, 0.65, 0.80, 0.90, 0.95 (planes y = const) |
| Chordwise coordinate | x/c = (x − x_LE)/c in the plane y = const, local chord from the section itself |
| Grid level | `coarse`, `medium`, `fine` (more levels: `L1`, `L2`, …, finest last) |
| Averaging | state in `metadata.yaml` (organiser: mean of the last 1000 iterations) |
| Missing values | leave the field empty |
| Encoding | UTF-8, comma separator, decimal point, header row exactly as in the template |
