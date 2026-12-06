#!/bin/bash
# TORAM Aero - Trefftz-plane induced drag of the three Euler solutions (python, numpy/scipy from the gmsh module's miniconda)
#SBATCH -p debug
#SBATCH -A USERNAME_HERE
#SBATCH -J toram-trefftz
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 16
#SBATCH --mem-per-cpu=2170
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
module purge; module load apps/gmsh/4.13.1
python3 -c "import numpy, scipy; print('numpy', numpy.__version__, 'scipy', scipy.__version__)"
for L in coarse medium fine; do
  echo "== EULER-$L"; python3 /arf/home/$USER/toram/scripts/trefftz.py /arf/scratch/$USER/toram/EULER-$L 25 26 27 28 30 33 36 40 45 50 60 80
done
