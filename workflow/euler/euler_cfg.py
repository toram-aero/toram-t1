"""Write the SU2 v8 Euler configuration for TORAM-T1 TC-2a conditions on a half-model grid (symmetry plane y = 0).
python3 euler_cfg.py <mesh.su2> <out.cfg> [--iters N]
Conditions as TC-2a: Ma 0.78, fixed CL 0.500, FL350 ISA (p 23 842 Pa, T 218.8 K). Euler has no Reynolds number, so this
inviscid solution is the common reference for TC-2a and TC-2b. Reference values as rans_cfg.py (full aircraft:
S 112 m2, MAC 3.584 m, moment point x = 18.870 m); on the half model REF_AREA = 56 m2 gives full-aircraft coefficients.
Numerics as the validated v0.3 Euler runs (section 47 of the foundation document): JST, implicit, W-cycle multigrid.
Fidelity: inviscid; shocks are expected aft of and stronger than in RANS, lift of aft-loaded sections over-predicted,
drag = pressure (wave + induced + spurious) drag only."""
import argparse
ap = argparse.ArgumentParser(); ap.add_argument('mesh'); ap.add_argument('out'); ap.add_argument('--iters', type=int, default=8000)
a = ap.parse_args()
s = f"""% TORAM Aero - SU2 v8 Euler, TORAM-T1 v0.3.1 WB half model, TC-2a conditions
SOLVER= EULER
MATH_PROBLEM= DIRECT
RESTART_SOL= NO
MACH_NUMBER= 0.78
AOA= 1.0
SIDESLIP_ANGLE= 0.0
FREESTREAM_PRESSURE= 23842.0
FREESTREAM_TEMPERATURE= 218.8
FLUID_MODEL= STANDARD_AIR
REF_ORIGIN_MOMENT_X= 18.870
REF_ORIGIN_MOMENT_Y= 0.0
REF_ORIGIN_MOMENT_Z= 0.0
REF_LENGTH= 3.584
REF_AREA= 56.0
REF_DIMENSIONALIZATION= DIMENSIONAL
MARKER_EULER= ( wall )
MARKER_FAR= ( farfield )
MARKER_SYM= ( symmetry )
MARKER_PLOTTING= ( wall )
MARKER_MONITORING= ( wall )
NUM_METHOD_GRAD= WEIGHTED_LEAST_SQUARES
CFL_NUMBER= 10.0
CFL_ADAPT= YES
CFL_ADAPT_PARAM= ( 0.5, 1.5, 5.0, 100.0 )
ITER= {a.iters}
LINEAR_SOLVER= FGMRES
LINEAR_SOLVER_PREC= ILU
LINEAR_SOLVER_ERROR= 1E-4
LINEAR_SOLVER_ITER= 10
MGLEVEL= 2
MGCYCLE= W_CYCLE
MG_PRE_SMOOTH= ( 1, 2, 3, 3 )
MG_POST_SMOOTH= ( 0, 0, 0, 0 )
MG_CORRECTION_SMOOTH= ( 0, 0, 0, 0 )
MG_DAMP_RESTRICTION= 0.75
MG_DAMP_PROLONGATION= 0.75
CONV_NUM_METHOD_FLOW= JST
JST_SENSOR_COEFF= ( 0.5, 0.02 )
TIME_DISCRE_FLOW= EULER_IMPLICIT
CONV_FIELD= RMS_DENSITY
CONV_RESIDUAL_MINVAL= -10
CONV_STARTITER= 25
MESH_FILENAME= {a.mesh}
MESH_FORMAT= SU2
TABULAR_FORMAT= CSV
CONV_FILENAME= history
RESTART_FILENAME= restart_flow.dat
SOLUTION_FILENAME= restart_flow.dat
VOLUME_FILENAME= flow
SURFACE_FILENAME= surface_flow
OUTPUT_FILES= (RESTART, SURFACE_CSV, SURFACE_PARAVIEW)
OUTPUT_WRT_FREQ= 250
SCREEN_OUTPUT= (INNER_ITER, WALL_TIME, RMS_DENSITY, LIFT, DRAG, MOMENT_Y, AOA)
HISTORY_OUTPUT= (ITER, RMS_RES, AERO_COEFF, AOA)
SCREEN_WRT_FREQ_INNER= 25
WRT_FORCES_BREAKDOWN= YES
FIXED_CL_MODE= YES
TARGET_CL= 0.500
DCL_DALPHA= 0.1
UPDATE_AOA_ITER_LIMIT= 150
ITER_DCL_DALPHA= 500
EVAL_DOF_DCX= NO
"""
open(a.out, 'w').write(s); print('written', a.out)
