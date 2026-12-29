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
# paper style (Figures 5 and 6): page-width figures, 9/8/7 pt text, no in-figure titles; labels as in Table 7
plt.rcParams.update({'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 8, 'legend.fontsize': 8,
                     'xtick.labelsize': 7, 'ytick.labelsize': 7, 'axes.titlelocation': 'left',
                     'savefig.dpi': 400, 'savefig.bbox': 'tight', 'legend.frameon': False})
MARK = ['o', 's', '^', 'D', 'v']
fig1, ax1 = plt.subplots(figsize=(6.0, 3.4), layout='constrained')
etas_cp = [0.15, 0.25, 0.38, 0.5, 0.7, 0.9]
fig2, axs = plt.subplots(2, 3, figsize=(7.2, 4.6), layout='constrained'); axs = axs.ravel()
for ir, (d, lab) in enumerate(runs):
    p, t, cp = load(d)
    h = pd.read_csv(d + '/history.csv'); h.columns = [c.strip().strip('"') for c in h.columns]
    last = h.iloc[-1]
    ys = np.linspace(1.6, 17.4, 60); ll = []
    for y in ys:
        r = sect_cn(p, t, cp, y); ll.append(r[0] if r else np.nan)
    ll = np.array(ll)
    ax1.plot(ys/(b/2), ll/cavg, '-', marker=MARK[ir], ms=3, markevery=4, lw=1.2, label=f"{lab}, α = {last['AoA']:.2f}°")
    cl_int = 2*np.trapezoid(np.nan_to_num(ll), ys)/S
    res[lab] = dict(CL_from_strips_exposed=float(cl_int), AoA=float(last['AoA']), CL=float(last['CL']), CD=float(last['CD']), CMy=float(last['CMy']),
                    rms_rho=float(last['rms[Rho]']), iters=int(last['Inner_Iter']), y=ys.tolist(), cnc=ll.tolist())
    for ax, e in zip(axs, etas_cp):
        y = e*b/2; r = sect_cn(p, t, cp, y)
        xu, cu, xl, cl_ = r[3]; c = r[2]; x0 = r[1]
        l, = ax.plot((xu-x0)/c, -cu, '-', lw=1.0, marker=MARK[ir], ms=2.5, markevery=0.1, label=lab)
        ax.plot((xl-x0)/c, -cl_, '--', lw=0.9, color=l.get_color())
        ax.set_title(f'η = {e} (y = {y:.2f} m)'); ax.grid(alpha=.3)
# elliptic reference: total CL 0.5 with same integral over exposed span
yy = np.linspace(0, b/2, 200); ell = 4*0.5*S/(np.pi*b)*np.sqrt(1-(yy/(b/2))**2)/cavg
ax1.plot(yy/(b/2), ell, 'k:', label='elliptic')
eta_t = yy/(b/2); tgt = (0.8*4/np.pi*np.sqrt(np.clip(1-eta_t**2, 0, None)) + 0.2*2*(1-eta_t))*0.5*S/b/cavg   # TLAR v0.2 target, as in twist_target_deviation.py
ax1.plot(eta_t, tgt, 'k--', lw=1, label='target (0.8 elliptic + 0.2 triangular)')
ax1.set_xlabel('η = 2y/b'); ax1.set_ylabel(r'$c_n c / c_{avg}$'); ax1.grid(alpha=.3); ax1.legend(loc='lower left')
ax1.set_xlim(0, 1.0); ax1.set_ylim(0, None); fig1.savefig('T1_v03_spanload.png')
for i, ax in enumerate(axs):
    if i >= 3: ax.set_xlabel('x/c')
    if i % 3 == 0: ax.set_ylabel(r'$-C_p$')
h, l = axs[0].get_legend_handles_labels()
h += [plt.Line2D([], [], color='0.3', ls='-'), plt.Line2D([], [], color='0.3', ls='--')]; l += ['upper surface', 'lower surface']
fig2.legend(h, l, loc='outside lower center', ncols=5); fig2.savefig('T1_v03_cp.png')
json.dump(res, open('T1_v03_euler_results.json', 'w'), indent=1)
for k, v in res.items(): print(k, {kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk not in ('y', 'cnc')})
