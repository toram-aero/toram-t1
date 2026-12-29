import numpy as np, pandas as pd
def load(rundir, mesh=None):
    import re
    if mesh is None:
        mesh = [l.split('=')[1].strip() for l in open(rundir + '/run.cfg') if l.startswith('MESH_FILENAME')][0]
        if not mesh.startswith('/'): mesh = rundir + '/' + mesh
    tri = []; inwall = False; n = 0
    import os, lzma
    if not os.path.exists(mesh) and os.path.exists(rundir + '/wall.su2.xz'): mesh = rundir + '/wall.su2.xz'   # reduced archive (D053)
    opener = lzma.open if mesh.endswith('.xz') else open
    with opener(mesh, 'rt') as f:
        for line in f:
            if line.startswith('MARKER_TAG'): inwall = line.split('=')[1].strip() == 'wall'; continue
            if inwall:
                if line.startswith('MARKER_ELEMS'): continue
                if line.startswith('MARKER_TAG') or line.startswith('NMARK'): inwall = False; continue
                p = line.split()
                if len(p) == 4 and p[0] == '5': tri.append([int(p[1]), int(p[2]), int(p[3])])
                else: inwall = False
    tri = np.array(tri)
    if os.path.exists(rundir + '/surface_flow.csv'):
        s = pd.read_csv(rundir + '/surface_flow.csv'); s.columns = [c.strip().strip('"') for c in s.columns]
    else:   # reduced archive: PointID, x, y, z, Cp, Mach (6 significant digits), see results/organiser/twist_study_v03/README.md
        s = pd.read_csv(rundir + '/surface_cp.csv.xz').rename(columns={'Cp': 'Pressure_Coefficient'})
    ids = s['PointID'].values; idx = {g: i for i, g in enumerate(ids)}
    loc = np.vectorize(idx.get)(tri)
    return s[['x', 'y', 'z']].values, loc, s['Pressure_Coefficient'].values
def section(pts, tri, val, y0):
    P = pts[tri]; V = val[tri]; out = []
    d = P[:, :, 1] - y0
    for t in np.where((d.min(1) < 0) & (d.max(1) > 0))[0]:
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if d[t, i]*d[t, j] < 0:
                s = d[t, i]/(d[t, i]-d[t, j]); p = P[t, i] + s*(P[t, j]-P[t, i]); v = V[t, i] + s*(V[t, j]-V[t, i])
                out.append((p[0], p[2], v))
    return np.array(out)

def section_loops(pts, tri, val, y0):
    """ordered closed loops of the cut y=y0 through the wall triangulation: list of arrays (x, z, val)"""
    P = pts[tri]; V = val[tri]; d = P[:, :, 1] - y0
    node = {}; adj = {}
    for t in np.where((d.min(1) < 0) & (d.max(1) > 0))[0]:
        keys = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if d[t, i]*d[t, j] < 0:
                k = (min(tri[t, i], tri[t, j]), max(tri[t, i], tri[t, j]))
                if k not in node:
                    s = d[t, i]/(d[t, i]-d[t, j]); p = P[t, i] + s*(P[t, j]-P[t, i]); v = V[t, i] + s*(V[t, j]-V[t, i])
                    node[k] = (p[0], p[2], v)
                keys.append(k)
        if len(keys) == 2:
            adj.setdefault(keys[0], []).append(keys[1]); adj.setdefault(keys[1], []).append(keys[0])
    seen = set(); loops = []
    for start in adj:
        if start in seen: continue
        loop = [start]; seen.add(start); prev = None; cur = start
        while True:
            nxt = [n for n in adj[cur] if n != prev and n not in seen]
            if not nxt: break
            prev, cur = cur, nxt[0]; loop.append(cur); seen.add(cur)
        loops.append(np.array([node[k] for k in loop]))
    return loops
