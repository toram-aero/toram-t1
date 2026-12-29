"""TORAM-T1 geometry v0.3.1 (Public Preview, NOT frozen) — 3 Dec 2026 (v0.3.1: belly-fairing correction).
Changes vs v0.2 follow the source-based design review (foundation doc §43, Appendix B):
 - sections built from SC(2) thickness/camber decomposition (sections_v03.py): root/side-of-body uncambered
   (SC(2)-0414 thickness shape), kink 0.6 x SC(2)-0610 camber, outboard SC(2)-0610 camber;
   t/c 15 / 14 / 11 / 10.5 / 10 %
 - twist specified as zero-lift-line incidence, linear washout W from side-of-body to tip
 - inboard trailing edge unswept (0 deg, CRM-like)
 - nose shortened to 5.5 m (Kundu Table 4.4), fuselage length 40.5 m
 - wing position and tail areas from class-I weight & balance (wb_v03.py): OEW CG at 25 % MAC,
   V_H = 1.00, V_V = 0.09 (selected values; typical for jet transports 1.00 / 0.08, Scholz 2015
   lecture notes Table 9.4 = paper ref. [30]; first taken from Raymer, not re-verified, D057)
Usage: python3 build_toram_t1_v03.py <W_washout_deg> [<W_kink_deg>]
"""
import json, math, sys, numpy as np
import cadquery as cq
from sections_v03 import make, alpha0_deg
import aerosandbox as asb
Wash = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
Wk = float(sys.argv[2]) if len(sys.argv) > 2 else None   # optional zero-lift washout at the kink (piecewise-linear twist)
tag = (f'W{Wash:g}' if Wk is None else f'W{Wash:g}K{Wk:g}') + '_r1'
WB_ = json.load(open('wb_v03.json'))
d2r = math.pi/180
P = dict(
 wing=dict(S_ref=112.0, span=35.0, taper_ref=0.25, sweep_c4_deg=25.0, x_le_root_ref=round(WB_['x_le_root_ref'], 3),
           z_root=-0.95, eta_kink=0.37, dihedral_deg=5.0, y_dihedral_start=1.505, te_sweep_inboard_deg=0.0,
           washout_zero_lift_deg=Wash,
           sections=[dict(name='root', eta=0.0,   t=0.15,  k=0.0, mix=0.0),
                     dict(name='sob',  eta=0.086, t=0.14,  k=0.0, mix=0.0),
                     dict(name='kink', eta=0.37,  t=0.11,  k=0.6, mix=0.5, kink=True),
                     dict(name='inter',eta=0.70,  t=0.105, k=1.0, mix=1.0),
                     dict(name='tip',  eta=1.0,   t=0.10,  k=1.0, mix=1.0)]),
 fuselage=dict(length=40.5, width=3.01, height=3.35, x_nose_end=5.5, x_tail_start=29.5, z_nose_tip=-0.35, z_tail_end=0.95, tail_end_scale=0.1),
 htp=dict(S=23.0, AR=4.5, taper=0.35, sweep_le_deg=32.0, dihedral_deg=4.0, airfoil='naca0010', x_le_root=34.6, z_root=0.55),
 vtp=dict(S=17.5, AR=1.7, taper=0.35, sweep_le_deg=40.0, airfoil='naca0012', x_le_root=32.2, z_root=1.2),
 # v0.3.1: fairing re-centred on the wing lower surface at y = 1.6 m (its widest section now meets the wing
 # lower surface at about 90 deg); v0.3 left the v0.2 fairing in place, which met the lowered root trailing edge
 # at a grazing angle (sliver faces, inverted boundary-layer prisms). Fairing bottom kept ~0.27 m below the fuselage.
 belly_fairing=dict(stations_x=[x+1.03 for x in [12.0,13.5,15.5,18.0,20.5,22.5,24.0]],
                    half_width=[0.35,1.2,1.62,1.75,1.7,1.35,0.4], half_height=[0.12,0.55,0.62,0.52,0.65,0.53,0.12],
                    z_centre=[-1.52,-1.40,-1.33,-1.43,-1.30,-1.42,-1.52]))
