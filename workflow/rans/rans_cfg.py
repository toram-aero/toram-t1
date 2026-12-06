"""Write SU2 v8 RANS (SA) configuration files for the TORAM-T1 test cases.
python3 rans_cfg.py <mesh.su2> <case: TC2a|TC2b|M6> <out.cfg> [--iters N] [--stage 1|2] [--cfl C]
Recommended two-stage start (tested on a coarse ONERA M6 hybrid grid, 3 Dec 2026):
  stage 1: first-order upwind (Roe), fixed CFL 5, ~500 iterations, from free stream;
  stage 2: restart with second-order MUSCL reconstruction (Venkatakrishnan-Wang limiter), CFL 5-20, until the
           Cauchy criterion on CL and CD is met (500-iteration window, eps 1e-6), or ITER is reached.
"""
import sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument('mesh'); ap.add_argument('case'); ap.add_argument('out')
ap.add_argument('--iters', type=int, default=20000); ap.add_argument('--stage', type=int, default=1)
ap.add_argument('--cfl', type=float, default=5.0)
a = ap.parse_args()
C = {  # case definitions (full-span grids: reference area = full wing area)
 'TC2a': dict(mach=0.78, re=5.0e6, lref=3.584, T=218.8, aoa=2.0, area=112.0, xmom=18.870, cl=0.500),
 'TC2b': dict(mach=0.78, re=21.95e6, lref=3.584, T=218.8, aoa=2.0, area=112.0, xmom=18.870, cl=0.500),
 # ONERA M6, test 2308 (Schmitt & Charpin 1979): full-span grid -> area = 2 x 0.7532 m2
 'M6':   dict(mach=0.8395, re=11.72e6, lref=0.64607, T=288.15, aoa=3.06, area=1.5064, xmom=0.0, cl=None),
}[a.case]
s = f"""% TORAM Aero - SU2 v8 RANS configuration, case {a.case}
SOLVER= RANS
KIND_TURB_MODEL= SA
SA_OPTIONS= NONE
MATH_PROBLEM= DIRECT
RESTART_SOL= {'YES' if a.stage == 2 else 'NO'}
MACH_NUMBER= {C['mach']}
AOA= {C['aoa']}
SIDESLIP_ANGLE= 0.0
INIT_OPTION= REYNOLDS
FREESTREAM_OPTION= TEMPERATURE_FS
FREESTREAM_TEMPERATURE= {C['T']}
REYNOLDS_NUMBER= {C['re']}
REYNOLDS_LENGTH= {C['lref']}
FLUID_MODEL= STANDARD_AIR
VISCOSITY_MODEL= SUTHERLAND
REF_ORIGIN_MOMENT_X= {C['xmom']}
REF_ORIGIN_MOMENT_Y= 0.0
REF_ORIGIN_MOMENT_Z= 0.0
REF_LENGTH= {C['lref']}
REF_AREA= {C['area']}
REF_DIMENSIONALIZATION= DIMENSIONAL
MARKER_HEATFLUX= ( wall, 0.0 )
MARKER_FAR= ( farfield )
MARKER_PLOTTING= ( wall )
MARKER_MONITORING= ( wall )
NUM_METHOD_GRAD= GREEN_GAUSS
CFL_NUMBER= {a.cfl}
CFL_ADAPT= {'NO' if a.stage == 1 else 'YES'}
CFL_ADAPT_PARAM= ( 0.5, 1.05, {a.cfl}, 20.0 )
ITER= {a.iters}
LINEAR_SOLVER= FGMRES
LINEAR_SOLVER_PREC= ILU
LINEAR_SOLVER_ERROR= 1E-4
LINEAR_SOLVER_ITER= 20
MGLEVEL= 0
CONV_NUM_METHOD_FLOW= ROE
MUSCL_FLOW= {'NO' if a.stage == 1 else 'YES'}
SLOPE_LIMITER_FLOW= VENKATAKRISHNAN_WANG
VENKAT_LIMITER_COEFF= 0.05
TIME_DISCRE_FLOW= EULER_IMPLICIT
CONV_NUM_METHOD_TURB= SCALAR_UPWIND
MUSCL_TURB= NO
TIME_DISCRE_TURB= EULER_IMPLICIT
{{conv}}
MESH_FILENAME= {a.mesh}
MESH_FORMAT= SU2
TABULAR_FORMAT= CSV
CONV_FILENAME= history
RESTART_FILENAME= restart_flow.dat
SOLUTION_FILENAME= restart_flow.dat
VOLUME_FILENAME= flow
SURFACE_FILENAME= surface_flow
OUTPUT_FILES= (RESTART, SURFACE_CSV, SURFACE_PARAVIEW)
OUTPUT_WRT_FREQ= 100
SCREEN_OUTPUT= (INNER_ITER, WALL_TIME, RMS_DENSITY, RMS_NU_TILDE, LIFT, DRAG, MOMENT_Y, AOA)
HISTORY_OUTPUT= (ITER, RMS_RES, AERO_COEFF, AOA)
SCREEN_WRT_FREQ_INNER= 10
WRT_FORCES_BREAKDOWN= YES
"""
# OUTPUT_WRT_FREQ 100 (5 Dec 2026): jobs end at the 4-h debug limit; restart files every 100 it. limit the loss.
# Convergence (stage 2): SU2 stops only when ALL fields in CONV_FIELD meet their criterion (SU2 docs, Solver Setup).
# On the M6 coarse RANS grid the density residual levelled off at about 1e-6.8 (3 Dec 2026), so a residual
# target alone would never stop the run. Stage 2 therefore uses a Cauchy criterion on CL and CD: the average
# change over the last CONV_CAUCHY_ELEMS iterations must fall below CONV_CAUCHY_EPS. The residual history is
# still written and checked after the run (rms[Rho] drop and plateau).
conv = ('CONV_FIELD= RMS_DENSITY\nCONV_RESIDUAL_MINVAL= -10\nCONV_STARTITER= 100' if a.stage == 1 else
        'CONV_FIELD= (LIFT, DRAG)\nCONV_CAUCHY_ELEMS= 500\nCONV_CAUCHY_EPS= 1E-6\nCONV_STARTITER= 1000')
s = s.replace('{conv}', conv)
# Fixed-CL: SU2 appears to restart the convergence (Cauchy) monitoring after each angle-of-attack update (inferred, not verified in the SU2 source). With updates every
# 250 iterations and a 500-iteration Cauchy window, the TC2a coarse run (4 Dec 2026) never stopped although CL, CD and
# CMy were constant for 1500 iterations. The update interval (600) must exceed CONV_CAUCHY_ELEMS (500).
if C['cl'] is not None:
    s += f"FIXED_CL_MODE= YES\nTARGET_CL= {C['cl']}\nDCL_DALPHA= 0.15\nUPDATE_AOA_ITER_LIMIT= 600\nITER_DCL_DALPHA= 0\nEVAL_DOF_DCX= NO\n"
open(a.out, 'w').write(s)
print('written', a.out)
