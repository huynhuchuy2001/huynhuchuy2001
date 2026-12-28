"""Tiny voxel ray tracer: sun shadows, ambient occlusion, water reflections, lamps."""
import numpy as np
from numba import njit, prange

@njit(cache=True)
def march(occ, ox, oy, oz, dx, dy, dz, maxs):
    nx, ny, nz = occ.shape
    o = (ox, oy, oz); d = (dx, dy, dz); n = (nx, ny, nz)
    t0, t1, ax = 0.0, 1e9, -1
    for i in range(3):
        if abs(d[i]) < 1e-9:
            if o[i] < 0 or o[i] >= n[i]: return -1, 0, 0, 0, 0.0
            continue
        a = -o[i] / d[i]; b = (n[i] - o[i]) / d[i]
        if a > b: a, b = b, a
        if a > t0: t0 = a; ax = i
        t1 = min(t1, b)
    if t0 >= t1: return -1, 0, 0, 0, 0.0
    c = [0, 0, 0]; st = [0, 0, 0]; tm = [1e9]*3; td = [1e9]*3
    for i in range(3):
        c[i] = min(max(int(np.floor(o[i] + d[i]*(t0 + 1e-6))), 0), n[i]-1)
        if d[i] > 1e-9: st[i] = 1; td[i] = 1/d[i]; tm[i] = (c[i]+1-o[i])/d[i]
        elif d[i] < -1e-9: st[i] = -1; td[i] = -1/d[i]; tm[i] = (c[i]-o[i])/d[i]
    t = t0
    for _ in range(maxs):
        if occ[c[0], c[1], c[2]]: return max(ax, 0), c[0], c[1], c[2], t
        ax = 0
        if tm[1] < tm[ax]: ax = 1
        if tm[2] < tm[ax]: ax = 2
        t = tm[ax]; tm[ax] += td[ax]; c[ax] += st[ax]
        if c[ax] < 0 or c[ax] >= n[ax]: break
    return -1, 0, 0, 0, 0.0

@njit(cache=True)
def shade(occ, col, emi, d, h, o, sun, light, amb, lamps, lampc, night):
    ax, x, y, z, t = h
    s = -1 if d[ax] > 0 else 1
    p = [o[0]+d[0]*t, o[1]+d[1]*t, o[2]+d[2]*t]; p[ax] += s*1e-3
    nd = s*sun[ax]; lit = 0.0
    if nd > 0 and march(occ, p[0], p[1], p[2], sun[0], sun[1], sun[2], 260)[0] < 0: lit = nd
    c = [x, y, z]; c[ax] += s; u = (ax+1) % 3; v = (ax+2) % 3; k = 0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q = [c[0], c[1], c[2]]; q[u] += a; q[v] += b
            if 0 <= q[0] < occ.shape[0] and 0 <= q[1] < occ.shape[1] and 0 <= q[2] < occ.shape[2] and occ[q[0], q[1], q[2]]: k += 1
    ao = 1 - .085*k
    if ax == 2: ao *= 1.12
    elif ax == 0: ao *= .82
    r = np.zeros(3); g = np.zeros(3)
    for i in range(len(lamps)):
        q = lamps[i]; e = (q[0]-p[0])**2 + (q[1]-p[1])**2 + (q[2]-p[2])**2
        g += lampc * (q[3]*night/(1 + e*.022))
    e = emi[x, y, z]*night
    for i in range(3):
        a = col[x, y, z, i]
        r[i] = a*(amb[i]*ao + light[i]*lit + g[i]*ao)*(1-min(e, 1.)) + e*min(1.25*a+.05, 1.1)
    return r

@njit(parallel=True, cache=True)
def render(occ, col, emi, wat, bg, haze, W, H, scale, az, el, center, sun, light, amb, lamps, lampc, night, img, mask):
    ca, sa, ce, se = np.cos(az), np.sin(az), np.cos(el), np.sin(el)
    d = np.array([sa*ce, ca*ce, -se]); rt = np.array([ca, -sa, 0.0]); up = np.array([sa*se, ca*se, ce])
    for j in prange(H):
        for i in range(W):
            o = center + rt*((i+.5-W/2)/scale) + up*((H/2-j-.5)/scale) - d*300
            h = march(occ, o[0], o[1], o[2], d[0], d[1], d[2], 420)
            if h[0] < 0:
                img[j, i] = bg[j, i]; continue
            mask[j, i] = 1
            c = shade(occ, col, emi, d, h, o, sun, light, amb, lamps, lampc, night)
            if wat[h[1], h[2], h[3]] and h[0] == 2:
                p = o + d*h[4]; p[2] += 1e-3
                r = np.array([d[0], d[1], -d[2]])
                g = march(occ, p[0], p[1], p[2], r[0], r[1], r[2], 260)
                rc = shade(occ, col, emi, r, g, p, sun, light, amb, lamps, lampc, night) if g[0] >= 0 else haze
                c = c*.55 + rc*.48
            img[j, i] = c

def hexc(s): return np.array([int(s[i:i+2], 16) for i in (1, 3, 5)])/255

class Grid:
    def __init__(s, *n):
        s.occ = np.zeros(n, np.uint8); s.col = np.zeros(n+(3,)); s.emi = np.zeros(n); s.wat = np.zeros(n, np.uint8)
    def copy(s):
        g = Grid(1, 1, 1); g.occ, g.col, g.emi, g.wat = s.occ.copy(), s.col.copy(), s.emi.copy(), s.wat.copy(); return g
    def put(s, x, y, z, c, e=0., w=0):
        x, y, z = int(x), int(y), int(z)
        if all(0 <= a < b for a, b in zip((x, y, z), s.occ.shape)):
            s.occ[x, y, z] = 1; s.col[x, y, z] = hexc(c) if isinstance(c, str) else c; s.emi[x, y, z] = e; s.wat[x, y, z] = w
    def box(s, x0, x1, y0, y1, z0, z1, c, e=0.):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1): s.put(x, y, z, c, e)
