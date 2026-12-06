"""Figures for section 6 of the TORAM-T1 paper from geom_sections.json (exact OpenCASCADE sections, geom_sections.py)."""
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
R=json.load(open('geom_sections.json'))
# --- Fig: cross-sections along the aircraft
xs=sorted(R['xsec'],key=float); n=len(xs)
fig,axs=plt.subplots(2,6,figsize=(16,7.4))
lab={'2.0':'nose','4.5':'nose / cockpit','8.0':'constant cabin','12.0':'cabin, ahead of wing','15.0':'wing root LE region\n+ belly fairing','17.5':'wing box\n+ belly fairing','20.0':'rear wing root','23.0':'fairing end','27.0':'constant cabin (aft)','31.0':'tail cone','34.0':'tail cone + VTP','36.5':'VTP + HTP'}
for a,x in zip(axs.flat,xs):
    area,cs=R['xsec'][x]
    for c in cs:
        c=np.array(c); a.plot(c[:,0],c[:,1],'k-',lw=0.8); a.plot(-c[:,0],c[:,1],'k-',lw=0.8,alpha=0.35)
    a.set_aspect('equal'); a.set_xlim(-3,3); a.set_ylim(-2.4,3.6); a.grid(alpha=.25)
    a.set_title(f'x = {float(x):.1f} m: {lab.get(x,"")}\nS = {area:.2f} m²',fontsize=8)
    a.tick_params(labelsize=7)
for a in axs[1]: a.set_xlabel('y [m]',fontsize=8)
for a in axs[:,0]: a.set_ylabel('z [m]',fontsize=8)
fig.suptitle('TORAM-T1 v0.3.1 (wing–body–tail): cross-sections x = const (exact OpenCASCADE sections of the released STEP; window ±3 m in y,\n'
             'wing and tail cut outside the window; mirrored half shown light). Cabin: 2+2 seating, 3.01 m × 3.35 m', fontsize=10)
fig.tight_layout(rect=[0,0,1,0.92],h_pad=2.5); fig.savefig('Fig_fuselage_cross_sections.png',dpi=200)
# --- Fig: area distribution
xa=np.array(R['xa']); S1=np.array(R['SWB']); S2=np.array(R['SWBT']); L=40.5
V=np.trapezoid(S2,xa); xi=xa/L; SH=16*V/(3*np.pi*L)*(4*xi*(1-xi))**1.5
fig,ax=plt.subplots(figsize=(9,4.2))
ax.plot(xa,S2,'k-',label=f'wing–body–tail (∫S dx = {V:.1f} m³)'); ax.plot(xa,S1,'C0--',label='wing–body')
ax.plot(xa,SH,'C3:',label='Sears–Haack body of equal length and volume')
for x0,t in [(14.326,'wing root LE'),(21.4,'wing root TE'),(32.2,'VTP root LE'),(34.6,'HTP root LE')]:
    ax.axvline(x0,c='0.6',lw=.7); ax.text(x0+0.2,0.5,t,rotation=90,fontsize=7,color='0.4')
ax.set_xlabel('x [m]'); ax.set_ylabel('cross-sectional area S(x) [m²]'); ax.grid(alpha=.3); ax.legend(fontsize=8); ax.set_xlim(0,40.5)
ax.set_title('TORAM-T1 v0.3.1: cross-sectional area distribution (planes x = const, 203 stations; not Mach-plane area)',fontsize=9)
fig.tight_layout(); fig.savefig('Fig_area_distribution.png',dpi=200)
print('V from S(x):',V)
# --- Fig: wing sections
ref=json.load(open(str(__import__('pathlib').Path(__file__).resolve().parents[2]/'geometry'/'toram_t1_v0.3.1_reference.json')))
fig,axs=plt.subplots(8,1,figsize=(8,10.5),sharex=True)
for a,(e,cs) in zip(axs,sorted(R['ysec'].items(),key=lambda t:float(t[0]))):
    P=np.vstack([np.array(c) for c in cs]); xle=P[:,0].min(); xte=P[:,0].max(); ch=xte-xle
    i_le=P[:,0].argmin(); i_te=P[:,0].argmax(); zle=P[i_le,1]; zte=P[i_te,1]
    tw=np.degrees(np.arctan2(zle-zte,ch))   # geometric incidence relative to x axis (nose up +)
    zz=np.vstack([np.array(c) for c in cs]); tc=0
    for c in cs:
        c=np.array(c); X0=(c[:,0]-xle)/ch; Z0=(c[:,1]-zle)/ch; t0=np.radians(tw)
        a.plot(X0*np.cos(t0)-Z0*np.sin(t0), X0*np.sin(t0)+Z0*np.cos(t0),'k-',lw=0.8)
    xg=np.linspace(0.02,0.98,97); 
    # thickness: max over x of (upper - lower) after rotating to chord line
    th=np.radians(-tw); X=(zz[:,0]-xle)/ch; Z=(zz[:,1]-zle)/ch; Xr=X*np.cos(th)-Z*np.sin(th); Zr=X*np.sin(th)+Z*np.cos(th)
    for xg0 in xg:
        m=np.abs(Xr-xg0)<0.01
        if m.sum()>1: tc=max(tc,Zr[m].max()-Zr[m].min())
    a.set_aspect('equal'); a.set_ylim(-0.09,0.09); a.grid(alpha=.25); a.tick_params(labelsize=7)
    a.text(1.07,0,f'η = {float(e):g}\nc = {ch:.2f} m\nt/c ≈ {tc:.3f}\nincidence {tw:+.2f}°',fontsize=7,va='center')
axs[-1].set_xlabel('(x − x_LE)/c')
fig.suptitle('TORAM-T1 v0.3.1 wing sections at the eight benchmark stations (exact sections y = const, normalised by local chord;\n'
             'shown de-rotated to the local chord line; incidence = chord-line angle to the fuselage axis, measured on the section, nose up +)',fontsize=9)
fig.tight_layout(rect=[0,0,0.86,0.95]); fig.savefig('Fig_wing_sections.png',dpi=200)
