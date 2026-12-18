#!/usr/bin/env python3
"""TORAM-T1 post-processing on the cluster (numpy only): where does the near-field drag come from? (Euler and RANS)

Integrates the surface pressure of an SU2 surface_flow.vtu (raw appended, UInt64 headers, triangles) face by face,
reproduces the solver's force coefficients, and splits the axial force and the drag into regions of the wing-body
half or full model. Used for the diagnosis of the Euler near-field drag deficit (paper Section 7.3) and of the grid
dependence of the RANS drag (Section 7.4/7.5). For RANS surfaces the skin-friction vector (Skin_Friction_Coefficient,
wall shear / dynamic pressure) is integrated in the same way and reported separately.

Usage: python3 euler_force_breakdown.py <surface_flow.vtu> <forces_breakdown.dat> <label> <out_dir>

Method
  Face force  dF = -Cp_face * A_face (outward area vector), Cp_face = mean of its three vertices; C = sum dF / S_ref
  (S_ref read from forces_breakdown.dat: 56 m^2 half model, 112 m^2 full span; regions use |y|). Outward orientation is fixed by the sign of the face normal relative to the local
  body centre line, checked by the closure sums sum(A) (should be zero in x and z for a body closed except at the
  symmetry plane). Angle of attack from forces_breakdown.dat; CD = CX cos a + CZ sin a, CL = -CX sin a + CZ cos a.
  Regions (face centroid): wing = y >= 1.925 m (eta >= 0.11), split by local x/c of the v0.3.1 planform into
  x/c < 0.02 (leading edge), 0.02-0.10, 0.10-0.60, 0.60-1.0; body = y < 1.925 m, split in x into nose (< 5.5 m),
  forward cabin (5.5-13), fairing/wing-root zone (13-25), aft cabin (25-29.5) and tail cone (> 29.5).
  Spanwise: wing axial force and drag in 0.5 m strips.
Outputs in out_dir: breakdown_<label>.txt, spanwise_<label>.csv"""
import sys, os, re, numpy as np

B2, TANLE = 17.5, 0.5209
YROOT = 0.11 * B2


