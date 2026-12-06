#!/usr/bin/env python3
"""TORAM-T1 RANS post-processing on the cluster (numpy only): sections, span loading, convergence history,
y+ statistics and a reversed-flow check from SU2 surface_flow.csv and history.csv files.

Usage: python3 extract_rans.py <case_dir> <label> <out_dir> [history_part.csv ...]
  case_dir  directory with surface_flow.csv (final solution)
  label     e.g. TC-2a_fine
  history   history.csv files of the successive jobs, in order (stage 2 only); concatenated with a running iteration

Method (identical to the organiser data of the first paper):
  strip |(|y|) - eta*b/2| < 0.035 m on both wings, x corrected for the leading-edge sweep inside the strip
  (tan L_LE = 0.5209); leading edge and chord from the planform definition of v0.3.1 (straight leading edge from
  x = 14.326 m at y = 0; unswept trailing edge x = 21.3997 m up to the kink y = 6.475 m, then straight to
  x = 24.7264 m at the tip y = 17.5 m), so that x/c does not depend on the surface-grid resolution;
  upper/lower split at the local mid-thickness,
  46 cosine-spaced bins in x/c; Cp and Cf_x are bin averages.
  Span loading: section normal-force coefficient from pressure only, c_n = integral (Cp_lower - Cp_upper) d(x/c)
  (trapezoidal over bin centres, Cp at x/c = 0 and 1 from the nearest bins), and c_n c / MAC.
Outputs in out_dir: sections_<label>.csv, spanload_<label>.csv, history_<label>.csv, summary_<label>.txt"""
import sys, os, numpy as np
B2, TANLE, HW, NB, MAC = 17.5, 0.5209, 0.035, 46, 3.584
ETA = [0.15, 0.25, 0.35, 0.50, 0.65, 0.80, 0.90, 0.95]
ed = 0.5 * (1 - np.cos(np.pi * np.arange(NB + 1) / NB)); xm = 0.5 * (ed[1:] + ed[:-1])

def load_surface(path):
    with open(path) as f: hdr = [h.strip().strip('"') for h in f.readline().split(',')]
    want = ['x', 'y', 'z', 'Pressure_Coefficient', 'Skin_Friction_Coefficient_x', 'Y_Plus']
    idx = [hdr.index(w) for w in want]
    d = np.loadtxt(path, delimiter=',', skiprows=1, usecols=idx)
    return {w: d[:, i] for i, w in enumerate(want)}

def section(S, eta):
    y0 = eta * B2; ay = np.abs(S['y']); m = np.abs(ay - y0) < HW
    x = S['x'][m] - TANLE * (ay[m] - y0); z = S['z'][m]; cp = S['Pressure_Coefficient'][m]; cf = S['Skin_Friction_Coefficient_x'][m]
    if x.size < 20: return None
    xle = 14.326 + TANLE * y0
    xte = 21.3997 if y0 <= 6.475 else 21.3997 + (24.7264 - 21.3997) * (y0 - 6.475) / (17.5 - 6.475)
    c = xte - xle; xc = np.clip((x - xle) / c, 0.0, 1.0)
    b = np.clip(np.searchsorted(ed, xc, side='right') - 1, 0, NB - 1)
    zmid = np.full(NB, np.nan)
    for i in range(NB):
        k = b == i
        if k.any(): zmid[i] = 0.5 * (z[k].max() + z[k].min())
    zmid = np.interp(np.arange(NB), np.flatnonzero(~np.isnan(zmid)), zmid[~np.isnan(zmid)])
    up = z > zmid[b]; out = {}
    for s, k in (('upper', up), ('lower', ~up)):
        cnt = np.bincount(b[k], minlength=NB)
        with np.errstate(invalid='ignore'):
            out[s] = (np.bincount(b[k], cp[k], NB) / cnt, np.bincount(b[k], cf[k], NB) / cnt, cnt)
    return c, out, (xc, up, cf)

def cn_of(out):
    cu, cl = out['upper'][0], out['lower'][0]; ok = ~np.isnan(cu) & ~np.isnan(cl)
    if ok.sum() < 10: return np.nan
    xx = np.r_[0.0, xm[ok], 1.0]; d = cl[ok] - cu[ok]; dd = np.r_[d[0], d, d[-1]]
    return float(np.trapezoid(dd, xx))

