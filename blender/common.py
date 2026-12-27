"""Wspólne narzędzia do budowania modeli (Part, kolory, eksport)."""
import bpy, bmesh, math, random, base64, os
from mathutils import Vector, Matrix, Euler, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)

def rgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return Vector([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c])

def mix(a, b, t):
    return a.lerp(b, max(0, min(1, t)))

def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def material(name, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    attr = nt.nodes.new('ShaderNodeVertexColor')
    attr.layer_name = 'Col'
    nt.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    return m

MATTE, GLOSS = material('Matte', .85), material('Gloss', .25)

class Part:
    """Jeden obiekt z własnym punktem obrotu; geometrię podajemy we współrzędnych modelu."""
    def __init__(self, name, pivot=(0, 0, 0), parent=None):
        self.name, self.pivot, self.parent = name, Vector(pivot), parent
        self.bm = bmesh.new()
        self.col = self.bm.verts.layers.float_color.new('Col')

    def _paint(self, verts, color, gloss, flat=False):
        for v in verts:
            c = color(v.co) if callable(color) else rgb(color)
            v[self.col] = (*c, 1)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = int(gloss)
            f.smooth = not flat

    def ball(self, loc, size, color, rot=(0, 0, 0), seg=20, gloss=False, deform=None, flat=False):
        size = (size,) * 3 if isinstance(size, (int, float)) else size
        m = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        vs = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=max(6, seg * 2 // 3), radius=1)['verts']
        if deform:
            for v in vs: v.co = deform(v.co)
        for v in vs: v.co = m @ v.co
        self._paint(vs, color, gloss, flat)
        return self

    def box(self, loc, size, color, rot=(0, 0, 0), bevel=.03):
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1, matrix=Matrix.Diagonal((*size, 1)))
        bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.5)
        m = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        mp = {v: self.bm.verts.new(m @ v.co) for v in tmp.verts}
        for f in tmp.faces: self.bm.faces.new([mp[v] for v in f.verts])
        tmp.free()
        self._paint(list(mp.values()), color, False, True)
        return self

    def tube(self, pts, radii, color, seg=12, flat_y=1, gloss=False):
        """Rura po punktach; promień 0 na końcu daje czubek."""
        pts = [Vector(p) for p in pts]
        rings, n = [], len(pts)
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            up = Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((0, 0, 1))
            a = up.cross(d).normalized(); b = d.cross(a)
            r = max(radii[i], .001)
            rings.append([self.bm.verts.new(p + a * r * math.cos(t) + b * r * flat_y * math.sin(t))
                          for t in (2 * math.pi * k / seg for k in range(seg))])
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(seg):
                self.bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
        self.bm.faces.new(rings[0][::-1]); self.bm.faces.new(rings[-1])
        self._paint([v for r in rings for v in r], color, gloss)
        return self

    def lathe(self, profile, color, loc=(0, 0, 0), seg=28, gloss=False, wobble=None, flat=False):
        loc, rings = Vector(loc), []
        for i, (r, z) in enumerate(profile):
            ring = []
            for k in range(seg):
                t = 2 * math.pi * k / seg
                w = wobble(i, t) if wobble else 1
                ring.append(self.bm.verts.new(loc + Vector((max(r, .001) * w * math.cos(t), max(r, .001) * w * math.sin(t), z))))
            rings.append(ring)
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(seg):
                self.bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
        self._paint([v for r in rings for v in r], color, gloss, flat)
        return self

    def done(self):
        me = bpy.data.meshes.new(self.name)
        for v in self.bm.verts: v.co -= self.pivot
        self.bm.to_mesh(me); self.bm.free()
        me.materials.append(MATTE); me.materials.append(GLOSS)
        me.color_attributes.active_color = me.color_attributes['Col']
        self.ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(self.ob)
        self.ob.location = self.pivot
        if self.parent:
            self.ob.parent = self.parent.ob
            self.ob.location = self.pivot - self.parent.pivot
        return self

def lumpy(k, f):
    off = Vector([random.random() * 50 for _ in range(3)])
    return lambda v: v * (1 + k * noise.noise(v * f + off))


def export(blend, out, var, flip=lambda name: False, open_up=lambda name: False):
    """Poprawia normalne i zapisuje web/<out>.glb, web/<out>.js oraz blender/<blend>.blend.
    flip: powierzchnie zbudowane 'na lewą stronę'; open_up: otwarte płaty, które mają patrzeć w górę."""
    for ob in bpy.data.objects:
        if not ob.data.polygons: continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        if flip(ob.name): bmesh.ops.reverse_faces(bm, faces=bm.faces)
        elif ob.name == 'Beach':
            bm.normal_update()
            bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.calc_center_median().z > .52])
            bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.z < 0 and f.calc_center_median().z <= .52])
        elif open_up(ob.name):
            bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.z < 0])
        else: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', blend + '.blend'))
    glb = os.path.join(ROOT, 'web', out + '.glb')
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_yup=True, export_animations=False,
                              export_vertex_color='MATERIAL', export_texcoords=False)
    with open(glb, 'rb') as f: data = f.read()
    with open(os.path.join(ROOT, 'web', out + '.js'), 'w') as f:
        f.write(f'// Wygenerowane w Blenderze ({out}.glb w base64)\nwindow.{var}="' + base64.b64encode(data).decode() + '";\n')
    print('GLB KB:', len(data) // 1024, 'faces:', sum(len(o.data.polygons) for o in bpy.data.objects))
