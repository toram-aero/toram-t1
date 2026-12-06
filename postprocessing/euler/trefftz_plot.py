"""Trefftz-plane induced drag of the three Euler solutions (output of trefftz.py on TRUBA, job 7147377, 6 Dec 2026).
Valid planes: downstream of the fuselage end (x = 40.5 m; fuselage length 40.5 m, foundation document section 45) and
with nodes in the inner slab (coarse/medium x = 60 m and all grids x = 80 m had an empty inner slab -> excluded).
Planes x < 40.5 m cut the fuselage: body crossflow and filled (non-fluid) cells contaminate them -> shown grey only."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
T={'coarse':{25:100.589,26:85.465,27:82.694,28:81.573,30:91.462,33:106.258,36:99.050,40:77.193,45:69.413,50:69.902},
   'medium':{25:99.967,26:84.550,27:82.024,28:80.948,30:90.905,33:106.369,36:98.765,40:76.200,45:69.872,50:68.715},
   'fine':{25:99.171,26:85.155,27:82.712,28:81.710,30:91.938,33:107.474,36:100.125,40:78.381,45:71.725,50:70.240,60:68.510}}
cdi_ell=0.5**2/(np.pi*35.0**2/112.0)*1e4; XF=40.5
fig,ax=plt.subplots(figsize=(8.5,4.6)); col={'coarse':'C1','medium':'C0','fine':'C3'}
for k,d in T.items():
    x=np.array(sorted(d)); y=np.array([d[i] for i in x]); v=x>XF
    ax.plot(x[~v],y[~v],'o:',c='0.6',ms=3); ax.plot(x[v],y[v],'o-',c=col[k],label=f'Euler {k}')
xf=np.array([45,50,60]); yf=np.array([T['fine'][i] for i in xf]); p=np.polyfit(xf,yf,1)
ax.plot([XF,60],np.polyval(p,[XF,60]),'--',c='C3',lw=1); e40=np.polyval(p,XF)
ax.axhline(cdi_ell,c='k',ls='--',lw=1,label=f'elliptic CL²/(πAR) = {cdi_ell:.1f}')
ax.axvline(XF,c='0.5',lw=.8); ax.text(XF+0.3,104,'fuselage end',fontsize=8,color='0.4')
ax.set_xlabel('Trefftz plane position x [m]'); ax.set_ylabel('CDi [counts]'); ax.grid(alpha=.3); ax.legend(fontsize=8)
ax.set_title(f'Euler, Ma 0.78, CL 0.5: crossflow-energy induced drag; fine-grid linear fit at x = {XF}: {e40:.1f} counts',fontsize=9)
fig.tight_layout(); fig.savefig('Euler_Trefftz_CDi.png',dpi=130)
print('fit slope',p[0],'value at 40.5',e40,'e (span efficiency) =',cdi_ell/e40)
