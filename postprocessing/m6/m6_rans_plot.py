"""ONERA M6 RANS (SU2 8.1.0, SA, TRUBA) vs Schmitt & Charpin (1979) test 2308.
Inputs: sections_binned.txt (Cp at the six stations from m6_sections.py, bin-averaged in sqrt(x/c), 40 bins/side),
history_reduced.txt (every 50th iteration of history_stage1.csv / history.csv)."""
import numpy as np, matplotlib, sys, json
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[2]/'validation'/'onera_m6'))
exp = {}; cur = None
for line in open(__import__('os').environ.get('M6_EXP','case_2308.dat')):
    if line.startswith('ZONE'): cur = int(line.split('Section')[1].split(',')[0].split('"')[0]); exp[cur] = []
    elif cur and line.strip() and line.strip()[0] in '-0123456789': exp[cur].append([float(v) for v in line.split()])
etas = {1: .2, 2: .44, 3: .65, 4: .8, 5: .9, 6: .95}
cfd = {}
for ln in open('sections_binned.txt'):
    k, v = ln.strip().split(':'); a = np.array([[float(s) for s in p.split(',')] for p in v.split()])/1000
    cfd[(int(k[0]), k[1])] = a
# optional: Euler coarse result from the project cloud workspace
eul = None
try:
    from slicer import load, section
    eul = load(str(__import__('pathlib').Path(__file__).resolve().parents[2]/'validation'/'onera_m6'/'m6c'))
except Exception as e: print('Euler overlay skipped:', e)
b = 1.1963; cr, ct = 0.8059, 0.8059*0.562
fig, axs = plt.subplots(2, 3, figsize=(15, 8.4)); axs = axs.ravel(); stats = {}
for ax, k in zip(axs, range(1, 7)):
    e = np.array(exp[k]); xe, cpe, ze = e[:, 2], e[:, 4], e[:, 3]
    ax.plot(xe, -cpe, 'ko', ms=4.5, mfc='none', label='Exp. test 2308')
    if eul is not None:
        p, t, cp = eul; y0 = etas[k]*b; xle = y0*np.tan(np.radians(30)); c = cr-(cr-ct)*etas[k]
        s = section(p, t, cp, y0); xc = (s[:, 0]-xle)/c; o = np.argsort(xc)
        for m in (s[o, 1] >= 0, s[o, 1] < 0): ax.plot(xc[o][m], -s[o, 2][m], ':', c='0.55', lw=1)
        ax.plot([], [], ':', c='0.55', label='Euler, coarse tet (cloud)')
    u, l = cfd[(k, 'u')], cfd[(k, 'l')]
    ax.plot(u[:, 0], -u[:, 1], '-', c='C0', lw=1.4, label='RANS SA upper')
    ax.plot(l[:, 0], -l[:, 1], '-', c='C3', lw=1.4, label='RANS SA lower')
    # deviation at the taps (upper: z>0, lower: z<0)
    d = []
    for xx, zz, cc in zip(xe, ze, cpe):
        a = u if zz >= 0 else l
        if a[0, 0] <= xx <= a[-1, 0]: d.append(np.interp(xx, a[:, 0], a[:, 1]) - cc)
    d = np.array(d); stats[etas[k]] = dict(rms_dCp=float(np.sqrt((d**2).mean())), n_taps=int(len(d)))
    ax.set_title(f'η = {etas[k]}   (RMS ΔCp = {stats[etas[k]]["rms_dCp"]:.3f})', fontsize=10)
    ax.set_xlabel('x/c'); ax.set_ylabel('−Cp'); ax.grid(alpha=.3); ax.set_xlim(-0.02, 1.02)
axs[0].legend(fontsize=7.5)
fig.suptitle('ONERA M6, M 0.8395, α 3.06°, Re 11.72×10⁶ — SU2 8.1.0 RANS (SA) on TRUBA, coarse hybrid grid (3.96M cells)', fontsize=11)
fig.tight_layout(); fig.savefig('M6_RANS_Cp_vs_exp.png', dpi=130)
# convergence
h = np.loadtxt('history_reduced.txt'); s1, s2 = h[h[:, 0] == 1], h[h[:, 0] == 2]
it = np.r_[s1[:, 1], 500+s2[:, 1]]; hh = np.vstack([s1, s2])
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
ax[0].plot(it, hh[:, 2], label='rms ρ'); ax[0].plot(it, hh[:, 3], label='rms ν̃'); ax[0].axvline(500, c='k', ls='--', lw=.8)
ax[0].set_ylabel('log10 residual'); ax[0].legend(); ax[0].text(510, ax[0].get_ylim()[1]-.3, 'stage 2 (MUSCL)', fontsize=8)
ax[1].plot(it, hh[:, 4]); ax[1].set_ylabel('CL'); ax[1].set_ylim(0.25, 0.30)
ax[2].plot(it, hh[:, 5]*1e4); ax[2].set_ylabel('CD [counts]'); ax[2].set_ylim(200, 300)
for a in ax: a.set_xlabel('iteration (stage 1 + stage 2)'); a.grid(alpha=.3); a.axvline(500, c='k', ls='--', lw=.8)
fig.tight_layout(); fig.savefig('M6_RANS_convergence.png', dpi=130)
last = s2[-1]; ref = s2[s2[:, 1] == 2050][0]
out = dict(final_iter_stage2=int(last[1]), CL=last[4], CD=last[5], CMy=last[6],
           dCL_last_1000=abs(last[4]-ref[4]), dCD_counts_last_1000=abs(last[5]-ref[5])*1e4, rms_rho=last[2], stations=stats)
json.dump(out, open('m6_rans_summary.json', 'w'), indent=1); print(json.dumps(out, indent=1))