def main():
    case, label, od = sys.argv[1:4]; hist = sys.argv[4:]; os.makedirs(od, exist_ok=True)
    S = load_surface(os.path.join(case, 'surface_flow.csv')); summ = [f'label {label}', f'surface points {S["x"].size}']
    case_id, grid = label.rsplit('_', 1)
    with open(os.path.join(od, f'sections_{label}.csv'), 'w') as f:
        f.write('case,config,grid_level,eta,surface,x_c,cp,cf_x\n')
        for eta in ETA:
            r = section(S, eta)
            if r is None: continue
            c, out, (xc, up, cf) = r
            for s in ('upper', 'lower'):
                cp, cfx, cnt = out[s]
                for i in range(NB):
                    if cnt[i]: f.write(f'{case_id},WB,{grid},{eta:.2f},{s},{xm[i]:.5f},{cp[i]:.4f},{cfx[i]:.6f}\n')
            neg = up & (cf < 0) & (xc > 0.02) & (xc < 0.98)
            summ.append(f'eta {eta:.2f}: chord {c:.3f} m; upper-surface points with Cf_x<0 (0.02<x/c<0.98): {neg.sum()} of {up.sum()}'
                        + (f'; x/c range {xc[neg].min():.3f}-{xc[neg].max():.3f}' if neg.any() else ''))
    with open(os.path.join(od, f'spanload_{label}.csv'), 'w') as f:
        f.write('case,config,grid_level,eta,cl_local,cl_c_over_cref\n')
        for eta in np.round(np.arange(0.11, 0.975, 0.02), 3):
            r = section(S, eta)
            if r is None: continue
            cn = cn_of(r[1])
            f.write(f'{case_id},WB,{grid},{eta:.3f},{cn:.4f},{cn * r[0] / MAC:.4f}\n')
    # whole-wing reversed-flow check (|y| > 1.8 m, i.e. outside fuselage and fairing)
    w = np.abs(S['y']) > 1.8; ng = w & (S['Skin_Friction_Coefficient_x'] < 0)
    summ.append(f'wing points |y|>1.8 m: {w.sum()}; Cf_x<0: {ng.sum()}')
    if ng.any():
        ay = np.abs(S['y'][ng]); xs = S['x'][ng]; xl = 14.326 + TANLE * ay
        xt = np.where(ay <= 6.475, 21.3997, 21.3997 + (24.7264 - 21.3997) * (ay - 6.475) / 11.025)
        xcn = (xs - xl) / (xt - xl)
        h, e = np.histogram(ay / B2, bins=[0.1, 0.2, 0.4, 0.6, 0.8, 0.9, 1.01])
        summ.append('  Cf_x<0 by eta ' + ' '.join(f'[{e[i]:.1f}-{e[i+1]:.2f}]:{h[i]}' for i in range(len(h))))
        summ.append('  Cf_x<0 x/c quantiles 5/50/95 %%: %.3f %.3f %.3f; z-mean %.3f m' % (*np.percentile(xcn, [5, 50, 95]), S['z'][ng].mean()))
    yp = S['Y_Plus'][np.abs(S['y']) > 2.2]
    summ.append('y+ (|y|>2.2 m): median %.3f p95 %.3f max %.3f' % (np.median(yp), np.percentile(yp, 95), yp.max()))
    # history concatenation
    if hist:
        rows, it0 = [], 0
        for k, h in enumerate(hist):
            with open(h) as f: hdr = [x.strip().strip('"') for x in f.readline().split(',')]
            try: d = np.atleast_2d(np.loadtxt(h, delimiter=',', skiprows=1))
            except Exception: continue
            if d.shape[0] < 10: continue
            col = {n: i for i, n in enumerate(hdr)}
            for r_ in d:
                rows.append((it0 + int(r_[col['Inner_Iter']]), r_[col['AoA']], r_[col['CL']], r_[col['CD']], r_[col['CMy']], r_[col['rms[Rho]']], k))
            it0 = rows[-1][0] + 1
            summ.append(f'history part {k}: {os.path.dirname(h)} rows {d.shape[0]}')
        with open(os.path.join(od, f'history_{label}.csv'), 'w') as f:
            f.write('iteration,alpha_deg,cl,cd,cmy,res_rho_log10,part\n')
            for j, r_ in enumerate(rows):
                if j % 10 == 0 or j == len(rows) - 1:
                    f.write('%d,%.5f,%.6f,%.7f,%.6f,%.3f,%d\n' % r_)
        last = np.array([r_[1:5] for r_ in rows[-1000:]])
        summ.append('last 1000 iterations mean: alpha %.4f CL %.5f CD %.7f CMy %.5f' % tuple(last.mean(0)))
    open(os.path.join(od, f'summary_{label}.txt'), 'w').write('\n'.join(summ) + '\n')
    print('\n'.join(summ))

if __name__ == '__main__':
    main()
