"""TORAM Aero - induced drag of the Euler solutions by a Trefftz-plane (crossflow kinetic energy) integral.
python3 trefftz.py <case dir> [x planes ...]      (run on TRUBA; reads <case>/restart_flow.dat, SU2 v8 binary restart)
Di = rho_inf/2 * integral over the plane x = const of (v'^2 + w'^2) dy dz, v' = v, w' = w - V_inf sin(alpha)
(small-perturbation crossflow form; streamwise perturbation u' neglected). Half model: CDi = Di_half / (q_inf * 56 m2),
equal to the full-aircraft coefficient with S = 112 m2. Several planes downstream of the trailing edge are evaluated;
numerical dissipation of the trailing vortex system on the unstructured grid makes the value decrease with distance,
so the trend is extrapolated back towards the trailing edge (see the report). Nodes in a slab |x - x_p| < dx are
projected onto the plane and averaged in the cells of a two-level Cartesian grid; empty cells are filled by
neighbour averaging (numpy only; scipy is not available in the TRUBA python module).
Free stream: Ma 0.78, p 23842 Pa, T 218.8 K (euler_cfg.py); alpha from the restart metadata file flow.meta."""
import sys, struct, numpy as np, os, re
case = sys.argv[1]; planes = [float(v) for v in sys.argv[2:]] or [25.0, 27.0, 30.0, 35.0, 45.0, 60.0]
fn = os.path.join(case, 'restart_flow.dat'); f = open(fn, 'rb')
hdr = struct.unpack('5i', f.read(20))
if hdr[0] == 535532:   # SU2 binary restart: 5 ints, field names (33 chars each), then point-major doubles
    nf, npnt = hdr[1], hdr[2]
    names = [f.read(33).split(b'\0')[0].decode() for _ in range(nf)]
    data = np.frombuffer(f.read(8 * nf * npnt), dtype=np.float64).reshape(npnt, nf)
else:                  # ASCII restart: header line of quoted names, then rows (point index first)
    f.close(); lines = open(fn).read().splitlines()
    names = [t.strip().strip('"') for t in re.split(r'[\t,]+', lines[0])][1:]
    data = np.array([[float(t) for t in re.split(r'[\t,\s]+', l.strip())[1:len(names)+1]] for l in lines[1:] if l and l[0].isdigit()])
    npnt, nf = data.shape
ix = {n: i for i, n in enumerate(names)}
print('fields:', names[:10], 'points:', npnt)
x, y, z = data[:, ix['x']], data[:, ix['y']], data[:, ix['z']]
rho = data[:, ix['Density']]
v = data[:, ix['Momentum_y']] / rho; w = data[:, ix['Momentum_z']] / rho
meta = open(os.path.join(case, 'flow.meta')).read()
aoa = float(re.search(r'AOA\s*=\s*([-0-9.eE+]+)', meta).group(1))
gam, R = 1.4, 287.058; p, T, M = 23842.0, 218.8, 0.78
rho_inf = p / (R * T); V = M * np.sqrt(gam * R * T); q = 0.5 * rho_inf * V**2
w_inf = V * np.sin(np.radians(aoa))
print(f'alpha {aoa:.4f} deg, rho_inf {rho_inf:.4f}, V {V:.2f}, q {q:.1f}')
def bin_fill(P, E, gy0, gz0, d, ny, nz):
    # cell average of the slab nodes; empty cells filled by repeated averaging of filled 4-neighbours (no scipy on TRUBA)
    iy = ((P[:, 0] - gy0) / d).astype(int); iz = ((P[:, 1] - gz0) / d).astype(int)
    ok = (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz)
    S = np.zeros((nz, ny)); C = np.zeros((nz, ny))
    np.add.at(S, (iz[ok], iy[ok]), E[ok]); np.add.at(C, (iz[ok], iy[ok]), 1)
    G = np.where(C > 0, S / np.maximum(C, 1), np.nan)
    for _ in range(2000):
        m = np.isnan(G)
        if not m.any(): break
        Gp = np.pad(G, 1, constant_values=np.nan)
        nb = np.stack([Gp[:-2, 1:-1], Gp[2:, 1:-1], Gp[1:-1, :-2], Gp[1:-1, 2:]])
        cnt = (~np.isnan(nb)).sum(0); sm = np.nansum(nb, 0)
        fill = m & (cnt > 0); G[fill] = sm[fill] / cnt[fill]
    return G, C
out = []
for xp in planes:
    rows = []
    for (ylo, yhi, zlo, zhi, d, dx) in [(0, 30, -12, 18, 0.04, 0.4), (0, 80, -60, 70, 0.4, 2.0)]:
        sel = (np.abs(x - xp) < dx) & (y >= 0) & (y <= yhi + 2) & (z >= zlo - 2) & (z <= zhi + 2)
        if sel.sum() < 100: rows.append(np.nan); continue
        P = np.c_[y[sel], z[sel]]; E = (v[sel]**2 + (w[sel] - w_inf)**2)
        ny, nz = int(round((yhi - ylo) / d)), int(round((zhi - zlo) / d))
        gy, gz = np.meshgrid(ylo + (np.arange(ny) + 0.5) * d, zlo + (np.arange(nz) + 0.5) * d)
        Ei, C = bin_fill(P, E, ylo, zlo, d, ny, nz)
        print(f'   x {xp} level d {d}: slab nodes {sel.sum()}, filled cells from data {100*(C>0).mean():.1f} %')
        if ylo == 0 and yhi == 80:   # outer level: exclude the inner window already integrated
            Ei[(gy < 30) & (gz > -12) & (gz < 18)] = 0.0
        rows.append(np.nansum(Ei) * d * d)
    Di = 0.5 * rho_inf * np.nansum(rows); cdi = Di / (q * 56.0)
    out.append((xp, rows[0], rows[1], cdi))
    print(f'x = {xp:6.1f} m: inner {rows[0]:.4e}, outer {rows[1]:.4e} m4/s2 -> CDi = {cdi*1e4:7.2f} counts')
with open(os.path.join(case, 'trefftz.csv'), 'w') as g:
    g.write('x_plane_m,int_inner,int_outer,CDi_counts\n')
    for r in out: g.write(f'{r[0]},{r[1]:.6e},{r[2]:.6e},{r[3]*1e4:.3f}\n')
