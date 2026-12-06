"""TORAM-T1 v0.3.1: exact cross-sections of the STEP geometry with gmsh/OpenCASCADE (open source), 6 Dec 2026.
(a) fuselage/aircraft cross-sections (planes x = const) of the WBT model, (b) cross-sectional area distribution S(x)
of WB and WBT (200 stations), (c) wing sections (planes y = const) of the WB model at the 8 benchmark stations,
normalised by the local chord. Geometry: TORAM-T1_v0.3.1_WB.step / _WBT.step (released package)."""
import gmsh, numpy as np, json
G=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'geometry')+'/'
def section(step, axis, pos, big=200.0):
    gmsh.clear(); vols=gmsh.model.occ.importShapes(step); gmsh.model.occ.synchronize()
    if axis=='x': pl=gmsh.model.occ.addRectangle(pos,-big/2,-big/2,big,big); gmsh.model.occ.rotate([(2,pl)],pos,-big/2,-big/2,0,1,0,-np.pi/2)
    else:
        pl=gmsh.model.occ.addRectangle(-big/2,pos,-big/2,big,big); gmsh.model.occ.rotate([(2,pl)],-big/2,pos,-big/2,1,0,0,np.pi/2)
    out,_=gmsh.model.occ.intersect([(2,pl)],vols,removeObject=True,removeTool=True); gmsh.model.occ.synchronize()
    area=sum(gmsh.model.occ.getMass(d,t) for d,t in out if d==2); curves=[]
    for d,t in out:
        if d!=2: continue
        for (cd,ct) in gmsh.model.getBoundary([(d,t)],oriented=False):
            a,b=gmsh.model.getParametrizationBounds(1,abs(ct)); u=np.linspace(a[0],b[0],400)
            curves.append(np.array(gmsh.model.getValue(1,abs(ct),u)).reshape(-1,3))
    return area,curves
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0)
res={}
xs=[2.0,4.5,8.0,12.0,15.0,17.5,20.0,23.0,27.0,31.0,34.0,36.5]
res['xsec']={}
for x in xs:
    a,c=section(G+'TORAM-T1_v0.3.1_WBT.step','x',x); res['xsec'][x]=(a,[cc[:,[1,2]].tolist() for cc in c]); print('x',x,'area',round(a,3))
xa=np.linspace(0.05,40.45,203); res['SWB']=[]; res['SWBT']=[]
for x in xa:
    res['SWB'].append(section(G+'TORAM-T1_v0.3.1_WB.step','x',x)[0]); res['SWBT'].append(section(G+'TORAM-T1_v0.3.1_WBT.step','x',x)[0])
res['xa']=xa.tolist()
res['ysec']={}
for e in [0.15,0.25,0.35,0.5,0.65,0.8,0.9,0.95]:
    a,c=section(G+'TORAM-T1_v0.3.1_WB.step','y',e*17.5); res['ysec'][e]=[cc[:,[0,2]].tolist() for cc in c]; print('eta',e,'n curves',len(c))
gmsh.finalize(); json.dump(res,open('geom_sections.json','w'))
