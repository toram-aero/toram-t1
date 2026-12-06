"""Flow-field slices of the Euler fine-grid solution (TORAM-T1 v0.3.1 WB, Ma 0.78, CL 0.5, alpha 0.726 deg), 6 Dec 2026.
Data: slices.py on TRUBA (job 7147626) -> node values in a slab around each plane averaged on a uniform 120 x 60 grid,
1-byte quantised (Mach 0-1.5, crossflow speed 0-0.5 V_inf; empty = 255). Streamwise planes y = 4.375 / 8.75 / 14.0 m
(eta = 0.25 / 0.50 / 0.80), slab +-6 cells (spanwise averaging over about +-2 % of the half span); crossflow planes
x = 22 m (through the outer wing, slab +-0.2 m) and x = 45 m (4.5 m behind the fuselage end, slab +-1 m)."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z_=np.load('slices.npz')   # no pickle: arrays only
def arr(key):
    k='|'.join(key); f,q=Z_[k+'|meta'],Z_[k+'|q']; nx,nz=int(f[3]),int(f[4]); vm=float(f[9]); a=q.reshape(nz,nx).astype(float)
    a=np.where(a==255,np.nan,a/254*vm); return a,[float(f[5]),float(f[6]),float(f[7]),float(f[8])]
fig=plt.figure(figsize=(16,9.6))
ax=[fig.add_axes([0.04+0.32*i,0.56,0.27,0.36]) for i in range(3)]+[fig.add_axes([0.04+0.32*i,0.08,0.27,0.36]) for i in range(3)]
lev=np.linspace(0.3,1.4,23)
for a,(k,eta) in zip(ax[:3],[('Y4.375',0.25),('Y8.75',0.5),('Y14.0',0.8)]):
    G,e=arr(('euler',k,'mach')); X=np.linspace(e[0],e[1],G.shape[1]); Z=np.linspace(e[2],e[3],G.shape[0])
    cf=a.contourf(X,Z,G,levels=lev,cmap='jet',extend='both'); a.contour(X,Z,G,levels=[1.0],colors='k',linewidths=1.2)
    a.set_aspect('equal'); a.set_title(f'Mach, streamwise plane η = {eta} (y = {float(k[1:]):.2f} m)',fontsize=9); a.set_xlabel('x [m]'); a.set_ylabel('z [m]')
fig.colorbar(cf,ax=ax[:3],shrink=0.85,label='Mach number (black: M = 1)')
G,e=arr(('euler','X22.0','mach')); Y=np.linspace(e[0],e[1],G.shape[1]); Z=np.linspace(e[2],e[3],G.shape[0])
cf2=ax[3].contourf(Y,Z,G,levels=lev,cmap='jet',extend='both'); ax[3].contour(Y,Z,G,levels=[1.0],colors='k',linewidths=1.2)
ax[3].set_title('Mach, crossflow plane x = 22 m (through the outer wing)',fontsize=9)
for a,(lab,k) in zip(ax[4:],[('euler','X22.0'),('euler45','X45.0')]):
    G,e=arr((lab,k,'cross')); Y=np.linspace(e[0],e[1],G.shape[1]); Z=np.linspace(e[2],e[3],G.shape[0])
    cf3=a.contourf(Y,Z,G,levels=np.linspace(0,0.2,21),cmap='magma_r',extend='max')
    a.set_title(f'crossflow speed √(v′²+w′²)/V∞, plane x = {float(k[1:]):.0f} m',fontsize=9)
for a in ax[3:]: a.set_aspect('equal'); a.set_xlabel('y [m]'); a.set_ylabel('z [m]')
fig.colorbar(cf3,ax=ax[4:],shrink=0.85,label='crossflow speed / V∞')
fig.suptitle('TORAM-T1 WB, Euler fine grid (17.2M cells, half model), Ma 0.78, CL 0.5, α = 0.726°: flow-field slices\n'
             'white = no data (inside the body / outside the slab); nodal values averaged in slabs, see script header',fontsize=10)
fig.savefig('Euler_flowfield_slices.png',dpi=130)
