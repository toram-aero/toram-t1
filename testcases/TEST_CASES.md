# TORAM-T1 benchmark test cases (geometry v0.3.1) — proposal, open for comment

These definitions are proposals. Any participating institution may propose to change, add or remove cases,
conditions or deliverables through the Request-for-Comments process (open an issue).

## Reference quantities (all cases)

| Quantity | Value |
|---|---|
| Reference area S_ref (full configuration) | 112.0 m² |
| Mean aerodynamic chord | 3.584 m |
| Reference span | 35.0 m |
| Moment reference point | x = 18.870 m, y = 0, z = 0 |
| Benchmark stations | η = 0.15, 0.25, 0.35, 0.50, 0.65, 0.80, 0.90, 0.95 (planes y = const, η = 2y/35.0) |
| Geometry files | `geometry/TORAM-T1_v0.3.1_WB.step`, `_WBT.step`, `_WB_half.step` |

## Design-point free stream (TC-1, TC-2)

ISA at FL350 (h = 10 668 m), derived with the ISA troposphere relations (T = 288.15 K − 0.0065 K/m · h,
p = 101 325 Pa · (T/288.15)^5.2559, R = 287.053 J/(kg K), γ = 1.4, Sutherland viscosity):

| Quantity | Value |
|---|---|
| Mach number | 0.78 |
| Static temperature | 218.81 K |
| Static pressure | 23 842 Pa |
| Density | 0.3796 kg/m³ |
| Speed of sound / velocity | 296.5 m/s / 231.3 m/s |
| Dynamic viscosity (Sutherland) | 1.4334 × 10⁻⁵ Pa s |
| Reynolds number based on MAC (flight) | 21.95 × 10⁶ |
| Target lift coefficient | C_L = 0.500 (angle of attack adjusted) |

## Cases

| Case | Content | Conditions | Deliverables (templates/) |
|---|---|---|---|
| TC-0 | geometry handling and reference quantities | WB, WBT; sections at the 8 stations | wetted area, enclosed volume, section coordinates; compare with `geometry/toram_t1_v0.3.1_reference.json` (WB 303.16 m³ / 578.1 m², WBT 312.14 m³ / 654.5 m²) |
| TC-1 | low-fidelity polar and span loading | incompressible α sweep; M 0.78, C_L 0.50 with a stated compressibility correction | C_L–α, C_Di, span efficiency e, span loading |
| TC-2a | RANS at the design point, reference Reynolds number | WB; M 0.78; C_L = 0.500; Re_MAC = 5 × 10⁶ (T = 218.8 K); SA model; ≥ 3 grids | `forces.csv` per grid, `sections.csv` (C_p, C_f), `spanload.csv`, separation description, GCI |
| TC-2b | as TC-2a at the flight Reynolds number | Re_MAC = 21.95 × 10⁶ | as TC-2a |
| TC-3 | off-design behaviour | α −1° to +4°; M 0.70–0.84 at C_L 0.50; WBT with i_H = 0 | polars, M_dd, separation onset, tail increments |
| Future | nacelle–pylon increment; low-speed case | WB vs WBNP (flow-through nacelle) at equal C_L; wind-tunnel conditions | ΔC_D, ΔC_L–α, C_p; low-speed polars |

TC-2a uses the Reynolds number of the AIAA Drag Prediction Workshops to ease comparison with CRM results.
Organiser solutions for TC-2a, TC-2b, an Euler solution at the design point and the ONERA M6 verification are in
`results/organiser/`. Participants are encouraged to compute TC-2 with their own grids **before** comparing.
Because organiser solutions are published, TC-2 is **not a blind case**. The off-design case TC-3, for which no
organiser solution is published, is proposed as the blind case of the opening workshop (TAPW-0).

## Recommended practice (not mandatory)

* Grid families: at least three systematically refined grids with a constant refinement ratio (organiser: 1.5 in
  surface size and first-cell height); report cell counts and y⁺ statistics.
* Grid convergence: GCI after Celik et al. (2008) — `python tools/gci.py N1 N2 N3 f1 f2 f3`.
* Iterative convergence: state the criterion; for fixed-C_L runs the organiser used a change of C_D below
  0.5 counts over 1000 iterations with constant α, and reports means over the last 1000 iterations.
* Report full-configuration coefficients also when a half model is computed.
