#!/bin/bash
# TORAM Aero - SU2 RANS run on ARF (orfoz: 112 cores/node, min 56 cores; 3-day limit)
# Usage (submit from under /arf/scratch, a TRUBA requirement):
#   cd /arf/scratch/$USER/toram && sbatch /arf/home/$USER/toram/20_run_su2.slurm <case dir>   e.g. TC2a-coarse
# Coarse grids fit the 4-hour debug queue on a full orfoz node:  sbatch -p debug --time=04:00:00 ...
#   (M6 coarse, 3.96M cells, 112 cores: stage 1 500 it. 3.7 min; stage 2 converged CL/CD after ~1500 it., ~10 min)
# --bind-to none: on 4 Dec 2026 a debug job on orfoz209 failed at start with OpenMPI 'binding to more cpus than are
#   available in your allocation' (112 tasks, BYCORE/CORE); jobs on other nodes had run with the default binding.
# Stage 2 stops on the Cauchy criterion for CL and CD (see rans_cfg.py).
# Re-submitting the same case continues stage 2 from restart_flow.dat (3-day queue limit).
#SBATCH -p orfoz
#SBATCH -A USERNAME_HERE
#SBATCH -J toram-su2
#SBATCH -N 1
#SBATCH --ntasks-per-node=112
#SBATCH -c 1
#SBATCH --time=1-00:00:00
#SBATCH --signal=B:USR1@900
#SBATCH --no-requeue
#SBATCH --output=%x-%j.out
set -uo pipefail
CASEDIR=/arf/scratch/$USER/toram/${1:?case dir}
module purge; module load apps/su2/8.1.0-openmpi-5.0.4   # TRUBA module, SU2 v8.1.0 + OpenMPI 5.0.4
cd $CASEDIR
save() {  # copy small results to /arf/home (scratch is purged after 30 days, no backup anywhere)
  D=/arf/home/$USER/toram/results/$(basename $CASEDIR)-$SLURM_JOB_ID; mkdir -p $D
  cp -p stage1.cfg stage2.cfg history_stage1.csv history.csv su2_stage*.log surface_flow.csv forces_breakdown.dat $D/ 2>/dev/null || true
  if [ -f grid.su2 ] && [[ $(basename $CASEDIR) == M6* ]]; then   # Cp at the six test-2308 stations
    (module purge; module load apps/gmsh/4.13.1; python3 /arf/home/$USER/toram/scripts/m6_sections.py grid.su2 surface_flow.csv $D/m6_sections.csv) || true
  fi
  tar czf $D/surface.tgz surface_flow.vtu 2>/dev/null || true
}
trap 'save; exit 0' USR1
export OMP_NUM_THREADS=1
export SLURM_EXPORT_ENV=ALL   # ARF sets NONE; mpirun then cannot start prted on other nodes (execve prted: No such file)
# --mca coll ^hcoll: suppresses the harmless "coll_hcoll_module" error messages on ARF (5 Dec 2026)
# stage 1: first-order start; stage 2: second-order restart (see rans_cfg.py)
if [ ! -f restart_flow.dat ]; then
  mpirun --bind-to none --mca coll ^hcoll -np $SLURM_NTASKS SU2_CFD stage1.cfg > su2_stage1.log 2>&1 &
  wait $!; cp history.csv history_stage1.csv
fi
cp stage2.cfg run.cfg
mpirun --bind-to none --mca coll ^hcoll -np $SLURM_NTASKS SU2_CFD stage2.cfg > su2_stage2.log 2>&1 &
wait $!
save
