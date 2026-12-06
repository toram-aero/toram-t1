"""TORAM-T1 v0.3.1 WB, Euler (SU2 8.1.0, JST) at TC-2a conditions (Ma 0.78, fixed CL 0.5): three tetrahedral half-model grids
(1.58M / 5.16M / 17.19M tets), compared with the TC-2a RANS-SA fine-grid solution (77.83M cells). 6 Dec 2026.
Sections: same extraction as tc2a_3grid_plots.py (strip |y - eta b/2| < 0.035 m, sweep-corrected x/c, mid-thickness split,
46 cosine bins); Euler data euler_sections_enc.txt (coarse/medium/fine, Cp = -1.5 + 2.5 q/4095); RANS from
../tc2a/sections_cf_enc_v2.txt (fine part). Forces: last iterate of each converged run (rho residual 1e-10 / 1e-9.9 / 1e-9.9)."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
ETA=[0.15,0.25,0.35,0.5,0.65,0.8,0.9,0.95]; NB=46; L=NB*2*16
M,g=0.78,1.4; cps=2/(g*M*M)*(((2+(g-1)*M*M)/(g+1))**(g/(g-1))-1)
ed=0.5*(1-np.cos(np.pi*np.arange(NB+1)/NB)); xm=0.5*(ed[1:]+ed[:-1])
def dec(s):
    out={}
    for j in range(16):
        seg=s[j*NB*2:(j+1)*NB*2]; pts=[[xm[i],-1.5+2.5*(A.index(seg[2*i])*64+A.index(seg[2*i+1]))/4095] for i in range(NB) if seg[2*i:2*i+2]!='..']
        out[(j//2,'ul'[j%2])]=np.array(pts)
    return out
def clean(p,tol=0.15):
    keep=np.ones(len(p),bool)
    for i in range(len(p)):
        nb=[p[j,1] for j in (i-1,i+1) if 0<=j<len(p)]
        if p[i,0]>0.03 and all(abs(p[i,1]-q)>tol for q in nb): keep[i]=False
    p=p[keep]; return p[p[:,0]<0.975]
E=open('euler_sections_enc.txt').read(); R=open('../tc2a/sections_cf_enc_v2.txt').read()
S={'Euler coarse':dec(E[:L]),'Euler medium':dec(E[L:2*L]),'Euler fine':dec(E[2*L:3*L]),'RANS-SA fine (TC-2a)':dec(R[L:2*L])}
sty={'Euler coarse':dict(c='C1',ls='--',lw=1),'Euler medium':dict(c='C0',ls='-',lw=1.1),'Euler fine':dict(c='C3',ls='-',lw=1.5),'RANS-SA fine (TC-2a)':dict(c='k',ls='-',lw=1.3)}
fig,axs=plt.subplots(2,4,figsize=(15,7.4),sharex=True,sharey=True)
for i,(e,a) in enumerate(zip(ETA,axs.flat)):
    for k,d in S.items():
        for sf in 'ul':
            p=clean(d[(i,sf)]); a.plot(p[:,0],p[:,1],label=k if sf=='u' else None,**sty[k])
    a.axhline(cps,c='0.5',ls=':',lw=.9); a.grid(alpha=.3); a.set_title(f'η = {e:g}',fontsize=9)
axs[0,0].invert_yaxis(); axs[0,0].set_ylim(1.0,-1.6); axs[0,0].legend(fontsize=7,loc='lower right')
for a in axs[1]: a.set_xlabel('x/c')
for a in axs[:,0]: a.set_ylabel('Cp')
fig.suptitle('TORAM-T1 WB, Ma 0.78, CL 0.500: Euler (three grids) vs RANS-SA (TC-2a, Re 5×10⁶, fine grid)\n'
             'α: Euler 0.799° / 0.768° / 0.726° (coarse/medium/fine), RANS 1.117°',fontsize=10)
fig.tight_layout(rect=[0,0,1,0.93]); fig.savefig('Euler_vs_RANS_Cp_sections.png',dpi=130)
# forces vs grid size
N=np.array([1.579209e6,5.164168e6,17.191923e6]); h=(N/N[-1])**(-1/3)
F={'CD [counts]':[5.98,18.67,31.43],'α [deg]':[0.7992,0.7677,0.7259],'CMy':[-0.1207,-0.1203,-0.1208]}
fig,axs=plt.subplots(1,3,figsize=(14,4.2))
for a,(k,v) in zip(axs,F.items()):
    a.plot(h,v,'ko-'); a.set_xlabel('h / h_fine = (N_fine/N)^(1/3)'); a.set_ylabel(k); a.grid(alpha=.3); a.set_xlim(-0.1,3.5)
    for hi,vi,n in zip(h,v,['coarse','medium','fine']): a.annotate(n,(hi,vi),textcoords='offset points',xytext=(5,5),fontsize=8)
AR=35.0**2/112.0; cdi=0.5**2/(np.pi*AR)*1e4
axs[0].axhline(cdi,c='r',ls='--',lw=1,label=f'elliptic induced drag CL²/(πAR) = {cdi:.0f} counts (AR = {AR:.2f})')
axs[0].legend(fontsize=8,loc='center right'); axs[0].set_ylim(0,90)
axs[0].set_title('not grid-converged: below the induced-drag lower bound',fontsize=9)
fig.suptitle('Euler, TORAM-T1 WB half model, Ma 0.78, CL 0.5: integrated quantities vs grid size',fontsize=10)
fig.tight_layout(); fig.savefig('Euler_forces_vs_grid.png',dpi=130)
print('AR',AR,'CDi',cdi)
