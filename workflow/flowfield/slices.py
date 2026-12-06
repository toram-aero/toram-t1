"""TORAM Aero - planar flow-field slices from SU2 restart files (nodes + fields only, no grid connectivity needed).
python3 slices.py <case dir> <label> <out.txt> <spec> ...   spec: Y:<y0>:<x0>:<x1>:<nx>:<nz>:<dz_below>:<dz_above>  (x-z plane)
                                                                 X:<x0>:<y0>:<y1>:<z0>:<z1>:<ny>:<nz>             (y-z plane)
Nodes in a thin slab around the plane are averaged in the cells of a uniform grid (slab half-thickness = 0.7 cell size);
empty cells are filled from filled neighbours for at most 2 passes, so solid interiors stay empty. Fields written:
Mach number (Y slices) and Mach + crossflow speed sqrt(v'^2+w'^2)/V_inf (X slices), quantised to 1 byte
(Mach 0-1.5, crossflow 0-0.5; 255 = empty), zlib-compressed, base64. For Y slices the vertical window is centred on the
median z of the slab nodes inside the chord (node clustering at the wall)."""
import sys, struct, zlib, base64, numpy as np, os, re
case, label, outf = sys.argv[1:4]; specs = sys.argv[4:]
fn = os.path.join(case, 'restart_flow.dat'); f = open(fn, 'rb'); hdr = struct.unpack('5i', f.read(20)); assert hdr[0] == 535532
nf, npnt = hdr[1], hdr[2]; names = [f.read(33).split(b'\0')[0].decode() for _ in range(nf)]
D = np.fromfile(f, dtype=np.float64, count=nf * npnt).reshape(npnt, nf); ix = {n: i for i, n in enumerate(names)}
x, y, z = D[:, ix['x']], np.abs(D[:, ix['y']]), D[:, ix['z']]
rho = D[:, ix['Density']]; u = D[:, ix['Momentum_x']] / rho; v = D[:, ix['Momentum_y']] / rho; w = D[:, ix['Momentum_z']] / rho
pres = D[:, ix['Pressure']]; mach = np.sqrt(u*u + v*v + w*w) / np.sqrt(1.4 * pres / rho)
aoa = float(re.search(r'AOA\s*=\s*([-0-9.eE+]+)', open(os.path.join(case, 'flow.meta')).read()).group(1))
V = 0.78 * np.sqrt(1.4 * 287.058 * 218.8); cross = np.sqrt(v**2 + (w - V*np.sin(np.radians(aoa)))**2) / V
print(label, 'points', npnt, 'alpha', aoa)
def grid(a, b, val, a0, a1, b0, b1, na, nb):
    ia = ((a - a0) / (a1 - a0) * na).astype(int); ib = ((b - b0) / (b1 - b0) * nb).astype(int)
    ok = (ia >= 0) & (ia < na) & (ib >= 0) & (ib < nb)
    S = np.zeros((nb, na)); C = np.zeros((nb, na)); np.add.at(S, (ib[ok], ia[ok]), val[ok]); np.add.at(C, (ib[ok], ia[ok]), 1)
    G = np.where(C > 0, S / np.maximum(C, 1), np.nan)
    for _ in range(2):
        Gp = np.pad(G, 1, constant_values=np.nan); nbs = np.stack([Gp[:-2, 1:-1], Gp[2:, 1:-1], Gp[1:-1, :-2], Gp[1:-1, 2:]])
        cnt = (~np.isnan(nbs)).sum(0); m = np.isnan(G) & (cnt >= 2); G[m] = np.nansum(nbs, 0)[m] / cnt[m]
    return G
def enc(G, vmax):
    q = np.where(np.isnan(G), 255, np.clip(np.round(G / vmax * 254), 0, 254)).astype(np.uint8)
    return base64.b64encode(zlib.compress(q.tobytes(), 9)).decode()
lines = []
for s in specs:
    t = s.split(':')
    if t[0] == 'Y':
        y0, x0, x1 = map(float, t[1:4]); nx, nz = int(t[4]), int(t[5]); dzb, dza = float(t[6]), float(t[7])
        h = (x1 - x0) / nx; sl = np.abs(y - y0) < 0.7 * h
        c0, c1 = x0 + 0.3 * (x1 - x0), x0 + 0.6 * (x1 - x0)
        zc = np.median(z[sl & (x > c0) & (x < c1) & (np.abs(z) < 6)])
        z0, z1 = zc - dzb, zc + dza
        G = grid(x[sl], z[sl], mach[sl], x0, x1, z0, z1, nx, nz)
        lines.append(f'{label}|Y{y0}|mach|{nx}|{nz}|{x0}|{x1}|{z0:.4f}|{z1:.4f}|1.5|' + enc(G, 1.5))
        print(s, 'slab nodes', sl.sum(), 'zc', round(zc, 3), 'empty %', round(100 * np.isnan(G).mean(), 1))
    else:
        x0, y0, y1, z0, z1 = map(float, t[1:6]); ny, nz = int(t[6]), int(t[7])
        h = (y1 - y0) / ny; sl = np.abs(x - x0) < max(0.7 * h, 0.05)
        for nm, val, vm in [('mach', mach, 1.5), ('cross', cross, 0.5)]:
            G = grid(y[sl], z[sl], val[sl], y0, y1, z0, z1, ny, nz)
            lines.append(f'{label}|X{x0}|{nm}|{ny}|{nz}|{y0}|{y1}|{z0}|{z1}|{vm}|' + enc(G, vm))
        print(s, 'slab nodes', sl.sum(), 'empty %', round(100 * np.isnan(G).mean(), 1))
open(outf, 'a').write('\n'.join(lines) + '\n')