def read_vtu(path):
    raw = open(path, 'rb').read()
    k = raw.index(b'<AppendedData'); head = raw[:k].decode('latin1')
    base = raw.index(b'_', k) + 1
    arrays = {}
    for m in re.finditer(r'<DataArray type="(\w+)" Name="([^"]*)" NumberOfComponents= ?"(\d+)" offset="(\d+)"', head):
        typ, name, nc, off = m.group(1), m.group(2) or 'Points', int(m.group(3)), int(m.group(4))
        n = int(np.frombuffer(raw, np.uint64, 1, base + off)[0])
        dt = {'Float32': np.float32, 'Float64': np.float64, 'Int32': np.int32, 'Int64': np.int64, 'UInt8': np.uint8}[typ]
        a = np.frombuffer(raw, dt, n // np.dtype(dt).itemsize, base + off + 8)
        arrays[name] = a.reshape(-1, nc) if nc > 1 else a
    return arrays


def chord_xle(y):
    xle = 14.326 + TANLE * y
    xte = np.where(y <= 6.475, 21.3997, 21.3997 + (24.7264 - 21.3997) * (y - 6.475) / (17.5 - 6.475))
    return xle, xte - xle


def main():
    vtu, fb, label, od = sys.argv[1:5]
    os.makedirs(od, exist_ok=True)
    A = read_vtu(vtu)
    P = A['Points'].astype(float); cp = A['Pressure_Coefficient'].astype(float)
    off = A['offsets']; conn = A['connectivity']; types = A['types']
    out = [f'label {label}', f'file {vtu}', f'points {len(P)}, cells {len(off)}, cell types {sorted(set(types.tolist()))}']
    if not np.all(np.diff(np.r_[0, off]) == 3):
        out.append('WARNING: non-triangle cells present; only triangles are used')
    tri = conn.reshape(-1, 3) if np.all(np.diff(np.r_[0, off]) == 3) else None
    txt = open(fb).read()
    alpha = float(re.search(r'Angle of attack \(AoA\): ([-\d.eE+]+) deg', txt).group(1))
    SREF = float(re.search(r'reference area is ([-\d.eE+]+) m', txt).group(1))
    pf = {k: re.search(rf'Total {k}: *([-\d.eE+]+) *\| *Pressure \( *\d+%\): *([-\d.eE+]+) *\| *Friction \( *\d+%\): *([-\d.eE+]+)', txt) for k in ('CD',)}
    su2 = {k: float(re.search(rf'Total {k}: *([-\d.eE+]+)', txt).group(1)) for k in ('CL', 'CD', 'CFx', 'CFz', 'CMy')}
    p0, p1, p2 = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    Av = 0.5 * np.cross(p1 - p0, p2 - p0); C = (p0 + p1 + p2) / 3.0; cpf = cp[tri].mean(1)
    # outward orientation: compare with a reference direction from the local section centre (body: fuselage axis;
    # wing: the face's own local chord line point). Use the sign that makes the majority consistent, then the closure.
    s = np.sign(np.sum(Av[:, 2] * np.sign(C[:, 2] - np.median(C[:, 2]))))
    Av *= (1.0 if s >= 0 else -1.0)
    out.append(f'alpha {alpha:.6f} deg; closure sum(A) x {Av[:,0].sum():.4f} y {Av[:,1].sum():.4f} z {Av[:,2].sum():.4f} m^2 '
               f'(total area {np.linalg.norm(Av,axis=1).sum():.2f} m^2)')
    F = -cpf[:, None] * Av / SREF
    has_cf = 'Skin_Friction_Coefficient' in A
    if has_cf:
        cf = A['Skin_Friction_Coefficient'].astype(float); Ff = cf[tri].mean(1) * np.linalg.norm(Av, axis=1)[:, None] / SREF
    else:
        Ff = np.zeros_like(F)
    a = np.radians(alpha); ca, sa = np.cos(a), np.sin(a)
    cd_f = F[:, 0] * ca + F[:, 2] * sa; cl_f = -F[:, 0] * sa + F[:, 2] * ca
    cdv_f = Ff[:, 0] * ca + Ff[:, 2] * sa
    out.append(f'S_ref {SREF} m^2; face integration pressure: CX {F[:,0].sum():+.6f} CZ {F[:,2].sum():+.6f} CL {cl_f.sum():.6f} CD {cd_f.sum()*1e4:+.2f} counts')
    if has_cf:
        out.append(f'face integration friction: CD {cdv_f.sum()*1e4:+.2f} counts; pressure + friction {1e4*(cd_f.sum()+cdv_f.sum()):+.2f} counts')
    m_ = pf['CD']
    if m_: out.append(f'SU2 breakdown: CD total {1e4*float(m_.group(1)):.2f}, pressure {1e4*float(m_.group(2)):.2f}, friction {1e4*float(m_.group(3)):.2f} counts')
    out.append(f'SU2 (vertex dual areas): CFx {su2["CFx"]:+.6f} CFz {su2["CFz"]:+.6f} CL {su2["CL"]:.6f} CD {su2["CD"]*1e4:+.2f} counts')
    out.append('drag-axis contribution of the lift vector tilt: CL*sin(alpha) = %.2f counts' % (1e4 * su2['CL'] * sa))
    # regions
    y, x = np.abs(C[:, 1]), C[:, 0]
    wing = y >= YROOT
    xle, c = chord_xle(np.maximum(y, YROOT)); xc = (x - xle) / c
    reg = {}
    reg['wing x/c<0.02'] = wing & (xc < 0.02)
    reg['wing 0.02-0.10'] = wing & (xc >= 0.02) & (xc < 0.10)
    reg['wing 0.10-0.60'] = wing & (xc >= 0.10) & (xc < 0.60)
    reg['wing 0.60-1.00'] = wing & (xc >= 0.60)
    body = ~wing
    reg['body nose x<5.5'] = body & (x < 5.5)
    reg['body cabin 5.5-13'] = body & (x >= 5.5) & (x < 13)
    reg['body fairing/root 13-25'] = body & (x >= 13) & (x < 25)
    reg['body cabin 25-29.5'] = body & (x >= 25) & (x < 29.5)
    reg['body tail cone >29.5'] = body & (x >= 29.5)
    out.append('')
    out.append(f'{"region":28s} {"faces":>8s} {"area m2":>9s} {"CX cnt":>9s} {"CZ":>9s} {"CDp cnt":>9s} {"CDf cnt":>9s} {"sumAx m2":>9s}')
    tot = np.zeros(5)
    for k, m in reg.items():
        r = (m.sum(), np.linalg.norm(Av[m], axis=1).sum(), 1e4 * F[m, 0].sum(), F[m, 2].sum(), 1e4 * cd_f[m].sum(), 1e4 * cdv_f[m].sum(), Av[m, 0].sum())
        tot += np.array(r[2:7]); out.append(f'{k:28s} {r[0]:8d} {r[1]:9.2f} {r[2]:+9.2f} {r[3]:+9.5f} {r[4]:+9.2f} {r[5]:+9.2f} {r[6]:+9.4f}')
    out.append(f'{"sum":28s} {"":8s} {"":9s} {tot[0]:+9.2f} {tot[1]:+9.5f} {tot[2]:+9.2f} {tot[3]:+9.2f} {tot[4]:+9.4f}')
    # spanwise
    edges = np.arange(0.0, B2 + 0.5, 0.5)
    b = np.clip(np.digitize(y, edges) - 1, 0, len(edges) - 2)
    with open(os.path.join(od, f'spanwise_{label}.csv'), 'w') as f:
        f.write('label,y_lo,y_hi,cx_counts,cz,cd_counts,cx_le02_counts,cdf_counts\n')
        for i in range(len(edges) - 1):
            m = b == i; le = m & wing & (xc < 0.02)
            f.write(f'{label},{edges[i]:.1f},{edges[i+1]:.1f},{1e4*F[m,0].sum():.3f},{F[m,2].sum():.6f},{1e4*cd_f[m].sum():.3f},{1e4*F[le,0].sum():.3f},{1e4*cdv_f[m].sum():.3f}\n')
    open(os.path.join(od, f'breakdown_{label}.txt'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
