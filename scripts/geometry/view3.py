import trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
m = trimesh.load(sys.argv[1]); out = sys.argv[2]
from matplotlib.collections import PolyCollection
fig, ax = plt.subplots(3, 1, figsize=(11, 13))
for a, (i, j, t) in zip(ax, [(0, 1, 'Top (x-y)'), (0, 2, 'Side (x-z)'), (1, 2, 'Front (y-z)')]):
    tri = m.vertices[m.faces][:, :, [i, j]]
    a.add_collection(PolyCollection(tri, facecolor='#9db4c8', edgecolor='none', alpha=0.25))
    sec = m.section_multiplane if False else None
    a.autoscale(); a.set_aspect('equal'); a.set_title(t); a.grid(alpha=.3)
fig.suptitle('TORAM-T1 v0.3 (W3) — WBT'); fig.tight_layout(); fig.savefig(out, dpi=110)
