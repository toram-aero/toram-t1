#!/usr/bin/env python3
"""TORAM-T1 Euler post-processing on the cluster (numpy only): span loading of the half-model Euler solution,
including the fuselage strip, from an SU2 surface_flow.csv. Used for the span-efficiency estimate of Section 7.3.

Usage: python3 extract_euler_spanload.py <surface_flow.csv> <label> <out_dir>

Method
  Strips |y - y0| < HW (HW = 0.035 m, as extract_rans.py) of the half model (y >= 0).
  Wing strips (y0 >= 1.925 m, eta >= 0.11): identical to extract_rans.py - leading edge and chord from the v0.3.1
    planform, x corrected for the leading-edge sweep inside the strip, upper/lower split at the local mid-thickness,
    46 cosine-spaced bins in x/c, c_n = integral (Cp_lower - Cp_upper) d(x/c).
  Fuselage/fairing strips (y0 < 1.925 m): no chord exists, so the sectional normal force per unit span is integrated
    directly in x: (c c_n)(y0) = integral (Cp_lower - Cp_upper) dx, in uniform 0.05 m bins over the strip,
    upper/lower split at the mid-height of each bin. The wing root inside the fairing is included.
  Output: y, eta, c*c_n/MAC (pressure normal force, axial force neglected), and the lift coefficient obtained by
  integrating the loading over the half span (check against the fixed CL = 0.500 of the run).
Outputs in out_dir: spanload_<label>.csv, summary_<label>.txt"""
import sys, os, numpy as np
B2, TANLE, HW, NB, MAC, SREF_HALF = 17.5, 0.5209, 0.035, 46, 3.584, 56.0
ETA_ROOT = 0.11
ed = 0.5 * (1 - np.cos(np.pi * np.arange(NB + 1) / NB)); xm = 0.5 * (ed[1:] + ed[:-1])


def load_surface(path):
    with open(path) as f:
        hdr = [h.strip().strip('"') for h in f.readline().split(',')]
    want = ['x', 'y', 'z', 'Pressure_Coefficient']
    idx = [hdr.index(w) for w in want]
    d = np.loadtxt(path, delimiter=',', skiprows=1, usecols=idx)
    return {w: d[:, i] for i, w in enumerate(want)}


def split_integrate(x, z, cp, edges, min_gap=0.0):
    """Bin x into edges, split upper/lower at the bin mid-height, return (Cp_low - Cp_up) per bin.
    Bins whose height range is below min_gap (only one surface present) are marked invalid."""
    nb = len(edges) - 1
    b = np.clip(np.searchsorted(edges, x, side='right') - 1, 0, nb - 1)
    zmid = np.full(nb, np.nan); thin = np.zeros(nb, bool)
    for i in np.unique(b):
        k = b == i
        zmid[i] = 0.5 * (z[k].max() + z[k].min())
        thin[i] = (z[k].max() - z[k].min()) < min_gap
    good = ~np.isnan(zmid)
    zmid = np.interp(np.arange(nb), np.flatnonzero(good), zmid[good])
    up = z > zmid[b]
    res = {}
    for s, k in (('u', up), ('l', ~up)):
        cnt = np.bincount(b[k], minlength=nb)
        with np.errstate(invalid='ignore', divide='ignore'):
            res[s] = np.bincount(b[k], cp[k], nb) / cnt
    ok = ~np.isnan(res['u']) & ~np.isnan(res['l']) & ~thin
    return ok, res['l'] - res['u']


def wing_strip(S, y0):
    m = np.abs(S['y'] - y0) < HW
    if m.sum() < 20:
        return None
    x = S['x'][m] - TANLE * (S['y'][m] - y0); z = S['z'][m]; cp = S['Pressure_Coefficient'][m]
    xle = 14.326 + TANLE * y0
    xte = 21.3997 if y0 <= 6.475 else 21.3997 + (24.7264 - 21.3997) * (y0 - 6.475) / (17.5 - 6.475)
    c = xte - xle
    xc = np.clip((x - xle) / c, 0.0, 1.0)
    ok, d = split_integrate(xc, z, cp, ed)
    if ok.sum() < 10:
        return None
    xx = np.r_[0.0, xm[ok], 1.0]; dd = np.r_[d[ok][0], d[ok], d[ok][-1]]
    return float(np.trapezoid(dd, xx)) * c, int(m.sum()), int(ok.sum())


def body_strip(S, y0, dx=0.05):
    m = np.abs(S['y'] - y0) < HW
    if m.sum() < 20:
        return None
    x = S['x'][m]; z = S['z'][m]; cp = S['Pressure_Coefficient'][m]
    edges = np.arange(x.min(), x.max() + dx, dx)
    ok, d = split_integrate(x, z, cp, edges, min_gap=0.05)
    if ok.sum() < 10:
        return None
    xc = 0.5 * (edges[1:] + edges[:-1])
    return float(np.trapezoid(d[ok], xc[ok])), int(m.sum()), int(ok.sum())


def main():
    path, label, od = sys.argv[1:4]
    os.makedirs(od, exist_ok=True)
    S = load_surface(path)
    summ = [f'label {label}', f'file {path}', f'surface points {S["x"].size}, y range {S["y"].min():.3f} to {S["y"].max():.3f}']
    ys = list(np.round(np.arange(HW, ETA_ROOT * B2 - 1e-9, 0.10), 3)) + list(np.round(np.arange(ETA_ROOT, 0.975, 0.02) * B2, 4))
    rows = []
    for y0 in ys:
        r = body_strip(S, y0) if y0 < ETA_ROOT * B2 - 1e-6 else wing_strip(S, y0)
        if r is None:
            summ.append(f'y {y0:.3f}: too few points'); continue
        ccn, npts, nbins = r
        rows.append((y0, y0 / B2, ccn / MAC, npts, nbins, 'body' if y0 < ETA_ROOT * B2 - 1e-6 else 'wing'))
    with open(os.path.join(od, f'spanload_{label}.csv'), 'w') as f:
        f.write('label,region,y_m,eta,ccn_over_mac,points,bins\n')
        for y0, eta, g, npts, nbins, reg in rows:
            f.write(f'{label},{reg},{y0:.4f},{eta:.4f},{g:.5f},{npts},{nbins}\n')
    # lift coefficient from the loading: CL = (2 / S_ref,full) * integral_0^{b/2} (c c_n) dy = MAC * integral g dy / S_half
    y = np.array([r[0] for r in rows]); g = np.array([r[2] for r in rows])
    yy = np.r_[0.0, y, B2]; gg = np.r_[g[0], g, 0.0]
    cl = MAC * np.trapezoid(gg, yy) / SREF_HALF
    cl_wing = MAC * np.trapezoid(np.r_[g[y >= ETA_ROOT * B2 - 1e-6], 0.0], np.r_[y[y >= ETA_ROOT * B2 - 1e-6], B2]) / SREF_HALF
    summ.append(f'strips {len(rows)}; CL from loading (normal force, y 0 to b/2) {cl:.4f}; outboard of eta 0.11 {cl_wing:.4f}')
    open(os.path.join(od, f'summary_{label}.txt'), 'w').write('\n'.join(summ) + '\n')
    print('\n'.join(summ))


if __name__ == '__main__':
    main()
