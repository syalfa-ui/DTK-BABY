"""Procedural geometry for the Bumiliy education videos (all original, generated in code).

A Mesh holds float32 positions/normals/colors (+ optional uv) and uint32 triangle indices.
Organic shapes are built from signed distance functions and meshed with marching cubes.
"""
import numpy as np
from skimage.measure import marching_cubes


class Mesh:
    def __init__(self, pos, nrm, idx, col=None, uv=None):
        self.pos = np.asarray(pos, np.float32)
        self.nrm = np.asarray(nrm, np.float32)
        self.idx = np.asarray(idx, np.uint32).reshape(-1, 3)
        n = len(self.pos)
        self.col = np.ones((n, 3), np.float32) if col is None else np.broadcast_to(np.asarray(col, np.float32), (n, 3)).copy()
        self.uv = None if uv is None else np.asarray(uv, np.float32)

    def colored(self, c):
        m = Mesh(self.pos, self.nrm, self.idx, c, self.uv); return m

    def transformed(self, M):
        M = np.asarray(M, np.float32)
        p = self.pos @ M[:3, :3].T + M[:3, 3]
        nm = np.linalg.inv(M[:3, :3]).T
        n = self.nrm @ nm.T
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        return Mesh(p, n, self.idx, self.col, self.uv)

    def bounds(self):
        return self.pos.min(0), self.pos.max(0)


def merge(meshes):
    pos, nrm, col, idx, off = [], [], [], [], 0
    for m in meshes:
        pos.append(m.pos); nrm.append(m.nrm); col.append(m.col); idx.append(m.idx + off); off += len(m.pos)
    return Mesh(np.concatenate(pos), np.concatenate(nrm), np.concatenate(idx), np.concatenate(col))


# ---------------------------------------------------------------- transforms
def T(x=0, y=0, z=0):
    M = np.eye(4, dtype=np.float32); M[:3, 3] = (x, y, z); return M


def S(x=1, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1]).astype(np.float32)


def Rx(a):
    c, s = np.cos(a), np.sin(a); M = np.eye(4, dtype=np.float32); M[1, 1] = c; M[1, 2] = -s; M[2, 1] = s; M[2, 2] = c; return M


def Ry(a):
    c, s = np.cos(a), np.sin(a); M = np.eye(4, dtype=np.float32); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; return M


def Rz(a):
    c, s = np.cos(a), np.sin(a); M = np.eye(4, dtype=np.float32); M[0, 0] = c; M[0, 1] = -s; M[1, 0] = s; M[1, 1] = c; return M


def chain(*Ms):
    out = np.eye(4, dtype=np.float32)
    for m in Ms:
        out = out @ m
    return out


def look_rot(direction, up=(0, 1, 0)):
    """Rotation whose local +y axis points along direction."""
    d = np.asarray(direction, np.float32); d = d / (np.linalg.norm(d) + 1e-9)
    a = np.array([1, 0, 0], np.float32) if abs(d[0]) < 0.9 else np.array([0, 0, 1], np.float32)
    x = np.cross(d, a); x /= np.linalg.norm(x); z = np.cross(x, d)
    M = np.eye(4, dtype=np.float32); M[:3, 0] = x; M[:3, 1] = d; M[:3, 2] = z; return M


# ---------------------------------------------------------------- primitives
def uv_sphere(r=1.0, seg=32, rings=20):
    th = np.linspace(0, np.pi, rings + 1); ph = np.linspace(0, 2 * np.pi, seg + 1)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    n = np.stack([np.sin(TH) * np.cos(PH), np.cos(TH), np.sin(TH) * np.sin(PH)], -1).reshape(-1, 3)
    idx = []
    for i in range(rings):
        for j in range(seg):
            a = i * (seg + 1) + j; b = a + seg + 1
            idx += [(a, b, a + 1), (a + 1, b, b + 1)]
    uv = np.stack([PH / (2 * np.pi), TH / np.pi], -1).reshape(-1, 2)
    return Mesh(n * r, n, idx, uv=uv)


def ellipsoid(rx, ry, rz, seg=32, rings=20):
    return uv_sphere(1, seg, rings).transformed(S(rx, ry, rz))