W, F, H, V = P['wing'], P['fuselage'], P['htp'], P['vtp']
S, b, lam, sw4 = W['S_ref'], W['span'], W['taper_ref'], W['sweep_c4_deg']
AR = b*b/S; cr = 2*S/(b*(1+lam)); ct = lam*cr
tanLE = math.tan(sw4*d2r) + (1/AR)*(1-lam)/(1+lam)
mac = (2/3)*cr*(1+lam+lam*lam)/(1+lam); ymac = (b/6)*(1+2*lam)/(1+lam)
xle0 = W['x_le_root_ref']; xle = lambda y: xle0 + y*tanLE
cref = lambda y: cr - (cr-ct)*y/(b/2)
yk = W['eta_kink']*b/2; xte_k = xle(yk) + cref(yk); tes = math.tan(W['te_sweep_inboard_deg']*d2r)
chord = lambda y: (xte_k - (yk-y)*tes - xle(y)) if y < yk else cref(y)
ys = np.linspace(0, b/2, 4001); S_gross = 2*np.trapezoid([chord(y) for y in ys], ys)
x_c4mac = xle(ymac) + 0.25*mac
# incidence: root zero-lift incidence theta_r chosen for ~2 deg fuselage attitude at CL 0.5 (refined by Euler fixed-CL)
theta_r = 2.8 + 0.45*Wash
def izl(eta):
    if eta <= 0.086: return theta_r
    if Wk is None: return theta_r - Wash*(eta-0.086)/(1-0.086)
    return float(np.interp(eta, [0.086, 0.37, 1.0], [theta_r, theta_r-Wk, theta_r-Wash]))
for s in W['sections']:
    s['alpha0_deg'] = round(alpha0_deg(s['k']), 3)
    s['i_zero_lift_deg'] = round(izl(s['eta']), 3)
    s['twist_geo_deg'] = round(izl(s['eta']) + s['alpha0_deg'], 3)
def section(y, s):
    c = chord(y); xq = xle(y) + 0.25*c
    z0 = W['z_root'] + max(0.0, y - W['y_dihedral_start'])*math.tan(W['dihedral_deg']*d2r)
    t = -s['twist_geo_deg']*d2r; pts = []
    for xc, zc in make(s['t'], s['k'], s['mix']):
        X = xle(y) + xc*c; Z = zc*c; dx = X - xq
        pts.append((xq + dx*math.cos(t) - Z*math.sin(t), y, z0 + dx*math.sin(t) + Z*math.cos(t)))
    return pts
def loft_sections(secs, n=81):
    wires = []
    for p in secs:
        p = np.asarray(p); idx = np.unique(np.round(np.linspace(0, len(p)-1, n)).astype(int)); p = p[idx]
        pts = [cq.Vector(*q) for q in p]
        e1 = cq.Edge.makeSpline(pts); e2 = cq.Edge.makeLine(pts[-1], pts[0])
        wires.append(cq.Wire.assembleEdges([e1, e2]))
    return cq.Solid.makeLoft(wires, ruled=False)
wsec = W['sections']
wing_pts = [section(s['eta']*b/2 if s['eta'] > 0 else -0.10, s) for s in wsec]
ik = [i for i, s in enumerate(wsec) if s.get('kink')][0]
wing_r = loft_sections(wing_pts[:ik+1]).fuse(loft_sections(wing_pts[ik:]))
wing_l = wing_r.mirror('XZ')
L, wmax, hmax = F['length'], F['width'], F['height']
def fus_station(x):
    xn, xt = F['x_nose_end'], F['x_tail_start']
    if x <= xn:
        s = max(math.sqrt(max(1-((xn-x)/xn)**2, 0)), 0.02); zc = F['z_nose_tip']*(1-x/xn)**2
    elif x < xt: s, zc = 1.0, 0.0
    else:
        u = (x-xt)/(L-xt); s = 1-(1-F['tail_end_scale'])*u**1.3; zc = F['z_tail_end']*u**1.5
    return s*wmax/2, s*hmax/2, zc
def fus_wire(x):
    a, bb, zc = fus_station(x)
    return cq.Wire.assembleEdges([cq.Edge.makeEllipse(bb, a, pnt=cq.Vector(x, 0, zc), dir=cq.Vector(1, 0, 0), xdir=cq.Vector(0, 0, 1))])
nose = cq.Solid.makeLoft([fus_wire(x) for x in np.linspace(0.05, F['x_nose_end'], 14)], ruled=False)
cabin = cq.Solid.makeLoft([fus_wire(F['x_nose_end']), fus_wire(F['x_tail_start'])], ruled=True)
tail = cq.Solid.makeLoft([fus_wire(x) for x in np.linspace(F['x_tail_start'], L, 12)], ruled=False)
fus = nose.fuse(cabin, tail).clean()
def tail_geom(T, vertical):
    span = math.sqrt(T['AR']*T['S']); c_r = 2*T['S']/(span*(1+T['taper'])); c_t = T['taper']*c_r
    half = span if vertical else span/2; tl = math.tan(T['sweep_le_deg']*d2r); lam_ = T['taper']
    macT = (2/3)*c_r*(1+lam_+lam_**2)/(1+lam_)
    return span, c_r, c_t, half, tl, macT, T['x_le_root'] + (half/3)*(1+2*lam_)/(1+lam_)*tl + 0.25*macT
