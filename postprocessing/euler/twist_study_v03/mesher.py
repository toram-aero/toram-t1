"""Half-model Euler mesh with gmsh: body STEP (y>=0, cut at y=0) inside a half-box farfield.
python3 mesher.py body.step out.su2 --scale 1 --lref 1 --hmin 0.002 --hsurf 0.02 --R 20 --hfar 2 [--curv 40]"""
import gmsh, sys, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('step'); ap.add_argument('out')
for k, d in [('scale',1.0),('hmin',0.002),('hsurf',0.02),('R',20.0),('hfar',2.0),('curv',40.0),('grow',1.2)]:
    ap.add_argument('--'+k, type=float, default=d)
a = ap.parse_args()
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 1); gmsh.option.setNumber('General.Verbosity', 2)
gmsh.model.add('m')
body = gmsh.model.occ.importShapes(a.step); gmsh.model.occ.synchronize()
vols = [t for t in gmsh.model.getEntities(3)]
if a.scale != 1.0: gmsh.model.occ.dilate(vols, 0, 0, 0, a.scale, a.scale, a.scale); gmsh.model.occ.synchronize()
xmin, ymin, zmin, xmax, ymax, zmax = gmsh.model.getBoundingBox(-1, -1)
xc = 0.5*(xmin+xmax); zc = 0.5*(zmin+zmax); R = a.R
box = gmsh.model.occ.addBox(xc-R, 0, zc-R, 2*R, R, 2*R)
out, _ = gmsh.model.occ.cut([(3, box)], vols); gmsh.model.occ.synchronize()
vol = [t[1] for t in gmsh.model.getEntities(3)]
assert len(vol) == 1, vol
wall, sym, far = [], [], []
for _, s in gmsh.model.getEntities(2):
    bb = gmsh.model.getBoundingBox(2, s)
    if abs(bb[1]) < 1e-3 and abs(bb[4]) < 1e-3: sym.append(s)
    elif (abs(bb[0]-(xc-R)) < 1e-3 and abs(bb[3]-(xc-R)) < 1e-3) or (abs(bb[0]-(xc+R)) < 1e-3 and abs(bb[3]-(xc+R)) < 1e-3) \
      or abs(bb[4]-R) < 1e-3 and abs(bb[1]-R) < 1e-3 or (abs(bb[2]-(zc-R)) < 1e-3 and abs(bb[5]-(zc-R)) < 1e-3) \
      or (abs(bb[2]-(zc+R)) < 1e-3 and abs(bb[5]-(zc+R)) < 1e-3): far.append(s)
    else: wall.append(s)
print('surfaces wall/sym/far', len(wall), len(sym), len(far))
gmsh.model.addPhysicalGroup(2, wall, name='wall'); gmsh.model.addPhysicalGroup(2, sym, name='symmetry')
gmsh.model.addPhysicalGroup(2, far, name='farfield'); gmsh.model.addPhysicalGroup(3, vol, name='fluid')
# size field: distance from wall surfaces, linear growth
f1 = gmsh.model.mesh.field.add('Distance'); gmsh.model.mesh.field.setNumbers(f1, 'SurfacesList', wall)
gmsh.model.mesh.field.setNumber(f1, 'Sampling', 60)
f2 = gmsh.model.mesh.field.add('MathEval')
gmsh.model.mesh.field.setString(f2, 'F', f'Min({a.hsurf}+({a.grow}-1)*F{f1},{a.hfar})')
gmsh.model.mesh.field.setAsBackgroundMesh(f2)
gmsh.option.setNumber('Mesh.MeshSizeFromCurvature', a.curv)
gmsh.option.setNumber('Mesh.MeshSizeMin', a.hmin); gmsh.option.setNumber('Mesh.MeshSizeMax', a.hfar)
gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary', 0)
gmsh.option.setNumber('Mesh.MeshSizeFromPoints', 0)
gmsh.option.setNumber('Mesh.Algorithm', 6); gmsh.option.setNumber('Mesh.Algorithm3D', 10)
gmsh.option.setNumber('General.NumThreads', 2)
gmsh.model.mesh.generate(2)
gmsh.model.mesh.generate(3)
gmsh.model.mesh.optimize('Netgen') if False else None
nt = sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]); ns = sum(len(t) for t in gmsh.model.mesh.getElements(2)[1])
print('tets', nt, 'surface tris', ns)
gmsh.option.setNumber('Mesh.SaveAll', 0)
gmsh.write(a.out); gmsh.finalize()
