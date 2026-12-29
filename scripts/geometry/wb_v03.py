"""TORAM-T1 v0.3 Class-I weight & balance (Torenbeek wing-group/fuselage-group method).
Group mass fractions of MTOW: assumptions (typical jet-transport values, first taken from Raymer 2nd ed.
Ch. 15 and Torenbeek Synthesis Ch. 8; not re-verified, D057), scaled so OEW/MTOW = 0.585 (assumption, D009/D056;
the E195-E2 Airport Planning Manual gives no operating empty weight). CG locations: rules of thumb (assumptions)."""
import math, json
MTOW=61500.; L=40.5; xn,xt=5.5,29.5
S,b,lam,sw4=112.,35.,0.25,25.
AR=b*b/S; cr=2*S/(b*(1+lam)); ct=lam*cr
tanLE=math.tan(math.radians(sw4))+(1/AR)*(1-lam)/(1+lam)
mac=(2/3)*cr*(1+lam+lam*lam)/(1+lam); ymac=(b/6)*(1+2*lam)/(1+lam)
# groups (fraction of MTOW)
wing=0.105; mlg=0.036; eng=0.085   # engines+nacelles+pylons, wing-mounted
fus=0.110; emp=0.022; nlg=0.006; sys=0.221  # systems, furnishings, operator items -> OEW 0.585
assert abs(wing+mlg+eng+fus+emp+nlg+sys-0.585)<1e-9
# CG positions
# wing group, in fraction of MAC from LEMAC: wing 0.40 MAC, MLG 0.60 MAC (aft of aft CG), engines 0.40 MAC forward of LEMAC
xw_wg=(wing*0.40+mlg*0.60+eng*(-0.40))/(wing+mlg+eng)
# fuselage group, metres from nose
x_fus=0.45*L; x_sys=0.45*L; x_nlg=0.10*L; x_emp=L-3.5
Mfg=fus+emp+nlg+sys; Mwg=wing+mlg+eng
x_fg=(fus*x_fus+sys*x_sys+nlg*x_nlg+emp*x_emp)/Mfg
xcg_target=0.25  # OEW CG at 25% MAC (Torenbeek: aim ~0.20-0.25 for aft-loaded configs)
x_lemac=x_fg+mac*(xw_wg*Mwg/Mfg - xcg_target*(1+Mwg/Mfg))
x_le_root=x_lemac-ymac*tanLE
x_c4mac=x_lemac+0.25*mac
# loading: payload 120 pax*95 kg=11400 (cabin centroid), fuel in wing at ~0.35 MAC
oew=0.585*MTOW
def cg(m_items): M=sum(m for m,_ in m_items); return sum(m*x for m,x in m_items)/M, M
x_oew=x_lemac+xcg_target*mac
x_cabin=(xn+0.5+xt-1.0)/2
cases={}
for nm,items in {'OEW':[(oew,x_oew)],
  'OEW+pax':[(oew,x_oew),(11400,x_cabin)],
  'OEW+pax fwd half':[(oew,x_oew),(5700,xn+0.5+(xt-1-xn-0.5)*0.25)],
  'OEW+pax aft half':[(oew,x_oew),(5700,xn+0.5+(xt-1-xn-0.5)*0.75)],
  'MTOW':[(oew,x_oew),(11400,x_cabin),(MTOW-oew-11400,x_lemac+0.38*mac)]}.items():
    x,M=cg(items); cases[nm]=dict(mass=round(M),xcg_pct_mac=round(100*(x-x_lemac)/mac,1))
# tails: arm from wing c/4 MAC to tail c/4 MAC; place tail MACs ~ fixed relative to fuselage end
lH=(L-4.6)-x_c4mac   # HT c/4 MAC ~4.6 m forward of fuselage end (v0.2 geometry relative)
lV=(L-6.2)-x_c4mac
SH=1.00*S*mac/lH; SV=0.09*S*b/lV
out=dict(L=L,MAC=mac,y_MAC=ymac,x_fg=x_fg,xw_wg_pctMAC=100*xw_wg,x_LEMAC=x_lemac,x_le_root_ref=x_le_root,x_c4MAC=x_c4mac,
 x_c4MAC_over_L=x_c4mac/L,lH=lH,lV=lV,lH_over_L=lH/L,lV_over_L=lV/L,S_H=SH,S_V=SV,S_H_over_S=SH/S,S_V_over_S=SV/S,cg_cases=cases)
print(json.dumps({k:(round(v,3) if isinstance(v,float) else v) for k,v in out.items()},indent=1))
json.dump(out,open('wb_v03.json','w'),indent=1)
