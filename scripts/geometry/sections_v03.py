"""TORAM-T1 v0.3 wing sections: thickness/camber decomposition of NASA SC(2) airfoils (TP-2969).
Section = k * camber(SC(2)-0610) +/- (t/t0) * half-thickness(base). Zero-lift angle from thin-airfoil theory."""
import numpy as np, aerosandbox as asb
xc = (1-np.cos(np.linspace(0,np.pi,121)))/2
def decomp(name):
    a = asb.Airfoil(name)
    yu = np.interp(xc, *a.upper_coordinates()[::-1].T[[0,1]]) if False else None
    up = a.upper_coordinates(); lo = a.lower_coordinates()
    up = up[np.argsort(up[:,0])]; lo = lo[np.argsort(lo[:,0])]
    yu = np.interp(xc, up[:,0], up[:,1]); yl = np.interp(xc, lo[:,0], lo[:,1])
    return (yu+yl)/2, (yu-yl)/2
CAM610, _ = decomp('sc20610')
_, HT414 = decomp('sc20414'); _, HT610 = decomp('sc20610')
def make(t, k, base_mix):
    """t: max t/c; k: camber factor on SC(2)-0610 camber; base_mix: 0 -> 0414 thickness shape, 1 -> 0610 shape"""
    ht = (1-base_mix)*HT414/HT414.max() + base_mix*HT610/HT610.max()
    ht = ht/ht.max()*t/2
    cam = k*CAM610
    up = np.c_[xc, cam+ht]; lo = np.c_[xc, cam-ht]
    return np.r_[up[::-1], lo[1:]]   # TE->upper->LE->lower->TE
def alpha0_deg(k):
    th = np.linspace(1e-4, np.pi-1e-4, 4000); x = (1-np.cos(th))/2
    dzdx = np.gradient(k*CAM610, xc); s = np.interp(x, xc, dzdx)
    return np.degrees(-(1/np.pi)*np.trapezoid(s*(np.cos(th)-1), th))
if __name__ == '__main__':
    for n in ['sc20410','sc20414','sc20610']:
        c,_ = decomp(n); th=np.linspace(1e-4,np.pi-1e-4,4000); x=(1-np.cos(th))/2
        s=np.interp(x,xc,np.gradient(c,xc)); print(n,'alpha0 thin-airfoil deg', round(np.degrees(-(1/np.pi)*np.trapezoid(s*(np.cos(th)-1),th)),2), 'cmax', round(c.max(),4))
    print('k=1 alpha0', round(alpha0_deg(1),2))
