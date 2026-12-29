#!/bin/bash
# TORAM Aero - D053: v0.3.1 W3 on the rerun grid settings (Table 7, last row), 28 Dec 2026.
# Same mesh settings as twist_rerun.slurm; original W3_v031 run.cfg with ITER 3000 (as the three v0.3 reruns).
#SBATCH -p debug
#SBATCH -J toram-twist31
#SBATCH -N 1
#SBATCH --ntasks-per-node=112
#SBATCH -c 1
#SBATCH --time=02:30:00
#SBATCH --output=%x-%j.out
set -uo pipefail
W=/arf/scratch/$USER/toram/twist_rerun; cd $W
OUT=/arf/home/$USER/toram/results/twist_v03_rerun; c=W3_v031; mkdir -p $c $OUT/$c
[ -f $c/run.cfg ] || cp W3_v031_run.cfg $c/run.cfg
if [ ! -f t1_W3r1.su2 ]; then
  (module purge; module load apps/gmsh/4.13.1
   python3 mesher.py TORAM-T1_v0.3.1_WB_half.step t1_W3r1.su2 --hsurf 0.1 --R 300 --hfar 20 --grow 1.13) > $c/mesh.log 2>&1
  grep tets $c/mesh.log
fi
cd $c
module purge; module load apps/su2/8.1.0-openmpi-5.0.4; export OMP_NUM_THREADS=1 SLURM_EXPORT_ENV=ALL
mpirun --bind-to none --mca coll ^hcoll -np $SLURM_NTASKS SU2_CFD run.cfg > su2_stage1.log 2>&1
tail -1 history.csv
awk '/^MARKER_TAG= *wall/{p=1;print;next} p&&/^MARKER_TAG|^NMARK/{p=0} p' ../t1_W3r1.su2 > wall.su2
cp -p run.cfg history.csv su2_stage1.log mesh.log wall.su2 surface_flow.csv $OUT/$c/
cd $OUT/..; tar czf twist_v03_rerun_v031.tar.gz twist_v03_rerun/$c; ls -l twist_v03_rerun_v031.tar.gz; sha256sum twist_v03_rerun_v031.tar.gz
