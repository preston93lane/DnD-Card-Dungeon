"""Weapons (diamonds), potions (hearts) and the bare-handed fist."""
import math
import random

from mathutils import Vector

from kit import *  # noqa: F401,F403

ITEMS = {}


def item(key, rim='#ffc04a', **view):
    def deco(fn):
        ITEMS[key] = (fn, dict(rim=rim, **view))
        return fn
    return deco


def steel(color='#b9c0cc', rough=0.24, **kw):
    return mat(color, rough=rough, metal=1.0, **kw)


GOLD = lambda: mat('#e0ac3a', rough=0.24, metal=1.0, mottle='#a87018', scale=3)
LEATHER = lambda c='#4a2a16': mat(c, rough=0.7, mottle='#24120a', scale=8, bump=0.5, bump_scale=40)
WOOD = lambda c='#7a5030': mat(c, rough=0.6, mottle='#3c2212', scale=9, bump=0.5, bump_scale=30)


def blade(z0, length, width, material, thick=0.09, tip=0.32, waist=1.0):
    """Double-edged blade with a diamond cross-section, standing on z0."""
    rows = [(z0, width), (z0 + length * 0.45, width * waist), (z0 + length - tip, width * 0.92), (z0 + length, 0.0)]
    verts, faces = [], []
    for z, w in rows:
        t = thick * (0.3 + 0.7 * w / width)
        verts += [(-w / 2, 0, z), (0, -t / 2, z), (w / 2, 0, z), (0, t / 2, z)]
    for k in range(len(rows) - 1):
        for i in range(4):
            a, b = k * 4 + i, k * 4 + (i + 1) % 4
            faces.append((a, b, b + 4, a + 4))
    faces.append((3, 2, 1, 0))
    me = bpy.data.meshes.new('blade')
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new('blade', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def grip(z0, z1, r, material):
    tube([(0, 0, z0), (0, 0, z1)], r, material, smooth_path=False)
    n = int((z1 - z0) / 0.09)
    for i in range(n):
        z = z0 + 0.05 + i * (z1 - z0 - 0.08) / max(1, n - 1)
        tube([(math.cos(a) * r, math.sin(a) * r, z + a * 0.01) for a in [TAU * k / 12 for k in range(13)]], r * 0.2, material)


@item('D2', rim='#ff8a3a')
def rusty_dagger():
    rust = steel('#8d8578', 0.45, mottle='#7a3410', scale=4.5, bump=0.8)
    blade(0.55, 1.35, 0.34, rust, tip=0.4)
    box((0, 0, 0.52), (0.62, 0.14, 0.11), mat('#5a4020', rough=0.5, metal=0.8, mottle='#2a1a08', scale=6))
    grip(0.02, 0.46, 0.085, LEATHER())
    ball((0, 0, -0.04), 0.12, rust)
    tilt(0.75, 0.9)


@item('D3', rim='#7aff9a')
def hunting_bow():
    wood = WOOD('#8a5a2c')
    pts = [(-0.28, 0, -1.3), (0.06, 0, -1.15), (0.55, 0, -0.62), (0.34, 0, 0), (0.55, 0, 0.62), (0.06, 0, 1.15), (-0.28, 0, 1.3)]
    tube(pts, [0.03, 0.065, 0.085, 0.1, 0.085, 0.065, 0.03], wood)
    tube([(-0.26, 0, -1.29), (-0.42, 0, 0), (-0.26, 0, 1.29)], 0.012, mat('#e8dcc0', rough=0.6), smooth_path=False)
    grip(-0.24, 0.24, 0.0, LEATHER())
    tube([(0.34, 0, -0.22), (0.34, 0, 0.22)], 0.125, LEATHER('#6a1f14'), smooth_path=False)
    for z in (-1.0, 1.0):
        tube([(0.17, 0, z * 1.05), (0.28, 0, z * 0.93)], 0.085, GOLD())
    shaft = WOOD('#c89a60')
    tube([(-0.78, -0.16, 0), (1.15, -0.16, 0)], 0.03, shaft, smooth_path=False)
    cone((1.28, -0.16, 0), 0.1, 0.002, 0.3, steel(), rot=(0, math.pi / 2, 0), verts=4, smooth=False)
    for dz in (-1, 1):
        sheet([(-0.82, -0.16, 0), (-0.62, -0.16, dz * 0.17), (-0.34, -0.16, dz * 0.17), (-0.48, -0.16, 0)], [(0, 1, 2, 3)],
              mat('#c0252c', rough=0.7), thickness=0.02)
    tilt(-0.62, 0)


def axe_head(z, x0, depth, material, side=1, height=0.55, thick=0.13):
    s = side
    pts = [(x0, z + height * 0.22), (x0 + s * depth * 0.55, z + height * 0.34), (x0 + s * depth * 0.92, z + height * 0.62),
           (x0 + s * depth * 1.08, z + height * 0.12), (x0 + s * depth * 0.95, z - height * 0.55),
           (x0 + s * depth * 0.45, z - height * 0.3), (x0, z - height * 0.2)]
    sheet([(x, 0, zz) for x, zz in pts], [tuple(range(len(pts)))], material, thickness=thick)
    edge = pts[2:5]
    tube([(x + s * 0.02, 0, zz) for x, zz in edge], [0.012, 0.05, 0.012], steel('#eef2f8', 0.15))


@item('D4', rim='#6ab8ff')
def hand_axe():
    tube([(0.05, 0, -0.05), (-0.03, 0, 0.55), (0.02, 0, 1.2), (0, 0, 1.75)], [0.1, 0.085, 0.09, 0.095], WOOD())
    iron = steel('#8a909c', 0.34, mottle='#4a4440', scale=4, bump=0.3)
    box((0, 0, 1.45), (0.24, 0.22, 0.36), iron, bevel=0.04)
    axe_head(1.45, 0.1, 0.55, iron)
    box((-0.17, 0, 1.45), (0.16, 0.16, 0.22), iron, bevel=0.03)
    grip(0.02, 0.55, 0.102, LEATHER())
    ball((0.06, 0, -0.08), 0.12, iron, scale=(1, 1, 0.7))
    tilt(0.6, 0.9)


@item('D5', rim='#5ad0ff')
def iron_spear():
    tube([(0, 0, -0.7), (0, 0, 1.75)], 0.062, WOOD('#8a6038'), smooth_path=False)
    iron = steel('#aab2c0', 0.28, mottle='#6a7280', scale=5, bump=0.25)
    cone((0, 0, 1.78), 0.11, 0.08, 0.22, iron)
    blade(1.88, 0.95, 0.4, iron, thick=0.12, tip=0.55, waist=1.12)
    for d in (-1, 1):
        tube([(d * 0.05, 0, 1.8), (d * 0.3, 0, 1.88), (d * 0.34, 0, 2.12)], [0.055, 0.04, 0.003], iron)
    for d in (-1, 0, 1):
        tube([(d * 0.06, -0.05, 1.68), (d * 0.18, -0.1, 1.42), (d * 0.14, -0.1, 1.18)], [0.028, 0.022, 0.008], mat('#b01820', rough=0.8))
    cone((0, 0, -0.78), 0.005, 0.085, 0.22, iron)
    grip(0.2, 0.7, 0.07, LEATHER())
    tilt(0.72, 1.0)


def spiked_ball(c, r, material, spike):
    ball(c, r, material)
    c = Vector(c)
    ga = math.pi * (3 - 5 ** 0.5)
    for i in range(18):
        y = 1 - 2 * (i + 0.5) / 18
        rr = (1 - y * y) ** 0.5
        d = Vector((math.cos(ga * i) * rr, y, math.sin(ga * i) * rr))
        ob = cone(c + d * (r + 0.11), 0.085, 0.002, 0.26, spike, verts=10)
        ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


@item('D6', rim='#c07aff')
def spiked_flail():
    iron = steel('#6c707c', 0.34, mottle='#3a3436', scale=4, bump=0.35)
    tube([(-0.55, 0, -0.2), (-0.2, 0, 1.05)], 0.095, WOOD('#5a3820'), smooth_path=False)
    tube([(-0.5, 0, -0.02), (-0.39, 0, 0.37)], 0.112, LEATHER(), smooth_path=False)
    ball((-0.57, 0, -0.27), 0.13, iron)
    ball((-0.19, 0, 1.09), 0.13, iron)
    pts = [Vector((-0.19, 0, 1.2)), Vector((0.02, 0, 1.55)), Vector((0.4, 0, 1.62)), Vector((0.68, 0, 1.38)), Vector((0.76, 0, 1.05))]
    links = []
    for a, b in zip(pts, pts[1:]):
        links += [(a.lerp(b, t), (b - a).normalized()) for t in (0.25, 0.75)]
    for i, (c, d) in enumerate(links):
        side = Vector((0, 1, 0)) if i % 2 else d.cross(Vector((0, 1, 0)))
        ring = [c + d * math.cos(a) * 0.135 + side * math.sin(a) * 0.085 for a in [TAU * k / 12 for k in range(13)]]
        tube(ring, 0.03, steel('#c8ced8', 0.2))
    spiked_ball((0.78, 0, 0.6), 0.34, iron, steel('#d8dee8', 0.18))


def longsword(blade_m, guard_m, grip_m, gem, width=0.34, length=1.9):
    blade(0.62, length, width, blade_m, thick=0.11, tip=0.4)
    box((0, -0.058, 0.62 + length * 0.38), (width * 0.13, 0.015, length * 0.7), steel('#6a7484', 0.3), bevel=0.005)
    tube([(-0.55, 0, 0.66), (-0.3, 0, 0.56), (0, 0, 0.55), (0.3, 0, 0.56), (0.55, 0, 0.66)], [0.045, 0.075, 0.11, 0.075, 0.045], guard_m)
    for d in (-1, 1):
        ball((d * 0.57, 0, 0.67), 0.075, guard_m)
    grip(0.02, 0.48, 0.078, grip_m)
    ball((0, 0, -0.08), 0.14, guard_m, scale=(1, 0.7, 1))
    ball((0, -0.1, -0.08), 0.07, gem)
    ball((0, -0.11, 0.56), 0.075, gem)


@item('D7', rim='#5a9cff')
def knights_sword():
    longsword(steel('#d5dce8', 0.18), GOLD(), LEATHER('#1c2c6a'), mat('#2050e0', rough=0.05, coat=1, emit='#1030a0', emit_strength=0.6))
    tilt(0.7, 1.2)


@item('D8', rim='#ff7a3a')
def warhammer():
    iron = steel('#7a808c', 0.3, mottle='#48444a', scale=3, bump=0.35)
    tube([(0, 0, -0.15), (0, 0, 1.75)], 0.09, WOOD('#4a2e1a'), smooth_path=False)
    box((0, 0, 1.75), (0.62, 0.52, 0.55), iron, bevel=0.07)
    for d in (-1, 1):
        box((d * 0.43, 0, 1.75), (0.28, 0.62, 0.66), iron, bevel=0.09)
        box((d * 0.58, 0, 1.75), (0.05, 0.5, 0.52), steel('#c8ced8', 0.25), bevel=0.02)
        box((d * 0.19, 0, 1.75), (0.09, 0.57, 0.6), GOLD(), bevel=0.02)
    cone((0, 0, 2.18), 0.13, 0.002, 0.34, iron, verts=4, smooth=False)
    ball((0, -0.28, 1.75), 0.11, glow('#ff6a10', 5), scale=(1, 0.5, 1))
    grip(0.0, 0.62, 0.1, LEATHER('#5a1c12'))
    ball((0, 0, -0.2), 0.14, GOLD())
    tilt(0.6, 0.9)


def bolt(points, r, color='#8fdcff', strength=12):
    tube(points, [r] * (len(points) - 1) + [0.002], glow(color, strength), smooth_path=False)


@item('D9', rim='#5ac8ff')
def storm_staff():
    wood = WOOD('#4a3a5a')
    tube([(0.04, 0, -0.55), (-0.08, 0, 0.4), (0.05, 0, 1.2), (0, 0, 1.85)], [0.055, 0.085, 0.075, 0.095], wood)
    for d in (-1, 1):
        tube([(0, 0, 1.8), (d * 0.34, 0, 2.05), (d * 0.36, 0, 2.45), (d * 0.14, 0, 2.66)], [0.085, 0.065, 0.04, 0.004], wood)
    ball((0, 0, 2.24), 0.24, mat('#2aa8ff', rough=0.03, coat=1, emit='#1c8cf0', emit_strength=1.6))
    ball((-0.07, -0.19, 2.33), 0.07, glow('#e8ffff', 9))
    for z in (1.7, 0.55, 0.3):
        tube([(math.cos(a) * 0.1, math.sin(a) * 0.1, z) for a in [TAU * k / 12 for k in range(13)]], 0.028, GOLD())
    random.seed(11)
    for d in (-1, 1):
        bolt([(d * 0.24, -0.1, 2.3), (d * 0.5, -0.1, 2.22), (d * 0.42, -0.1, 2.04), (d * 0.7, -0.1, 1.86), (d * 0.62, -0.1, 1.74), (d * 0.86, -0.1, 1.5)], 0.028)
        bolt([(d * 0.2, -0.1, 2.45), (d * 0.42, -0.1, 2.62), (d * 0.38, -0.1, 2.74), (d * 0.6, -0.1, 2.92)], 0.02)
    for _ in range(16):
        ball((random.uniform(-0.8, 0.8), -0.1, random.uniform(1.5, 2.9)), random.uniform(0.008, 0.024), glow('#a0e8ff', 10))
    tilt(0.42, 1.1)


@item('D10', rim='#ffd060')
def holy_avenger():
    gold = GOLD()
    longsword(steel('#fff4d8', 0.14, emit='#ffd060', emit_strength=0.28), gold, LEATHER('#e8dcc4'),
              mat('#ff3050', rough=0.04, coat=1, emit='#c01030', emit_strength=1.0), width=0.4, length=2.0)
    for d in (-1, 1):   # feathered wings on the crossguard
        for i in range(4):
            tube([(d * 0.14, 0.02, 0.6), (d * (0.55 + i * 0.05), 0.02, 0.84 + i * 0.02 - i * 0.13),
                  (d * (0.92 - i * 0.11), 0.02, 1.18 - i * 0.24)], [0.085, 0.07, 0.003], mat('#fff2d0', rough=0.3, emit='#ffcc50', emit_strength=0.5))
    for i in range(7):
        ball((0, -0.075, 0.85 + i * 0.2), 0.024, glow('#ffe9a0', 9), scale=(1, 0.4, 1.8))
    random.seed(5)
    for _ in range(22):
        ball((random.uniform(-0.62, 0.62), -0.1, random.uniform(0.9, 2.75)), random.uniform(0.008, 0.026), glow('#ffe080', 10))
    tilt(0.68, 1.3)


@item('FIST', rim='#ff5a3a', azim=12, elev=10)
def fist():
    skin = mat('#c98a68', rough=0.55, mottle='#a8654a', scale=5, bump=0.3, bump_scale=30)
    leather = LEATHER('#4a2814')
    parts = [ball((0, 0, 1.0), 0.45, scale=(1.05, 0.75, 0.95))]
    for i in range(4):
        x = -0.34 + i * 0.228
        parts.append(limb([(x, -0.05, 1.33), (x, -0.4, 1.4), (x, -0.47, 1.08), (x, -0.3, 0.98)], [0.12, 0.125, 0.11, 0.095]))
    parts.append(limb([(-0.45, -0.05, 0.8), (-0.42, -0.45, 0.82), (-0.08, -0.56, 0.9)], [0.17, 0.13, 0.1]))
    fuse(parts, skin, voxel=0.02, smooth=2)
    fuse([limb([(0, 0.05, 0.62), (0, 0.12, -0.2)], [0.37, 0.42])], leather, voxel=0.025)
    for z, r in ((0.5, 0.42), (0.02, 0.45)):
        tube([(math.cos(a) * r, math.sin(a) * r * 0.82 + 0.08, z) for a in [TAU * k / 20 for k in range(21)]], 0.06, LEATHER('#2a160a'))
    for a in (-0.7, 0, 0.7):
        ball((math.sin(a) * 0.45, -math.cos(a) * 0.37 + 0.08, 0.5), 0.05, steel())


# ------------------------------------------------------------------ potions
def bottle(body, neck_r, color, level, deep):
    """body = [(radius, z), ...] from the base up to the shoulder."""
    top = body[-1][1]
    profile = [(0.001, body[0][1])] + body + [(neck_r, top + 0.08), (neck_r, top + 0.38), (neck_r * 1.3, top + 0.42), (neck_r * 1.3, top + 0.5)]
    zmax = body[0][1] + (top - body[0][1]) * level
    liquid = [(0.001, body[0][1] + 0.03)]
    prev = body[0]
    for r, z in body:
        if z > zmax:
            t = (zmax - prev[1]) / (z - prev[1])
            liquid.append(((prev[0] + (r - prev[0]) * t) * 0.93, zmax))
            break
        liquid.append((r * 0.93, max(z, body[0][1] + 0.03)))
        prev = (r, z)
    liquid.append((0.001, liquid[-1][1]))
    lathe(liquid, mat(color, rough=0.14, emit=color, emit_strength=0.16, coat=0.6, mottle=deep, scale=2.2))
    lathe(profile, mat('#dff4ff', rough=0.04, alpha=0.2, coat=1.0))
    cone((0, 0, top + 0.56), neck_r * 0.95, neck_r * 1.12, 0.2, mat('#a8743c', rough=0.85, mottle='#6a4420', scale=14, bump=0.6))
    random.seed(int(level * 100))
    for _ in range(16):
        a, z = random.uniform(-2.4, -0.7), random.uniform(body[0][1] + 0.12, liquid[-1][1] - 0.04)
        r = liquid[len(liquid) // 2][0] * 0.96
        ball((math.cos(a) * r, math.sin(a) * r, z), random.uniform(0.012, 0.035), mat('#ffe8ee', rough=0.05, emit='#ffb0c0', emit_strength=0.5))
    # glints painted onto the glass
    rmax = max(r for r, _ in body)
    zr = [z for r, z in body if r > rmax * 0.8]
    mid = (zr[0] + zr[-1]) / 2
    shine = mat('#ffffff', rough=0.05, emit='#ffffff', emit_strength=1.0)
    tube([(math.cos(-2.25) * rmax * 0.93, math.sin(-2.25) * rmax * 0.93, mid - 0.2), (math.cos(-2.3) * rmax * 1.01, math.sin(-2.3) * rmax * 1.01, mid),
          (math.cos(-2.25) * rmax * 0.93, math.sin(-2.25) * rmax * 0.93, mid + 0.2)], [0.004, 0.035, 0.004], shine)
    ball((math.cos(-2.25) * rmax * 0.82, math.sin(-2.25) * rmax * 0.82, mid + 0.36), 0.03, shine)
    return top


def twine(r, z, tag=True):
    tube([(math.cos(a) * r, math.sin(a) * r, z) for a in [TAU * k / 16 for k in range(17)]], 0.024, mat('#c8a868', rough=0.9))
    if tag:
        tube([(r * 0.5, -r * 0.9, z), (r + 0.08, -r - 0.05, z - 0.18)], 0.01, mat('#c8a868', rough=0.9))
        box((r + 0.12, -r - 0.07, z - 0.3), (0.18, 0.03, 0.24), mat('#e8d8b0', rough=0.9), rot=(0, -0.35, 0), bevel=0.01)


def round_body(R, cz, neck_r, n=16):
    """Spherical flask profile, centre height cz."""
    a1 = math.acos(min(0.95, neck_r / R))
    return [(math.cos(a) * R, cz + math.sin(a) * R) for a in [-1.3 + (a1 + 1.3) * i / n for i in range(n + 1)]]


def potion(key, value, rim='#ff5a8a'):
    # small values sit smaller in the frame, so bottle size still reads as strength
    return item(key, rim=rim, elev=10, margin=1.05 + (10 - value) * 0.085)


@potion('H2', 2)
def bandage_tonic():
    top = bottle([(0.2, 0), (0.24, 0.06), (0.24, 0.62), (0.2, 0.74), (0.12, 0.82)], 0.11, '#ff8fa8', 0.62, '#e0607c')
    twine(0.125, top + 0.14)
    for y, a in ((-0.245, 0.4), (-0.265, -0.4)):
        box((0, y, 0.3), (0.34, 0.015, 0.09), mat('#efe6d0', rough=0.9), rot=(0, a, 0), bevel=0.005)


@potion('H3', 3, rim='#8aff6a')
def herbal_draught():
    top = bottle([(0.26, 0), (0.31, 0.08), (0.31, 0.6), (0.2, 0.8), (0.13, 0.86)], 0.12, '#ff6a86', 0.68, '#a82a48')
    twine(0.135, top + 0.2, tag=False)
    leaf = mat('#4a9a2a', rough=0.6)
    for d in (-1, 1):
        tube([(d * 0.1, -0.1, top + 0.18), (d * 0.3, -0.2, top + 0.32), (d * 0.46, -0.2, top + 0.2)], [0.008, 0.085, 0.004], leaf)


@potion('H4', 4)
def minor_vial():
    top = bottle(round_body(0.4, 0.38, 0.13), 0.12, '#ff4a70', 0.62, '#a01238')
    twine(0.135, top + 0.18)


@potion('H5', 5)
def healing_potion():
    top = bottle(round_body(0.5, 0.48, 0.15), 0.14, '#f0264e', 0.68, '#8a0420')
    twine(0.155, top + 0.18)
    ball((0, -0.5, 0.45), 0.17, mat('#f4e4c0', rough=0.85), scale=(1, 0.14, 1.15))
    red = mat('#b00820', rough=0.5)
    box((0, -0.585, 0.45), (0.06, 0.02, 0.2), red, bevel=0.005)
    box((0, -0.61, 0.45), (0.18, 0.02, 0.065), red, bevel=0.005)


@potion('H6', 6, rim='#ffb03a')
def alchemists_brew():
    top = bottle([(0.56, 0), (0.62, 0.08), (0.52, 0.34), (0.28, 0.78), (0.17, 1.0)], 0.15, '#e81a58', 0.66, '#6a0448')
    twine(0.165, top + 0.2)
    for i, (x, z, r) in enumerate(((0.05, 1.82, 0.11), (-0.14, 2.02, 0.085), (0.12, 2.16, 0.06), (-0.02, 2.3, 0.045))):
        ball((x, 0, z), r, mat('#ff9ac0', rough=0.1, alpha=0.75, emit='#ff4a90', emit_strength=0.8))


@potion('H7', 7)
def greater_potion():
    top = bottle(round_body(0.62, 0.6, 0.18), 0.17, '#d80a3c', 0.7, '#680018')
    gold = GOLD()
    for z in (0.6,):
        tube([(math.cos(a) * 0.63, math.sin(a) * 0.63, z - 0.22) for a in [TAU * k / 24 for k in range(25)]], 0.035, gold)
    tube([(math.cos(a) * 0.185, math.sin(a) * 0.185, top + 0.14) for a in [TAU * k / 16 for k in range(17)]], 0.045, gold)


@potion('H8', 8, rim='#6aff5a')
def troll_blood():
    top = bottle(round_body(0.66, 0.66, 0.2), 0.19, '#c00430', 0.76, '#1c6a10')
    iron = steel('#5a6258', 0.4, mottle='#2a3a20', scale=5, bump=0.4)
    for k in range(4):
        a = k / 4 * TAU - 0.6
        c, s = math.cos(a), math.sin(a)
        tube([(c * 0.2, s * 0.2, top + 0.12), (c * 0.72, s * 0.72, 0.85), (c * 0.62, s * 0.62, 0.28), (c * 0.42, s * 0.42, -0.02)],
             [0.035, 0.035, 0.035, 0.07], iron)
    tube([(math.cos(a) * 0.66, math.sin(a) * 0.66, 0.66) for a in [TAU * k / 24 for k in range(25)]], 0.04, iron)


@potion('H9', 9, rim='#ffb020')
def phoenix_draught():
    top = bottle(round_body(0.62, 0.72, 0.17), 0.16, '#ff3a12', 0.74, '#e8a000')
    gold = GOLD()
    lathe([(0.001, -0.18), (0.46, -0.18), (0.38, -0.06), (0.16, 0.02), (0.3, 0.14)], gold)
    for d in (-1, 1):
        for i in range(4):
            tube([(d * 0.52, 0, 0.55 - i * 0.04), (d * (1.0 - i * 0.04), 0, 0.82 - i * 0.14), (d * (1.1 - i * 0.13), 0, 1.45 - i * 0.24)],
                 [0.085, 0.075, 0.003], gold)
    fire = mat('#ff8a10', emit='#ff6a00', emit_strength=1.5, alpha=0.92)
    fuse([ball((0, 0, 2.08), 0.13), limb([(0, 0, 2.1), (0.08, 0, 2.3), (-0.05, 0, 2.55)], [0.11, 0.06, 0.006]),
          limb([(-0.05, 0, 2.1), (-0.16, 0, 2.24), (-0.13, 0, 2.38)], [0.06, 0.035, 0.004])], fire, voxel=0.016, lumps=0.06, lump_scale=0.1)


@potion('H10', 10, rim='#ffe070')
def elixir_of_life():
    top = bottle(round_body(0.74, 0.8, 0.2), 0.18, '#ff2a6a', 0.8, '#ffc020')
    gold = GOLD()
    lathe([(0.001, -0.2), (0.6, -0.2), (0.62, -0.1), (0.4, 0.0), (0.28, 0.1), (0.4, 0.18)], gold)
    for k in range(3):
        a = -math.pi / 2 + (k - 1) * 1.15
        c, s = math.cos(a), math.sin(a)
        tube([(c * 0.4, s * 0.4, 0.05), (c * 0.82, s * 0.82, 0.75), (c * 0.55, s * 0.55, 1.4), (c * 0.2, s * 0.2, top + 0.18)],
             [0.07, 0.045, 0.035, 0.05], gold)
        ball((c * 0.84, s * 0.84, 0.75), 0.11, mat('#30e0ff', rough=0.03, coat=1, emit='#10a0d0', emit_strength=1.0))
    ball((0, 0, top + 0.82), 0.16, mat('#ffe890', rough=0.05, coat=1, emit='#ffc830', emit_strength=1.8))
    for i in range(8):
        a = i / 8 * TAU
        cone((math.cos(a) * 0.26, 0, top + 0.82 + math.sin(a) * 0.26), 0.03, 0.002, 0.18, gold,
             rot=(0, math.pi / 2 - a, 0), verts=8)
    random.seed(9)
    for _ in range(20):
        ball((random.uniform(-1.05, 1.05), -0.4, random.uniform(0.1, 2.6)), random.uniform(0.01, 0.03), glow('#ffe080', 10))
