"""Small modelling + lighting kit used by the art scripts (runs inside Blender).

Creatures face -Y (toward the camera), Z is up, the ground is z = 0.
"Soft" parts are fused into one clay-like mesh; "hard" parts (eyes, horns,
claws, metal) stay crisp.
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector, Matrix

TAU = math.pi * 2


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)


def hex_rgb(h):
    """'#rrggbb' -> linear RGBA, which is what Blender materials expect."""
    h = h.lstrip('#')
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(int(h[0:2], 16)), lin(int(h[2:4], 16)), lin(int(h[4:6], 16)), 1.0)


# ------------------------------------------------------------------ materials
def mat(color, rough=0.6, metal=0.0, emit=None, emit_strength=0.0, mottle=None,
        scale=4.0, bump=0.0, bump_scale=18.0, alpha=1.0, coat=0.0, transmit=0.0):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = hex_rgb(color)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Alpha'].default_value = alpha
    bsdf.inputs['Coat Weight'].default_value = coat
    bsdf.inputs['Transmission Weight'].default_value = transmit
    if emit:
        bsdf.inputs['Emission Color'].default_value = hex_rgb(emit)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    coords = nt.nodes.new('ShaderNodeTexCoord')
    if mottle:  # blotchy two-tone skin / stone / rust
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = scale
        noise.inputs['Detail'].default_value = 6
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.42
        ramp.color_ramp.elements[0].color = hex_rgb(mottle)
        ramp.color_ramp.elements[1].position = 0.62
        ramp.color_ramp.elements[1].color = hex_rgb(color)
        nt.links.new(coords.outputs['Object'], noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    if bump:
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = bump_scale
        noise.inputs['Detail'].default_value = 4
        b = nt.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.08
        nt.links.new(coords.outputs['Object'], noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def spectral(color, edge='#e8fbff', strength=1.6):
    """Ghost stuff: see-through in the middle, bright around the silhouette."""
    m = mat(color, rough=0.5, emit=color, emit_strength=strength)
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.45
    for name, lo, hi in (('Alpha', 0.34, 1.0), ('Emission Strength', 0.25, strength)):
        r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs['To Min'].default_value = lo
        r.inputs['To Max'].default_value = hi
        nt.links.new(lw.outputs['Facing'], r.inputs['Value'])
        nt.links.new(r.outputs['Result'], bsdf.inputs[name])
    return m


def tilt(angle, pivot_z=0.0):
    """Lean everything in the scene sideways (used to pose weapons)."""
    bpy.context.view_layer.update()
    rot = Matrix.Translation((0, 0, pivot_z)) @ Matrix.Rotation(angle, 4, 'Y') @ Matrix.Translation((0, 0, -pivot_z))
    for ob in list(bpy.context.scene.collection.objects):
        ob.matrix_world = rot @ ob.matrix_world


def glow(color, strength=6.0):
    # AgX bleaches very bright emitters to white, so keep them modest
    return mat(color, rough=0.4, emit=color, emit_strength=strength * 0.36)


# ------------------------------------------------------------------ geometry
def _obj(name, mesh, material=None, smooth=True):
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    if material:
        mesh.materials.append(material)
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    return ob


def ball(pos, r, material=None, scale=(1, 1, 1), rot=(0, 0, 0), sub=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    me = bpy.data.meshes.new('ball')
    bm.to_mesh(me)
    bm.free()
    ob = _obj('ball', me, material)
    ob.location = pos
    ob.scale = scale
    ob.rotation_euler = rot
    return ob


def box(pos, size, material=None, rot=(0, 0, 0), bevel=0.04):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new('box')
    bm.to_mesh(me)
    bm.free()
    ob = _obj('box', me, material, smooth=False)
    ob.location = pos
    ob.rotation_euler = rot
    if bevel:
        m = ob.modifiers.new('bevel', 'BEVEL')
        m.width = bevel
        m.segments = 2
    return ob


def cone(pos, r1, r2, depth, material=None, rot=(0, 0, 0), verts=32, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r1, radius2=r2, depth=depth)
    me = bpy.data.meshes.new('cone')
    bm.to_mesh(me)
    bm.free()
    ob = _obj('cone', me, material, smooth=False)
    if smooth:
        for p in me.polygons:
            p.use_smooth = len(p.vertices) == 4
    ob.location = pos
    ob.rotation_euler = rot
    return ob


def tube(points, radii, material=None, res=10, smooth_path=True):
    """A tapering tube through `points` (horns, tails, limbs, tentacles)."""
    cu = bpy.data.curves.new('tube', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 5
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER' if smooth_path else 'POLY')
    pts = sp.bezier_points if smooth_path else sp.points
    pts.add(len(points) - 1)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(points)
    for p, co, r in zip(pts, points, radii):
        if smooth_path:
            p.co = co
            p.handle_left_type = p.handle_right_type = 'AUTO'
        else:
            p.co = (*co, 1)
        p.radius = r
    ob = bpy.data.objects.new('tube', cu)
    bpy.context.scene.collection.objects.link(ob)
    # convert to a real mesh so it can be fused and framed like everything else
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    out = _obj('tube', me, None)
    if material:
        me.materials.clear()
        me.materials.append(material)
    return out


def limb(points, radii):
    """Soft, rounded limb: a tube with ball joints, meant to be fused."""
    parts = [tube(points, radii, smooth_path=False)]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(points)
    parts += [ball(p, r, sub=2) for p, r in zip(points, radii)]
    return parts


def fuse(parts, material, voxel=0.035, smooth=6, lumps=0.0, lump_scale=0.35):
    """Merge soft parts into one organic mesh."""
    flat = []
    for p in parts:
        flat.extend(p if isinstance(p, list) else [p])
    bpy.context.view_layer.update()
    bm = bmesh.new()
    for ob in flat:
        tmp = ob.data.copy()
        tmp.transform(ob.matrix_world)
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bpy.data.objects.remove(ob)
    me = bpy.data.meshes.new('body')
    bm.to_mesh(me)
    bm.free()
    ob = _obj('body', me, material)
    r = ob.modifiers.new('remesh', 'REMESH')
    r.mode = 'VOXEL'
    r.voxel_size = voxel
    r.use_smooth_shade = True
    if smooth:
        s = ob.modifiers.new('smooth', 'SMOOTH')
        s.iterations = smooth
        s.factor = 0.6
    if lumps:
        tex = bpy.data.textures.new('lumps', 'CLOUDS')
        tex.noise_scale = lump_scale
        d = ob.modifiers.new('lumps', 'DISPLACE')
        d.texture = tex
        d.strength = lumps
        d.mid_level = 0.5
    return ob


def sheet(verts, faces, material, thickness=0.025, subdiv=0):
    """Thin surface from explicit points (wings, capes, hoods)."""
    me = bpy.data.meshes.new('sheet')
    me.from_pydata([Vector(v) for v in verts], [], faces)
    ob = _obj('sheet', me, material)
    if subdiv:
        s = ob.modifiers.new('sub', 'SUBSURF')
        s.subdivision_type = 'SIMPLE'
        s.levels = s.render_levels = subdiv
    t = ob.modifiers.new('solid', 'SOLIDIFY')
    t.thickness = thickness
    return ob


def lathe(profile, material=None, segs=48, pos=(0, 0, 0), smooth=True):
    """Spin a [(radius, z), ...] profile around Z (bottles, pommels, robes)."""
    verts, faces = [], []
    for r, z in profile:
        for i in range(segs):
            a = i / segs * TAU
            verts.append((math.cos(a) * r, math.sin(a) * r, z))
    for k in range(len(profile) - 1):
        for i in range(segs):
            a, b = k * segs + i, k * segs + (i + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    me = bpy.data.meshes.new('lathe')
    me.from_pydata(verts, [], faces)
    ob = _obj('lathe', me, material, smooth)
    ob.location = pos
    return ob


def mirror_x(fn):
    """Call fn(side) for the left and right side."""
    return [fn(-1), fn(1)]


def eyes(x, y, z, r, color='#ffb020', strength=9, pupil=None, sclera=None, squash=0.75):
    for s in (-1, 1):
        ball((s * x, y, z), r, glow(color, strength) if not sclera else mat(sclera, rough=0.15),
             scale=(1, 0.7, squash), rot=(0, s * -0.25, 0))
        if sclera:
            ball((s * x, y - r * 0.55, z), r * 0.55, glow(color, strength), scale=(1, 0.6, 1))
        if pupil:
            ball((s * x, y - r * (0.95 if sclera else 0.68), z), r * 0.28, mat('#050203', rough=0.2),
                 scale=(0.6 if pupil == 'slit' else 1, 0.5, 2.0 if pupil == 'slit' else 1))


def teeth_row(x0, x1, y, z, n, length, r, material, down=True, curve=0.0, jitter=0.25):
    for i in range(n):
        t = i / max(1, n - 1)
        x = x0 + (x1 - x0) * t
        ln = length * (1 + random.uniform(-jitter, jitter))
        yy = y + curve * (2 * t - 1) ** 2
        cone((x, yy, z + (-ln / 2 if down else ln / 2)), r if not down else 0.004,
             0.004 if not down else r, ln, material, verts=10)


def claws(tip, direction, material, n=3, spread=0.07, length=0.18, r=0.035):
    tip = Vector(tip)
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 0.01 else Vector((1, 0, 0))
    for i in range(n):
        o = side * (i - (n - 1) / 2) * spread
        a = tip + o
        tube([a, a + d * length * 0.6 + Vector((0, 0, 0.02)), a + d * length + Vector((0, 0, -0.04))],
             [r, r * 0.6, 0.002], material)


# ------------------------------------------------------------------ camera, light
def _bounds():
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for ob in bpy.context.scene.collection.objects:
        if ob.type != 'MESH':
            continue
        ev = ob.evaluated_get(dg)
        mw = ev.matrix_world
        me = ev.to_mesh()
        pts.extend(mw @ v.co for v in me.vertices)
        ev.to_mesh_clear()
    return pts


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def area(pos, target, color, power, size):
    li = bpy.data.lights.new('a', 'AREA')
    li.color = hex_rgb(color)[:3]
    li.energy = power
    li.size = size
    ob = bpy.data.objects.new('a', li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    look_at(ob, target)
    return ob


def world(color, strength):
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = hex_rgb(color)
    bg.inputs['Strength'].default_value = strength


def settings(w, h, samples, transparent=True):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'


def portrait(path, rim='#8a5cff', size=512, samples=40, elev=8, azim=0, margin=1.04, lens=80):
    """Frame whatever is in the scene, light it like a torch-lit dungeon, render."""
    bpy.context.view_layer.update()
    pts = _bounds()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mid = (lo + hi) / 2
    e, a = math.radians(elev), math.radians(azim)
    back = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    right = Vector((0, 0, 1)).cross(back).normalized()
    up = back.cross(right)
    cam_data = bpy.data.cameras.new('c')
    cam_data.lens = lens
    half = 18 / lens  # tan(half fov) for a square frame on a 36mm sensor
    # distance needed so every vertex sits inside the frame
    xs = [(p - mid).dot(right) for p in pts]
    ys = [(p - mid).dot(up) for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    mid = mid + right * cx + up * cy
    dist = max((max(abs((p - mid).dot(right)), abs((p - mid).dot(up))) / half) + (p - mid).dot(back) for p in pts) * margin
    cam = bpy.data.objects.new('c', cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = mid + back * dist
    look_at(cam, mid)
    bpy.context.scene.camera = cam

    s = max(hi.x - lo.x, hi.z - lo.z, 1.0)
    k = s * s
    area(mid + Vector((-1.1 * s, -1.3 * s, 0.9 * s)), mid, '#ffd2a1', 62 * k, 0.9 * s)   # torch key
    area(mid + Vector((1.4 * s, -0.9 * s, 0.1 * s)), mid, '#8fb4ff', 16 * k, 1.4 * s)    # cool fill
    area(mid + Vector((0.9 * s, 1.1 * s, 0.8 * s)), mid, rim, 110 * k, 0.5 * s)          # rim
    area(mid + Vector((-1.2 * s, 0.9 * s, 0.1 * s)), mid, rim, 55 * k, 0.5 * s)          # rim
    world('#41364a', 0.55)
    settings(size, size, samples)
    r = bpy.context.scene.render
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    r.filepath = path
    bpy.ops.render.render(write_still=True)
