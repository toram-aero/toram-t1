"""TC-2a (Re 5e6) vs TC-2b (Re 21.95e6), RANS-SA fine grids, Ma 0.78, CL 0.5: chordwise Cp and grid convergence. 6 Dec 2026.
Sections: identical extraction (strip |y - eta b/2| < 0.035 m, sweep-corrected x/c, mid-thickness split, 46 cosine bins);
TC-2a fine from ../tc2a/sections_cf_enc_v2.txt, TC-2b fine from sections_tc2b_fine_enc.txt (browser parse of
TC2b-fine/surface_flow.csv). Forces: tc2a_gci.py / tc2b_gci.py (means of the last 1000 stage-2 iterations)."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
ETA=[0.15,0.25,0.35,0.5,0.65,0.8,0.9,0.95]; NB=46; L=NB*2*16
M,g=0.78,1.4; cps=2/(g*M*M)*(((2+(g-1)*M*M)/(g+1))**(g/(g-1))-1)
ed=0.5*(1-np.cos(np.pi*np.arange(NB+1)/NB)); xm=0.5*(ed[1:]+ed[:-1])
def dec(s):
    out={}
    for j in range(16):
        seg=s[j*NB*2:(j+1)*NB*2]; out[(j//2,'ul'[j%2])]=np.array([[xm[i],-1.5+2.5*(A.index(seg[2*i])*64+A.index(seg[2*i+1]))/4095] for i in range(NB) if seg[2*i:2*i+2]!='..'])
    return out
def clean(p,tol=0.15):
    keep=np.ones(len(p),bool)
    for i in range(len(p)):
        nb=[p[j,1] for j in (i-1,i+1) if 0<=j<len(p)]
        if p[i,0]>0.03 and all(abs(p[i,1]-q)>tol for q in nb): keep[i]=False
    p=p[keep]; return p[p[:,0]<0.975]
S={'TC-2a, Re 5×10⁶ (α 1.117°)':dec(open('../tc2a/sections_cf_enc_v2.txt').read()[L:2*L]),
   'TC-2b, Re 21.95×10⁶ (α 1.014°)':dec(open('sections_tc2b_fine_enc.txt').read())}
sty=[dict(c='C0',lw=1.3),dict(c='C3',lw=1.3,ls='--')]
fig,axs=plt.subplots(2,4,figsize=(15,7.4),sharex=True,sharey=True)
for i,(e,a) in enumerate(zip(ETA,axs.flat)):
    for (k,d),st in zip(S.items(),sty):
        for sf in 'ul':
            p=clean(d[(i,sf)]); a.plot(p[:,0],p[:,1],label=k if sf=='u' else None,**st)
    a.axhline(cps,c='0.5',ls=':',lw=.9); a.grid(alpha=.3); a.set_title(f'η = {e:g}',fontsize=9)
axs[0,0].invert_yaxis(); axs[0,0].set_ylim(1.0,-1.4); axs[0,0].legend(fontsize=7.5,loc='lower right')
for a in axs[1]: a.set_xlabel('x/c')
for a in axs[:,0]: a.set_ylabel('Cp')
fig.suptitle('TORAM-T1 WB, RANS-SA fine grids, Ma 0.78, CL 0.500: Reynolds-number effect on chordwise Cp (TC-2a vs TC-2b)',fontsize=10)
fig.tight_layout(rect=[0,0,1,0.95]); fig.savefig('TC2a_vs_TC2b_Cp_sections.png',dpi=130)
# grid convergence, both cases
def hrel(N): N=np.array(N); return (N/N[-1])**(-1/3)
cases={'TC-2a (Re 5×10⁶)':(hrel([7.63e6,23.45e6,77.83e6]),[338.31,311.90,298.14],[1.1715,1.1009,1.1171],[-0.08181,-0.09193,-0.09126],(285.7,1.86),'C0'),
       'TC-2b (Re 21.95×10⁶)':(hrel([8.729e6,27.56e6,90.42e6]),[317.38,287.73,272.51],[1.0992,1.0145,1.0141],[-0.08590,-0.09750,-0.10017],(257.9,1.80),'C3')}
fig,axs=plt.subplots(1,3,figsize=(14,4.3))
for k,(h,cd,al,cm,(ext,p),c) in cases.items():
    axs[0].plot(h,cd,'o-',c=c,label=k); hh=np.linspace(0,1,30); axs[0].plot(hh,ext+(cd[2]-ext)*hh**p,'--',c=c,lw=.8); axs[0].plot([0],[ext],'*',c=c,ms=11)
    axs[1].plot(h,al,'o-',c=c,label=k); axs[2].plot(h,cm,'o-',c=c,label=k)
for a,t in zip(axs,['CD [counts] (★ Richardson extrapolation)','α [deg]','CMy']):
    a.set_ylabel(t); a.set_xlabel('h / h_fine'); a.grid(alpha=.3); a.set_xlim(-0.1,2.4)
axs[0].legend(fontsize=8)
fig.suptitle('Grid convergence, TC-2a and TC-2b (mean of the last 1000 iterations; CMy still drifting slowly on medium/fine)',fontsize=10)
fig.tight_layout(); fig.savefig('TC2a_TC2b_grid_convergence.png',dpi=130)
