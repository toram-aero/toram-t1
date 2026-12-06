#!/usr/bin/env python3
"""Triangulate the released STEP files to STL with Gmsh/OpenCASCADE (surface mesh only).
Usage: python step_to_stl.py <in.step> <out.stl> [size_m]   (default size 0.05 m; curvature-based refinement on)"""
import sys, gmsh
inp, out = sys.argv[1], sys.argv[2]; h = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.importShapes(inp); gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeMin", h / 20)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40); gmsh.option.setNumber("Mesh.Binary", 1)
gmsh.model.mesh.generate(2); gmsh.write(out); gmsh.finalize()
