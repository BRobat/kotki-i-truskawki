"""Buduje wszystkie modele gry i eksportuje web/models.glb + web/models.js.
Uruchom: /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/build_models.py
Przód postaci = -Y w Blenderze (czyli +Z w three.js). Kolory są w atrybucie wierzchołków "Col".
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

# ---------------------------------------------------------------- KOT
ORANGE, STRIPE, CREAM, PINK = rgb('#f39a3d'), rgb('#c9621b'), rgb('#fff3de'), rgb('#f58a94')

def body_col(p):
    s = smooth(.35, .75, math.sin(p.y * 17)) * smooth(.5, .66, p.z)
    c = mix(ORANGE, STRIPE, s)
    c = mix(c, CREAM, smooth(.46, .36, p.z))
    return mix(c, CREAM, smooth(-.24, -.36, p.y) * smooth(.8, .6, p.z))

HC, HS = Vector((0, -.46, 1.04)), Vector((.5, .41, .4))
def head_y(x, z):
    return HC.y - HS.y * math.sqrt(max(0, 1 - ((x - HC.x) / HS.x) ** 2 - ((z - HC.z) / HS.z) ** 2))

def head_col(p):
    top = smooth(1.2, 1.3, p.z)
    s = max(smooth(.045, .025, abs(p.x)), smooth(.045, .025, abs(abs(p.x) - .13))) * top
    side = smooth(.35, .42, abs(p.x)) * smooth(.5, .8, math.sin(p.z * 34))
    c = mix(ORANGE, STRIPE, max(s, side))
    face = smooth(.3, .2, math.hypot(p.x, (p.z - .86) * 1.15)) * smooth(-.55, -.68, p.y)
    return mix(c, CREAM, face)

cat = Part('Cat').done()
body = Part('CatBody', (0, .1, .5), cat)
body.ball((0, .1, .56), (.35, .52, .34), body_col, seg=64,
          deform=lambda v: Vector((v.x * (1 + .12 * v.y), v.y, v.z)))
body.done()

head = Part('CatHead', (0, -.28, .82), body)
head.ball(HC, HS, head_col, seg=80, deform=lambda v: Vector((v.x * (1 + .1 * max(0, -v.z)), v.y, v.z)))
for s in (-1, 1):
    base = Vector((s * .29, -.42, 1.25)); tip = Vector((s * .43, -.44, 1.68))
    ts = [0, .25, .5, .75, .9, 1]; rs = [.2, .165, .12, .068, .034, .005]
    head.tube([base.lerp(tip, t) for t in ts], rs, lambda p: mix(ORANGE, STRIPE, smooth(1.5, 1.62, p.z)), seg=20, flat_y=.5)
    o = Vector((0, -.055, .0))
    head.tube([base.lerp(tip, .06 + t * .76) + o * (1 - .5 * t) for t in ts], [r * .68 for r in rs], '#f7a3a6', seg=16, flat_y=.5)
    # oczy
    x, z = s * .205, 1.04
    y = head_y(x, z)
    head.ball((x, y + .012, z), (.088, .045, .112), '#2b1a1c', rot=(0, 0, s * .38), seg=28, gloss=True)
    head.ball((x - .026, y - .036, z + .044), (.031, .014, .034), '#ffffff', seg=12, gloss=True)
    head.ball((x + .032, y - .03, z - .046), (.015, .009, .017), '#ffffff', seg=10, gloss=True)
    # policzki, pyszczek, wąsy
    x, z = s * .33, .915
    head.ball((x, head_y(x, z) + .005, z), (.068, .02, .042), '#f58a7c', rot=(0, 0, s * .75), seg=16)
    head.ball((s * .06, head_y(0, .9) + .015, .895), (.082, .06, .062), '#fff8ec', seg=20)
    for k in (-1, 0, 1):
        a = Vector((s * .13, head_y(.13, .9) - .012, .9 + k * .022))
        head.tube([a, a + Vector((s * .2, -.03, k * .03 + .015)), a + Vector((s * .4, .03, k * .07 - .005))],
                  [.006, .005, .002], '#fffaf0', seg=5)
head.ball((0, head_y(0, .95) - .03, .945), (.042, .03, .028), '#ea5f70', seg=16, gloss=True)
head.done()

# obroża z dzwoneczkiem
collar = Part('CatCollar', (0, -.28, .8), body)
ring = [Vector((.27 * math.cos(a), -.285 + .1 * math.sin(a), .735 + .16 * -math.sin(a) * -.55)) for a in [2 * math.pi * k / 24 for k in range(25)]]
collar.tube(ring, [.032] * 25, '#2f8f83', seg=8)
collar.ball((0, -.43, .64), .06, '#ffd046', seg=16, gloss=True)
collar.done()

for nm, x, y in (('CatLegFL', .18, -.2), ('CatLegFR', -.18, -.2), ('CatLegBL', .2, .42), ('CatLegBR', -.2, .42)):
    leg = Part(nm, (x, y, .42), body)
    leg.tube([(x, y, .48), (x, y, .34), (x, y, .2), (x, y, .08), (x, y, .03)], [.12, .125, .108, .11, .08],
             lambda p: mix(CREAM, ORANGE, smooth(.16, .21, p.z)), seg=20)
    leg.ball((x, y - .035, .075), (.118, .15, .075), '#fff3de', seg=20)
    leg.done()

prev, p = body, Vector((0, .56, .68))
for i in range(6):
    ang = .55 + i * .17
    q = p + Vector((0, math.cos(ang), math.sin(ang))) * .15
    c = '#fff3de' if i == 5 else ('#c9621b' if i % 2 else '#f39a3d')
    seg = Part(f'CatTail{i}', p, prev)
    r = .085 - i * .003
    seg.tube([p, p.lerp(q, .5), q], [r, r, r], c, seg=16)
    seg.ball(q, r, c, seg=16); 
    if i == 0: seg.ball(p, r, c, seg=16)
    seg.done(); prev, p = seg, q

basket = Part('CatBasket', (0, .2, .84), body)
wick = lambda p: mix(rgb('#a8692f'), rgb('#e0ab62'), .5 + .5 * math.sin(math.atan2(p.y - .2, p.x) * 14) * math.sin(p.z * 75))
basket.lathe([(.0, .84), (.2, .84), (.235, .9), (.265, .97), (.285, 1.05), (.25, 1.05), (.235, .97), (.2, .92), (0, .92)], wick, (0, .2, 0), seg=56)
rim = [Vector((.27 * math.cos(a), .2 + .27 * math.sin(a), 1.055)) for a in [2 * math.pi * k / 32 for k in range(33)]]
basket.tube(rim, [.034] * 33, '#c98a45', seg=8)
strap = [Vector((.375 * math.cos(a), .2, .56 + .36 * math.sin(a))) for a in [2 * math.pi * k / 32 for k in range(33)]]
basket.tube(strap, [.024] * 33, '#8a5226', seg=8)
basket.done()

# ---------------------------------------------------------------- TRUSKAWKI
def berry(name, lo, hi, seed, leaf='#4fa83a'):
    prof = [(0, 0), (.05, .008), (.1, .04), (.15, .1), (.195, .18), (.225, .27), (.23, .34), (.205, .405), (.15, .445), (.07, .455), (0, .45)]
    b = Part(name)
    b.lathe(prof, lambda p: mix(rgb(lo), rgb(hi), p.z / .42), seg=28, gloss=True)
    def rad(z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return .1
    for i in range(38):
        z = .05 + .33 * (i / 37); a = i * 2.39996; r = rad(z)
        b.ball((r * math.cos(a), r * math.sin(a), z), (.007, .011, .017), seed, rot=(0, -.3, a), seg=6)
    for i in range(7):
        a = 2 * math.pi * i / 7; d = Vector((math.cos(a), math.sin(a), 0))
        b.tube([Vector((0, 0, .46)) + d * t + Vector((0, 0, h)) for t, h in ((.0, .005), (.08, .015), (.16, -.005), (.24, .0), (.27, .03))],
               [.03, .05, .045, .02, .002], leaf, seg=8, flat_y=.25)
    b.tube([(0, 0, .45), (.01, 0, .52), (.04, 0, .58)], [.022, .018, .02], '#6dbb4a', seg=8)
    b.done()
berry('Berry', '#c80f26', '#f2303c', '#ffd877')
berry('GoldBerry', '#f09a00', '#ffd53a', '#fff6c8')

# ---------------------------------------------------------------- KRZACZEK
bush = Part('Bush')
for i in range(22):
    a = i * 2.4; t = i / 22; r = .1 + .45 * t; h = .42 - .26 * t
    g = mix(rgb('#6cc04a'), rgb('#2f7d33'), t * .8 + random.random() * .2)
    bush.ball((r * math.cos(a), r * math.sin(a), h), (.2, .15, .045), lambda p, g=g: g, rot=(0, .25 + t * .5, a), seg=12)
for a, r in ((.5, .5), (2.4, .52), (4.4, .5)):
    x, y = r * math.cos(a), r * math.sin(a)
    bush.ball((x, y, .17), (.085, .085, .11), '#e3223a', seg=14, gloss=True)
    bush.ball((x, y, .28), (.07, .07, .015), '#4fa83a', seg=8)
for a in (1.4, 3.4, 5.5):
    c = Vector((.3 * math.cos(a), .3 * math.sin(a), .43))
    for k in range(5):
        b = k * 1.2566
        bush.ball(c + Vector((.055 * math.cos(b), .055 * math.sin(b), 0)), (.042, .042, .014), '#ffffff', seg=8)
    bush.ball(c + Vector((0, 0, .012)), (.03, .03, .02), '#ffd046', seg=8)
bush.done()

# ---------------------------------------------------------------- DRZEWA
def make_tree(name, dark, light):
    tree = Part(name)
    tree.tube([(0, 0, -.1), (0, 0, .15), (.03, 0, .8), (-.02, .02, 1.5), (0, 0, 2.1)], [.38, .25, .19, .17, .12], '#8d5a36', seg=12)
    tree.tube([(0, 0, 1.2), (.3, 0, 1.6), (.55, 0, 2)], [.09, .08, .05], '#8d5a36', seg=8)
    leafc = lambda p: mix(rgb(dark), rgb(light), (p.z - 1.5) / 2.2)
    for loc, r in (((0, 0, 2.7), 1.0), ((.75, .1, 2.25), .68), ((-.7, .2, 2.3), .7), ((.1, -.65, 2.2), .66), ((0, .7, 2.3), .66), ((.2, -.1, 3.3), .66)):
        tree.ball(loc, (r, r, r * .88), leafc, seg=24, deform=lumpy(.22, 2.6))
    tree.done()
make_tree('Tree', '#2f8a46', '#a5d95a')
make_tree('TreeAutumn', '#b8431f', '#ffc044')
make_tree('TreeCherry', '#d9618f', '#ffd3e2')

def make_pine(name, dark, light):
    pine = Part(name)
    pine.tube([(0, 0, -.1), (0, 0, .3), (0, 0, 1)], [.26, .18, .15], '#7a4b30', seg=10)
    for z, r in ((.55, 1.0), (1.25, .8), (1.9, .58), (2.5, .36)):
        pine.lathe([(0, z + .1), (r * .8, z - .02), (r, z), (r * .55, z + .5), (r * .12, z + 1.02), (0, z + 1.08)],
                   lambda p, z=z: mix(rgb(dark), rgb(light), (p.z - z) / .9), seg=24,
                   wobble=lambda i, t: 1 + (.08 * math.sin(t * 8) if i < 4 else 0))
    pine.done()
make_pine('Pine', '#1d6b52', '#59ab68')
make_pine('PineSnow', '#3f8f86', '#ffffff')

# ---------------------------------------------------------------- DROBIAZGI
rock = Part('Rock')
rock.ball((0, 0, .22), (.55, .45, .38), lambda p: mix(rgb('#8a8794'), rgb('#cfcad2'), p.z / .6), seg=10, deform=lumpy(.5, 1.6), flat=True)
rock.ball((.5, -.2, .1), (.24, .22, .18), '#a5a1ad', seg=8, deform=lumpy(.5, 1.6), flat=True)
rock.done()

def flower(name, petal, mid):
    f = Part(name)
    f.tube([(0, 0, 0), (.01, 0, .15), (0, 0, .3)], [.014, .012, .012], '#4b9c3e', seg=6)
    f.ball((.07, 0, .09), (.08, .03, .012), '#5cb04a', rot=(0, -.5, 0), seg=8)
    for k in range(6):
        a = k * math.pi / 3
        f.ball((.07 * math.cos(a), .07 * math.sin(a), .31), (.055, .036, .015), petal, rot=(0, -.2, a), seg=10)
    f.ball((0, 0, .32), (.04, .04, .028), mid, seg=10); f.done()
flower('FlowerWhite', '#ffffff', '#ffc52e')
flower('FlowerPink', '#ff9dbd', '#fff0b0')
flower('FlowerBlue', '#7fa4f5', '#fff0b0')

m = Part('Mushroom')
m.lathe([(0, 0), (.1, 0), (.085, .1), (.075, .22), (0, .24)], '#fff1da', seg=16)
m.lathe([(0, .2), (.2, .19), (.225, .22), (.2, .32), (.13, .4), (0, .43)], '#e8553b', seg=20)
for a, r, z in ((0, .0, .43), (.3, .16, .37), (1.6, .17, .36), (2.8, .15, .375), (4.1, .17, .36), (5.2, .15, .375)):
    m.ball((r * math.cos(a), r * math.sin(a), z), (.036, .036, .022), '#fff7ea', seg=8)
m.done()

g = Part('Grass')
for i in range(6):
    a = i * 1.05 + random.random() * .5; d = Vector((math.cos(a), math.sin(a), 0)); h = .16 + random.random() * .1
    g.tube([d * .03, d * .05 + Vector((0, 0, h * .6)), d * .12 + Vector((0, 0, h))], [.022, .017, .001],
           lambda p: mix(rgb('#5fae45'), rgb('#b4e068'), p.z / .24), seg=4, flat_y=.4)
g.done()

fence = Part('Fence')
for x in (-.75, .75):
    fence.box((x, 0, .38), (.15, .15, .86), '#f6e6cb')
    fence.ball((x, 0, .84), (.09, .09, .08), '#f6e6cb', seg=10)
for z in (.32, .62): fence.box((0, 0, z), (1.6, .07, .13), '#fff6e4')
fence.done()

c = Part('Cloud')
for x, y, z, r in ((0, 0, 0, 1), (1.05, .1, -.15, .72), (-1.05, 0, -.18, .76), (.45, -.3, .35, .72), (-.45, .2, .3, .7), (1.75, 0, -.35, .42), (-1.75, 0, -.35, .45)):
    c.ball((x, y, z), (r, r * .8, r * .72), lambda p: mix(rgb('#d9ddf5'), rgb('#ffffff'), (p.z + .6) / .8), seg=20)
c.done()

# ---------------------------------------------------------------- DOMEK
def make_house(name, wall, roof1, roof2, ridge, door):
    h = Part(name)
    h.box((0, 0, 1.0), (3, 2.6, 2.0), wall, bevel=.08)
    h.box((0, 0, .15), (3.15, 2.75, .36), '#b8aeb0', bevel=.08)
    for s in (-1, 1):  # szczyty i dach
        for k in range(8):
            w = 1.42 - k * .18
            h.box((0, s * 1.2, 2.08 + k * .17), (w * 2, .18, .19), wall, bevel=.02)
        for k in range(6):
            t = k / 5
            h.box((s * (1.72 - t * 1.6), 0, 1.93 + t * 1.55), (.5, 3.3, .13), roof1 if k % 2 else roof2, rot=(0, s * .77, 0), bevel=.04)
    h.box((0, 0, 3.6), (.3, 3.36, .16), ridge, bevel=.05)
    h.box((.85, .5, 3.35), (.42, .42, 1.1), '#c98570', bevel=.04); h.box((.85, .5, 3.92), (.54, .54, .14), '#a9604f', bevel=.04)
    h.box((0, -1.33, .92), (.86, .12, 1.5), door, bevel=.05); h.ball((0, -1.33, 1.66), (.43, .06, .3), door, seg=20)
    h.ball((.28, -1.43, .92), .055, '#ffd046', seg=10, gloss=True)
    h.ball((0, -1.4, 1.45), (.13, .03, .11), '#ffe9a8', seg=14)
    for s in (-1, 1):
        h.box((s * 1.0, -1.32, 1.2), (.62, .1, .66), '#ffffff', bevel=.03); h.box((s * 1.0, -1.36, 1.2), (.48, .06, .52), '#8fd3ea', bevel=.02)
        h.box((s * 1.0, -1.39, 1.2), (.05, .05, .52), '#ffffff', bevel=.01); h.box((s * 1.0, -1.39, 1.2), (.48, .05, .05), '#ffffff', bevel=.01)
        h.box((s * 1.0, -1.44, .8), (.7, .24, .17), '#a8692f', bevel=.03)
        for k in range(4): h.ball((s * 1.0 - .24 + k * .16, -1.46, .94), .085, ('#ff9dbd', '#e3223a')[k % 2], seg=10)
    h.box((0, -1.62, .1), (1.1, .5, .2), '#cfc6c6', bevel=.05)
    h.done()
make_house('House', '#fff0d6', '#d93a45', '#ec5a58', '#b92c3b', '#2f8f83')
make_house('HouseBlue', '#fff7ea', '#2f6fb5', '#4a8fd6', '#21508a', '#e8a628')
make_house('HousePlum', '#ffe3cf', '#7a4a9c', '#9a68bd', '#5a3278', '#d9506b')

# ---------------------------------------------------------------- JEŻ
hog = Part('Hog').done()
hb = Part('HogBody', (0, 0, .25), hog)
hb.ball((0, .06, .32), (.34, .42, .3), '#6b4630', seg=24)
hb.ball((0, -.24, .26), (.24, .26, .2), '#f3d3a4', seg=24)
hb.tube([(0, -.36, .24), (0, -.5, .25), (0, -.58, .27)], [.13, .075, .03], '#f3d3a4', seg=14)
hb.ball((0, -.595, .285), .048, '#2b1a1c', seg=14, gloss=True)
for s in (-1, 1):
    hb.ball((s * .12, -.44, .35), (.036, .026, .045), '#2b1a1c', seg=12, gloss=True)
    hb.ball((s * .112, -.464, .368), .012, '#ffffff', seg=6, gloss=True)
    hb.ball((s * .19, -.23, .44), (.07, .03, .075), '#d9a06c', seg=12)
    hb.ball((s * .17, -.39, .25), (.035, .02, .025), '#f08c80', seg=8)
for i in range(150):
    z = 1 - (i + .5) / 150 * 1.25; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z))
    n = Vector((r * math.cos(a), r * math.sin(a), z))
    if n.y < -.55 or n.y < -.2 and z < .35: continue
    b = Vector((0, .06, .32)) + Vector((n.x * .33, n.y * .41, n.z * .29)); d = (n + Vector((0, .45, .1))).normalized()
    hb.tube([b, b + d * .15], [.04, .002], lambda p, b=b: mix(rgb('#543322'), rgb('#e8c79a'), ((p - b).length - .05) / .1), seg=5)
hb.done()
for nm, x, y in (('HogLegFL', .15, -.2), ('HogLegFR', -.15, -.2), ('HogLegBL', .17, .25), ('HogLegBR', -.17, .25)):
    l = Part(nm, (x, y, .14), hog); l.ball((x, y - .02, .06), (.07, .1, .075), '#d9a06c', seg=12); l.done()

# ---------------------------------------------------------------- WYSPA
isl = Part('Island')
R, SEG = 21, 128
edge = lambda a: 1 + .035 * math.sin(a * 3 + 1) + .025 * math.sin(a * 5) + .012 * math.sin(a * 11)
def ground(p):
    n = noise.noise(Vector((p.x * .16, p.y * .16, 3))) + .5 * noise.noise(Vector((p.x * .5, p.y * .5, 9)))
    c = mix(rgb('#6dba4b'), rgb('#a3d95c'), .5 + n * .9)
    # ścieżka od domku (0, +8 w Blenderze) na polanę
    path = abs(p.x - 1.1 * math.sin(p.y * .55)) + .25 * noise.noise(Vector((p.x, p.y, 1)))
    k = smooth(.95, .65, path) * smooth(-7.5, -6, p.y) * smooth(9, 8, p.y)
    c = mix(c, rgb('#ecd29a'), k)
    return mix(c, rgb('#4f9c3f'), smooth(18.5, 21, math.hypot(p.x, p.y)))
isl.lathe([(R * i / 80, 0) for i in range(81)], ground, seg=SEG, wobble=lambda i, t: 1 + (edge(t) - 1) * (i / 80))
isl.lathe([(R, 0), (R + .25, -.15), (R + .2, -.55), (R - .1, -.75)], '#4f9c3f', seg=SEG, wobble=lambda i, t: edge(t))
def cliff(i, t):
    return edge(t) * (1 + .13 * i / 6 * noise.noise(Vector((math.cos(t) * 3, math.sin(t) * 3, i * .8))) * 2)
isl.lathe([(R - .1, -.7), (R - .8, -1.8), (R - 2.5, -3.6), (R * .68, -6), (R * .45, -8.5), (R * .2, -11), (0, -12.5)],
          lambda p: mix(rgb('#8a5a45'), rgb('#d19a68'), (p.z + 9) / 9), seg=64, wobble=cliff, flat=True)
isl.done()

# ---------------------------------------------------------------- WAKACJE
sh = Part('Shades', (0, -.28, .82))
for s in (-1, 1):
    x, z = s * .2, 1.05; y = head_y(x, z)
    sh.ball((x, y - .045, z), (.155, .035, .125), '#d81e3a', rot=(0, 0, s * .38), seg=24, gloss=True)
    sh.ball((x, y - .062, z), (.125, .032, .097), '#1d2440', rot=(0, 0, s * .38), seg=24, gloss=True)
    sh.tube([(s * .33, head_y(.33, z) - .03, z), (s * .47, -.6, z + .02), (s * .52, -.42, z + .03)], [.022, .022, .018], '#d81e3a', seg=8)
sh.tube([(-.08, head_y(0, 1.07) - .05, 1.07), (0, head_y(0, 1.09) - .06, 1.09), (.08, head_y(0, 1.07) - .05, 1.07)], [.022] * 3, '#d81e3a', seg=8)
sh.done()

# ---------------------------------------------------------------- MAŁE WYSPY I MOST
def make_isle(name, lo, hi, rim, soil1='#8a5a45', soil2='#d19a68'):
    o, IR = Part(name), 11
    def top(p):
        n = noise.noise(Vector((p.x * .2, p.y * .2, 5))) + .5 * noise.noise(Vector((p.x * .6, p.y * .6, 2)))
        return mix(mix(rgb(lo), rgb(hi), .5 + n * .9), rgb(rim), smooth(9, 11, math.hypot(p.x, p.y)))
    o.lathe([(IR * i / 30, 0) for i in range(31)], top, seg=72, wobble=lambda i, t: 1 + (edge(t) - 1) * (i / 30))
    o.lathe([(IR, 0), (IR + .2, -.12), (IR + .15, -.45), (IR - .1, -.65)], rim, seg=72, wobble=lambda i, t: edge(t))
    o.lathe([(IR - .1, -.6), (IR - .7, -1.4), (IR - 2, -2.7), (IR * .6, -4.4), (IR * .35, -6.2), (IR * .12, -7.8), (0, -8.4)],
            lambda p: mix(rgb(soil1), rgb(soil2), (p.z + 6.5) / 6.5), seg=40, wobble=cliff, flat=True)
    o.done()
make_isle('IsleMeadow', '#6dba4b', '#a3d95c', '#4f9c3f')
make_isle('IsleAutumn', '#d99a3a', '#f3cf62', '#b87328')
make_isle('IsleCherry', '#7cc98f', '#c4ebb0', '#58a878')
make_isle('IsleSnow', '#d5e6f5', '#ffffff', '#b5cfe6', '#66708c', '#a9b4cc')

bg = Part('Bridge')  # przęsło długości 2 wzdłuż osi Y
for k in range(5):
    bg.box((0, -.8 + k * .4, -.05), (2.5, .35, .12), ('#c98a4b', '#b97a3f', '#d69a5a')[k % 3], rot=(0, 0, (k % 3 - 1) * .015), bevel=.025)
for s in (-1, 1):
    bg.box((s * .95, 0, -.17), (.16, 2.0, .14), '#8a5226', bevel=.02)
    bg.box((s * 1.24, -.8, .32), (.13, .13, .95), '#8a5226', bevel=.03); bg.ball((s * 1.24, -.8, .82), .09, '#e0303f', seg=10)
    for z in (.36, .7):
        bg.tube([(s * 1.24, -.8 + 2 * t, z - .1 * math.sin(math.pi * t)) for t in (0, .2, .4, .6, .8, 1)], [.03] * 6, '#f1dcae', seg=6)
bg.done()

# koło do pływania zakładane na tułów kota
sr = Part('SwimRing', (0, .1, .5))
sr.tube([(.45 * math.cos(t), .1 + .62 * math.sin(t), .5) for t in [2 * math.pi * k / 64 for k in range(65)]], [.145] * 65,
        lambda p: rgb('#e0303f' if int((math.atan2((p.y - .1) / .62, p.x / .45) + math.pi) / (math.pi / 5) + .02) % 2 else '#fff6e4'), seg=16, gloss=True)
sr.done()

pl = Part('Plane')
red = lambda p: rgb('#fff3de') if abs(p.z - 1.2) < .13 and p.y > -1.2 else rgb('#e0303f')
pl.tube([(0, y, z) for y, z in ((-1.75, 1.2), (-1.6, 1.2), (-1.1, 1.2), (-.3, 1.2), (.5, 1.22), (1.3, 1.32), (2.1, 1.45), (2.3, 1.48))],
        [.42, .56, .7, .76, .7, .47, .22, .08], red, seg=40)
pl.tube([(0, -1.95, 1.2), (0, -1.72, 1.2)], [.3, .45], '#ffd046', seg=24, gloss=True)
pl.ball((0, .12, 1.86), (.46, .68, .12), '#4a2a22', seg=28)
pl.tube([(.46 * math.cos(a), .12 + .68 * math.sin(a), 1.9) for a in [2 * math.pi * k / 32 for k in range(33)]], [.055] * 33, '#fff3de', seg=8)
for z in (.85, 2.75 - 1.0):
    if z < 1: pl.box((0, -.5, z), (5.2, .95, .13), '#fff3de', bevel=.05)
for s in (-1, 1):
    pl.box((s * 2.35, -.5, .85), (.52, .97, .15), '#2f8f83', bevel=.05)
    pl.tube([(s * .45, -.7, .7), (s * .62, -.7, .3)], [.05, .05], '#8a8794', seg=8)
    pl.ball((s * .64, -.7, .24), (.09, .24, .24), '#3a3038', seg=20); pl.ball((s * .7, -.7, .24), (.06, .11, .11), '#ffd046', seg=12)
pl.box((0, 2.0, 1.5), (1.7, .5, .09), '#fff3de', bevel=.03)
pl.box((0, 2.08, 1.85), (.09, .52, .8), '#2f8f83', bevel=.03)
pl.ball((0, 2.1, .95), .001, '#3a3038', seg=6)
pl.done()
pr = Part('Propeller', (0, -1.98, 1.2), pl)
for a in (0, math.pi / 2): pr.box((0, -1.98, 1.2), (1.5, .05, .15), '#8a5226', rot=(0, a, 0), bevel=.02)
pr.ball((0, -2.02, 1.2), .13, '#d81e3a', seg=16, gloss=True); pr.done()

be = Part('Beach')
be.lathe([(0, -.12), (4, -.12), (9, -.12), (11, -.12), (16, -.13), (30, -.14), (120, -.15)],
         lambda p: mix(mix(rgb('#b9f3e4'), rgb('#3cc7cf'), smooth(9, 13, math.hypot(p.x, p.y))), rgb('#1c8fc4'), smooth(14, 60, math.hypot(p.x, p.y))), seg=64)
be.lathe([(0, .5), (3, .48), (5, .38), (6.8, .2), (8, .02), (9.2, -.2)],
         lambda p: mix(rgb('#e2bd80'), rgb('#fbe3ae'), smooth(-.12, .15, p.z)), seg=64,
         wobble=lambda i, t: 1 + .05 * math.sin(t * 3) + .03 * math.sin(t * 7))
def palm(x, y, lean, h):
    pts = [Vector((x + lean * (t / 8) ** 2, y, .3 + h * t / 8)) for t in range(9)]
    be.tube(pts, [.2 - .012 * t for t in range(9)], lambda p: mix(rgb('#9a6a3f'), rgb('#c4935c'), .5 + .5 * math.sin(p.z * 14)), seg=12)
    top = pts[-1]
    for k in range(9):
        a = k * .698; d = Vector((math.cos(a), math.sin(a), 0))
        be.tube([top + d * u + Vector((0, 0, w)) for u, w in ((0, 0), (.5, .28), (1.05, .25), (1.55, -.1), (1.9, -.62))],
                [.06, .24, .27, .19, .01], lambda p, t=top: mix(rgb('#1f7d47'), rgb('#6fc653'), (p.z - t.z + .6) / .9), seg=8, flat_y=.16)
    for k in range(3): be.ball(top + Vector((.17 * math.cos(k * 2.1), .17 * math.sin(k * 2.1), -.12)), .13, '#7a4b30', seg=12)
palm(2.6, 1.4, -.7, 3.7); palm(3.6, 2.2, .7, 3.0); palm(-4.6, 2.6, -.8, 3.4)
be.tube([(-1.7, .7, .4), (-1.5, .6, 2.75)], [.045, .045], '#fff3de', seg=8)
for k in range(12):  # parasol
    a0 = k * math.pi / 6
    c = '#e0303f' if k % 2 else '#fff6e4'
    prof = [(.0, 2.8), (.5, 2.7), (1.0, 2.46), (1.4, 2.1)]
    vs = [[be.bm.verts.new((-1.52 + r * math.cos(a0 + j * math.pi / 12), .6 + r * math.sin(a0 + j * math.pi / 12), z)) for j in range(3)] for r, z in [(.02, 2.8)] + prof[1:]]
    for q0, q1 in zip(vs, vs[1:]):
        for j in range(2):
            be.bm.faces.new((q0[j], q1[j], q1[j + 1], q0[j + 1]))
    low = [[be.bm.verts.new(v.co - Vector((0, 0, .03))) for v in row] for row in vs]
    for q0, q1 in zip(low, low[1:]):
        for j in range(2): be.bm.faces.new((q0[j], q0[j + 1], q1[j + 1], q1[j]))
    be._paint([v for row in vs + low for v in row], c, False)
be.ball((-1.52, .6, 2.83), .07, '#ffd046', seg=10)
for k in range(8): be.box((-.84 + k * .24, .15, .51), (.24, 2.1, .05), '#2f8f83' if k % 2 else '#fff6e4', bevel=.01)
be.ball((1.75, -.9, .78), .32, lambda p: rgb(('#e0303f', '#fff6e4', '#ffd046', '#fff6e4', '#3b9fd8', '#fff6e4')[int((math.atan2(p.y + .9, p.x - 1.75) + math.pi) / 1.0473) % 6]), seg=36, gloss=True)
# walizka i koktajl
be.box((-1.65, -.35, .84), (.8, .34, .62), '#8a5226', bevel=.07); be.box((-1.65, -.35, .84), (.82, .36, .09), '#ffd046', bevel=.02)
be.tube([(-1.8, -.35, 1.14), (-1.77, -.35, 1.25), (-1.53, -.35, 1.25), (-1.5, -.35, 1.14)], [.03] * 4, '#5a3216', seg=8)
be.lathe([(0, .5), (.13, .5), (.12, .53), (.03, .56), (.03, .7), (.12, .78), (.17, .95), (.16, 1.08), (0, 1.07)], '#ff7f93', (1.12, -.75, 0), seg=20, gloss=True)
be.tube([(1.14, -.75, .95), (1.24, -.75, 1.4)], [.018, .018], '#ffffff', seg=6)
be.ball((1.0, -.8, 1.1), (.07, .07, .085), '#e3223a', seg=12, gloss=True)
be.done()

# ---------------------------------------------------------------- WNĘTRZE DOMKU
# pokój 9 x 7, otwarty od frontu; wymiary mebli muszą się zgadzać z FURNITURE w web/index.html
def make_room(name, wall, stripe, low):
    o = Part(name)
    o.box((0, 0, -.16), (9.5, 7.5, .2), '#7a4b30', bevel=.04)
    for k in range(14): o.box((0, -3.25 + k * .5, -.04), (9, .485, .08), ('#d9a066', '#cf9459', '#e0ab72')[k % 3], bevel=.012)
    o.box((0, 3.62, 1.6), (9.5, .22, 3.3), wall, bevel=.03)
    for s in (-1, 1): o.box((s * 4.62, 0, 1.6), (.22, 7.4, 3.3), wall, bevel=.03)
    for k in range(15): o.box((-4.2 + k * .6, 3.505, 2.05), (.22, .015, 2.3), stripe, bevel=.003)
    for s in (-1, 1):
        for k in range(11): o.box((s * 4.505, 3 - k * .6, 2.05), (.015, .22, 2.3), stripe, bevel=.003)
        o.box((s * 4.49, 0, .45), (.05, 7.3, .9), low, bevel=.015); o.box((s * 4.47, 0, .92), (.1, 7.3, .08), '#fff6e4', bevel=.02)
        o.box((s * 4.62, 0, 3.28), (.32, 7.5, .12), '#fff6e4', bevel=.03)
    o.box((0, 3.49, .45), (9, .05, .9), low, bevel=.015); o.box((0, 3.47, .92), (9, .1, .08), '#fff6e4', bevel=.02)
    o.box((0, 3.62, 3.28), (9.5, .32, .12), '#fff6e4', bevel=.03)
    o.done()
make_room('RoomRed', '#ffe9c9', '#ffdcae', '#d9836a')
make_room('RoomBlue', '#dcecf7', '#c6e0f2', '#5b94c4')
make_room('RoomPlum', '#eadcf3', '#decaec', '#8d62ae')

st = Part('RoomStuff')
# łóżko: x -4.3..-2.5, y .3..3.3
st.box((-3.4, 1.8, .1), (1.8, 3.0, .08), '#8a5226', bevel=.02)  # niska rama: materac ma się gdzie ugiąć
for s in (-1, 1): st.box((-3.4 + s * .87, 1.8, .24), (.08, 3.0, .3), '#a8692f', bevel=.03)
st.box((-3.4, .33, .24), (1.82, .08, .3), '#a8692f', bevel=.03); st.box((-3.4, 3.3, .62), (1.86, .14, 1.15), '#a8692f', bevel=.06)
# kominek: x -.95...95, y 2.75..3.5
for s in (-1, 1): st.box((s * .75, 3.12, .65), (.4, .75, 1.3), '#b9735c', bevel=.04)
st.box((0, 3.12, 1.35), (1.9, .78, .36), '#b9735c', bevel=.04); st.box((0, 3.08, 1.58), (2.15, .9, .12), '#8a5226', bevel=.04)
st.box((0, 3.25, 2.4), (1.2, .5, 1.75), '#c98570', bevel=.05); st.box((0, 3.44, .6), (1.2, .06, 1.2), '#3a2622', bevel=.01)
st.box((0, 3.05, .03), (1.8, .95, .08), '#8f8a96', bevel=.02)
for a in (-.35, .35): st.tube([(-.35, 3.1 + a * .4, .14), (.35, 3.1 - a * .4, .2)], [.085, .085], '#7a4b30', seg=10)
st.ball((-.65, 3.0, 1.78), (.1, .1, .14), '#e3223a', seg=14, gloss=True); st.ball((-.65, 3.0, 1.92), (.09, .09, .02), '#4fa83a', seg=8)
st.box((.55, 3.0, 1.84), (.34, .05, .42), '#ffd046', rot=(-.12, 0, 0), bevel=.02); st.box((.55, 2.97, 1.84), (.25, .03, .33), '#8fd3ea', rot=(-.12, 0, 0), bevel=.01)
# sofa: x 2.0..4.3, y 2.2..3.4
st.box((3.15, 2.8, .26), (2.3, 1.2, .4), '#2f8f83', bevel=.09); st.box((3.15, 3.26, .7), (2.3, .34, .95), '#2f8f83', bevel=.12)
for s in (-1, 1): st.box((3.15 + s * 1.05, 2.78, .5), (.26, 1.2, .62), '#277a70', bevel=.1); st.box((3.15 + s * .46, 2.68, .47), (.88, .95, .16), '#3fa89a', bevel=.07)
st.box((2.6, 2.95, .78), (.46, .16, .46), '#ffd046', rot=(-.25, .15, 0), bevel=.07)
# stół i taborety: x 1.6..3.4, y -.7...7
st.lathe([(0, .78), (.95, .78), (1.0, .82), (.95, .87), (0, .87)], '#c98a4b', (2.5, 0, 0), seg=36)
st.lathe([(.45, 0), (.4, .06), (.12, .14), (.1, .78)], '#8a5226', (2.5, 0, 0), seg=20)
for x, y in ((1.25, -.35), (3.65, .45)):
    st.lathe([(0, .4), (.3, .4), (.33, .44), (.3, .5), (0, .5)], '#e0303f', (x, y, 0), seg=22)
    for k in range(3): st.tube([(x + .2 * math.cos(k * 2.1), y + .2 * math.sin(k * 2.1), .42), (x + .28 * math.cos(k * 2.1), y + .28 * math.sin(k * 2.1), 0)], [.04, .035], '#8a5226', seg=8)
st.lathe([(0, .88), (.12, .88), (.15, 1.0), (.1, 1.15), (.12, 1.2)], '#8fd3ea', (2.95, .3, 0), seg=18, gloss=True)
for k in range(5):
    a = k * 1.256; q = Vector((2.95 + .14 * math.cos(a), .3 + .14 * math.sin(a), 1.45 + .05 * (k % 2)))
    st.tube([(2.95, .3, 1.15), q], [.012, .012], '#4b9c3e', seg=5); st.ball(q, (.085, .085, .06), ('#ff9dbd', '#ffffff', '#ffd046')[k % 3], seg=10)
# regał: x -4.45..-3.85, y -2.2..-.6
st.box((-4.15, -1.4, 1.1), (.56, 1.6, 2.2), '#a8692f', bevel=.04)
bc = ('#e0303f', '#ffd046', '#2f8f83', '#4a8fd6', '#9a68bd', '#fff6e4')
for lv in range(4):
    st.box((-3.9, -1.4, .3 + lv * .52), (.1, 1.42, .44), '#6b3f1f', bevel=.01)
    for k in range(8 if lv % 2 else 6):
        hh = .28 + .1 * ((k * 7 + lv * 3) % 3) / 2
        st.box((-3.86, -2.0 + k * .16, .09 + lv * .52 + hh / 2), (.16, .13, hh), bc[(k * 5 + lv) % 6], bevel=.012)
# drapak: x 3.45..4.35, y -2.25..-1.35
st.box((3.9, -1.8, .05), (.95, .95, .1), '#8a5226', bevel=.03)
st.tube([(3.9, -1.8, .1 + k * .1) for k in range(11)], [.13 + .012 * (k % 2) for k in range(11)], '#e6c892', seg=14)
st.lathe([(0, 1.02), (.46, 1.02), (.5, 1.08), (.46, 1.15), (0, 1.15)], '#ff9dbd', (3.9, -1.8, 0), seg=26)
st.tube([(3.55, -2.1, 1.02), (3.55, -2.1, .72)], [.012, .012], '#fff6e4', seg=5); st.ball((3.55, -2.1, .66), .08, '#ffd046', seg=12)
# dywan, miska, kłębek, wycieraczka
st.lathe([(0, .025), (.55, .025)], '#ffd9a0', (-.4, .2, 0), seg=40); st.lathe([(.55, .025), (1.05, .025)], '#e0303f', (-.4, .2, 0), seg=40)
st.lathe([(1.05, .025), (1.5, .025)], '#fff0d6', (-.4, .2, 0), seg=40); st.lathe([(1.5, .025), (1.65, .022), (1.68, 0)], '#e0303f', (-.4, .2, 0), seg=40)
st.lathe([(.26, 0), (.3, .05), (.24, .15), (.2, .13), (0, .1)], '#4a8fd6', (-2.1, 2.9, 0), seg=22, gloss=True); st.lathe([(0, .125), (.21, .125)], '#ffffff', (-2.1, 2.9, 0), seg=22)
st.ball((-1.9, -1.7, .2), .2, lambda p: mix(rgb('#9a68bd'), rgb('#c79be0'), .5 + .5 * math.sin((p.x + p.z * 1.4) * 42)), seg=30)
st.tube([(-1.75, -1.75, .03), (-1.4, -1.6, .03), (-1.2, -1.9, .03), (-.9, -1.8, .03)], [.018] * 4, '#b080d0', seg=6)
st.box((0, -3.05, .03), (1.9, .8, .05), '#5cb04a', bevel=.02); st.box((0, -3.05, .045), (1.7, .6, .04), '#7cc95f', bevel=.015)
st.tube([(0, -2.85, .07), (0, -3.12, .07)], [.06, .06], '#ffffff', seg=8, flat_y=.3)
st.tube([(0, -3.08, .07), (0, -3.3, .07)], [.17, .005], '#ffffff', seg=8, flat_y=.2)
# okna z zasłonami i obrazek
for x in (-2.3, 2.15 + 1.0):
    st.box((x, 3.48, 2.05), (1.25, .08, 1.2), '#ffffff', bevel=.03); st.box((x, 3.44, 2.05), (1.07, .05, 1.02), '#9adcf2', bevel=.01)
    st.box((x, 3.41, 2.05), (.06, .04, 1.02), '#ffffff', bevel=.01); st.box((x, 3.41, 2.05), (1.07, .04, .06), '#ffffff', bevel=.01)
    for s in (-1, 1): st.tube([(x + s * .62, 3.36, 2.75), (x + s * .6, 3.36, 2.2), (x + s * .72, 3.36, 1.35)], [.14, .11, .17], '#e0303f', seg=12, flat_y=.45)
    st.tube([(x - .85, 3.36, 2.76), (x + .85, 3.36, 2.76)], [.035, .035], '#8a5226', seg=8)
st.done()
# materac z kołdrą: gęsta siatka, którą gra wygina pod skaczącym kotem
bs = Part('BedSoft')
NX, NY = 44, 70
def bed_col(p):
    if p.y > 2.32: return rgb('#fff6e4')
    if p.y > 2.12: return rgb('#ffd9dc')
    u, v = (p.x + 3.4) / .56, (p.y - .5) / .5
    v0 = round(v); u0 = round(u - .5 * (v0 % 2)) + .5 * (v0 % 2)
    return mix(rgb('#fff6e4'), rgb('#e0303f'), smooth(.1, .135, math.hypot((u - u0) * .56, (v - v0) * .5)))
rows = []
for a in range(NY + 1):
    row = []
    for b in range(NX + 1):
        x, y = -.9 + 1.8 * b / NX, -1.45 + 2.9 * a / NY
        e = min(.9 - abs(x), 1.45 - abs(y))
        row.append(bs.bm.verts.new((x - 3.4, y + 1.77, .34 + .28 * math.sqrt(max(0, 1 - (1 - min(1, e / .13)) ** 2)))))
    rows.append(row)
for q0, q1 in zip(rows, rows[1:]):
    for b in range(NX): bs.bm.faces.new((q0[b], q0[b + 1], q1[b + 1], q1[b]))
bs._paint([v for q in rows for v in q], bed_col, False); bs.done()
pw = Part('Pillow', (-3.4, 2.8, .62)); pw.ball((-3.4, 2.8, .7), (.62, .34, .17), '#ffffff', seg=24); pw.done()
fl = Part('Flame')
for x, h, w in ((0, .62, .2), (-.2, .4, .14), (.2, .44, .14)):
    fl.tube([(x, 3.05, .16), (x, 3.05, .16 + h * .3), (x + .02, 3.05, .16 + h * .65), (x, 3.05, .16 + h)], [w * .7, w, w * .55, .003],
            lambda p: mix(rgb('#ffe066'), rgb('#ff5a1f'), (p.z - .2) / .5), seg=12)
fl.done()

export('models', 'models', 'MODELS_GLB', flip=lambda n: n.startswith('Isl'))
