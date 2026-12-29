"""Upper-surface Cp of the twist options with the sonic line (paper Figure 7).

Usage (from a folder holding the case folders, e.g. results/organiser/twist_study_v03/):
    python t1_isobars.py "t1W3:Linear 3° (adopted)" "t1W45:Linear 4.5°" "t1W3K2:Piecewise (2° to kink)"
Writes T1_v03_isobars.png (7.2 in wide, page width).

The sonic line is the isentropic level Cp* for M = 0.78 (gamma = 1.4): Cp* = -0.494.
Earlier versions drew the fixed level -0.435, which is Cp* at M = 0.80 (local Mach 0.97 at M = 0.78); see D052, D053.
The grey strip marks the fuselage side (y < 1.6 m); only wing triangles (y > 1.4 m) are plotted.
"""
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib.lines import Line2D
from slicer import load

GAMMA, MACH = 1.4, 0.78
CPS = 2/(GAMMA*MACH**2)*(((2+(GAMMA-1)*MACH**2)/(GAMMA+1))**(GAMMA/(GAMMA-1)) - 1)

runs = [r.split(':', 1) for r in sys.argv[1:]]
plt.rcParams.update({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'legend.fontsize': 8,
                     'xtick.labelsize': 7, 'ytick.labelsize': 7, 'axes.titlelocation': 'left',
                     'savefig.dpi': 400, 'savefig.bbox': 'tight'})
fig, axs = plt.subplots(1, len(runs), figsize=(7.2, 2.5), sharey=True, layout='constrained')
axs = np.atleast_1d(axs)
lv = np.linspace(-1.3, 0.4, 35)
for ax, (d, lab) in zip(axs, runs):
    p, t, cp = load(d)
    nz = np.cross(p[t[:, 1]]-p[t[:, 0]], p[t[:, 2]]-p[t[:, 0]])[:, 2]
    zc = p[t].mean(1)[:, 2]; yc = p[t].mean(1)[:, 1]
    keep = (nz > 0) & (yc > 1.4)
    # orientation of SU2/gmsh boundary faces is not guaranteed; choose the set whose centroids are higher
    up = t[keep] if zc[keep].mean() > zc[~keep & (yc > 1.4)].mean() else t[~keep & (yc > 1.4)]
    tr = mtri.Triangulation(p[:, 1], p[:, 0], up)
    cs = ax.tricontourf(tr, np.clip(cp, lv[0], lv[-1]), levels=lv, cmap='RdBu')
    # linestyles='solid': matplotlib draws negative single-colour contour levels dashed by default
    ax.tricontour(tr, cp, levels=[CPS], colors='k', linewidths=1.0, linestyles='solid')
    ax.axvspan(0, 1.6, color='0.8', zorder=3)
    ax.set_xlim(0, 18); ax.set_ylim(25.5, 14); ax.set_aspect('equal')
    ax.set_title(lab); ax.set_xlabel('y [m]')
axs[0].set_ylabel('x [m]')
axs[0].legend(handles=[Line2D([], [], color='k', lw=1.0, label=f'sonic line, $C_p^*$ = {CPS:.3f}'.replace('-', '\u2212'))],
              loc='upper right', frameon=True, framealpha=0.9, edgecolor='none')
cb = fig.colorbar(cs, ax=axs, shrink=0.9, ticks=[0.4, 0.2, 0, -0.2, -0.4, -0.6, -0.8, -1.0, -1.2])
cb.set_label('$C_p$ (upper surface)'); cb.ax.invert_yaxis()
fig.savefig('T1_v03_isobars.png')
print(f'Cp* = {CPS:.4f}')
