#!/bin/bash
# TORAM Aero - small "dispatcher" job, submitted from the Open OnDemand Project Manager (project TORAM, directory
# /arf/scratch/$USER/toram), so that job submission and file housekeeping need neither an ARF Desktop nor a terminal.
# It runs the commands in dispatch_request.sh (written via OOD Files), logs the output and renames the request.
cd /arf/scratch/$USER/toram
R=dispatch_request.sh; TS=$(date +%Y%m%d_%H%M%S)
if [ -f $R ]; then
  mv $R dispatch_running_$TS.sh
  { echo "dispatch $TS on $(hostname)"; cat dispatch_running_$TS.sh; echo "-----"; bash dispatch_running_$TS.sh; echo "exit $?"; } > dispatch_$TS.log 2>&1
  mkdir -p dispatch_done; mv dispatch_running_$TS.sh dispatch_done/
else
  echo "dispatch $TS: no request" > dispatch_$TS.log
fi
