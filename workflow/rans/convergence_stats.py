#!/usr/bin/env python3
"""TORAM-T1: iterative-convergence statistics of the RANS runs (numpy only), from the full SU2 history files.

Usage: python3 convergence_stats.py <label> <stage1_history.csv> <stage2_part1.csv> [<stage2_part2.csv> ...]
  stage-2 parts in order (successive jobs); they are concatenated with a running iteration count (as extract_rans.py).

For the last N = 1000 and 2000 stage-2 iterations it reports, for alpha, CL, CD [counts] and CMy:
  mean, standard deviation, max - min, the change between the means of the first and second halves of the window,
  and the least-squares slope per 1000 iterations; the iterations since the last change of alpha; and the density
  residual (log10 rms) at the start of stage 1, its minimum and its last value. Output: one block of text per run."""
import sys, numpy as np


def read(path):
    with open(path) as f:
        hdr = [h.strip().strip('"') for h in f.readline().split(',')]
    d = np.atleast_2d(np.loadtxt(path, delimiter=',', skiprows=1))
    col = {n: i for i, n in enumerate(hdr)}
    return d, col


def main():
    label, st1, parts = sys.argv[1], sys.argv[2], sys.argv[3:]
    rows, it0 = [], 0
    for p in parts:
        d, c = read(p)
        if d.shape[0] < 10:
            continue
        for r in d:
            rows.append((it0 + int(r[c['Inner_Iter']]), r[c['AoA']], r[c['CL']], r[c['CD']] * 1e4, r[c['CMy']], r[c['rms[Rho]']]))
        it0 = rows[-1][0] + 1
    a = np.array(rows)
    out = [f'== {label}: stage-2 iterations {int(a[-1,0])+1} in {len(parts)} part(s)']
    try:
        d1, c1 = read(st1)
        out.append(f'   residual log10 rms[Rho]: stage-1 start {d1[0, c1["rms[Rho]"]]:.2f}, minimum {min(d1[:, c1["rms[Rho]"]].min(), a[:,5].min()):.2f}, last {a[-1,5]:.2f}')
    except Exception as e:
        out.append(f'   residual: stage-1 history not read ({e}); stage-2 minimum {a[:,5].min():.2f}, last {a[-1,5]:.2f}')
    da = np.abs(np.diff(a[:, 1])) > 1e-9
    last_change = int(a[-1, 0] - a[np.flatnonzero(da)[-1] + 1, 0]) if da.any() else int(a[-1, 0])
    out.append(f'   iterations since the last change of alpha: {last_change}')
    for N in (1000, 2000):
        w = a[a[:, 0] > a[-1, 0] - N]
        if len(w) < N * 0.9:
            out.append(f'   last {N}: only {len(w)} samples'); continue
        h = len(w) // 2
        for k, name, fmt in ((1, 'alpha', '%.5f'), (2, 'CL', '%.6f'), (3, 'CD[cnt]', '%.3f'), (4, 'CMy', '%.6f')):
            y = w[:, k]; s = np.polyfit(w[:, 0], y, 1)[0] * 1000
            out.append(f'   last {N} {name:8s} mean ' + fmt % y.mean() + ' std ' + fmt % y.std() + ' max-min ' + fmt % (y.max() - y.min())
                       + ' half-diff ' + fmt % (y[h:].mean() - y[:h].mean()) + ' slope/1000 ' + fmt % s)
    print('\n'.join(out))


if __name__ == '__main__':
    main()
