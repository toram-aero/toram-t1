#!/usr/bin/env python3
"""Grid convergence index after Celik et al. (2008), J. Fluids Eng. 130, 078001 (Fs = 1.25, h = N^(-1/3) for 3-D grids).
Usage: python gci.py N1 N2 N3 f1 f2 f3     (1 = finest grid; N = number of cells)
Example (TORAM-T1 TC-2a drag, counts): python gci.py 77.83e6 23.45e6 7.63e6 298.14 311.90 338.31"""
import sys, math

def gci(N, f, Fs=1.25):
    h = [n ** (-1 / 3) for n in N]
    r21, r32 = h[1] / h[0], h[2] / h[1]
    e21, e32 = f[1] - f[0], f[2] - f[1]
    if e21 == 0 or e32 == 0:
        return {"status": "zero difference between grids; GCI not defined"}
    R = e21 / e32
    if R < 0:
        return {"status": "oscillatory convergence; GCI formula not applicable", "r21": r21, "r32": r32, "R": R}
    if R > 1:
        return {"status": "monotonic divergence; GCI not defined", "r21": r21, "r32": r32, "R": R}
    s = math.copysign(1, e32 / e21); p = 1.0
    for _ in range(500):
        p = abs(math.log(abs(e32 / e21)) + math.log((r21 ** p - s) / (r32 ** p - s))) / math.log(r21)
    fext = (r21 ** p * f[0] - f[1]) / (r21 ** p - 1)
    ea = abs((f[0] - f[1]) / f[0])
    return {"status": "monotonic convergence", "r21": r21, "r32": r32, "p": p, "f_extrapolated": fext,
            "e_a21": ea, "gci_fine": Fs * ea / (r21 ** p - 1)}

if __name__ == "__main__":
    a = [float(x) for x in sys.argv[1:7]]
    for k, v in gci(a[:3], a[3:]).items():
        print(f"{k:16s} {v:.6g}" if isinstance(v, float) else f"{k:16s} {v}")
