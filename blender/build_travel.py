"""Buduje miejsca wakacyjne i eksportuje web/travel-models.glb + .js.
Uruchom: /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/build_travel.py
Teren opisują funkcje h(x, z) w układzie gry (z = -y w Blenderze); gra odczytuje wysokości prosto z siatki Ground*.
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
random.seed(21)
C = {k: rgb(v) for k, v in dict(grass='#7cc552', grass2='#a9dc62', dark='#4b9a45', rock='#8d8896', rock2='#b9b3bd', snow='#ffffff', snow2='#d3e4f6',
     path='#e6cb92', sand='#fbe3ae', sand2='#e2bd80', mud='#a98a5c', wood='#a8692f', dwood='#7a4b30').items()}
n2 = lambda x, z, f, o=0: noise.noise(Vector((x * f, z * f, o)))

def terrain(name, x0, x1, z0, z1, step, h, col):
    g = Part(name); nx, nz = round((x1 - x0) / step), round((z1 - z0) / step); rows = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            x, z = x0 + i * step, z0 + j * step; y = h(x, z)
            v = g.bm.verts.new((x, -z, y)); e = .5
            sl = math.hypot(h(x + e, z) - h(x - e, z), h(x, z + e) - h(x, z - e))
            v[g.col] = (*col(x, z, y, sl), 1); row.append(v)
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(nx):
            f = g.bm.faces.new((a[i], b[i], b[i + 1], a[i + 1])); f.smooth = True
    g.done()

def cone(x, z, cx, cz, H, R, k=1.2):
    r = math.hypot(x - cx, z - cz)
    return H * max(0, 1 - r / R) ** k

# ================================================================ GÓRY LATEM
RANGE = [(-25, -39, 25, 21), (3, -47, 29, 21), (29, -38, 23, 20), (-39, -14, 19, 15), (40, -14, 18, 14), (-14, -45, 20, 14), (17, -45, 20, 14)]
trail = lambda z: 2.6 * math.sin(z * .42)
def h_mount(x, z):
    y = .25 * n2(x, z, .16) + .1
    top = min(12.2, cone(x, z, 0, -20, 13.4, 19, 1.15)); y += top + top * .05 * n2(x, z, .5, 4)
    for cx, cz, H, R in RANGE:
        c = cone(x, z, cx, cz, H, R, 1.35); y = max(y, c * (1 + .22 * n2(x, z, .23, 7)) + (.4 if c else 0) * n2(x, z, .7, 2))
    r = math.hypot(x - 11, z - 3)
    return y - 1.5 * smooth(5.2, 2.6, r) * (1 if y < 2 else 0)
def c_mount(x, z, y, sl):
    c = mix(C['grass'], C['grass2'], .5 + n2(x, z, .2, 5))
    if math.hypot(x - 11, z - 3) < 5.4: c = mix(c, C['sand2'], smooth(5.4, 4.6, math.hypot(x - 11, z - 3)))
    c = mix(c, mix(C['rock'], C['rock2'], .5 + n2(x, z, .6)), max(smooth(6, 9, y + 2 * n2(x, z, .4)), smooth(1.0, 1.5, sl)))
    c = mix(c, C['snow'], smooth(12.6, 14.5, y + 2 * n2(x, z, .5, 3)))
    if -19.5 < z < 7: c = mix(c, C['path'], smooth(1.7, .5, abs(x - trail(z))))
    return c
terrain('GroundMount', -44, 44, -52, 22.4, .8, h_mount, c_mount)
w = Part('LakeWater'); w.lathe([(5.4 * i / 14, -.3) for i in range(15)], lambda p: mix(rgb('#2f9fd0'), rgb('#9fe6ee'), smooth(3, 5.2, math.hypot(p.x, p.y))), seg=40); w.done()

# ================================================================ RZEKA
rz = lambda x: -5 + 2.2 * math.sin(x * .16)
def h_river(x, z):
    d = abs(z - rz(x)); bank = .32 + .22 * n2(x, z, .2) + .25 * smooth(4.5, 9, d)
    y = -1.5 + (bank + 1.5) * smooth(2.9, 5.0, d)
    hill = smooth(-15, -32, z) * (9 + 5 * n2(x, z, .09, 3)) + smooth(24, 38, abs(x)) * 4 * smooth(4, 9, d)
    return y + hill
def c_river(x, z, y, sl):
    d = abs(z - rz(x)); c = mix(C['grass'], C['grass2'], .5 + n2(x, z, .2, 5) * 1.1)
    c = mix(c, C['dark'], smooth(1.5, 7, y)); return mix(c, C['sand2'], smooth(6.0, 4.9, d + .5 * n2(x, z, .5)))
terrain('GroundRiver', -40, 40, -40, 20, 1, h_river, c_river)
w = Part('RiverWater'); rows = []
for i in range(0, 161):
    x = -40 + i * .5; row = []
    for k in range(-8, 9):
        t = k / 8; v = w.bm.verts.new((x, -(rz(x) + t * 5.3), -.25))
        c = mix(rgb('#2d9bc9'), rgb('#a5e8ea'), smooth(.55, .92, abs(t)))
        v[w.col] = (*mix(c, rgb('#5cc0dd'), smooth(.25, .5, n2(x * .25, t * 6, 1, 2))), 1); row.append(v)
    rows.append(row)
for a, b in zip(rows, rows[1:]):
    for k in range(16): w.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])).smooth = True
w.done()

# ================================================================ TROPIKI
def h_trop(x, z):
    a = math.atan2(z, x); r = math.hypot(x, z) / (1 + .09 * math.sin(a * 2 + 1) + .06 * math.sin(a * 5))
    y = .55 + .2 * n2(x, z, .2) * smooth(15, 12, r) - 1.9 * smooth(14.5, 20, r)
    q = math.hypot(x, z + 9); v = 8.6 * max(0, 1 - q / 8.8) ** 1.12
    if q < 1.7: v = 8.6 * (1 - 1.7 / 8.8) ** 1.12 - 1.5 * smooth(1.7, .7, q)
    y += v * (1 + .05 * n2(x, z, .9))
    return y - 1.9 * smooth(3.7, 2.0, math.hypot(x - 7.5, z - 5.5))
def c_trop(x, z, y, sl):
    r = math.hypot(x, z); q = math.hypot(x, z + 9); lag = math.hypot(x - 7.5, z - 5.5)
    c = mix(C['sand'], C['sand2'], smooth(.2, -.2, y))
    c = mix(c, mix(rgb('#4fae4e'), rgb('#93d455'), .5 + n2(x, z, .25)), smooth(12.5, 10.5, r + 2.5 * n2(x, z, .2, 6)) * smooth(3.6, 4.8, lag) * smooth(2.5, 4.5, math.hypot(x, z - 8)))
    c = mix(c, mix(rgb('#5b4038'), rgb('#8a6354'), .5 + n2(x, z, .7)), smooth(8.2, 6.4, q))
    a = math.atan2(z + 9, x)
    if q < 6.5: c = mix(c, rgb('#ff6a1f'), smooth(.82, .95, math.sin(a * 5 + .5 * math.sin(q * 1.6))) * smooth(6.5, 3.5, q))
    return c
terrain('GroundTrop', -26, 26, -26, 26, .65, h_trop, c_trop)
w = Part('Sea'); w.lathe([(r, -.12) for r in (0, 5, 10, 14, 17, 20, 24, 30, 45, 120)],
    lambda p: mix(mix(rgb('#a4f0df'), rgb('#35c9cf'), smooth(17, 23, math.hypot(p.x, p.y))), rgb('#1b86c4'), smooth(26, 80, math.hypot(p.x, p.y))), seg=64); w.done()
w = Part('Lava'); w.lathe([(0, .02), (.5, 0), (1.0, .02), (1.35, 0)], lambda p: mix(rgb('#ffe45c'), rgb('#ff4a12'), math.hypot(p.x, p.y) / 1.3), seg=24, wobble=lambda i, t: 1 + .1 * math.sin(t * 5)); w.done()

# ================================================================ STOK NARCIARSKI
LEN = 262; JUMPS = [(48, -3), (100, 3), (152, 0), (205, -2)]
def run(s):
    s = max(0, s); y = -.3 * (s * s / 24 if s < 12 else s - 6)
    if s > LEN - 26: k = min(26, s - (LEN - 26)); y = -.3 * (LEN - 26 - 6) - .3 * (k - k * k / 52)
    return y + .45 * math.sin(s * .13) * smooth(14, 30, s) * smooth(LEN - 20, LEN - 40, s)
def h_ski(x, z):
    s = -z - 3; y = run(s) + .22 * max(0, abs(x) - 9) ** 1.55 + .12 * n2(x, z, .3) * smooth(5, 15, s)
    for sj, xj in JUMPS:
        if sj - 8 <= s <= sj: y += 1.7 * ((s - sj + 8) / 8) ** 2 * smooth(3.4, 2.4, abs(x - xj))
    return y
def c_ski(x, z, y, sl):
    c = mix(C['snow'], C['snow2'], .35 + .9 * n2(x, z, .25)); s = -z - 3
    for sj, xj in JUMPS:
        if sj - 2.5 <= s <= sj and abs(x - xj) < 2.6: c = rgb('#ff8f5a')
    return c
terrain('GroundSki', -20, 20, -292, 16, 1, h_ski, c_ski)
cb = Part('SkiCable')
for dx in (-.8, .8): cb.tube([(-14.5 + dx, 3 + k * 6, h_ski(-14.5, -3 - k * 6) + 5.6) for k in range(44)], [.035] * 44, '#4a4652', seg=5)
cb.done()
o = Part('LiftPole'); o.tube([(0, 0, -.5), (0, 0, 5.6)], [.2, .14], '#7f8794', seg=10); o.box((0, 0, 5.62), (2.1, .2, .18), '#e0303f'); o.done()
o = Part('LiftChair'); o.tube([(0, 0, 0), (0, 0, -1.5)], [.035, .035], '#4a4652', seg=6); o.box((0, -.2, -1.95), (1.3, .5, .09), '#ffd046'); o.box((0, .06, -1.6), (1.3, .08, .65), '#ffd046'); o.done()
for nm, c in (('GateRed', '#e0303f'), ('GateBlue', '#2f7fd6')):
    o = Part(nm); o.tube([(0, 0, -.4), (0, 0, 1.75)], [.055, .05], c, seg=8); o.box((.34, 0, 1.35), (.62, .04, .6), c, bevel=.01); o.done()
o = Part('Finish')
for s in (-1, 1): o.tube([(s * 6, 0, -.6), (s * 6, 0, 8.0)], [.18, .16], '#2f8f83', seg=10); o.ball((s * 6, 0, 8.1), .24, '#ffd046', seg=12)
for i in range(16):
    for k in range(2): o.box((-5.6 + i * .75, 0, 7.0 + k * .5), (.75, .1, .5), '#ffffff' if (i + k) % 2 else '#2b1a1c', bevel=.005)
o.done()
o = Part('Snowman'); W = lambda p: mix(C['snow2'], C['snow'], .4 + p.z * .5)
o.ball((0, 0, .45), .55, W, seg=20); o.ball((0, 0, 1.15), .4, W, seg=20); o.ball((0, 0, 1.68), .29, W, seg=18)
o.tube([(0, -.26, 1.68), (0, -.6, 1.65)], [.06, .005], '#ff8a2a', seg=8)
for s in (-1, 1): o.ball((s * .1, -.26, 1.77), .035, '#2b1a1c', seg=8); o.tube([(s * .35, 0, 1.25), (s * .85, -.05, 1.55)], [.035, .02], '#7a4b30', seg=6)
o.tube([(.3 * math.cos(k * .3927), .3 * math.sin(k * .3927), 1.42) for k in range(17)], [.075] * 17, '#e0303f', seg=8)
o.lathe([(.36, 1.9), (.36, 1.94), (.22, 1.95), (.21, 2.3), (0, 2.31)], '#2f4a8a', seg=18); o.done()

# ================================================================ REKWIZYTY
o = Part('Peak')
def pk(p):
    return mix(mix(rgb('#7c86a3'), rgb('#a5aec6'), p.z / 20), C['snow'], smooth(11, 15, p.z + 3 * noise.noise(p * .35)))
o.lathe([(18 * (1 - t) ** .9, 24 * t) for t in (0, .12, .25, .4, .55, .7, .84, .95, 1)], pk, seg=22, flat=True, wobble=lambda i, t: 1 + .3 * noise.noise(Vector((math.cos(t) * 2, math.sin(t) * 2, i * .5)))); o.done()
o = Part('Tent'); o.lathe([(1.75, 0), (1.62, .16), (0, 2.0)], lambda p: rgb('#ff9a3c') if p.z > .1 else rgb('#d9702a'), seg=4, flat=True)
o.tube([(0, -.98, .03), (0, -.55, 1.12)], [.42, .01], '#5a2f26', seg=3, flat_y=.25)
o.tube([(0, 0, 1.95), (0, 0, 2.5)], [.03, .03], '#7a4b30', seg=6); o.box((.2, 0, 2.38), (.4, .03, .24), '#e0303f', bevel=.005); o.done()
o = Part('Campfire')
for k in range(8): a = k * math.pi / 4; o.ball((.55 * math.cos(a), .55 * math.sin(a), .08), (.17, .15, .13), '#9a95a3', seg=8, flat=True)
for k in range(4): a = k * math.pi / 4 + .3; o.tube([(-.4 * math.cos(a), -.4 * math.sin(a), .08), (.3 * math.cos(a), .3 * math.sin(a), .3)], [.07, .06], '#7a4b30', seg=8)
o.done()
o = Part('CampFlame')
for x, y, hh, ww in ((0, 0, .85, .24), (-.17, .06, .5, .15), (.17, -.05, .55, .15)):
    o.tube([(x, y, .12), (x, y, .12 + hh * .3), (x + .03, y, .12 + hh * .65), (x, y, .12 + hh)], [ww * .7, ww, ww * .55, .003], lambda p: mix(rgb('#ffe066'), rgb('#ff5a1f'), (p.z - .2) / .6), seg=12)
o.done()
o = Part('Flag'); o.tube([(0, 0, -.3), (0, 0, 2.7)], [.06, .05], '#fff6e4', seg=8); o.ball((0, 0, 2.75), .1, '#ffd046', seg=10)
o.box((.62, 0, 2.2), (1.15, .05, .78), '#fff6e4', bevel=.01); o.ball((.62, 0, 2.15), (.21, .05, .25), '#e0303f', seg=14); o.ball((.62, 0, 2.38), (.17, .055, .06), '#4fa83a', seg=10)
for k in range(7): a = k * .9; o.ball((.42 * math.cos(a), .42 * math.sin(a), .1), (.24, .2, .17), '#a39eac', seg=8, flat=True)
o.done()
o = Part('Signpost'); o.tube([(0, 0, -.2), (0, 0, 1.7)], [.08, .07], C['wood'] and '#8a5226', seg=8)
o.box((.25, -.08, 1.42), (1.0, .07, .3), '#e0ab62'); o.box((-.2, -.08, 1.02), (.9, .07, .28), '#d69a5a'); o.ball((.66, -.13, 1.42), (.07, .02, .09), '#e0303f', seg=8); o.done()
o = Part('Sheep')
for i in range(26):
    z = 1 - (i + .5) / 13; a = i * 2.4; r = math.sqrt(max(0, 1 - z * z))
    o.ball((.3 * r * math.cos(a), .44 * r * math.sin(a) + .05, .62 + .27 * z), .17, lambda p: mix(rgb('#ddd3cf'), rgb('#ffffff'), (p.z - .3) / .5), seg=10)
o.ball((0, -.55, .82), (.17, .23, .19), '#4a3a3c', seg=16); o.ball((0, -.45, 1.0), (.19, .16, .11), '#ffffff', seg=12)
for s in (-1, 1):
    o.ball((s * .2, -.5, .88), (.1, .04, .055), '#4a3a3c', rot=(0, s * .4, 0), seg=8); o.ball((s * .09, -.72, .88), (.035, .025, .04), '#ffffff', seg=8); o.ball((s * .09, -.74, .88), .018, '#1a1012', seg=6)
    for y in (-.22, .3): o.tube([(s * .17, y, .45), (s * .17, y, 0)], [.06, .055], '#4a3a3c', seg=8)
o.done()

o = Part('Pier')
for k in range(12): o.box((0, -2.1 + k * .383, .37), (2.1, .34, .1), ('#c98a4b', '#b97a3f', '#d69a5a')[k % 3], bevel=.02)
for s in (-1, 1):
    for y in (-2.1, .1, 2.2): o.tube([(s * .95, y, -1.7), (s * .95, y, .72 if y > 0 else .55)], [.1, .1], '#7a4b30', seg=10)
    o.box((s * .8, 0, .28), (.14, 4.6, .12), '#7a4b30', bevel=.02)
o.lathe([(.16, .42), (.2, .74), (.17, .72), (.14, .5), (0, .5)], '#4a8fd6', (.68, 1.55, 0), seg=16); o.done()
o = Part('StepStone'); o.lathe([(.55, -1.3), (.8, -.6), (.78, -.1), (.68, .04), (0, .05)], lambda p: mix(rgb('#77727f'), rgb('#bdb7c2'), (p.z + .8) / .8), seg=11, flat=True, wobble=lambda i, t: 1 + .1 * math.sin(t * 3 + 1)); o.done()
o = Part('Canoe')
o.tube([(0, y, .3 + .28 * abs(y / 1.9) ** 3) for y in (-1.9, -1.6, -1, 0, 1, 1.6, 1.9)], [.04, .26, .42, .47, .42, .26, .04], '#d9402f', seg=18, flat_y=.62)
o.ball((0, 0, .53), (.36, 1.45, .06), '#7a4b30', seg=20)
for y in (-.6, .6): o.box((0, y, .58), (.78, .2, .05), '#e0ab62', bevel=.01)
o.tube([(.3, -.9, .62), (-.35, .8, .72)], [.03, .03], '#e0ab62', seg=6); o.ball((-.4, .95, .73), (.1, .22, .03), '#e0ab62', rot=(0, 0, .36), seg=10); o.done()
o = Part('Reed')
for k in range(7):
    a = k * .9; x, y, hh = .22 * math.cos(a), .22 * math.sin(a), .8 + .5 * random.random()
    o.tube([(x, y, -.4), (x * 1.3, y * 1.3, hh)], [.022, .012], '#5a9c3f', seg=5)
    if k % 2: o.tube([(x * 1.25, y * 1.25, hh - .1), (x * 1.3, y * 1.3, hh + .2)], [.05, .05], '#7a4b30', seg=8)
o.done()
o = Part('Duck'); o.ball((0, .05, .1), (.2, .3, .17), '#fff6e4', seg=16); o.tube([(0, .28, .15), (0, .42, .28)], [.1, .01], '#fff6e4', seg=8)
o.tube([(0, -.15, .15), (0, -.2, .4)], [.08, .07], '#2f8f5a', seg=10); o.ball((0, -.22, .44), .115, '#2f8f5a', seg=14); o.ball((0, -.36, .42), (.055, .1, .025), '#ffab2e', seg=10)
for s in (-1, 1): o.ball((s * .08, -.29, .48), .018, '#1a1012', seg=6); o.ball((s * .18, .08, .15), (.05, .2, .1), '#c9a27a', seg=10)
o.done()
o = Part('Fish'); o.ball((0, 0, 0), (.1, .32, .16), lambda p: mix(rgb('#ffd9b0'), rgb('#ff7a3c'), .5 + p.z * 4), seg=16, gloss=True); o.tube([(0, .26, 0), (0, .5, 0)], [.03, .17], '#ff7a3c', seg=8, flat_y=.25)
for s in (-1, 1): o.ball((s * .08, -.2, .04), .03, '#1a1012', seg=6)
o.done()

def palm(name, lean, hh):
    o = Part(name); pts = [Vector((lean * (t / 8) ** 2, 0, -.3 + hh * t / 8)) for t in range(9)]
    o.tube(pts, [.2 - .012 * t for t in range(9)], lambda p: mix(rgb('#9a6a3f'), rgb('#c4935c'), .5 + .5 * math.sin(p.z * 14)), seg=10); top = pts[-1]
    for k in range(9):
        a = k * .698; d = Vector((math.cos(a), math.sin(a), 0))
        o.tube([top + d * u + Vector((0, 0, ww)) for u, ww in ((0, 0), (.5, .28), (1.05, .25), (1.55, -.1), (1.9, -.62))], [.06, .24, .27, .19, .01], lambda p: mix(rgb('#1f7d47'), rgb('#6fc653'), (p.z - top.z + .6) / .9), seg=8, flat_y=.16)
    for k in range(3): o.ball(top + Vector((.17 * math.cos(k * 2.1), .17 * math.sin(k * 2.1), -.12)), .13, '#7a4b30', seg=10)
    o.done()
palm('PalmA', -.8, 4.1); palm('PalmB', .7, 3.4)
o = Part('TikiHut')
for x in (-1.4, 1.4):
    for y in (-1.1, 1.1): o.tube([(x, y, -.2), (x, y, 2.1)], [.11, .1], '#8a5226', seg=8)
o.box((0, .95, .85), (2.7, .1, 1.5), '#d8a860', bevel=.02); o.box((0, -1.15, .55), (2.6, .45, 1.0), '#c98a4b', bevel=.04); o.box((0, -1.2, 1.08), (2.9, .65, .1), '#e0ab62', bevel=.03)
o.lathe([(2.35, 1.85), (2.2, 2.0), (1.3, 2.7), (.3, 3.4), (0, 3.45)], lambda p: mix(rgb('#b98a3e'), rgb('#f0d27c'), .5 + .5 * math.sin(math.atan2(p.y, p.x) * 24)), seg=48, wobble=lambda i, t: 1 + (.05 * math.sin(t * 24) if i < 2 else 0))
for x, c in ((-.7, '#ff7f93'), (0, '#ffd046'), (.7, '#7fd0c0')):
    o.lathe([(0, 1.13), (.11, 1.13), (.03, 1.17), (.03, 1.27), (.14, 1.42), (.13, 1.5), (0, 1.5)], c, (x, -1.25, 0), seg=14, gloss=True); o.tube([(x + .03, -1.25, 1.45), (x + .1, -1.25, 1.75)], [.014, .014], '#ffffff', seg=5)
o.done()
o = Part('Totem')
for k, c in enumerate(('#c9622f', '#2f8f83', '#ffb52e')):
    z = .4 + k * .72; o.lathe([(.36, z - .36), (.4, z - .3), (.4, z + .3), (.36, z + .36)], c, seg=16)
    for s in (-1, 1): o.ball((s * .15, -.36, z + .1), (.1, .07, .1), '#fff6e4', seg=10); o.ball((s * .15, -.42, z + .1), .045, '#2b1a1c', seg=8)
    o.box((0, -.4, z - .14), (.36, .08, .11), '#fff6e4', bevel=.02)
for s in (-1, 1): o.box((s * .55, 0, 1.95), (.5, .1, .32), '#e0303f', rot=(0, -s * .3, 0), bevel=.03)
o.lathe([(.4, 2.2), (.1, 2.25), (0, 2.25)], '#8a5226', seg=16); o.done()
o = Part('Chest'); o.box((0, 0, .28), (1.0, .65, .56), '#8a5226', bevel=.04); o.box((0, .3, .85), (1.0, .14, .6), '#a8692f', rot=(-.35, 0, 0), bevel=.04)
for x in (-.38, .38): o.box((x, 0, .29), (.09, .69, .58), '#ffd046', bevel=.01)
for k in range(16): o.ball((random.uniform(-.36, .36), random.uniform(-.2, .16), .6 + random.random() * .1), (.11, .11, .13), '#e3223a' if k % 4 else '#ffd046', seg=10, gloss=True)
o.done()
o = Part('Crab'); o.ball((0, 0, .17), (.26, .18, .12), '#ff6a3c', seg=16)
for s in (-1, 1):
    o.tube([(s * .08, -.12, .24), (s * .09, -.14, .38)], [.02, .02], '#ff6a3c', seg=6); o.ball((s * .09, -.15, .4), .045, '#ffffff', seg=8); o.ball((s * .09, -.19, .4), .022, '#1a1012', seg=6)
    o.ball((s * .36, -.2, .22), (.12, .09, .08), '#ff4a24', seg=10)
    for k in range(3): o.tube([(s * .2, -.05 + k * .08, .16), (s * .4, -.08 + k * .11, .14), (s * .46, -.09 + k * .12, 0)], [.03, .025, .01], '#e6552c', seg=6)
o.done()
pa = Part('Parrot'); pa.ball((0, 0, 0), (.15, .28, .16), '#e0303f', seg=14); pa.ball((0, -.26, .13), .13, '#e0303f', seg=14); pa.tube([(0, -.36, .14), (0, -.46, .08)], [.06, .01], '#ffd046', seg=8); pa.tube([(0, .22, 0), (0, .7, -.05)], [.08, .02], '#2f7fd6', seg=8, flat_y=.4)
for s in (-1, 1): pa.ball((s * .1, -.32, .17), .025, '#1a1012', seg=6)
pa.done()
for s, nm in ((-1, 'ParrotWingL'), (1, 'ParrotWingR')):
    q = Part(nm, (s * .1, 0, .06), pa); q.ball((s * .4, .03, .06), (.34, .17, .03), lambda p: mix(rgb('#ffd046'), rgb('#2f7fd6'), abs(p.x) * 1.6), seg=12); q.done()

# ================================================================ STROJE (układ współrzędnych kota)
HP = (0, -.28, .82)
def hat(name, brim, crown, colr, band):
    o = Part(name, HP); c = (0, -.42, 0)
    o.lathe([(0, 1.36), (brim, 1.33), (brim + .02, 1.36), (brim, 1.385), (crown, 1.42), (crown * .96, 1.6), (crown * .75, 1.68), (0, 1.69)], colr, c, seg=30)
    o.lathe([(crown + .012, 1.41), (crown + .008, 1.49)], band, c, seg=30); return o
o = hat('HatHike', .3, .2, '#4b7a3e', '#8a5226'); o.tube([(.19, -.42, 1.45), (.27, -.4, 1.68), (.26, -.36, 1.88)], [.02, .055, .005], '#e0303f', seg=8, flat_y=.35); o.done()
hat('HatStraw', .4, .22, lambda p: mix(rgb('#e5bf62'), rgb('#ffe9a3'), .5 + .5 * math.sin(math.hypot(p.x, p.y + .42) * 70)), '#e0303f').done()
o = Part('HatSki', HP); o.lathe([(.335, 1.27), (.355, 1.33), (.335, 1.4)], '#fff6e4', (0, -.42, 0), seg=30)
o.lathe([(.32, 1.38), (.3, 1.5), (.2, 1.64), (0, 1.7)], lambda p: rgb('#2f7fd6') if math.sin(p.z * 45) > -.3 else rgb('#ffffff'), (0, -.42, 0), seg=30); o.ball((0, -.42, 1.76), .11, '#ff9dbd', seg=14)
HCx, HSx = Vector((0, -.46, 1.04)), Vector((.5, .41, .4))
hy = lambda x, z: HCx.y - HSx.y * math.sqrt(max(0, 1 - (x / HSx.x) ** 2 - ((z - HCx.z) / HSx.z) ** 2))
o.tube([(x, hy(x, 1.06) - .035, 1.06) for x in [-.4 + .8 * k / 14 for k in range(15)]], [.05] + [.135] * 13 + [.05], '#ffffff', seg=12, flat_y=.45)
o.tube([(x, hy(x, 1.06) - .062, 1.06) for x in [-.35 + .7 * k / 12 for k in range(13)]], [.03] + [.1] * 11 + [.03], lambda p: mix(rgb('#ff8f2e'), rgb('#ff4f7a'), .5 + p.x), seg=12, flat_y=.45, gloss=True)
o.tube([(.51 * math.cos(a), -.46 + .43 * math.sin(a), 1.07) for a in [-.35 + (math.pi + .7) * k / 24 for k in range(25)]], [.035] * 25, '#2b2f45', seg=8); o.done()
BP = (0, .1, .5)
ring = lambda k, n, r=1: ((.29 * r * math.cos(2 * math.pi * k / n), -.29 + .14 * r * math.sin(2 * math.pi * k / n), .74 + .09 * r * math.sin(2 * math.pi * k / n)))
o = Part('Scarf', BP); o.tube([ring(k, 24) for k in range(25)], [.075] * 25, lambda p: rgb('#e0303f') if math.sin(math.atan2(p.y + .29, p.x) * 9) > 0 else rgb('#fff6e4'), seg=10)
o.tube([(.17, -.44, .68), (.2, -.52, .5), (.21, -.52, .33)], [.07, .08, .075], '#e0303f', seg=8, flat_y=.4); o.done()
o = Part('Lei', BP); cs = ('#ff7fb0', '#ffffff', '#ffd046', '#ff9a3c')
for k in range(15):
    p = Vector(ring(k, 15, 1.12)); o.ball(p, .062, cs[k % 4], seg=8)
    for q in range(5): a = q * 1.2566 + k; o.ball(p + Vector((.06 * math.cos(a), -.02, .06 * math.sin(a))), (.042, .025, .042), cs[k % 4], seg=6)
o.done()
o = Part('Skis')
for s in (-1, 1):
    o.tube([(s * .2, 1.05, .035), (s * .2, .4, .03), (s * .2, -.5, .03), (s * .2, -1.05, .045), (s * .2, -1.3, .14), (s * .2, -1.42, .27)], [.1, .115, .115, .115, .1, .03], lambda p: mix(rgb('#e0303f'), rgb('#ffd046'), smooth(-.2, -.9, p.y)), seg=10, flat_y=.22, gloss=True)
o.done()

UP = ('Ground', 'Lake', 'River', 'Sea', 'Lava')
export('travel', 'travel-models', 'TRAVEL_GLB', open_up=lambda n: n.startswith(UP))
