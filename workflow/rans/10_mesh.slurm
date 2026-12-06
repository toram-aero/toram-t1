#!/bin/bash
# TORAM Aero - grid generation on a compute node with the TRUBA gmsh module (no user installs needed).
# Usage (TRUBA accepts jobs only when submitted from under /arf/scratch):
#   cd /arf/scratch/$USER/toram && sbatch /arf/home/$USER/toram/10_mesh.slurm <coarse|medium|fine> <TC2a|TC2b|M6>
# Partition: hamsi requires a full 56-core node (TRUBA sbatch message, 3 Dec 2026). Coarse grids take < 5 min
# (M6 coarse: 37 s), so they can also be run with  sbatch -p debug -c 112 --time=01:00:00 ...
#SBATCH -p hamsi
#SBATCH -A USERNAME_HERE
#SBATCH -J toram-mesh
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 56
#SBATCH --time=06:00:00
#SBATCH --output=%x-%j.out
set -euo pipefail
LEVEL=${1:-coarse}; CASE=${2:-TC2a}
module purge; module load apps/gmsh/4.13.1     # TRUBA module: python3 with gmsh 4.13.1 + numpy 2.2 (checked 3 Dec 2026)
PY=python3
WD=/arf/scratch/$USER/toram/$CASE-$LEVEL; mkdir -p $WD; cd $WD
GEO=/arf/home/$USER/toram/geometry/TORAM-T1_v0.3.1_WB.step
# first-cell heights for y+ ~ 1 (flat-plate estimate): TC2a (Re 5e6) 1.9e-5 m, TC2b (Re 21.95e6) 4.8e-6 m
case $CASE in TC2a) H1=1.9e-5;; TC2b) H1=4.8e-6;; M6) H1=1.6e-6;; esac
# three systematically refined levels (refinement ratio ~1.5 in surface size and layer spacing)
case $LEVEL in
  coarse) A="--hsurf 0.12 --hmin 0.006 --curv 30 --growth 1.25 --nlay 27";;
  medium) A="--hsurf 0.08 --hmin 0.004 --curv 45 --growth 1.16 --nlay 40";;
  fine)   A="--hsurf 0.053 --hmin 0.0027 --curv 68 --growth 1.105 --nlay 60";;
esac
# TORAM cases: the first-cell height is scaled with the grid level as well (ratio 1.5, medium = y+ ~ 1 value), so the
# three grids form a geometrically similar family, as the GCI procedure assumes. Lesson from the M6 study (4 Dec 2026):
# with a fixed first cell, CL and CMy did not converge monotonically. Layer counts give a total layer thickness of
# ~0.045-0.048 m on all levels (coarse 27 x 1.25, medium 40 x 1.16, fine 60 x 1.105).
if [ "$CASE" != "M6" ]; then
  case $LEVEL in coarse) H1=$(python3 -c "print($H1*1.5)");; fine) H1=$(python3 -c "print($H1/1.5)");; esac
fi
# TC2b (Re 21.95e6): first cell ~4x thinner, so more layers keep a total layer thickness of ~0.035 m (TC2a ~0.045 m;
# turbulent boundary-layer thickness scales ~Re^-0.2, i.e. x0.74). Derivation: N = ln(1 + 0.035 (g-1)/h1)/ln g with
# h1 = 7.2e-6/4.8e-6/3.2e-6 m and g = 1.25/1.16/1.105 -> 32/48/71 layers (5 Dec 2026). argparse keeps the last --nlay.
if [ "$CASE" = "TC2b" ]; then
  case $LEVEL in coarse) A="$A --nlay 32";; medium) A="$A --nlay 48";; fine) A="$A --nlay 71";; esac
fi
echo "case $CASE level $LEVEL first-cell height $H1 m; options: $A"
if [ "$CASE" = "M6" ]; then   # ONERA M6 (mm in the STEP file; half wing mirrored to full span)
  case $LEVEL in coarse) A="--hsurf 0.03 --hmin 0.0015 --curv 30 --growth 1.25 --nlay 30";;
                 medium) A="--hsurf 0.02 --hmin 0.001 --curv 45 --growth 1.16 --nlay 44";;
                 fine)   A="--hsurf 0.0133 --hmin 0.00067 --curv 68 --growth 1.105 --nlay 64";; esac
  $PY /arf/home/$USER/toram/scripts/toram_blmesh.py /arf/home/$USER/toram/geometry/AileM6_with_sharp_TE.stp grid.su2 \
      --scale 0.001 --mirror $A --h1 $H1 --R 15 --hfar 1.5 --grow 1.2 --threads $SLURM_CPUS_PER_TASK
else
  $PY /arf/home/$USER/toram/scripts/toram_blmesh.py $GEO grid.su2 $A --h1 $H1 --R 400 --hfar 40 --grow 1.2 --threads $SLURM_CPUS_PER_TASK
fi
$PY /arf/home/$USER/toram/scripts/rans_cfg.py grid.su2 $CASE stage1.cfg --stage 1 --iters 500
$PY /arf/home/$USER/toram/scripts/rans_cfg.py grid.su2 $CASE stage2.cfg --stage 2 --iters 20000
ls -lh grid.su2