def lathe(profile, seg=48, caps=False):
    """Revolve a polyline [(radius, y), ...] around the y axis. Normals from the 2D profile."""
    P = np.asarray(profile, np.float32); n = len(P)
    d = np.gradient(P, axis=0); t = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    n2 = np.stack([t[:, 1], -t[:, 0]], 1)  # outward normal in (r, y)
    ph = np.linspace(0, 2 * np.pi, seg + 1)
    pos, nrm, uv = [], [], []
    for i in range(n):
        r, y = P[i]; nr, ny = n2[i]
        for j, a in enumerate(ph):
            c, s = np.cos(a), np.sin(a)
            pos.append((r * c, y, r * s)); nrm.append((nr * c, ny, nr * s)); uv.append((j / seg, i / (n - 1)))
    idx = []
    for i in range(n - 1):
        for j in range(seg):
            a = i * (seg + 1) + j; b = a + seg + 1
            idx += [(a, a + 1, b), (a + 1, b + 1, b)]
    m = Mesh(pos, nrm, idx, uv=uv)
    return m


def cylinder(r=0.5, h=1.0, seg=32, cap=True):
    prof = [(0, -h / 2), (r, -h / 2), (r, -h / 2), (r, h / 2), (r, h / 2), (0, h / 2)] if cap else [(r, -h / 2), (r, h / 2)]
    if not cap:
        return lathe(prof, seg)
    side = lathe([(r, -h / 2), (r, h / 2)], seg)
    top = disc(r, seg).transformed(T(0, h / 2, 0))
    bot = disc(r, seg).transformed(chain(T(0, -h / 2, 0), Rx(np.pi)))
    return merge([side, top, bot])


def disc(r=1.0, seg=32):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    pos = [(0, 0, 0)] + [(r * np.cos(x), 0, r * np.sin(x)) for x in a]
    nrm = [(0, 1, 0)] * (seg + 1)
    idx = [(0, 1 + (i + 1) % seg, 1 + i) for i in range(seg)]
    uv = [(0.5, 0.5)] + [(0.5 + 0.5 * np.cos(x), 0.5 + 0.5 * np.sin(x)) for x in a]
    return Mesh(pos, nrm, idx, uv=uv)


def capsule(r=0.2, h=1.0, seg=24):
    prof = []
    for a in np.linspace(-np.pi / 2, 0, 8):
        prof.append((r * np.cos(a), -h / 2 + r * np.sin(a)))
    for a in np.linspace(0, np.pi / 2, 8):
        prof.append((r * np.cos(a), h / 2 + r * np.sin(a)))
    prof[0] = (0, prof[0][1]); prof[-1] = (0, prof[-1][1])
    return lathe(prof, seg)


def torus(R=1.0, r=0.25, seg=48, tseg=16, arc=2 * np.pi):
    u = np.linspace(0, arc, seg + 1); v = np.linspace(0, 2 * np.pi, tseg + 1)
    U, V = np.meshgrid(u, v, indexing="ij")
    cx, cz = np.cos(U), np.sin(U)
    pos = np.stack([(R + r * np.cos(V)) * cx, r * np.sin(V), (R + r * np.cos(V)) * cz], -1).reshape(-1, 3)
    nrm = np.stack([np.cos(V) * cx, np.sin(V), np.cos(V) * cz], -1).reshape(-1, 3)
    idx = []
    for i in range(seg):
        for j in range(tseg):
            a = i * (tseg + 1) + j; b = a + tseg + 1
            idx += [(a, b, a + 1), (a + 1, b, b + 1)]
    return Mesh(pos, nrm, idx)


def plane(w=1.0, d=1.0, nx=1, nz=1):
    xs = np.linspace(-w / 2, w / 2, nx + 1); zs = np.linspace(-d / 2, d / 2, nz + 1)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    pos = np.stack([X, np.zeros_like(X), Z], -1).reshape(-1, 3)
    uv = np.stack([(X + w / 2) / w, 1 - (Z + d / 2) / d], -1).reshape(-1, 2)
    idx = []
    for i in range(nx):
        for j in range(nz):
            a = i * (nz + 1) + j; b = a + nz + 1
            idx += [(a, a + 1, b), (a + 1, b + 1, b)]
    return Mesh(pos, np.tile([0, 1, 0], (len(pos), 1)), idx, uv=uv)


