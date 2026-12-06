# TORAM-T1 RANS workflow on TRUBA (ARF cluster)

Open-source chain: **gmsh 4.15** (surface mesh, tetrahedra) + **toram_blmesh.py** (prismatic boundary layer, validity
checks, SU2 export) + **SU2 v8.1.0** (RANS, Spalart–Allmaras). Everything runs on TRUBA compute nodes; nothing is
compiled or executed on the `arf-ui` login servers, as required by the TRUBA rules.

## TRUBA facts used (docs.truba.gov.tr, checked 3 Dec 2026)
| Item | Value |
|---|---|
| Access | OpenVPN (`TRUBA-genel.ovpn`, OpenVPN ≥ 2.4) → SSH to `arf-ui1…5`; Open OnDemand at `https://openondemand.yonetim` |
| Queues | `orfoz` 112 cores/node, ≥ 56 cores per job; `hamsi` 56 cores/node, ≥ 28; `barbun` 40 cores/node, ≥ 20; `debug` ≤ 4 h; all others ≤ 3 days |
| SLURM account | `-A <username>` |
| Storage | `/arf/home/$USER` and `/arf/scratch/$USER`; documentation (Apr 2026): 2 TB and 500k files per user; a 2024 login notice states 100 GB / 100k files (home) and 1 TB / 200k (scratch) — use the smaller values until confirmed; scratch is purged after 30 days; **no backup** |
| Python | no pip/conda on `/arf`; use site modules or a user Apptainer container built from `/arf/sw/containers/miniconda3` |
| Compiling | only in an interactive `debug` job (`srun -p debug … --pty bash -i`) |
| Job submission | `sbatch` is accepted only from under `/arf/scratch` (sbatch message: "Lütfen işlerinizi /arf/scratch/ dizini altında çalıştırınız") |
| `hamsi` | a full 56-core node must be requested (sbatch message, 3 Dec 2026) |
| Memory | orfoz node 256 GB; debug MaxMemPerCPU 2170 MB (243 GB per 112-core node); a RANS grid of ~78M cells needs ~280 GB, so grids above ~60M cells need more than one node (or the `smp` node: 224 cores, 4.1 TB, MaxMemPerCPU 17000, 3 days) |
| Multi-node MPI | ARF sets `SLURM_EXPORT_ENV=NONE`; `mpirun` (OpenMPI 5) then cannot start `prted` on the other nodes. `20_run_su2.slurm` exports `SLURM_EXPORT_ENV=ALL` before `mpirun` (2-node test passed, 5 Dec 2026). `srun --mpi=pmix` is not available |
| Open OnDemand | the ARF Desktop app gives a full node (on `debug`: 112-core orfoz node); in its terminal `SLURM_NTASKS=1`, so MPI runs need `mpirun --map-by :OVERSUBSCRIBE -np 112`. Files can be read without a Desktop through Files → `…/files/fs//arf/...?download=1` |

## Directory layout on TRUBA
```
/arf/home/$USER/toram/
    scripts/      toram_blmesh.py  rans_cfg.py  slicer.py  t1_post.py  m6_compare.py
    geometry/     TORAM-T1_v0.3.1_WB.step   AileM6_with_sharp_TE.stp   case_2308.dat
    results/      (small result files copied back by the job scripts)
/arf/scratch/$USER/toram/<case>-<level>/   grid.su2  run.cfg  history.csv  restart_flow.dat ...
```

## Steps
1. **Software (no build needed)** — TRUBA provides the required modules (checked on orfoz292, 3 Dec 2026):
   `apps/su2/8.1.0-openmpi-5.0.4` (SU2 v8.1.0 "Harrier", OpenMPI 5.0.4) and `apps/gmsh/4.13.1`
   (python3 with gmsh 4.13.1 and numpy 2.2.4; SciPy is not required). Also available: `apps/paraview/5.13.1`,
   Apptainer 1.2.5. The scripts in `fallback/` (own SU2 build, own Python container) are only needed if the
   modules change.
2. **Validation (ONERA M6 RANS)** — `cd /arf/scratch/$USER/toram`;
   `sbatch -p debug -c 112 --time=01:00:00 /arf/home/$USER/toram/10_mesh.slurm coarse M6` (writes `grid.su2`,
   `stage1.cfg`, `stage2.cfg`); then `sbatch -p debug --time=04:00:00 /arf/home/$USER/toram/20_run_su2.slurm M6-coarse`.
   The job script copies the results and `m6_sections.csv` (Cp at the six test-2308 stations, from `m6_sections.py`)
   to `/arf/home/$USER/toram/results/`.
3. **TORAM-T1 TC-2a / TC-2b** — from `/arf/scratch/$USER/toram`: `sbatch …/10_mesh.slurm coarse TC2a`, then
   `sbatch …/20_run_su2.slurm TC2a-coarse`; repeat for `medium` and `fine`
   (refinement ratio ≈ 1.5) for the grid-convergence index.
4. **Post-processing** — `t1_post.py` (span loading, Cp at stations), `t1_isobars.py`; copy `results/` to the
   project Drive folder (TRUBA keeps no backup).

## Status of the chain (tested in the project cloud workspace, 3 Dec 2026)
- `toram_blmesh.py`: valid hybrid grids for TORAM-T1 v0.3.1 WB and ONERA M6 (no non-positive volumes; every
  interior face shared by exactly two elements; total volume equal to far-field cube minus body).
- SU2 RANS configuration: smoke-tested on coarse grids with the serial SU2 binary (see foundation document).
- On TRUBA (3 Dec 2026): modules load; `SU2_CFD` and `mpirun` resolve; `import gmsh, numpy` works.
- ONERA M6 RANS on TRUBA (3 Dec 2026): coarse hybrid grid 3.96M cells (3.36M prisms, 0.60M tetrahedra), meshed in
  37 s; SU2 job 7131731 on one 112-core orfoz node (debug). Stage 2, 3051 iterations: CL 0.28336, CD 0.02246,
  CMy −0.2104; CL changed by 5e-6 and CD by 0.06 counts over the last 1000 iterations; rms[ρ] levelled off at
  1e-6.8. Cp at the six stations agrees with test 2308 to RMS ΔCp 0.05–0.09. One grid only: no grid-convergence
  statement yet.
