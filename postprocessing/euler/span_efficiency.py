#!/usr/bin/env python3
"""TORAM-T1: span efficiency from the computed span loading (Fourier lifting-line analysis of the circulation).

Independent check of the Trefftz-plane induced drag of Section 7.3: the induced drag of a planar wake follows from the
spanwise distribution of section lift alone, Gamma ~ c*c_n, expanded as sum A_n sin(n theta) (odd n, symmetric
loading); e = 1 / (1 + sum_{n>1} n (A_n/A_1)^2), CDi = CL^2 / (pi AR e).
Inputs (repository):
  results/organiser/EUL_ORG/spanload_raw/spanload_EUL_<level>.csv  (workflow/farfield/extract_euler_spanload.py on TRUBA)
  results/organiser/TC-2a_ORG/spanload.csv, TC-2b_ORG/spanload.csv (workflow/rans/extract_rans.py)
Variants: A measured loading incl. fuselage strips; B as A with the three wing-fairing junction strips
(y = 1.335-1.535 m) replaced by linear interpolation; C wing strips only, root value held to the centreline
(carry-over assumption, the only one possible for the RANS data, which start at eta = 0.11).
Limitations: planar wake (dihedral and wake roll-up ignored), pressure normal force used for lift (alpha < 1.2 deg),
loading of the fuselage region from strip integration (variant A/B) or assumed (C). Python 3, numpy, pandas."""
import os, numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
R = os.path.join(ROOT, 'results', 'organiser')
B2, MAC, S, CL0 = 17.5, 3.584, 112.0, 0.5
AR = 35.0 ** 2 / S
CDI_ELL = 1e4 * CL0 ** 2 / (np.pi * AR)


def e_fourier(y, g, N=25):
    yy = np.r_[y, B2]; gg = np.r_[g, 0.0]
    if yy[0] > 0:
        yy = np.r_[0.0, yy]; gg = np.r_[gg[0], gg]
    th = np.linspace(1e-4, np.pi / 2, 600); gi = np.interp(B2 * np.cos(th), yy, gg)
    n = np.arange(1, 2 * N, 2); A = np.linalg.lstsq(np.sin(np.outer(th, n)), gi, rcond=None)[0]
    return 1.0 / (1.0 + np.sum(n[1:] * (A[1:] / A[0]) ** 2))


def cl_of(y, g):
    return MAC * np.trapezoid(np.r_[g[0], g, 0.0], np.r_[0.0, y, B2]) / (S / 2)


def main():
    rows = []
    for lev in ('medium', 'fine'):
        d = pd.read_csv(os.path.join(R, 'EUL_ORG', 'spanload_raw', f'spanload_EUL_{lev}.csv'))
        y, g = d.y_m.values, d.ccn_over_mac.values
        jn = (y > 1.3) & (y < 1.6); gB = g.copy(); gB[jn] = np.interp(y[jn], y[~jn], g[~jn])
        w = d.region.values == 'wing'
        rows.append((f'Euler {lev}', cl_of(y, g), e_fourier(y, g), e_fourier(y, gB), e_fourier(y[w], g[w])))
    for case in ('TC-2a', 'TC-2b'):
        d = pd.read_csv(os.path.join(R, f'{case}_ORG', 'spanload.csv')); f = d[d.grid_level == 'fine'].sort_values('eta')
        rows.append((f'RANS {case} fine', np.nan, np.nan, np.nan, e_fourier(f.eta.values * B2, f.cl_c_over_cref.values)))
    t = pd.DataFrame(rows, columns=['solution', 'CL_from_loading', 'e_A', 'e_B', 'e_C'])
    for c in ('A', 'B', 'C'):
        t[f'CDi_{c}_counts'] = CDI_ELL / t[f'e_{c}']
    print(f'elliptic CL^2/(pi AR) = {CDI_ELL:.1f} counts')
    print(t.round(4).to_string(index=False))


if __name__ == '__main__':
    main()
