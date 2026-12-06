import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
from slicer import load, section
runs = sys.argv[1:]  # dir:label
exp = {}; cur = None
for line in open(__import__('os').environ.get('M6_EXP','case_2308.dat')):
    if line.startswith('ZONE'): cur = int(line.split('Section')[1].split(',')[0].split('"')[0]); exp[cur] = []
    elif cur and line.strip() and line.strip()[0] in '-0123456789': exp[cur].append([float(v) for v in line.split()])
etas = {1: .2, 2: .44, 3: .65, 4: .8, 5: .9, 6: .95, 7: .99}
b = 1.1963; cr, ct = 0.8059, 0.8059*0.562
fig, axs = plt.subplots(2, 3, figsize=(15, 8)); axs = axs.ravel()
data = [(r.split(':')[1], load(r.split(':')[0])) for r in runs]
stats = []
for ax, k in zip(axs, [1, 2, 3, 4, 5, 6]):
    y0 = etas[k]*b; xle = y0*np.tan(np.radians(30)); c = cr - (cr-ct)*etas[k]
    e = np.array(exp[k]); ax.plot(e[:, 2], -e[:, 4], 'ko', ms=4, mfc='none', label='Exp. (Schmitt & Charpin 1979)')
    for lab, (p, t, cp) in data:
        s = section(p, t, cp, y0); xc = (s[:, 0]-xle)/c
        up = s[:, 1] >= np.interp(xc, *zip(*sorted(zip(xc, s[:, 1]))))*0  # split by z sign relative to camber~0 (symmetric section)
        o = np.argsort(xc); ax.plot(xc[o][s[o, 1] >= 0], -s[o, 2][s[o, 1] >= 0], '-', lw=1, label=lab+' upper')
        ax.plot(xc[o][s[o, 1] < 0], -s[o, 2][s[o, 1] < 0], '--', lw=1, label=lab+' lower')
    ax.set_title(f'y/b = {etas[k]}'); ax.set_xlabel('x/c'); ax.set_ylabel('-Cp'); ax.grid(alpha=.3)
axs[0].legend(fontsize=7)
fig.suptitle('ONERA M6, M 0.8395, α 3.06°: SU2 Euler on gmsh tetrahedral meshes vs experiment'); fig.tight_layout(); fig.savefig('M6_validation.png', dpi=110)
