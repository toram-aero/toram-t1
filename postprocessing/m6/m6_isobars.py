"""Upper-surface Cp isobars on the ONERA M6 planform from SU2 surface_flow.csv.
Input: iso_<grid>.txt = upper-surface Cp bin averages (40 spanwise x 64 chordwise bins, both half-wings averaged),
encoded with 64 levels (base64 alphabet, Cp = -1.4 + 2.4 q/63; '.' = empty bin), produced in the browser
from <TRUBA results directory>/<case>/surface_flow.csv. Empty bins are filled by linear interpolation."""
import sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
s = open(src).read().replace('\n', ''); NE, NX = 40, 64
v = np.array([np.nan if ch == '.' else -1.4 + 2.4*A.index(ch)/63 for ch in s]).reshape(NE, NX)
eta = (np.arange(NE)+.5)/NE; xc = (np.arange(NX)+.5)/NX
E, X = np.meshgrid(eta, xc, indexing='ij'); ok = ~np.isnan(v)
v = griddata((E[ok], X[ok]), v[ok], (E, X), method='linear')
v = np.where(np.isnan(v), griddata((E[ok], X[ok]), np.nan_to_num(v)[ok], (E, X), method='nearest'), v)
v = gaussian_filter(v, 0.6)   # light smoothing of bin noise
b, cr, lam = 1.1963, 0.8059, 0.562; t = np.tan(np.radians(30))
Y = E*b; C = cr*(1-(1-lam)*E); XX = Y*t + X*C
M, g = 0.8395, 1.4
cps = 2/(g*M*M)*(((2+(g-1)*M*M)/(g+1))**(g/(g-1))-1)
fig, ax = plt.subplots(figsize=(8.6, 6.2))
lev = np.arange(-1.3, 0.51, 0.1)
cf = ax.contourf(Y, XX, v, levels=lev, cmap='RdBu', extend='both')   # suction (negative Cp) red
ax.contour(Y, XX, v, levels=lev, colors='k', linewidths=0.3, linestyles='solid')
cs = ax.contour(Y, XX, v, levels=[cps], colors='k', linewidths=1.8, linestyles='solid')
yy = np.linspace(0, b, 50); ax.plot(yy, yy*t, 'k', lw=1); ax.plot(yy, yy*t+cr*(1-(1-lam)*yy/b), 'k', lw=1)
ax.plot([b, b], [b*t, b*t+cr*lam], 'k', lw=1)
for e in (0.2, 0.44, 0.65, 0.8, 0.9, 0.95):
    y0 = e*b; ax.plot([y0, y0], [y0*t, y0*t+cr*(1-(1-lam)*e)], ':', c='0.3', lw=0.8)
    ax.text(y0, y0*t-0.03, f'{e}', ha='center', fontsize=7)
ax.invert_yaxis(); ax.set_aspect('equal'); ax.set_xlabel('y [m]'); ax.set_ylabel('x [m]')
cb = fig.colorbar(cf, ax=ax, shrink=0.8); cb.set_label('Cp (upper surface)')
ax.plot([], [], 'k', lw=1.8, label=f'sonic line, Cp* = {cps:.3f}'); ax.plot([], [], ':', c='0.3', label='test-2308 stations (η)')
ax.legend(loc='lower left', fontsize=8); ax.set_title(title, fontsize=10)
fig.tight_layout(); fig.savefig(out, dpi=140); print('Cp*', round(cps, 4))
