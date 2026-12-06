"""Check an SU2 grid: element volumes, total volume vs. expected, duplicate faces (unmatched internal faces)."""
import numpy as np, sys
f = open(sys.argv[1]); exp = float(sys.argv[2]) if len(sys.argv) > 2 else None
assert f.readline().startswith('NDIME'); ne = int(f.readline().split('=')[1])
E = [list(map(int, f.readline().split())) for _ in range(ne)]
npo = int(f.readline().split('=')[1]); X = np.loadtxt(f, max_rows=npo)[:, :3]
def tv(a, b, c, d): return np.einsum('ij,ij->i', b-a, np.cross(c-a, d-a))/6
pr = np.array([e[1:7] for e in E if e[0] == 13]); te = np.array([e[1:5] for e in E if e[0] == 10])
vt = tv(X[te[:, 0]], X[te[:, 1]], X[te[:, 2]], X[te[:, 3]]) if len(te) else np.zeros(0)
P = X[pr]
vp = (tv(P[:, 0], P[:, 1], P[:, 2], P[:, 3]) + tv(P[:, 1], P[:, 2], P[:, 3], P[:, 4]) + tv(P[:, 2], P[:, 3], P[:, 4], P[:, 5]))
print('prisms', len(pr), 'vol sum', vp.sum(), 'neg', (vp < 0).sum(), 'pos', (vp > 0).sum())
print('tets', len(te), 'vol sum', abs(vt).sum(), 'neg', (vt < 0).sum())
print('total |V|', abs(vp).sum() + abs(vt).sum(), 'expected', exp)
# face matching: every interior face must appear exactly twice
faces = {}
def add(k): faces[k] = faces.get(k, 0) + 1
for t in te:
    for c in ((0,1,2),(0,1,3),(0,2,3),(1,2,3)): add(tuple(sorted(t[list(c)])))
for p in pr:
    add(tuple(sorted(p[[0,1,2]]))); add(tuple(sorted(p[[3,4,5]])))
    for (i, j) in ((0,1),(1,2),(2,0)): add(tuple(sorted([p[i], p[j], p[j+3], p[i+3]])))
cnt = np.bincount(list(faces.values())); print('face multiplicity histogram', cnt)
