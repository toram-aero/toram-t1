#!/bin/bash
# TORAM Aero - rerun of the v0.3 twist study (paper Section 6.7, Figures 5-7, Table 7), decision D053 (28 Dec 2026).
# Original runs (1-3 Dec 2026) were made in the cloud container with gmsh 4.15.2; their surface solutions were not kept.
# Here: same v0.3 geometries (rebuilt with build_toram_t1_v03.py; W3 identical to the archived STEP), same SU2 configs
# (run.cfg fixed-CL stage; final.cfg fixed-alpha continuation where the original had one), gmsh 4.13.1 on TRUBA.
# Mesh settings calibrated to the original grid (824k tets, 156k boundary triangles, R = 300 m):
#   hsurf 0.1, hmin 0.002 (default), curv 40 (default), grow 1.13, hfar 20, R 300  ->  833k tets / 159k tris (gmsh 4.15.2).
#SBATCH -p debug
#SBATCH -J toram-twist
#SBATCH -N 1
#SBATCH --ntasks-per-node=112
#SBATCH -c 1
#SBATCH --time=04:00:00
#SBATCH --output=%x-%j.out
set -uo pipefail
W=/arf/scratch/$USER/toram/twist_rerun; cd $W
OUT=/arf/home/$USER/toram/results/twist_v03_rerun; mkdir -p $OUT
declare -A GEO=( [t1W3]=TORAM-T1_v0.3_W3_WB_half.step [t1W45]=TORAM-T1_v0.3_W4.5_WB_half.step [t1W3K2]=TORAM-T1_v0.3_W3K2_WB_half.step )
declare -A MSH=( [t1W3]=t1_W3.su2 [t1W45]=t1_W45.su2 [t1W3K2]=t1_W3K2.su2 )
for c in t1W3 t1W45 t1W3K2; do
  echo "=== $c $(date)"
  mkdir -p $c; [ -f $c/run.cfg ] || cp ${c}_run.cfg $c/run.cfg; [ -f ${c}_final.cfg ] && [ ! -f $c/final.cfg ] && cp ${c}_final.cfg $c/final.cfg
  if [ ! -f ${MSH[$c]} ]; then
    (module purge; module load apps/gmsh/4.13.1
     python3 mesher.py ${GEO[$c]} ${MSH[$c]} --hsurf 0.1 --R 300 --hfar 20 --grow 1.13) > $c/mesh.log 2>&1
    grep "tets" $c/mesh.log
  fi
  cd $c
  module purge; module load apps/su2/8.1.0-openmpi-5.0.4; export OMP_NUM_THREADS=1 SLURM_EXPORT_ENV=ALL
  mpirun --bind-to none --mca coll ^hcoll -np $SLURM_NTASKS SU2_CFD run.cfg > su2_stage1.log 2>&1
  if [ -f final.cfg ]; then
    A=$(tail -1 history.csv | awk -F, -v k=$(head -1 history.csv | tr ',' '\n' | grep -n '"AoA"' | cut -d: -f1) '{print $k+0}')
    echo "$c stage-1 final alpha $A"
    mv history.csv history_fixedcl.csv
    sed -i "s/^AOA= .*/AOA= $A/" final.cfg
    mpirun --bind-to none --mca coll ^hcoll -np $SLURM_NTASKS SU2_CFD final.cfg > su2_final.log 2>&1
  fi
  tail -1 history.csv
  # wall triangles only (MARKER_TAG= wall block) for post-processing with slicer.load()
  awk '/^MARKER_TAG= *wall/{p=1;print;next} p&&/^MARKER_TAG|^NMARK/{p=0} p' ../${MSH[$c]} > wall.su2
  mkdir -p $OUT/$c; cp -p *.cfg history*.csv su2_*.log mesh.log ../$c/mesh.log wall.su2 surface_flow.csv $OUT/$c/ 2>/dev/null
  cd $W
done
cd $OUT/..; tar czf twist_v03_rerun.tar.gz twist_v03_rerun; ls -l twist_v03_rerun.tar.gz; sha256sum twist_v03_rerun.tar.gz
