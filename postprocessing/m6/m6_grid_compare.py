"""ONERA M6 RANS (SU2 8.1.0, SA) on two grids vs Schmitt & Charpin (1979) test 2308: Cp at six stations,
convergence histories, integrated coefficients. Inputs: sections_binned*.txt, history_reduced*.txt."""
import numpy as np, matplotlib, json
matplotlib.use('Agg'); import matplotlib.pyplot as plt
exp = {}; cur = None
for line in open(__import__('os').environ.get('M6_EXP','case_2308.dat')):
    if line.startswith('ZONE'): cur = int(line.split('Section')[1].split(',')[0].split('"')[0]); exp[cur] = []
    elif cur and line.strip() and line.strip()[0] in '-0123456789': exp[cur].append([float(v) for v in line.split()])
etas = {1: .2, 2: .44, 3: .65, 4: .8, 5: .9, 6: .95}
def load(fn):
    d = {}
    for ln in open(fn):
        k, v = ln.strip().split(':'); d[(int(k[0]), k[1])] = np.array([[float(s) for s in p.split(',')] for p in v.split()])/1000
    return d
G = [('coarse, 3.96M cells', load('sections_binned.txt'), 'C1', ':'), ('medium, 12.16M cells', load('sections_binned_medium.txt'), 'C2', '--'),
     ('fine, 38.35M cells', load('sections_binned_fine.txt'), 'C0', '-')]
fig, axs = plt.subplots(2, 3, figsize=(15, 8.4)); axs = axs.ravel(); stats = {}
for ax, k in zip(axs, range(1, 7)):
    e = np.array(exp[k]); xe, ze, cpe = e[:, 2], e[:, 3], e[:, 4]
    ax.plot(xe, -cpe, 'ko', ms=4.5, mfc='none', label='Exp. test 2308')
    for lab, d, c, ls in G:
        for side in 'ul': a = d[(k, side)]; ax.plot(a[:, 0], -a[:, 1], ls, c=c, lw=1.3, label=lab if side == 'u' else None)
        dd = [np.interp(x, d[(k, 'u' if z >= 0 else 'l')][:, 0], d[(k, 'u' if z >= 0 else 'l')][:, 1]) - cp for x, z, cp in zip(xe, ze, cpe)]
        stats.setdefault(lab, {})[etas[k]] = round(float(np.sqrt(np.mean(np.square(dd)))), 3)
    ax.set_title(f'η = {etas[k]}   RMS ΔCp  C {stats[G[0][0]][etas[k]]:.3f} / M {stats[G[1][0]][etas[k]]:.3f} / F {stats[G[2][0]][etas[k]]:.3f}', fontsize=9.5)
    ax.set_xlabel('x/c'); ax.set_ylabel('−Cp'); ax.grid(alpha=.3); ax.set_xlim(-0.02, 1.02)
axs[0].legend(fontsize=8)
fig.suptitle('ONERA M6, M 0.8395, α 3.06°, Re 11.72×10⁶ — SU2 8.1.0 RANS (SA) on TRUBA: three grids vs experiment', fontsize=11)
fig.tight_layout(); fig.savefig('M6_RANS_Cp_grids_vs_exp.png', dpi=130)
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
for fn, lab, c in (('history_reduced.txt', 'coarse', 'C1'), ('history_reduced_medium.txt', 'medium', 'C2'), ('history_reduced_fine.txt', 'fine', 'C0')):
    h = np.loadtxt(fn); it = np.where(h[:, 0] == 1, h[:, 1], 500+h[:, 1])
    ax[0].plot(it, h[:, 2], c=c, label=f'{lab} rms ρ'); ax[1].plot(it, h[:, 4], c=c, label=lab); ax[2].plot(it, h[:, 5]*1e4, c=c, label=lab)
ax[0].set_ylabel('log10 rms ρ'); ax[1].set_ylabel('CL'); ax[1].set_ylim(0.25, 0.30); ax[2].set_ylabel('CD [counts]'); ax[2].set_ylim(185, 280)
for a in ax: a.axvline(500, c='k', ls='--', lw=.8); a.grid(alpha=.3); a.legend(fontsize=8); a.set_xlabel('iteration (stage 1 + stage 2)')
ax[0].text(520, -3.2, 'stage 2 (MUSCL)', fontsize=8)
fig.tight_layout(); fig.savefig('M6_RANS_convergence_grids.png', dpi=130)
json.dump(stats, open('m6_rms_dcp_grids.json', 'w'), indent=1); print(json.dumps(stats, indent=1))
