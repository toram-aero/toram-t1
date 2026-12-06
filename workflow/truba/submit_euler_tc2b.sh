#!/bin/bash
# TORAM Aero - submit the Euler three-grid study and the TC-2b three-grid RANS study (5 Dec 2026, decision D017).
# Run from a Desktop terminal:  bash /arf/scratch/$USER/toram/submit_euler_tc2b.sh
set -e
cd /arf/scratch/$USER/toram
H=/arf/home/$USER/toram
DBG="-p debug --time=04:00:00"
# Euler (half model, mesh + solve in one job)
for L in coarse medium fine; do echo "EULER-$L: $(sbatch --parsable $DBG $H/30_euler.slurm $L)"; done
# TC-2b grids (debug partition, full orfoz node: 112 threads, 2170 MB/core)
MC=$(sbatch --parsable $DBG -c 112 --mem-per-cpu=2170 $H/10_mesh.slurm coarse TC2b)
MM=$(sbatch --parsable $DBG -c 112 --mem-per-cpu=2170 $H/10_mesh.slurm medium TC2b)
MF=$(sbatch --parsable $DBG -c 112 --mem-per-cpu=2170 $H/10_mesh.slurm fine TC2b)
echo "mesh TC2b: $MC $MM $MF"
# TC-2b RANS: coarse/medium on one node, fine on three nodes (TC-2a fine needed ~280 GB); restarts chained with afterany
R=$(sbatch --parsable $DBG --dependency=afterok:$MC $H/20_run_su2.slurm TC2b-coarse)
R2=$(sbatch --parsable $DBG --dependency=afterany:$R $H/20_run_su2.slurm TC2b-coarse); echo "TC2b-coarse: $R $R2"
P=$(sbatch --parsable $DBG --mem-per-cpu=2170 --dependency=afterok:$MM $H/20_run_su2.slurm TC2b-medium); L="$P"
for i in 1 2; do P=$(sbatch --parsable $DBG --mem-per-cpu=2170 --dependency=afterany:$P $H/20_run_su2.slurm TC2b-medium); L="$L $P"; done
echo "TC2b-medium: $L"
P=$(sbatch --parsable $DBG -N 3 --mem-per-cpu=2170 --dependency=afterok:$MF $H/20_run_su2.slurm TC2b-fine); L="$P"
for i in 1 2 3; do P=$(sbatch --parsable $DBG -N 3 --mem-per-cpu=2170 --dependency=afterany:$P $H/20_run_su2.slurm TC2b-fine); L="$L $P"; done
echo "TC2b-fine: $L"
squeue -u $USER
