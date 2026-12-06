#!/bin/bash
# TORAM Aero - flow-field slices (Euler fine, RANS TC-2a medium) for figures; output /arf/scratch/$USER/toram/slices.txt
#SBATCH -p debug
#SBATCH -A USERNAME_HERE
#SBATCH -J toram-slices
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 16
#SBATCH --mem-per-cpu=2170
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
module purge; module load apps/gmsh/4.13.1
O=/arf/scratch/$USER/toram/slices.txt; rm -f $O
S=/arf/home/$USER/toram/scripts/slices.py; T=/arf/scratch/$USER/toram
Y="Y:4.375:15.162:24.802:120:60:1.928:2.892 Y:8.75:17.926:24.324:120:60:1.280:1.920 Y:14.0:21.009:25.104:120:60:0.819:1.229"
python3 $S $T/EULER-fine euler $O $Y X:22.0:0:24:-6:6:120:60 X:45.0:0:24:-6:6:120:60
python3 $S $T/TC2a-medium rans $O $Y
ls -l $O
