"""Hero: floating voxel bay, one loop = one day. Usage: island.py out.gif | island.py --still dir"""
import sys, numpy as np
from PIL import Image
from voxel import Grid, render, hexc
W, H, F, Z = 880, 500, 84, 20
rng = np.random.default_rng(7)
def smooth(n, m, k):
    a = rng.random((n//k+3, m//k+3)); x = np.arange(n)/k; y = np.arange(m)/k
    i, j = x.astype(int), y.astype(int); fx, fy = (x-i)[:, None], (y-j)[None]
    return (a[i][:, j]*(1-fx)*(1-fy) + a[i+1][:, j]*fx*(1-fy) + a[i][:, j+1]*(1-fx)*fy + a[i+1][:, j+1]*fx*fy)
NX, NY, NZ = 132, 76, 104
n1, n2, n3 = smooth(NX, NY, 9), smooth(NX, NY, 4), rng.random((NX, NY))
G = Grid(NX, NY, NZ)
def vary(c, a): return np.clip(hexc(c)*(1+(rng.random()-.5)*a), 0, 1)
KARST = [(20, 52, 36, 10), (37, 61, 27, 9), (95, 60, 44, 11), (113, 48, 28, 9), (66, 65, 22, 9), (118, 34, 10, 6)]
FALL = range(50, 60)
rad = np.zeros((NX, NY))
for x in range(NX):
    for y in range(NY):
        r = np.hypot((x-66)/63, (y-38)/35.5) + (n1[x, y]-.5)*.16; rad[x, y] = r
        if r > 1: continue
        for z in range(max(0, int(Z - (1-r**1.8)*20*(.55+.75*n2[x, y]) - 2)), Z):
            G.put(x, y, z, vary("#7A5A4A" if z > Z-5 else "#5D4A63" if z > Z-11 else "#463B5C", .16))
        kh = max(h*(1-(np.hypot(x-a, y-b)/q)**3.2) for a, b, h, q in KARST) + (n2[x, y]-.5)*7
        if kh > 1.5:
            for z in range(Z, Z+int(kh)):
                top = z >= Z+int(kh)-2
                green = top or (n3[x, y] + .25*np.sin(z*.9) > .86)
                G.put(x, y, z, vary("#4FA35A" if green else ("#B9AFA8" if (z+int(n1[x, y]*5)) % 7 else "#8F8792"), .18))
        elif r > .9 and not (y < 38 and x in FALL):
            sand = n1[x, y] > .5
            G.put(x, y, Z, vary("#F0D49A" if sand else "#63B75B", .12))
            if not sand and n3[x, y] > .5: G.put(x, y, Z+1, vary("#4FA35A", .2))
        else: G.put(x, y, Z-1, "#1F8FA8", 0, 1)
def tree(x, y, z, c, s=2):
    G.box(x, x+1, y, y+1, z, z+4, "#6B4430")
    for a in range(-s-1, s+2):
        for b in range(-s-1, s+2):
            for e in range(-s, s+1):
                if a*a+b*b+e*e*1.5 <= s*s+1.2 and rng.random() > .08: G.put(x+a, y+b, z+4+e, vary(c, .22))
# letters are apartment blocks
FONT = {"H": ["#...#"]*3+["#####"]+["#...#"]*3, "U": ["#...#"]*6+["#####"], "Y": ["#...#", "#...#", "#####", "..#..", "..#..", "..#..", "..#.."]}
U, X0, Y0 = 4, 30, 24
for li, ch in enumerate("HUY"):
    ox = X0 + li*26
    for row, line in enumerate(FONT[ch]):
        for cx, k in enumerate(line):
            if k == ".": continue
            for a in range(U):
                for b in range(9):
                    for e in range(U):
                        z = Z+1 + (6-row)*U + e; t = (z-Z)/(7*U)
                        c = hexc("#FF3D6E")*(1-t) + hexc("#FFB53D")*t
                        G.put(ox+cx*U+a, Y0+b, z, c*(.95 if e == 0 else 1))
            lit = rng.random() > .22
            for a in (1, 2):
                for e in (1, 2): G.put(ox+cx*U+a, Y0, Z+1+(6-row)*U+e, "#FFE9A8" if lit else "#6C7FB5", 1. if lit else .1)
    for cx in range(5):
        for a in range(U):
            for b in range(9):
                col = G.occ[ox+cx*U+a, Y0+b, Z+1:Z+30]; z = Z+1+int(np.max(np.nonzero(col)[0], initial=-1))+1
                if col.any(): G.put(ox+cx*U+a, Y0+b, z, vary("#6CC25F", .15))
    G.box(ox-1, ox+21, Y0-1, Y0+10, Z-1, Z+1, "#D9C3A0")
for x, y, z, c, s in [(32, 28, Z+30, "#FF9EC4", 2), (75, 29, Z+30, "#FF9EC4", 2), (99, 28, Z+30, "#57B35A", 2),
                      (8, 34, Z, "#FF8DB8", 3), (113, 21, Z, "#FF8DB8", 3), (102, 12, Z, "#57B35A", 2), (26, 12, Z, "#57B35A", 2)]: tree(x, y, z, c, s)
# stilt house
G.box(104, 114, 26, 34, Z+3, Z+8, "#A8683C"); G.box(106, 108, 26, 27, Z+4, Z+7, "#FFD978", 1.); G.box(110, 112, 26, 27, Z+4, Z+7, "#FFD978", 1.)
for a in (104, 113):
    for b in (26, 33): G.box(a, a+1, b, b+1, Z-1, Z+3, "#6B4430")
for k in range(5): G.box(103, 115, 25+k, 35-k, Z+8+k, Z+9+k, "#D9573F")

def boat(g, x, y, z):
    for a in range(-8, 9):
        hw = 2 if abs(a) < 6 else 1; l = 1 if abs(a) > 6 else 0
        for b in range(-hw, hw+1):
            for e in range(l, 3+l): g.put(x+a, y+b, z+e, "#7A4326" if e < 2+l else "#B8743F")
    for mx, h, w in ((-4, 11, 2), (2, 15, 3)):
        g.box(x+mx, x+mx+1, y, y+1, z+3, z+h+3, "#4A2C1C")
        for e in range(h-2):
            ww = int(w*(1-.45*(e/h)**2))
            for a in range(-ww, ww+1): g.put(x+mx+a, y-1, z+5+e, "#C9824A" if e % 4 == 3 else "#FFF1D0")
    g.box(x+7, x+8, y, y+1, z+4, z+6, "#FFD25E", 1.)
def cloud(g, x, y, z, s):
    for a, b, e, r in ((0, 0, 0, 4), (5, 1, -1, 3), (-5, 0, -1, 3), (9, 0, -1, 2)):
        for i in range(-r, r+1):
            for j in range(-r, r+1):
                for k in range(-1, r): 
                    if i*i+j*j+k*k*1.6 <= r*r: g.put(x+(a+i)*s, y+b+j, z+k+e, "#FFFFFF")

KEYS = [ # phase, sky top, sky bottom, light, ambient, night
 (0, "#53398F", "#FF9C5C", (1.25, .78, .48), (.42, .36, .56), .45), (.2, "#1B1748", "#C2568C", (.5, .36, .6), (.27, .25, .48), .9),
 (.36, "#070B26", "#2A3D7C", (.34, .44, .8), (.15, .19, .4), 1), (.6, "#070B26", "#2A3D7C", (.34, .44, .8), (.15, .19, .4), 1),
 (.74, "#4C5FB5", "#FFB4AC", (1., .7, .62), (.42, .42, .6), .4), (.87, "#3490E6", "#C4ECFF", (1.1, 1.03, .9), (.48, .54, .68), 0), (1, "#53398F", "#FF9C5C", (1.25, .78, .48), (.42, .36, .56), .45)]
def key(p):
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= p <= b[0]:
            t = (p-a[0])/(b[0]-a[0]); t = t*t*(3-2*t)
            f = lambda i: np.array(hexc(a[i]) if isinstance(a[i], str) else a[i])*(1-t) + np.array(hexc(b[i]) if isinstance(b[i], str) else b[i])*t
            return [f(i) for i in range(1, 6)]
PX = 5; bw, bh = W//PX, H//PX
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16
STAR = [(rng.integers(bw), rng.integers(int(bh*.8)), rng.random()) for _ in range(110)]
def sky(p, top, bot, night):
    yy, xx = np.mgrid[:bh, :bw]; steps = 11
    q = np.floor(yy/bh*steps + np.tile(BAYER, (bh//4+1, bw//4+1))[:bh, :bw])/steps
    im = top*(1-q[..., None]) + bot*q[..., None]
    for x, y, k in STAR:
        im[y, x] += max(0, night-.5)*2*(.35+.65*np.sin(2*np.pi*(p*4+k))**2)*.8
    def disc(cx, cy, r, c, a, bite=0):
        d = np.hypot(xx-cx, yy-cy); m = d < r
        if bite: m &= np.hypot(xx-cx+bite, yy-cy+bite*.5) > r*.9
        g = (d < r*1.7) & ~(d < r); im[g] += c*.09*a; im[m] = im[m]*(1-a) + c*a
    s = np.cos(2*np.pi*(p+.13)); disc(bw*.15, bh*(.36-.16*s), 11, hexc("#FFE08A"), 1-min(1, max(0, night-.6)*4))
    m = -np.cos(2*np.pi*(p+.02)); disc(bw*.86, bh*(.5-.27*m), 9, hexc("#F4F1D8"), min(1, max(0, night-.6)*4), 5)
    return np.kron(np.clip(im, 0, 1), np.ones((PX, PX, 1)))
LAN = [(rng.integers(8, NX-8), rng.integers(8, 70), rng.random()) for _ in range(20)]
WN = smooth(NX, NY, 5)
def frame(i, F=F):
    p = i/F; w = 2*np.pi*p; top, bot, light, amb, night = key(p); night = float(night[()]) if np.ndim(night) == 0 else float(night)
    g = G.copy()
    X, Y = np.nonzero(G.wat[:, :, Z-1])
    v = np.sin(X*.5+Y*.9+WN[X, Y]*9 + w*5)
    base = np.where((v > .86)[:, None], hexc("#A9F0EA"), np.where((v > .2)[:, None], hexc("#2AA7B8"), hexc("#1F93AC")))
    g.col[X, Y, Z-1] = base
    for x in FALL:  # waterfall over the front rim
        ys = [y for y in range(38) if rad[x, y] <= 1]
        if not ys: continue
        y0 = min(ys)-1
        for z in range(1, Z):
            c = "#E9FFFF" if (z + i*Z*6//F*1 + int(n3[x, 5]*7)) % 7 < 2 + (z < 6) else "#5CCBD8"
            if n3[x, 9] < 1.2*(z+3)/Z: g.put(x, y0, z, c)
    boat(g, 83+int(round(2*np.sin(w))), 15, Z-1+int(np.sin(w*3) > 0))
    cloud(g, 22+int(round(7*np.sin(w))), 40, 63, 1); cloud(g, 104-int(round(8*np.sin(w+1))), 60, 66, 1)
    lamps = [(109, 22, Z+6, .8), (88, 13, Z+5, .5), (40, 20, Z+8, .55), (66, 20, Z+8, .55), (92, 20, Z+8, .55)]
    for x, y, k in LAN:
        z = Z+2+((p*1+k) % 1)*(NZ-Z-6)
        if night < .5 or g.occ[x:x+2, y:y+2, int(z):int(z)+3].any(): continue
        g.box(x, x+2, y, y+2, int(z), int(z)+3, "#FF9A3D", 1.); lamps.append((x, y, z, .35))
    az = np.radians(-24*np.sin(w)); el = np.radians(24+3*np.cos(w))
    a = np.radians(215+30*np.sin(w)); e = np.radians(38); sun = np.array([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)])
    img = np.zeros((H, W, 3)); mask = np.zeros((H, W), np.uint8)
    render(g.occ, g.col, g.emi, g.wat, sky(p, top, bot, night), top*.4+bot*.6, W, H, 5.7, az, el, np.array([66., 38., 33.]),
           sun, light, amb, np.array(lamps, float), np.array([1., .62, .28]), night, img, mask)
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8))
if __name__ == "__main__":
    if sys.argv[1] == "--still":
        s = Image.new("RGB", (W*2, H*2))
        for n, p in enumerate((0, .25, .48, .87)): s.paste(frame(int(p*F)), (n % 2*W, n//2*H))
        s.save(sys.argv[2])
    else:
        fs = [frame(i).quantize(128, method=Image.Quantize.MAXCOVERAGE, kmeans=1, dither=0) for i in range(F)]
        fs[0].save(sys.argv[1], save_all=True, append_images=fs[1:], duration=100, loop=0, optimize=False)
