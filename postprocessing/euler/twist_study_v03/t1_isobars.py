import numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.tri as mtri
from slicer import load
runs = [r.split(':') for r in sys.argv[1:]]
fig, axs = plt.subplots(1, len(runs), figsize=(6*len(runs), 6.5))
for ax, (d, lab) in zip(np.atleast_1d(axs), runs):
    p, t, cp = load(d)
    nz = np.cross(p[t[:, 1]]-p[t[:, 0]], p[t[:, 2]]-p[t[:, 0]])[:, 2]
    zc = p[t].mean(1)[:, 2]; yc = p[t].mean(1)[:, 1]
    keep = (nz > 0) & (yc > 1.4) if True else None
    # orientation of SU2/gmsh boundary faces is not guaranteed; choose the set whose centroids are higher
    up = t[keep] if zc[keep].mean() > zc[~keep & (yc > 1.4)].mean() else t[~keep & (yc > 1.4)]
    tr = mtri.Triangulation(p[:, 1], p[:, 0], up)
    lv = np.linspace(-1.3, 0.6, 39)
    cs = ax.tricontourf(tr, cp, levels=lv, cmap='RdBu')
    ax.tricontour(tr, cp, levels=[-0.435], colors='k', linewidths=1.2)   # sonic Cp* at M 0.78
    ax.set_aspect('equal'); ax.invert_yaxis(); ax.set_xlabel('y [m]'); ax.set_ylabel('x [m]'); ax.set_title(f'{lab}: upper-surface Cp (black: Cp* = -0.435)')
fig.colorbar(cs, ax=axs, shrink=0.7, label='Cp'); fig.savefig('T1_v03_isobars.png', dpi=110)
