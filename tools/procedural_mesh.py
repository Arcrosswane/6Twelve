"""Procedural mesh toolkit for 6TWELVE (pure Panda3D, no external modelling app).

Builds merged GeomNodes with vertex colours and normals so hundreds of organic
shapes (trees, bushes, characters, furniture) render in a handful of draw calls.
"""

import math

from panda3d.core import Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter, LColor, Mat4, NodePath, Vec3


def _hpr_matrix(h=0.0, p=0.0, r=0.0):
    mat = Mat4.rotateMat(h, Vec3(0.0, 0.0, 1.0))
    if p:
        mat = Mat4.rotateMat(p, Vec3(1.0, 0.0, 0.0)) * mat
    if r:
        mat = Mat4.rotateMat(r, Vec3(0.0, 1.0, 0.0)) * mat
    return mat


def _c(color, alpha=1.0):
    if len(color) == 4:
        return (color[0], color[1], color[2], color[3])
    return (color[0], color[1], color[2], alpha)


def shade(color, factor):
    return (min(1.0, color[0] * factor), min(1.0, color[1] * factor), min(1.0, color[2] * factor), 1.0)


class MeshBuilder:
    """Accumulates triangles into one vertex-coloured Geom."""

    def __init__(self, with_uv: bool = False):
        self.with_uv = with_uv
        self.verts = []
        self.normals = []
        self.colors = []
        self.uvs = []
        self.tris = []

    # ---------------- low level ----------------
    def add_vertex(self, p, n, color, uv=(0.0, 0.0)):
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        self.normals.append((float(n[0]), float(n[1]), float(n[2])))
        self.colors.append(_c(color))
        self.uvs.append((float(uv[0]), float(uv[1])))
        return len(self.verts) - 1

    def add_tri(self, a, b, c):
        self.tris.append((a, b, c))

    @staticmethod
    def _normal(a, b, c):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return (nx / ln, ny / ln, nz / ln)

    def face(self, pts, color, normal=None, double=False, uv_scale=1.0):
        """Flat polygon (convex, 3+ points) as a triangle fan."""
        if len(pts) < 3:
            return
        n = normal or self._normal(pts[0], pts[1], pts[2])
        base = len(self.verts)
        for i, p in enumerate(pts):
            self.add_vertex(p, n, color, (p[0] * uv_scale, p[1] * uv_scale + p[2] * uv_scale))
        for i in range(1, len(pts) - 1):
            self.tris.append((base, base + i, base + i + 1))
        if double:
            base2 = len(self.verts)
            nn = (-n[0], -n[1], -n[2])
            for p in pts:
                self.add_vertex(p, nn, color)
            for i in range(1, len(pts) - 1):
                self.tris.append((base2, base2 + i + 1, base2 + i))

    # ---------------- primitives ----------------
    def box(self, center, size, color, h=0.0, p=0.0, r=0.0, top_color=None, double=False):
        sx, sy, sz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        mat = _hpr_matrix(h, p, r)
        c = Vec3(*center)

        def tp(x, y, z):
            v = mat.xformPoint(Vec3(x, y, z)) + c
            return (v.x, v.y, v.z)

        corners = {
            (-1, -1, -1): tp(-sx, -sy, -sz), (1, -1, -1): tp(sx, -sy, -sz),
            (1, 1, -1): tp(sx, sy, -sz), (-1, 1, -1): tp(-sx, sy, -sz),
            (-1, -1, 1): tp(-sx, -sy, sz), (1, -1, 1): tp(sx, -sy, sz),
            (1, 1, 1): tp(sx, sy, sz), (-1, 1, 1): tp(-sx, sy, sz),
        }
        faces = [
            ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
            ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)),
            ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)),
            ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)),
            ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)),
            ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)),
        ]
        for fi, f in enumerate(faces):
            col = top_color if (top_color is not None and fi == 4) else color
            self.face([corners[k] for k in f], col, double=double)

    def cylinder(self, base, r_bottom, r_top, height, segments, color, h=0.0, p=0.0, r=0.0, caps=True, smooth=True, cap_color=None):
        mat = _hpr_matrix(h, p, r)
        c = Vec3(*base)
        seg = max(3, segments)

        def tp(x, y, z):
            v = mat.xformPoint(Vec3(x, y, z)) + c
            return (v.x, v.y, v.z)

        slope = (r_bottom - r_top) / max(height, 1e-5)
        for i in range(seg):
            a0 = 2.0 * math.pi * i / seg
            a1 = 2.0 * math.pi * (i + 1) / seg
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            p00, p10 = tp(r_bottom * c0, r_bottom * s0, 0.0), tp(r_bottom * c1, r_bottom * s1, 0.0)
            p01, p11 = tp(r_top * c0, r_top * s0, height), tp(r_top * c1, r_top * s1, height)
            if smooth:
                # outward normal in rotated space
                n0 = mat.xformVec(Vec3(c0, s0, slope)).normalized()
                n1 = mat.xformVec(Vec3(c1, s1, slope)).normalized()
                b = len(self.verts)
                self.add_vertex(p00, (n0.x, n0.y, n0.z), color, (i / seg, 0.0))
                self.add_vertex(p10, (n1.x, n1.y, n1.z), color, ((i + 1) / seg, 0.0))
                self.add_vertex(p11, (n1.x, n1.y, n1.z), color, ((i + 1) / seg, 1.0))
                self.add_vertex(p01, (n0.x, n0.y, n0.z), color, (i / seg, 1.0))
                self.tris.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
            else:
                self.face([p00, p10, p11, p01], color, double=True)
            if caps:
                cc = cap_color or color
                if r_bottom > 1e-4:
                    self.face([tp(0, 0, 0)] + [tp(r_bottom * math.cos(2 * math.pi * k / seg), r_bottom * math.sin(2 * math.pi * k / seg), 0.0) for k in range(seg)][::-1], cc, normal=tuple(-v for v in mat.xformVec(Vec3(0, 0, 1))))
                if r_top > 1e-4:
                    self.face([tp(0, 0, height)] + [tp(r_top * math.cos(2 * math.pi * k / seg), r_top * math.sin(2 * math.pi * k / seg), height) for k in range(seg)], cc, normal=tuple(mat.xformVec(Vec3(0, 0, 1))))

    def cone(self, base, radius, height, segments, color, h=0.0, p=0.0, r=0.0, cap=True, tip_color=None, smooth=True):
        mat = _hpr_matrix(h, p, r)
        c = Vec3(*base)
        seg = max(3, segments)

        def tp(x, y, z):
            v = mat.xformPoint(Vec3(x, y, z)) + c
            return (v.x, v.y, v.z)

        tip = tp(0, 0, height)
        tc = tip_color or color
        for i in range(seg):
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            p0, p1 = tp(radius * math.cos(a0), radius * math.sin(a0), 0.0), tp(radius * math.cos(a1), radius * math.sin(a1), 0.0)
            if smooth:
                n_mid = self._normal(p0, p1, tip)
                b = len(self.verts)
                self.add_vertex(p0, n_mid, color, (i / seg, 0.0))
                self.add_vertex(p1, n_mid, color, ((i + 1) / seg, 0.0))
                self.add_vertex(tip, n_mid, tc, ((i + 0.5) / seg, 1.0))
                self.add_tri(b, b + 1, b + 2)
            else:
                # alternating colour shading gives foliage depth
                f = 0.86 if i % 2 else 1.06
                self.face([p0, p1, tip], shade(tc if i % 3 == 0 else color, f))
            if cap:
                self.face([tp(0, 0, 0)] + [tp(radius * math.cos(2 * math.pi * k / seg), radius * math.sin(2 * math.pi * k / seg), 0.0) for k in range(seg)][::-1], shade(color, 0.7), normal=(0, 0, -1))

    def sphere(self, center, radius, color, segments=10, rings=6, scale=(1.0, 1.0, 1.0), smooth=True, h=0.0, p=0.0, r=0.0):
        mat = _hpr_matrix(h, p, r)
        c = Vec3(*center)
        sx, sy, sz = scale
        seg, rng = max(4, segments), max(3, rings)

        def pt(i, j):
            theta = math.pi * j / rng
            phi = 2.0 * math.pi * i / seg
            x, y, z = math.sin(theta) * math.cos(phi) * sx, math.sin(theta) * math.sin(phi) * sy, math.cos(theta) * sz
            v = mat.xformPoint(Vec3(x * radius, y * radius, z * radius)) + c
            n = mat.xformVec(Vec3(math.sin(theta) * math.cos(phi) / max(sx, 1e-4), math.sin(theta) * math.sin(phi) / max(sy, 1e-4), math.cos(theta) / max(sz, 1e-4))).normalized()
            return (v.x, v.y, v.z), (n.x, n.y, n.z)

        for j in range(rng):
            for i in range(seg):
                (p00, n00), (p10, n10) = pt(i, j), pt(i + 1, j)
                (p01, n01), (p11, n11) = pt(i, j + 1), pt(i + 1, j + 1)
                if smooth:
                    b = len(self.verts)
                    self.add_vertex(p00, n00, color, (i / seg, 1 - j / rng))
                    self.add_vertex(p10, n10, color, ((i + 1) / seg, 1 - j / rng))
                    self.add_vertex(p11, n11, color, ((i + 1) / seg, 1 - (j + 1) / rng))
                    self.add_vertex(p01, n01, color, (i / seg, 1 - (j + 1) / rng))
                    if j > 0:
                        self.add_tri(b, b + 1, b + 2)
                    if j < rng - 1:
                        self.add_tri(b, b + 2, b + 3)
                else:
                    if j > 0:
                        self.face([p00, p10, p11], color)
                    if j < rng - 1:
                        self.face([p00, p11, p01], color)

    def limb(self, p0, p1, r0, r1, color, segments=8, caps=False):
        """Tapered cylinder between two arbitrary 3D points."""
        v = Vec3(p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        height = v.length()
        if height < 1e-5:
            return
        # orientation from +Z to v
        up = Vec3(0, 0, 1)
        dirn = v / height
        axis = up.cross(dirn)
        if axis.length() > 1e-5:
            angle = math.degrees(math.acos(max(-1.0, min(1.0, up.dot(dirn)))))
            mat = Mat4.rotateMat(angle, axis.normalized())
        elif dirn.z < 0:
            mat = Mat4.rotateMat(180.0, Vec3(1, 0, 0))
        else:
            mat = Mat4()
        c = Vec3(*p0)
        seg = max(3, segments)
        slope = (r0 - r1) / height
        for i in range(seg):
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            q00 = mat.xformPoint(Vec3(r0 * c0, r0 * s0, 0)) + c
            q10 = mat.xformPoint(Vec3(r0 * c1, r0 * s1, 0)) + c
            q01 = mat.xformPoint(Vec3(r1 * c0, r1 * s0, height)) + c
            q11 = mat.xformPoint(Vec3(r1 * c1, r1 * s1, height)) + c
            n0 = mat.xformVec(Vec3(c0, s0, slope)).normalized()
            n1 = mat.xformVec(Vec3(c1, s1, slope)).normalized()
            b = len(self.verts)
            self.add_vertex((q00.x, q00.y, q00.z), (n0.x, n0.y, n0.z), color)
            self.add_vertex((q10.x, q10.y, q10.z), (n1.x, n1.y, n1.z), color)
            self.add_vertex((q11.x, q11.y, q11.z), (n1.x, n1.y, n1.z), color)
            self.add_vertex((q01.x, q01.y, q01.z), (n0.x, n0.y, n0.z), color)
            self.tris.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
            if caps:
                if r0 > 1e-4:
                    self.face([(c.x, c.y, c.z), (q00.x, q00.y, q00.z), (q10.x, q10.y, q10.z)], shade(color, 0.8), normal=(-dirn.x, -dirn.y, -dirn.z))
                if r1 > 1e-4:
                    pe = Vec3(*p1)
                    self.face([(pe.x, pe.y, pe.z), (q11.x, q11.y, q11.z), (q01.x, q01.y, q01.z)], shade(color, 0.8), normal=(dirn.x, dirn.y, dirn.z))

    def quad_y(self, x0, x1, z0, z1, y, color, double=True, facing=-1):
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        if facing > 0:
            pts = pts[::-1]
        self.face(pts, color, double=double)

    # ---------------- output ----------------
    def build(self, name="mesh", parent=None, two_sided=False, light_off=False):
        if not self.verts:
            return None
        fmt = GeomVertexFormat.getV3n3c4t2() if self.with_uv else GeomVertexFormat.getV3n3c4()
        vdata = GeomVertexData(name, fmt, Geom.UHStatic)
        vdata.setNumRows(len(self.verts))
        vw = GeomVertexWriter(vdata, "vertex")
        nw = GeomVertexWriter(vdata, "normal")
        cw = GeomVertexWriter(vdata, "color")
        tw = GeomVertexWriter(vdata, "texcoord") if self.with_uv else None
        for i, p in enumerate(self.verts):
            vw.addData3(*p)
            nw.addData3(*self.normals[i])
            col = self.colors[i]
            cw.addData4(col[0], col[1], col[2], col[3])
            if tw is not None:
                tw.addData2(*self.uvs[i])
        prim = GeomTriangles(Geom.UHStatic)
        for a, b, c in self.tris:
            prim.addVertices(a, b, c)
        geom = Geom(vdata)
        geom.addPrimitive(prim)
        gnode = GeomNode(name)
        gnode.addGeom(geom)
        np = NodePath(gnode)
        if two_sided:
            np.setTwoSided(True)
        if light_off:
            np.setLightOff()
        if parent is not None:
            np.reparentTo(parent)
        return np


# Convenience single-primitive creators -------------------------------------

def make_sphere(parent, name, center, radius, color, segments=10, rings=6, scale=(1, 1, 1), light_off=False):
    mb = MeshBuilder()
    mb.sphere((0, 0, 0), radius, color, segments=segments, rings=rings, scale=scale)
    np = mb.build(name, parent, light_off=light_off)
    if np is not None:
        np.setPos(*center)
    return np


def make_cylinder(parent, name, base, r0, r1, height, color, segments=10, light_off=False, caps=True):
    mb = MeshBuilder()
    mb.cylinder((0, 0, 0), r0, r1, height, segments, color, caps=caps)
    np = mb.build(name, parent, light_off=light_off)
    if np is not None:
        np.setPos(*base)
    return np


def make_boxmb(parent, name, center, size, color, h=0.0, p=0.0, r=0.0, light_off=False):
    mb = MeshBuilder()
    mb.box((0, 0, 0), size, color, h=h, p=p, r=r)
    np = mb.build(name, parent, light_off=light_off)
    if np is not None:
        np.setPos(*center)
    return np
