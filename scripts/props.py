"""Spinning voxel props on transparent background. Usage: props.py outdir"""
import sys, numpy as np
from PIL import Image
from voxel import Grid, render, hexc
S, F, N = 300, 40, 40; C = N//2
def phone():
    g = Grid(N, N, N)
    g.box(11, 29, 18, 22, 4, 36, "#7B5BE0")
    for x, z in ((11, 4), (28, 4), (11, 35), (28, 35)): g.occ[x, 18:22, z] = 0
    for x in range(12, 28):
        for z in range(6, 34):
            t = (z-6)/28; g.put(x, 18, z, hexc("#FF3D6E")*(1-t)+hexc("#FFB53D")*t)
    pal = ["#FFF4E3", "#27B7C9", "#6CC25F", "#3D6BFF", "#FFD25E", "#FF8DB8"]
    for n in range(6):
        x, z = 14+(n % 2)*7, 24-(n//2)*7; g.box(x, x+5, 17, 19, z, z+5, pal[n])
    g.box(17, 23, 18, 19, 31, 33, "#2B2540"); g.box(13, 18, 21, 23, 28, 33, "#FFD25E"); g.box(14, 17, 22, 24, 29, 32, "#27B7C9")
    return g
def computer():
    g = Grid(N, N, N)
    g.box(7, 33, 14, 30, 12, 34, "#F0DFC0"); g.box(11, 29, 30, 33, 15, 31, "#D8C3A0"); g.box(10, 30, 13, 14, 15, 32, "#D8C3A0")
    g.box(11, 29, 13, 14, 16, 31, "#1C2146"); g.box(14, 26, 16, 28, 9, 12, "#CDB692"); g.box(6, 34, 5, 32, 6, 9, "#F0DFC0")
    for r, (a, b, c) in enumerate([(12, 18, "#FF5C7A"), (14, 24, "#27B7C9"), (14, 21, "#FFD25E"), (16, 27, "#6CC25F"), (14, 19, "#B79BFF"), (12, 15, "#FF5C7A")]):
        g.box(a, b, 12, 14, 28-r*2, 29-r*2, c)
    for x in range(8, 32, 2):
        for y in (6, 8, 10): g.put(x, y, 9, "#FF5C7A" if (x, y) == (30, 6) else "#8D7C68")
    return g
def coffee():
    g = Grid(N, N, N)
    for x in range(N):
        for y in range(N):
            r = np.hypot(x-C+.5, y-C+.5)
            if r < 15: g.put(x, y, 3, "#D9573F"); 
            if 13.6 < r < 15: g.put(x, y, 4, "#FFD25E")
            for z in range(4, 27):
                if r < 8.2+(z-4)*.1:
                    g.put(x, y, z, "#FFF0D2" if z < 9 else "#C98B55" if z < 12 else "#6A3A22" if z < 24 else "#8A5230" if r < 9 else "#BFE6EE")
            if r < 12.5: g.put(x, y, 27, "#BFC6D8")
            for z in range(28, 35):
                if r < 7.6: g.put(x, y, z, "#D7DDEB" if z % 3 else "#A9B2C8")
            if r < 8.6: g.put(x, y, 35, "#E9EDF6")
            if r < 2: g.box(x, x+1, y, y+1, 36, 38, "#2B2540")
    g.box(27, 31, 18, 22, 30, 32, "#2B2540")
    return g
def kanban():
    g = Grid(N, N, N); g.box(4, 36, 19, 22, 6, 34, "#3D6BFF")
    for n, (x, k) in enumerate(((6, 3), (16, 1), (26, 2))):
        for y in (18, 22):
            g.box(x, x+8, y, y+1, 8, 32, "#2A49C4")
            for j in range(k): g.box(x+1, x+7, y-(y == 18), y+1+(y == 22), 25-j*7, 30-j*7, ["#FFF4E3", "#FFD25E", "#FF8DB8"][(n+j) % 3])
    g.box(17, 23, 13, 15, 12, 18, "#FF5C3D"); g.box(17, 23, 26, 28, 12, 18, "#FF5C3D")
    return g
def share():
    g = Grid(N, N, N); g.box(8, 32, 12, 28, 4, 20, "#6CC25F"); 
    g.box(10, 30, 14, 26, 8, 20, "#2F6B3A"); g.occ[10:30, 14:26, 9:20] = 0
    g.box(18, 22, 18, 22, 9, 29, "#FFF4E3")
    for k in range(8): g.box(12+k, 28-k, 18, 22, 28+k, 29+k, "#FFF4E3")
    return g
def camera():
    g = Grid(N, N, N); g.box(5, 35, 15, 25, 9, 29, "#3B3450"); g.box(5, 35, 14, 26, 12, 24, "#FF7A3D")
    g.box(5, 35, 15, 25, 9, 11, "#FFF4E3"); g.box(5, 35, 15, 25, 26, 29, "#FFF4E3"); g.box(14, 26, 16, 24, 29, 33, "#FFF4E3")
    g.box(17, 23, 15, 16, 30, 32, "#27B7C9"); g.box(28, 32, 18, 22, 29, 31, "#FF3D6E"); g.box(7, 11, 18, 22, 29, 30, "#3B3450")
    g.box(10, 30, 26, 27, 12, 24, "#1C2146")
    for k, c in enumerate(["#FF5C7A", "#FFD25E", "#6CC25F", "#27B7C9", "#7B5BE0"]): g.box(11+k*4, 13+k*4, 26, 28, 13, 15+(k*5) % 8, c)
    for x in range(N):
        for z in range(N):
            r = np.hypot(x-19.5, z-18)
            if r < 8.3: g.box(x, x+1, 8 if r > 5.8 else 10, 15, z, z+1, "#4A4170" if r > 5.8 else "#1C2146" if r > 3.4 else "#27B7C9")
    g.box(16, 18, 9, 10, 20, 22, "#FFFFFF")
    return g
for name, g in (("kanban", kanban()), ("share", share()), ("camera", camera()), ("phone", phone()), ("computer", computer()), ("coffee", coffee())):
    fs = []
    for i in range(F):
        w = 2*np.pi*i/F; az = w; a = w+np.radians(235); e = np.radians(48)
        # light follows the camera so every side stays bright
        a = -az + np.radians(235)
        sun = np.array([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)])
        img = np.zeros((S, S, 3)); m = np.zeros((S, S), np.uint8)
        render(g.occ, g.col, g.emi, g.wat, img.copy(), np.ones(3), S, S, 6., az, np.radians(24), np.array([20., 20., 20.]),
               sun, np.array([.95, .88, .78]), np.array([.5, .48, .6]), np.zeros((1, 4)), np.zeros(3), 0., img, m)
        q = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).quantize(63, dither=0)
        d = np.array(q); d[m == 0] = 63; pal = (q.getpalette() + [0]*192)[:189] + [0, 0, 0]
        o = Image.fromarray(d.astype(np.uint8), "P"); o.putpalette(pal); fs.append(o)
    fs[0].save(f"{sys.argv[1]}/{name}.gif", save_all=True, append_images=fs[1:], duration=80, loop=0, transparency=63, disposal=2, optimize=False)
