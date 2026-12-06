"""Grid-convergence index for ONERA M6 RANS (3 grids) following Celik et al. (2008), J. Fluids Eng. 130, 078001
(procedure based on Roache's GCI). Representative cell size h = (1/N)^(1/3); safety factor Fs = 1.25.
Values: final converged coefficients of the three SU2 runs (coarse job 7131731 it. 3051; medium 7131880 Cauchy stop it. 1541;
fine 7133200+7133201 Cauchy stop at stage-2 it. ~2551)."""
import numpy as np, json
N = np.array([38.35e6, 12.16e6, 3.96e6])           # fine, medium, coarse
f = {'CL': [0.2801624, 0.2825124, 0.2833590], 'CD': [0.01931435, 0.02043350, 0.02246280], 'CMy': [-0.2048380, -0.2081600, -0.2103580]}
h = (1/N)**(1/3); r21, r32 = h[1]/h[0], h[2]/h[1]
out = {'N': N.tolist(), 'r21': r21, 'r32': r32}
for k, (f1, f2, f3) in f.items():
    e21, e32 = f2-f1, f3-f2; s = np.sign(e32/e21); R = e21/e32
    d = {'f1': f1, 'f2': f2, 'f3': f3, 'e21': e21, 'e32': e32, 'R': R}
    if 0 < R < 1:   # monotonic convergence
        p = 2.0
        for _ in range(200):
            q = np.log((r21**p - s)/(r32**p - s)); p = abs(np.log(abs(e32/e21)) + q)/np.log(r21)
        fext = (r21**p*f1 - f2)/(r21**p - 1); ea = abs((f1-f2)/f1); gci = 1.25*ea/(r21**p - 1)
        d.update(p=p, f_extrap=fext, e_a21=ea, e_ext21=abs((fext-f1)/fext), GCI21_fine=gci, status='monotonic convergence')
    elif R < 0: d['status'] = 'oscillatory'
    else: d['status'] = 'monotonic divergence (difference grows with refinement); GCI not defined'
    out[k] = d
json.dump(out, open('m6_gci.json', 'w'), indent=1)
for k in f:
    d = out[k]; print(k, d['status'], {x: (round(v, 6) if isinstance(v, float) else v) for x, v in d.items() if x not in ('status',)})
print('r21 %.3f r32 %.3f' % (r21, r32))