def quad_xy(w=1.0, h=1.0):
    """Upright quad facing +z with uv (0,0) bottom-left."""
    pos = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    return Mesh(pos, [(0, 0, 1)] * 4, [(0, 1, 2), (0, 2, 3)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def tube(path, radius=0.05, seg=16, closed=False):
    P = np.asarray(path, np.float32); n = len(P)
    R = np.broadcast_to(np.asarray(radius, np.float32), (n,))
    tan = np.gradient(P, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    ref = np.array([0, 1, 0], np.float32) if abs(tan[0][1]) < 0.9 else np.array([1, 0, 0], np.float32)
    nor = np.cross(tan[0], ref); nor /= np.linalg.norm(nor)
    frames = []
    for i in range(n):
        nor = nor - tan[i] * np.dot(nor, tan[i]); nor /= np.linalg.norm(nor) + 1e-9
        bin_ = np.cross(tan[i], nor); frames.append((nor.copy(), bin_))
    a = np.linspace(0, 2 * np.pi, seg + 1)
    pos, nrm = [], []
    for i in range(n):
        nn, bb = frames[i]
        for x in a:
            d = nn * np.cos(x) + bb * np.sin(x)
            pos.append(P[i] + d * R[i]); nrm.append(d)
    idx = []
    for i in range(n - 1):
        for j in range(seg):
            q = i * (seg + 1) + j; w = q + seg + 1
            idx += [(q, w, q + 1), (q + 1, w, w + 1)]
    return Mesh(pos, nrm, idx)


def rounded_box(sx, sy, sz, r=0.05, res=None):
    """Rounded box via SDF (smooth, shading-friendly)."""
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    def f(p):
        q = np.abs(p) - np.array([hx - r, hy - r, hz - r])
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0) - r
    res = res or 48
    pad = 0.06 * max(sx, sy, sz) + r
    return sdf_mesh(f, (-hx - pad, -hy - pad, -hz - pad), (hx + pad, hy + pad, hz + pad), res)


def biconcave(R=1.0, seg=40, rings=24):
    """Red blood cell: biconcave disc (Evans-Fung shape)."""
    th = np.linspace(0, np.pi, rings + 1); ph = np.linspace(0, 2 * np.pi, seg + 1)
    pos = []
    for t in th:
        rho = np.sin(t)
        h = 0.5 * np.sqrt(max(1 - rho ** 2, 0)) * (0.207 + 2.003 * rho ** 2 - 1.123 * rho ** 4)
        y = h if t <= np.pi / 2 else -h
        for p in ph:
            pos.append((R * rho * np.cos(p), R * y, R * rho * np.sin(p)))
    pos = np.array(pos, np.float32)
    idx = []
    for i in range(rings):
        for j in range(seg):
            a = i * (seg + 1) + j; b = a + seg + 1
            idx += [(a, b, a + 1), (a + 1, b, b + 1)]
    m = Mesh(pos, np.zeros_like(pos), idx)
    m.nrm = vertex_normals(m.pos, m.idx)
    return m


def vertex_normals(pos, idx):
    n = np.zeros_like(pos)
    tri = pos[idx]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    for k in range(3):
        np.add.at(n, idx[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return n.astype(np.float32)


# ---------------------------------------------------------------- SDF toolkit
def sdf_mesh(fn, lo, hi, res=64, color=None):
    lo = np.asarray(lo, np.float32); hi = np.asarray(hi, np.float32)
    ext = hi - lo; step = float(ext.max()) / res
    nx, ny, nz = [max(8, int(np.ceil(e / step)) + 1) for e in ext]
    xs = np.linspace(lo[0], hi[0], nx); ys = np.linspace(lo[1], hi[1], ny); zs = np.linspace(lo[2], hi[2], nz)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    P = np.stack([X, Y, Z], -1)
    vol = fn(P).astype(np.float32)
    sp = (xs[1] - xs[0], ys[1] - ys[0], zs[1] - zs[0])
    verts, faces, norms, _ = marching_cubes(vol, 0.0, spacing=sp)
    verts += lo
    # marching_cubes normals point toward increasing values (outside->positive): flip to outward
    norms = -norms
    faces = faces[:, ::-1]
    return Mesh(verts, norms, faces, color)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def sd_sphere(p, c, r):
    return np.linalg.norm(p - np.asarray(c, np.float32), axis=-1) - r


def sd_ellipsoid(p, c, r):
    q = (p - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.asarray(r, np.float32), axis=-1)
    return k0 * (k0 - 1.0) / (k1 + 1e-9)


def sd_capsule(p, a, b, r):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32)
    pa = p - a; ba = b - a
    h = np.clip(np.sum(pa * ba, -1) / np.dot(ba, ba), 0, 1)
    return np.linalg.norm(pa - ba * h[..., None], axis=-1) - r


def sd_box(p, c, half, r=0.0):
    q = np.abs(p - np.asarray(c, np.float32)) - (np.asarray(half, np.float32) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0) - r


def sd_torus(p, c, R, r):
    q = p - np.asarray(c, np.float32)
    xz = np.sqrt(q[..., 0] ** 2 + q[..., 2] ** 2) - R
    return np.sqrt(xz ** 2 + q[..., 1] ** 2) - r


def sd_plane_y(p, h):
    return p[..., 1] - h
