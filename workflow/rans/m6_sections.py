"""Extract surface Cp at the ONERA M6 measurement stations from an SU2 run (numpy only).
usage: python3 m6_sections.py <grid.su2> <surface_flow.csv> <out.csv>   (full-span grid, stations on y>0)"""
import sys, numpy as np
mesh, surf, out = sys.argv[1:4]
tri = []; inwall = False
with open(mesh) as f:
    for line in f:
        if line.startswith('MARKER_TAG'): inwall = line.split('=')[1].strip() == 'wall'; continue
        if inwall:
            if line.startswith('MARKER_ELEMS'): continue
            p = line.split()
            if len(p) == 4 and p[0] == '5': tri.append([int(p[1]), int(p[2]), int(p[3])])
            elif tri: inwall = False
tri = np.array(tri)
hdr = open(surf).readline().strip().split(',')
hdr = [h.strip().strip('"') for h in hdr]
d = np.genfromtxt(surf, delimiter=',', skip_header=1)
pid = d[:, hdr.index('PointID')].astype(int); X = d[:, [hdr.index('x'), hdr.index('y'), hdr.index('z')]]
cp = d[:, hdr.index('Pressure_Coefficient')]
loc = np.full(pid.max()+1, -1); loc[pid] = np.arange(len(pid)); T = loc[tri]
b = 1.1963; cr = 0.8059; ct = cr*0.562
rows = []
for k, eta in enumerate([0.2, 0.44, 0.65, 0.8, 0.9, 0.95], 1):
    y0 = eta*b; P = X[T]; V = cp[T]; dd = P[:, :, 1] - y0
    for t in np.where((dd.min(1) < 0) & (dd.max(1) > 0))[0]:
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if dd[t, i]*dd[t, j] < 0:
                s = dd[t, i]/(dd[t, i]-dd[t, j]); p = P[t, i]+s*(P[t, j]-P[t, i]); v = V[t, i]+s*(V[t, j]-V[t, i])
                xle = y0*np.tan(np.radians(30)); c = cr-(cr-ct)*eta
                rows.append((k, eta, (p[0]-xle)/c, p[2]/c, v))
np.savetxt(out, np.array(rows), delimiter=',', header='station,eta,x_c,z_c,cp', comments='', fmt='%.6g')
print('written', out, len(rows))
