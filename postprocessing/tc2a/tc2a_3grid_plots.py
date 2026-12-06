"""TC-2a: coarse / medium / fine comparison (5 Dec 2026).
Sections: strip |y - eta b/2| < 0.035 m, sweep-corrected x/c, upper/lower split at local mid-thickness, 46 cosine bins.
medium: sections_medium_v2.txt (x/c bin centroids); coarse+fine: sections_cf_enc_v2.txt (coarse re-split with a wider window, ±0.06 x/c, because the coarse strip is sparse) (same bins, Cp per bin coded in
2 base64 chars, Cp = -1.5 + 2.5 q/4095, plotted at bin mid-points; '..' = empty bin). Forces: tc2a_gci.py values."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
ETA=[0.15,0.25,0.35,0.5,0.65,0.8,0.9,0.95]; B2=17.5; NB=46
M,g=0.78,1.4; cps=2/(g*M*M)*(((2+(g-1)*M*M)/(g+1))**(g/(g-1))-1)
ed=0.5*(1-np.cos(np.pi*np.arange(NB+1)/NB)); xm=0.5*(ed[1:]+ed[:-1])
E=open('sections_cf_enc_v2.txt').read(); L=NB*2*16
def dec(s):
    out={}
    for j in range(16):
        seg=s[j*NB*2:(j+1)*NB*2]; pts=[]
        for i in range(NB):
            t=seg[2*i:2*i+2]
            if t!='..': pts.append([xm[i],-1.5+2.5*(A.index(t[0])*64+A.index(t[1]))/4095])
        out[(j//2,'ul'[j%2])]=np.array(pts)
    return out
S={'coarse':dec(E[:L]),'fine':dec(E[L:2*L]),'medium':{}}
for ln in open('sections_medium_v2.txt'):
    k,v=ln.strip().split(':',1)
    if k[0]=='g': continue
    S['medium'][(int(k[0]),k[1])]=np.array([[float(a) for a in t.split(',')] for t in v.split()])/1000.
def clean(p,tol=0.15):
    keep=np.ones(len(p),bool)
    for i in range(len(p)):
        nb=[p[j,1] for j in (i-1,i+1) if 0<=j<len(p)]
        if p[i,0]>0.03 and all(abs(p[i,1]-q)>tol for q in nb): keep[i]=False
    return p[keep]
sty={'coarse':dict(c='C1',lw=1.0,ls='--'),'medium':dict(c='C0',lw=1.2,ls='-'),'fine':dict(c='k',lw=1.4,ls='-')}
lab={'coarse':'coarse 7.63M','medium':'medium 23.45M','fine':'fine 77.83M'}
fig,axs=plt.subplots(2,4,figsize=(15,7.4),sharex=True,sharey=True)
for i,(e,a) in enumerate(zip(ETA,axs.flat)):
    for gname in ['coarse','medium','fine']:
        for sf in 'ul':
            p=clean(S[gname][(i,sf)]); p=p[p[:,0]<0.975]  # TE closure bins dropped
            a.plot(p[:,0],p[:,1],label=lab[gname] if sf=='u' else None,**sty[gname])
    a.axhline(cps,c='0.4',ls=':',lw=.9); a.grid(alpha=.3); a.set_title(f'η = {e:g}',fontsize=9)
axs[0,0].invert_yaxis(); axs[0,0].set_ylim(1.0,-1.4)
axs[0,0].plot([],[],c='0.4',ls=':',label=f'Cp* = {cps:.3f}'); axs[0,0].legend(fontsize=7.5,loc='lower right')
for a in axs[1]: a.set_xlabel('x/c')
for a in axs[:,0]: a.set_ylabel('Cp')
fig.suptitle('TORAM-T1 WB, TC-2a (M 0.78, CL 0.5, Re 5×10⁶, SA, SU2 8.1.0): chordwise Cp, three grids\n'
             'α = 1.172° / 1.101° / 1.117° (coarse / medium / fine); upper and lower surfaces',fontsize=10)
fig.tight_layout(rect=[0,0,1,0.93]); fig.savefig('TC2a_3grid_Cp_sections.png',dpi=130)
# forces vs h
N=np.array([7.63e6,23.45e6,77.83e6]); h=(N/N[-1])**(-1/3)
F={'CD [counts]':[338.31,311.90,298.14],'α [deg]':[1.1715,1.1009,1.1171],'CMy':[-0.08181,-0.09193,-0.09126]}
fig,axs=plt.subplots(1,3,figsize=(14,4.2))
for a,(k,v) in zip(axs,F.items()):
    a.plot(h,v,'ko-'); a.set_xlabel('h / h_fine = (N_fine/N)^(1/3)'); a.set_ylabel(k); a.grid(alpha=.3); a.set_xlim(-0.1,2.4)
    for hi,vi,n in zip(h,v,['coarse','medium','fine']): a.annotate(n,(hi,vi),textcoords='offset points',xytext=(5,5),fontsize=8)
axs[0].plot([0],[285.7],'r*',ms=12,label='Richardson extrapolation 285.7 (p = 1.86)')
hh=np.linspace(0,1,20); p=1.86; axs[0].plot(hh,285.7+(298.14-285.7)*hh**p,'r--',lw=1)
axs[0].errorbar([1],[298.14],yerr=[0.0521*298.14],fmt='none',ecolor='r',capsize=4,label='GCI_fine 5.2%')
axs[0].legend(fontsize=8)
axs[1].set_title('oscillatory: GCI (Celik 2008) not applicable',fontsize=9); axs[2].set_title('oscillatory: GCI not applicable; slow drift',fontsize=9)
fig.suptitle('TC-2a grid convergence (mean of last 1000 stage-2 iterations)',fontsize=10)
fig.tight_layout(); fig.savefig('TC2a_3grid_forces.png',dpi=130)
