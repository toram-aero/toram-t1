#!/bin/bash
# TORAM Aero - Euler reference solution for TORAM-T1 v0.3.1 WB (half model), TC-2a conditions (Ma 0.78, CL 0.5).
# Grid generation (gmsh, tetrahedra, half box R = 400 m) and SU2 Euler run in one job.
# Usage (submit from under /arf/scratch):
#   cd /arf/scratch/$USER/toram && sbatch -p debug --time=04:00:00 /arf/home/$USER/toram/30_euler.slurm <coarse|medium|fine>
# Re-submitting the same level continues from restart_flow.dat (fine grid: ~7 s/it. on 112 cores, so >1 job).
# Three systematically refined levels, refinement ratio 1.5 in surface size, minimum size, curvature resolution and
# volume size gradient (so the three grids are geometrically similar, as the GCI procedure assumes).
#SBATCH -p orfoz
#SBATCH -A USERNAME_HERE
#SBATCH -J toram-euler
#SBATCH -N 1
#SBATCH --ntasks-per-node=112
#SBATCH -c 1
#SBATCH --time=04:00:00
#SBATCH --signal=B:USR1@600
#SBATCH --no-requeue
#SBATCH --output=%x-%j.out
set -uo pipefail
LEVEL=${1:-coarse}
WD=/arf/scratch/$USER/toram/EULER-$LEVEL; mkdir -p $WD; cd $WD
S=/arf/home/$USER/toram/scripts; GEO=/arf/home/$USER/toram/geometry/TORAM-T1_v0.3.1_WB.step
case $LEVEL in   # hsurf hmin curv grow(=1+size gradient) hfar
  coarse) A="--hsurf 0.08  --hmin 0.004  --curv 45  --grow 1.100 --hfar 40";;
  medium) A="--hsurf 0.053 --hmin 0.0027 --curv 68  --grow 1.067 --hfar 26.7";;
  fine)   A="--hsurf 0.0356 --hmin 0.0018 --curv 101 --grow 1.044 --hfar 17.8";;
esac
save() {
  D=/arf/home/$USER/toram/results/EULER-$LEVEL-$SLURM_JOB_ID; mkdir -p $D
  cp -p run.cfg history.csv su2.log mesh.log surface_flow.csv forces_breakdown.dat $D/ 2>/dev/null || true
}
trap 'save; exit 0' USR1
# gmsh 4.13.1 crashed once with a segmentation fault (EULER-medium, 112 threads, job 7144668, 6 Dec 2026) while the
# coarse and fine grids built normally with the same settings; retry with fewer threads before giving up.
if [ ! -f grid.su2 ]; then
  for NT in $SLURM_NTASKS 32 8; do
    (module purge; module load apps/gmsh/4.13.1
     echo "level $LEVEL options $A threads $NT"
     python3 $S/toram_eulermesh.py $GEO grid.su2 $A --R 400 --threads $NT) >> mesh.log 2>&1 && break
    echo "mesh attempt with $NT threads failed" >> mesh.log; rm -f grid.su2
  done
  ls -lh grid.su2 >> mesh.log || exit 1
fi
module purge; module load apps/gmsh/4.13.1; python3 $S/euler_cfg.py grid.su2 run.cfg --iters 8000
# continuation: a re-submitted job restarts from restart_flow.dat (written every 250 it.) and keeps the previous history
if [ -f restart_flow.dat ]; then
  sed -i 's/^RESTART_SOL= NO/RESTART_SOL= YES/' run.cfg
  n=$(ls history_part*.csv 2>/dev/null | wc -l); cp history.csv history_part$((n+1)).csv 2>/dev/null || true
  cp su2.log su2_part$((n+1)).log 2>/dev/null || true
fi
module purge; module load apps/su2/8.1.0-openmpi-5.0.4
export OMP_NUM_THREADS=1 SLURM_EXPORT_ENV=ALL
mpirun --bind-to none --mca coll ^hcoll -np $SLURM_NTASKS SU2_CFD run.cfg > su2.log 2>&1 &
wait $!
save