# size tails to the target volume coefficients (fixed-point on area, tail root LE positions fixed)
for _ in range(20):
    xh = tail_geom(H, False)[-1]; xv = tail_geom(V, True)[-1]
    H['S'] = round(1.00*S*mac/(xh - x_c4mac), 3); V['S'] = round(0.09*S*b/(xv - x_c4mac), 3)
def tail_surface(T, vertical=False):
    span, c_r, c_t, half, tl, macT, xmac = tail_geom(T, vertical); secs = []
    for e in (0.0, 1.0):
        c = c_r + (c_t-c_r)*e; s = e*half if (e > 0 or vertical) else -0.05; pts = []
        for xc, zc in asb.Airfoil(T['airfoil']).coordinates:
            X = T['x_le_root'] + s*tl + xc*c
            pts.append((X, zc*c, T['z_root']+s) if vertical else (X, s, T['z_root'] + s*math.tan(T['dihedral_deg']*d2r) + zc*c))
        secs.append(pts)
    return loft_sections(secs), dict(S=T['S'], span=span, c_root=c_r, c_tip=c_t, mac=macT, x_mac_c4=xmac)
htp_r, hinfo = tail_surface(H); htp_l = htp_r.mirror('XZ'); vtp, vinfo = tail_surface(V, True)
BF = P['belly_fairing']
bf = cq.Solid.makeLoft([cq.Wire.assembleEdges([cq.Edge.makeEllipse(h, a, pnt=cq.Vector(x, 0, zc), dir=cq.Vector(1, 0, 0), xdir=cq.Vector(0, 0, 1))])
                        for x, a, h, zc in zip(BF['stations_x'], BF['half_width'], BF['half_height'], BF['z_centre'])], ruled=False)
fusbf = fus.fuse(bf).clean()
WB = fusbf.fuse(wing_r, wing_l).clean()
WBT = fusbf.fuse(htp_r, htp_l, vtp, wing_r, wing_l).clean()
# half model (y >= 0) for CFD
box = cq.Solid.makeBox(100, 50, 50, pnt=cq.Vector(-10, 0, -25))
WB_half = WB.intersect(box).clean()
import trimesh
res = {}
for name, sol in (('WB', WB), ('WBT', WBT), ('WB_half', WB_half)):
    fn = f'TORAM-T1_v0.3_{tag}_{name}'
    cq.exporters.export(cq.Workplane().add(sol), fn + '.step')
    cq.exporters.export(cq.Workplane().add(sol), fn + '.stl', tolerance=0.005, angularTolerance=0.1)
    m = trimesh.load(fn + '.stl')
    res[name] = dict(brep_valid=sol.isValid(), n_solids=len(sol.Solids()), watertight=bool(m.is_watertight),
                     volume=round(float(m.volume), 2), area=round(float(m.area), 1))
    print(name, res[name])
ref = dict(version='0.3 ' + tag, S_ref=S, b_ref=b, AR_ref=AR, taper_ref=lam, c_root_ref=cr, c_tip_ref=ct, MAC_ref=mac,
           y_MAC=ymac, x_LE_MAC=xle(ymac), x_c4_MAC=x_c4mac, sweep_LE_deg=math.atan(tanLE)/d2r, S_gross_actual=S_gross,
           y_kink=yk, moment_ref_point=[x_c4mac, 0.0, 0.0], HTP=hinfo, VTP=vinfo,
           V_H=H['S']*(hinfo['x_mac_c4']-x_c4mac)/(S*mac), V_V=V['S']*(vinfo['x_mac_c4']-x_c4mac)/(S*b),
           lH_over_L=(hinfo['x_mac_c4']-x_c4mac)/L, lV_over_L=(vinfo['x_mac_c4']-x_c4mac)/L,
           fuselage_fineness=L/math.sqrt(wmax*hmax), nose_ratio=F['x_nose_end']/math.sqrt(wmax*hmax),
           aft_ratio=(L-F['x_tail_start'])/math.sqrt(wmax*hmax), checks=res)
for s in wsec:
    y = s['eta']*b/2; s.update(y=round(y, 4), x_le=round(xle(y), 4), chord=round(chord(y), 4))
ref['params'] = P
json.dump(ref, open(f'toram_t1_v0.3_{tag}_reference.json', 'w'), indent=1)
print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in ref.items() if k not in ('params', 'checks', 'HTP', 'VTP')}, indent=0))
for s in wsec: print(s)
print('HTP', {k: round(v, 3) for k, v in hinfo.items()}); print('VTP', {k: round(v, 3) for k, v in vinfo.items()})
