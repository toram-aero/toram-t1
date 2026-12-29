"""Post-processing for TORAM-T1 Euler runs: spanload from sectional Cp integration, Cp at stations, upper-surface isobars."""
import numpy as np, json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pandas as pd
from slicer import load, section, section_loops
runs = [r.split(':') for r in sys.argv[1:]]
b = 35.0; S = 112.0; cavg = S/b
def xs_at(y, ref):
    w = ref['params']['wing']; secs = w['sections']
    return None
def sect_cn(p, t, cp, y):
    loops = section_loops(p, t, cp, y)
    if not loops: return None
    L = max(loops, key=len); x, z, c = L.T
    xx = np.r_[x, x[0]]; zz = np.r_[z, z[0]]; cc = np.r_[c, c[0]]
    area2 = np.sum(xx[:-1]*zz[1:] - xx[1:]*zz[:-1])        # >0 counter-clockwise in (x,z)
    cnc = np.sum(0.5*(cc[:-1]+cc[1:])*np.diff(xx))          # closed-contour integral of Cp dx
    cnc = cnc if area2 > 0 else -cnc                        # CCW (x aft, z up): upper traversed TE->LE
    ile = np.argmin(x); ite = np.argmax(x); n = len(x)
    a = np.r_[ile:ite+1] if ile < ite else np.r_[ile:n, 0:ite+1]
    bb = np.r_[ite:ile+1] if ite < ile else np.r_[ite:n, 0:ile+1]
    up, lo = (a, bb) if z[a].mean() > z[bb].mean() else (bb, a)
    ou = np.argsort(x[up]); ol = np.argsort(x[lo])
    return cnc, x[ile], x[ite]-x[ile], (x[up][ou], c[up][ou], x[lo][ol], c[lo][ol])
res = {}
fig1, ax1 = plt.subplots(figsize=(8, 5))
etas_cp = [0.15, 0.25, 0.38, 0.5, 0.7, 0.9]
fig2, axs = plt.subplots(2, 3, figsize=(15, 8)); axs = axs.ravel()
for d, lab in runs:
    p, t, cp = load(d)
    h = pd.read_csv(d + '/history.csv'); h.columns = [c.strip().strip('"') for c in h.columns]
    last = h.iloc[-1]
    ys = np.linspace(1.6, 17.4, 60); ll = []
    for y in ys:
        r = sect_cn(p, t, cp, y); ll.append(r[0] if r else np.nan)
    ll = np.array(ll)
    ax1.plot(ys/(b/2), ll/(0.5*cavg) if False else ll/cavg, '-o', ms=2, label=f"{lab}: α={last['AoA']:.2f}°")
    cl_int = 2*np.trapezoid(np.nan_to_num(ll), ys)/S
    res[lab] = dict(CL_from_strips_exposed=float(cl_int), AoA=float(last['AoA']), CL=float(last['CL']), CD=float(last['CD']), CMy=float(last['CMy']),
                    rms_rho=float(last['rms[Rho]']), iters=int(last['Inner_Iter']), y=ys.tolist(), cnc=ll.tolist())
    for ax, e in zip(axs, etas_cp):
        y = e*b/2; r = sect_cn(p, t, cp, y)
        xu, cu, xl, cl_ = r[3]; c = r[2]; x0 = r[1]
        l, = ax.plot((xu-x0)/c, -cu, '-', lw=1.2, label=lab); ax.plot((xl-x0)/c, -cl_, '--', lw=1, color=l.get_color())
        ax.set_title(f'η = {e}  (y = {y:.2f} m)'); ax.set_xlabel('x/c'); ax.set_ylabel('-Cp'); ax.grid(alpha=.3)
# elliptic reference: total CL 0.5 with same integral over exposed span
yy = np.linspace(0, b/2, 200); ell = 4*0.5*S/(np.pi*b)*np.sqrt(1-(yy/(b/2))**2)/cavg
ax1.plot(yy/(b/2), ell, 'k:', label='elliptic (CL 0.5)')
eta_t = yy/(b/2); tgt = (0.8*4/np.pi*np.sqrt(np.clip(1-eta_t**2, 0, None)) + 0.2*2*(1-eta_t))*0.5*S/b/cavg   # TLAR v0.2 target, as in twist_target_deviation.py
ax1.plot(eta_t, tgt, 'k--', lw=1, label='v0.2 target: 0.8 elliptic + 0.2 triangular')
ax1.set_xlabel('η = 2y/b'); ax1.set_ylabel('c_n·c / c_avg'); ax1.grid(alpha=.3); ax1.legend(fontsize=8)
ax1.set_title('TORAM-T1 v0.3 WB, Euler, M 0.78, CL 0.50: span loading'); fig1.tight_layout(); fig1.savefig('T1_v03_spanload.png', dpi=110)
axs[0].legend(fontsize=8); fig2.suptitle('TORAM-T1 v0.3 WB, SU2 Euler, M 0.78, CL 0.50 (solid upper, dashed lower)'); fig2.tight_layout(); fig2.savefig('T1_v03_cp.png', dpi=110)
json.dump(res, open('T1_v03_euler_results.json', 'w'), indent=1)
for k, v in res.items(): print(k, {kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk not in ('y', 'cnc')})
