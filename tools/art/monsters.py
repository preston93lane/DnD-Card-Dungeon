"""The 26 monsters. Each function builds one creature; keys match the game's
suit+value ids (S14 = Ace of Spades = Shadow Dragon)."""
import math
import random

from mathutils import Vector

from kit import *  # noqa: F401,F403

MONSTERS = {}


def monster(key, rim, **view):
    def deco(fn):
        MONSTERS[key] = (fn, dict(rim=rim, **view))
        return fn
    return deco


def bone_mat():
    return mat('#d9cba6', rough=0.55, mottle='#8a7552', scale=3.5, bump=0.35)


def skull(c, s=1.0, bone=None, eye='#ff7a1a', jaw_open=0.12):
    """A skull centred at c, about 0.9*s wide."""
    bone = bone or bone_mat()
    x, y, z = c
    P = lambda dx, dy, dz: (x + dx * s, y + dy * s, z + dz * s)
    head = fuse([
        ball(P(0, 0.02, 0.1), 0.45 * s, scale=(1, 1.0, 0.95)),
        ball(P(0, -0.2, -0.16), 0.27 * s, scale=(1.15, 0.9, 0.8)),
        ball(P(-0.24, -0.24, -0.08), 0.14 * s), ball(P(0.24, -0.24, -0.08), 0.14 * s),
        limb([P(-0.34, -0.32, 0.15), P(0, -0.43, 0.19), P(0.34, -0.32, 0.15)], 0.075 * s),
    ], bone, voxel=0.022 * s, smooth=4)
    dark = mat('#060304', rough=1)
    for d in (-1, 1):
        ball(P(d * 0.17, -0.385, 0.01), 0.125 * s, dark, scale=(1, 0.55, 0.95))
        ball(P(d * 0.17, -0.44, 0.0), 0.045 * s, glow(eye, 14))
    cone(P(0, -0.47, -0.15), 0.06 * s, 0.004, 0.14 * s, dark, verts=3)
    teeth_row(x - 0.19 * s, x + 0.19 * s, y - 0.42 * s, z - 0.27 * s, 8, 0.09 * s, 0.026 * s, bone, curve=0.07 * s, jitter=0.1)
    jz = -0.42 - jaw_open
    fuse([limb([P(-0.28, -0.1, jz + 0.14), P(-0.2, -0.33, jz), P(0, -0.39, jz - 0.02),
                P(0.2, -0.33, jz), P(0.28, -0.1, jz + 0.14)], 0.065 * s)], bone, voxel=0.02 * s, smooth=3)
    teeth_row(x - 0.16 * s, x + 0.16 * s, y - 0.37 * s, z + (jz + 0.04) * s, 7, 0.08 * s, 0.024 * s, bone, down=False, curve=0.06 * s, jitter=0.1)
    return head


def ribcage(z0, n=5, w=0.46, bone=None):
    bone = bone or bone_mat()
    tube([(0, 0.14, z0 - 0.45), (0, 0.2, z0), (0, 0.12, z0 + 0.45)], 0.075, bone)
    for i in range(n):
        z = z0 + 0.34 - i * 0.16
        ww = w * (1 - abs(i - 1.3) * 0.1)
        for d in (-1, 1):
            tube([(0, 0.17, z + 0.05), (d * ww * 0.85, 0.07, z + 0.03), (d * ww, -0.2, z - 0.05),
                  (d * 0.07, -0.34, z - 0.11)], [0.04, 0.04, 0.035, 0.028], bone)
    box((0, -0.33, z0 + 0.06), (0.09, 0.06, 0.55), bone, bevel=0.025)


def cloth(color):
    return mat(color, rough=0.92, mottle='#050408', scale=2.2, bump=0.5, bump_scale=40)


def robe(z_top, r_top, r_bottom, color, z_bottom=0.0, ragged=0.16, folds=9, segs=72):
    """A flowing, tattered robe."""
    verts, faces = [], []
    rows = 16
    random.seed(3)
    hem = [random.uniform(0, ragged) for _ in range(segs)]
    for k in range(rows + 1):
        t = k / rows
        r = r_top + (r_bottom - r_top) * t ** 1.3
        for i in range(segs):
            a = i / segs * TAU
            f = 1 + 0.13 * t * math.sin(a * folds) + 0.05 * t * math.sin(a * 3 + 1)
            z = z_top + (z_bottom - z_top) * t
            if k == rows:
                z += hem[i] + (ragged if i % 4 == 0 else 0)
            verts.append((math.cos(a) * r * f, math.sin(a) * r * f * 0.75, z))
    for k in range(rows):
        for i in range(segs):
            a, b = k * segs + i, k * segs + (i + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    return sheet(verts, faces, cloth(color))


def hood(c, r, color):
    x, y, z = c
    verts, faces = [], []
    n, m = 30, 14
    for j in range(m + 1):
        t = j / m            # 0 = face opening, 1 = back of the head
        rr = r * math.sin((1 - t) * math.pi / 2 * 1.0 + 0.04)
        yy = y - r * 0.55 + t * r * 1.6
        for i in range(n + 1):
            a = -0.55 + (math.pi + 1.1) * i / n
            peak = 1 + 0.28 * max(0, math.sin(a)) ** 6
            verts.append((x + math.cos(a) * rr * 1.02, yy - (0.22 * r * max(0, math.sin(a)) ** 4 if j == 0 else 0),
                          z + math.sin(a) * rr * 1.1 * peak))
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    return sheet(verts, faces, cloth(color), thickness=0.05)


def bat_wing(side, root, span, material, bone_m, lift=0.5, y=0.0):
    rx, ry, rz = root
    s = side
    wrist = Vector((rx + s * span * 0.45, y, rz + span * lift))
    tips = [Vector((rx + s * span * 1.0, y, rz + span * lift * 0.85)),
            Vector((rx + s * span * 0.95, y + 0.02, rz + span * lift * 0.15)),
            Vector((rx + s * span * 0.68, y + 0.02, rz - span * 0.22)),
            Vector((rx + s * span * 0.3, y, rz - span * 0.28))]
    r = Vector(root)
    pts = [wrist]
    for i, t in enumerate(tips):
        pts.append(t)
        if i < len(tips) - 1:
            pts.append((t + tips[i + 1]) / 2 * 0.72 + wrist * 0.28)   # scalloped edge
    verts = [wrist] + pts[1:] + [r + Vector((0, 0.02, -span * 0.15)), r]
    faces = [(0, i, i + 1) for i in range(1, len(verts) - 1)]
    sheet([tuple(v) for v in verts], faces, material, thickness=0.015)
    tube([root, (r + wrist) / 2 + Vector((s * -0.05, -0.03, span * 0.1)), wrist], [span * 0.055, span * 0.04, span * 0.03], bone_m)
    for t in tips[:3]:
        tube([wrist, (wrist + t) / 2 + Vector((0, -0.02, span * 0.05)), t], [span * 0.028, span * 0.018, 0.004], bone_m)
    tube([wrist, wrist + Vector((s * 0.03, -0.04, span * 0.14))], [span * 0.028, 0.002], bone_m)


# ============================================================ SPADES: undead
@monster('S2', '#7c6cff', elev=14, azim=-18)
def bone_rat():
    fur = mat('#5b4a40', rough=0.9, mottle='#2a201c', scale=6, bump=0.6, bump_scale=60)
    pink = mat('#a86a68', rough=0.5, mottle='#6e3d3f', scale=8)
    bone = bone_mat()
    fuse([ball((0, 0.35, 0.62), 0.55, scale=(0.95, 1.15, 0.92)), ball((0, -0.1, 0.55), 0.4),
          ball((0, -0.5, 0.66), 0.3, scale=(1, 1.05, 0.92)),
          limb([(0, -0.6, 0.62), (0, -0.98, 0.52)], [0.2, 0.07])], fur, voxel=0.028, lumps=0.07, lump_scale=0.15)
    ball((0, -1.04, 0.54), 0.065, pink)
    for d in (-1, 1):
        ball((d * 0.27, -0.42, 0.98), 0.19, pink, scale=(1, 0.22, 1.05), rot=(0.1, d * 0.35, 0))
        fuse([limb([(d * 0.3, -0.25, 0.45), (d * 0.42, -0.55, 0.2), (d * 0.4, -0.75, 0.07)], [0.15, 0.09, 0.07])], fur, voxel=0.025)
        claws((d * 0.4, -0.78, 0.07), (d * 0.1, -1, 0), bone, n=3, spread=0.06, length=0.14, r=0.028)
        fuse([limb([(d * 0.45, 0.45, 0.5), (d * 0.56, 0.2, 0.22), (d * 0.52, 0.0, 0.07)], [0.24, 0.11, 0.08])], fur, voxel=0.028)
        for k in (-1, 0, 1):
            tube([(d * 0.08, -0.93, 0.55), (d * 0.45, -1.0, 0.57 + k * 0.1), (d * 0.68, -0.95, 0.56 + k * 0.2)], [0.008, 0.005, 0.001], bone)
        for i in range(3):   # exposed ribs
            yy = 0.14 + i * 0.2
            tube([(d * 0.3, yy, 1.08), (d * 0.54, yy - 0.02, 0.8), (d * 0.52, yy - 0.05, 0.45)], [0.035, 0.042, 0.02], bone)
    eyes(0.15, -0.76, 0.76, 0.065, '#ff2a1a', 14)
    teeth_row(-0.05, 0.05, -0.93, 0.47, 2, 0.14, 0.03, bone, jitter=0)
    tube([(0, 0.95, 0.5), (0.75, 1.05, 0.15), (1.05, 0.4, 0.09), (0.85, -0.15, 0.2), (1.0, -0.35, 0.45)],
         [0.1, 0.075, 0.055, 0.035, 0.01], pink)


@monster('S3', '#b05cff')
def crypt_bat():
    fur = mat('#35283f', rough=0.85, mottle='#171019', scale=5, bump=0.7, bump_scale=55)
    skin = mat('#5a2f4d', rough=0.55, mottle='#2b1426', scale=3, bump=0.25)
    dark = mat('#241722', rough=0.45)
    bone = bone_mat()
    fuse([ball((0, 0, 1.25), 0.42, scale=(1, 0.95, 1.18)), ball((0, -0.12, 1.78), 0.34)], fur, voxel=0.026, lumps=0.07, lump_scale=0.14)
    for d in (-1, 1):
        cone((d * 0.24, -0.08, 2.2), 0.17, 0.006, 0.55, skin, rot=(0.0, d * 0.35, 0), verts=16)
        cone((d * 0.235, -0.15, 2.17), 0.09, 0.004, 0.4, dark, rot=(0.0, d * 0.35, 0), verts=16)
        bat_wing(d, (d * 0.3, 0.1, 1.5), 1.65, skin, dark, lift=0.42, y=0.12)
        tube([(d * 0.18, -0.15, 0.9), (d * 0.22, -0.28, 0.62)], [0.07, 0.04], dark)
        claws((d * 0.22, -0.3, 0.62), (0, -0.4, -1), bone, length=0.13, r=0.025)
    ball((0, -0.42, 1.73), 0.09, dark, scale=(1.2, 0.7, 0.8))
    ball((0, -0.37, 1.56), 0.16, mat('#1a0308', rough=0.35), scale=(1.05, 0.6, 0.8))
    for d in (-1, 1):
        cone((d * 0.07, -0.47, 1.58), 0.004, 0.03, 0.15, bone, verts=10)
        cone((d * 0.05, -0.46, 1.49), 0.025, 0.004, 0.09, bone, verts=10)
    eyes(0.14, -0.41, 1.86, 0.07, '#ff3b2e', 14, pupil='slit')


@monster('S4', '#5f8cff', elev=5)
def skeleton():
    bone = bone_mat()
    skull((0, -0.05, 2.35), 0.95, bone)
    ribcage(1.45, bone=bone)
    tube([(0, 0.15, 1.6), (0, 0.05, 2.05)], 0.07, bone)
    fuse([ball((0, 0.05, 0.85), 0.2, scale=(1.5, 0.8, 0.75))], bone, voxel=0.025)
    steel = mat('#8b8f99', rough=0.38, metal=0.95, mottle='#5a3522', scale=3, bump=0.3)
    for d in (-1, 1):
        tube([(d * 0.02, 0.05, 1.82), (d * 0.42, 0.05, 1.85)], [0.05, 0.06], bone)
        ball((d * 0.45, 0.04, 1.84), 0.1, bone)
        hand = (-0.82, -0.35, 1.05) if d < 0 else (0.8, -0.45, 1.6)
        elbow = (-0.68, 0.05, 1.38) if d < 0 else (0.82, -0.02, 1.34)
        tube([(d * 0.45, 0.04, 1.82), elbow], [0.065, 0.055], bone)
        ball(elbow, 0.085, bone)
        tube([elbow, hand], [0.055, 0.042], bone)
        ball(hand, 0.095, bone, scale=(1, 0.8, 1))
        claws((hand[0], hand[1] - 0.06, hand[2] - 0.02), (0, -0.6, -0.5), bone, n=3, spread=0.055, length=0.14, r=0.025)
        tube([(d * 0.2, 0.05, 0.82), (d * 0.3, -0.06, 0.45), (d * 0.34, 0.05, 0.08)], [0.075, 0.06, 0.05], bone, smooth_path=False)
        ball((d * 0.3, -0.06, 0.45), 0.09, bone)
        ball((d * 0.36, -0.08, 0.07), 0.11, bone, scale=(0.9, 1.6, 0.6))
    # notched sword
    hx, hy, hz = 0.8, -0.45, 1.6
    box((hx + 0.13, hy, hz + 0.62), (0.15, 0.04, 1.05), steel, rot=(0, 0.2, 0), bevel=0.018)
    cone((hx + 0.245, hy, hz + 1.2), 0.108, 0.002, 0.2, steel, rot=(0, 0.2, math.pi / 4), verts=4, smooth=False)
    box((hx + 0.02, hy, hz + 0.09), (0.45, 0.09, 0.08), mat('#6b5320', rough=0.4, metal=0.9), rot=(0, 0.2, 0))
    tube([(hx - 0.05, hy, hz - 0.2), (hx, hy, hz + 0.06)], 0.045, mat('#3a2416', rough=0.8))


@monster('S5', '#4dffb0')
def ghoul():
    skin = mat('#7c8f76', rough=0.6, mottle='#46534a', scale=3.2, bump=0.5, bump_scale=26)
    bone = mat('#cfc4a0', rough=0.4)
    parts = [ball((0, 0.15, 1.35), 0.42, scale=(1.15, 0.8, 1.0)), ball((0, 0.2, 1.0), 0.26, scale=(1, 0.8, 1.3)),
             ball((0, 0.1, 0.78), 0.28, scale=(1.2, 0.85, 0.8)), limb([(0, 0.05, 1.6), (0, -0.28, 1.78)], [0.17, 0.14])]
    for d in (-1, 1):
        parts.append(limb([(d * 0.42, 0.1, 1.55), (d * 0.82, -0.05, 1.05), (d * 0.72, -0.55, 0.72)], [0.17, 0.085, 0.07]))
        parts.append(ball((d * 0.71, -0.6, 0.68), 0.13, scale=(1, 0.8, 1.1)))
        parts.append(limb([(d * 0.22, 0.12, 0.76), (d * 0.48, -0.22, 0.48), (d * 0.42, 0.02, 0.1)], [0.17, 0.11, 0.08]))
        parts.append(limb([(d * 0.42, 0.02, 0.09), (d * 0.45, -0.3, 0.06)], [0.09, 0.07]))
    fuse(parts, skin, voxel=0.028, smooth=4, lumps=0.035, lump_scale=0.2)
    head = fuse([ball((0, -0.36, 1.92), 0.31, scale=(0.95, 1, 1.05)), ball((0, -0.52, 1.72), 0.17, scale=(1.2, 0.9, 0.7)),
                 limb([(-0.24, -0.56, 2.0), (0, -0.66, 1.98), (0.24, -0.56, 2.0)], 0.06)], skin, voxel=0.022, smooth=3)
    for d in (-1, 1):
        cone((d * 0.38, -0.28, 1.96), 0.09, 0.004, 0.36, skin, rot=(0, d * 1.15, 0), verts=12)
        claws((d * 0.72, -0.66, 0.66), (d * 0.1, -0.7, -0.7), bone, n=4, spread=0.065, length=0.26, r=0.032)
        for i in range(3):
            tube([(d * 0.05, -0.2, 1.48 - i * 0.14), (d * 0.3, -0.19, 1.45 - i * 0.14), (d * 0.4, -0.08, 1.38 - i * 0.14)],
                 0.022, mat('#59665a', rough=0.7))
    ball((0, -0.63, 1.7), 0.13, mat('#14040a', rough=0.35), scale=(1.25, 0.6, 0.8))
    teeth_row(-0.11, 0.11, -0.72, 1.775, 6, 0.09, 0.022, bone, curve=0.04, jitter=0.5)
    teeth_row(-0.1, 0.1, -0.71, 1.62, 5, 0.07, 0.022, bone, down=False, curve=0.04, jitter=0.5)
    tube([(0, -0.66, 1.68), (0.02, -0.82, 1.55), (0.06, -0.82, 1.36)], [0.055, 0.045, 0.012], mat('#8c2d45', rough=0.3))
    eyes(0.12, -0.645, 1.91, 0.06, '#d8ff3a', 12, pupil='round')
    for i in range(9):
        a = -1.2 + i * 0.3
        tube([(math.sin(a) * 0.2, -0.3, 2.18), (math.sin(a) * 0.45, -0.15 + (i % 2) * 0.1, 2.12),
              (math.sin(a) * 0.5, -0.05, 1.75 - (i % 3) * 0.1)], [0.014, 0.009, 0.001], mat('#1b1d18', rough=0.9))
    robe(0.92, 0.3, 0.46, '#3a2a1e', z_bottom=0.42, ragged=0.12, folds=6)


@monster('S6', '#7de8ff')
def phantom():
    ghost = spectral('#4fc4f5')
    core = mat('#e8fbff', rough=0.4, emit='#7fd6ff', emit_strength=1.3, alpha=0.9)
    body = fuse([ball((0, 0, 1.9), 0.44, scale=(1, 0.95, 1.08)),
                 limb([(0, 0, 1.75), (0, 0.02, 1.15), (0.14, 0.05, 0.7), (-0.06, 0.02, 0.35), (-0.32, 0, 0.2)],
                      [0.4, 0.42, 0.24, 0.13, 0.015]),
                 limb([(-0.25, 0, 1.55), (-0.72, -0.2, 1.45), (-0.98, -0.45, 1.72)], [0.2, 0.11, 0.06]),
                 limb([(0.25, 0, 1.55), (0.72, -0.2, 1.3), (0.98, -0.5, 1.5)], [0.2, 0.11, 0.06])],
                ghost, voxel=0.03, smooth=8, lumps=0.05, lump_scale=0.35)
    for d, p in ((-1, (-1.0, -0.48, 1.76)), (1, (1.0, -0.53, 1.52))):
        for k in range(4):
            a = 0.4 + k * 0.42
            tube([p, (p[0] + d * math.sin(a) * 0.17, p[1] - 0.05, p[2] + math.cos(a) * 0.17),
                  (p[0] + d * math.sin(a) * 0.27, p[1] - 0.14, p[2] + math.cos(a) * 0.24)], [0.04, 0.026, 0.002], core)
    dark = mat('#01040a', rough=1)
    for d in (-1, 1):
        ball((d * 0.17, -0.38, 1.96), 0.12, dark, scale=(0.85, 0.6, 1.25), rot=(0, d * 0.45, 0))
        ball((d * 0.165, -0.45, 1.95), 0.033, glow('#eaffff', 18))
    ball((0, -0.38, 1.66), 0.12, dark, scale=(0.85, 0.6, 1.5))
    for i in range(14):
        a = random.uniform(0, TAU)
        ball((math.cos(a) * random.uniform(0.6, 1.1), random.uniform(-0.3, 0.3), random.uniform(0.3, 2.3)),
             random.uniform(0.012, 0.035), glow('#8fe4ff', 6))


@monster('S7', '#ff5a8a', elev=22)
def tomb_spider():
    hide = mat('#2a2030', rough=0.42, mottle='#0e0a12', scale=4, bump=0.6, bump_scale=30)
    hair = mat('#4a3a4e', rough=0.8)
    mark = mat('#b01a3a', rough=0.35, emit='#d01030', emit_strength=1.2)
    fuse([ball((0, 0.75, 1.05), 0.68, scale=(1, 1.1, 0.92))], hide, voxel=0.035, lumps=0.06, lump_scale=0.2)
    fuse([ball((0, -0.1, 0.78), 0.4, scale=(1, 1.1, 0.75)), ball((0, -0.45, 0.76), 0.27)], hide, voxel=0.028, lumps=0.03, lump_scale=0.15)
    for z, y, r in ((1.66, 0.55, 0.13), (1.6, 0.9, 0.1), (1.47, 1.18, 0.07)):
        ball((0, y, z), r, mark, scale=(1, 1.2, 0.3))
    for d in (-1, 1):
        for i, (ang, reach, hgt) in enumerate(((-1.05, 1.35, 1.55), (-0.3, 1.6, 1.5), (0.35, 1.6, 1.4), (1.0, 1.4, 1.3))):
            base = Vector((d * 0.3, -0.25 + i * 0.16, 0.8))
            direction = Vector((d * math.cos(ang), math.sin(ang), 0))
            knee = base + direction * reach * 0.55 + Vector((0, 0, hgt - 0.8))
            mid = base + direction * reach * 0.85 + Vector((0, 0, hgt * 0.45 - 0.5))
            foot = base + direction * reach + Vector((0, 0, -0.78))
            tube([base, knee], [0.1, 0.085], hide, smooth_path=False)
            tube([knee, mid], [0.085, 0.06], hide, smooth_path=False)
            tube([mid, foot], [0.06, 0.008], hide, smooth_path=False)
            ball(knee, 0.1, hair)
            ball(mid, 0.07, hair)
        fuse([limb([(d * 0.13, -0.62, 0.72), (d * 0.2, -0.82, 0.56)], [0.11, 0.09])], hide, voxel=0.022)
        tube([(d * 0.2, -0.83, 0.55), (d * 0.2, -0.92, 0.36), (d * 0.08, -0.9, 0.22)], [0.065, 0.04, 0.003], mat('#d8c8a0', rough=0.3))
        tube([(d * 0.25, -0.5, 0.65), (d * 0.45, -0.85, 0.55), (d * 0.38, -0.98, 0.28)], [0.06, 0.045, 0.02], hair)
    for x, z, r in ((0.09, 0.86, 0.075), (0.22, 0.91, 0.045), (0.07, 0.99, 0.04), (0.19, 0.79, 0.032)):
        for d in (-1, 1):
            ball((d * x, -0.69 + x * 0.4, z), r, glow('#ff2244', 9))


@monster('S8', '#8a4dff', elev=2)
def wraith():
    robe(1.9, 0.34, 0.85, '#2c2442', z_bottom=0.12, ragged=0.3, folds=11)
    hood((0, -0.05, 2.15), 0.46, '#332a4c')
    ball((0, 0.06, 2.1), 0.34, mat('#010002', rough=1))
    eyes(0.12, -0.29, 2.15, 0.055, '#b98cff', 22, squash=0.55)
    hand = mat('#3d3450', rough=0.7, bump=0.3)
    claw = mat('#8d80a8', rough=0.3)
    for d in (-1, 1):
        shoulder = (d * 0.36, 0, 1.75)
        elbow = (d * 0.78, -0.18, 1.45)
        wrist = (d * 0.86, -0.65, 1.55)
        tube([shoulder, elbow, (d * 0.84, -0.48, 1.52)], [0.18, 0.15, 0.2], cloth('#2c2442'))
        fuse([limb([elbow, wrist], [0.06, 0.05]), ball(wrist, 0.1, scale=(1, 0.7, 1))], hand, voxel=0.02)
        for k in range(4):
            x = wrist[0] + (k - 1.5) * 0.085
            tube([(x, wrist[1] - 0.04, wrist[2]), (x + (k - 1.5) * 0.03, wrist[1] - 0.22, wrist[2] + 0.08),
                  (x + (k - 1.5) * 0.04, wrist[1] - 0.34, wrist[2] - 0.1)], [0.032, 0.024, 0.002], claw)
    for i in range(11):
        a = i / 11 * TAU
        tube([(math.cos(a) * 0.55, math.sin(a) * 0.4, 0.5), (math.cos(a + 0.5) * 0.95, math.sin(a + 0.5) * 0.6, 0.22),
              (math.cos(a + 1.0) * 1.05, math.sin(a + 1.0) * 0.6, 0.35)], [0.06, 0.035, 0.001],
             mat('#1a1228', rough=1, emit='#3a1a80', emit_strength=0.6, alpha=0.75))


def humanoid_bust(skin, head_c=(0, -0.05, 1.95), head_r=0.34):
    x, y, z = head_c
    return fuse([ball(head_c, head_r, scale=(0.95, 0.95, 1.08)),
                 ball((x, y - 0.1, z - 0.2), head_r * 0.55, scale=(1, 0.95, 0.9)),
                 limb([(x, y + 0.03, z - 0.1), (x, 0.02, 1.45)], [0.14, 0.17])], skin, voxel=0.022, smooth=5)


@monster('S9', '#ff2d55', elev=3)
def vampire():
    skin = mat('#d9ced8', rough=0.45, mottle='#b9a8bc', scale=3)
    hair = mat('#0d0a10', rough=0.35, coat=0.5)
    coat_m = mat('#241320', rough=0.6, bump=0.3, bump_scale=40)
    red = mat('#8a0c1e', rough=0.5, bump=0.3, bump_scale=30)
    gold = mat('#c8993a', rough=0.3, metal=1)
    humanoid_bust(skin)
    fuse([ball((0, 0.06, 1.3), 0.45, scale=(1.3, 0.72, 0.85)), limb([(0, 0.08, 1.2), (0, 0.08, 0.5)], [0.36, 0.3])], coat_m, voxel=0.03)
    # slicked hair with a widow's peak
    fuse([ball((0, 0.06, 2.1), 0.35, scale=(1.04, 1, 0.9)), limb([(0, -0.2, 2.3), (0, -0.33, 2.17)], [0.09, 0.012]),
          ball((0, 0.2, 1.9), 0.27)], hair, voxel=0.022, smooth=3)
    for d in (-1, 1):
        cone((d * 0.35, -0.02, 2.02), 0.07, 0.003, 0.3, skin, rot=(0, d * 0.75, 0), verts=12)
        # tall collar
        sheet([(d * 0.1, -0.12, 1.48), (d * 0.55, -0.02, 1.58), (d * 0.82, 0.18, 2.35), (d * 0.34, 0.3, 2.05), (d * 0.08, 0.24, 1.6)],
              [(0, 1, 2, 3, 4)], red, thickness=0.05)
        # cape
        sheet([(d * 0.35, 0.2, 1.65), (d * 1.1, 0.25, 1.35), (d * 1.28, 0.2, 0.3), (d * 0.9, 0.15, 0.55), (d * 0.7, 0.2, 0.2), (d * 0.25, 0.25, 0.5)],
              [(0, 1, 2, 3, 4, 5)], red, thickness=0.04)
        fuse([limb([(d * 0.52, 0.02, 1.45), (d * 0.78, -0.15, 1.05), (d * 0.45, -0.5, 1.22)], [0.17, 0.12, 0.09])], coat_m, voxel=0.025)
        fuse([ball((d * 0.42, -0.57, 1.25), 0.09, scale=(1, 0.8, 1.1))], skin, voxel=0.018)
        for k in range(3):
            z0 = 1.3 - k * 0.07
            tube([(d * 0.4, -0.62, z0), (d * 0.32, -0.74, z0 + 0.04), (d * 0.24, -0.76, z0 - 0.02)], [0.028, 0.018, 0.002], skin)
        tube([(d * 0.05, -0.355, 2.075), (d * 0.14, -0.385, 2.09), (d * 0.24, -0.34, 2.14)], [0.022, 0.03, 0.008], hair)
        cone((d * 0.055, -0.415, 1.72), 0.004, 0.018, 0.09, mat('#fff6ea', rough=0.2), verts=10)
    eyes(0.115, -0.345, 2.005, 0.05, '#ff1430', 12, pupil='slit', squash=0.65)
    tube([(0, -0.37, 2.0), (0, -0.44, 1.87), (0, -0.39, 1.84)], [0.025, 0.04, 0.03], skin)
    tube([(-0.1, -0.385, 1.78), (0, -0.415, 1.77), (0.1, -0.385, 1.78)], [0.012, 0.028, 0.012], mat('#5e0814', rough=0.25))
    for i in range(3):
        ball((0, -0.34, 1.38 - i * 0.2), 0.045, gold)
    ball((0, -0.33, 1.5), 0.1, glow('#e0102a', 1.5), scale=(1, 0.6, 1.2))
    tube([(-0.1, -0.3, 1.58), (0, -0.35, 1.5), (0.1, -0.3, 1.58)], 0.022, gold)


@monster('S10', '#3dff8a', elev=3)
def necromancer():
    robe(1.75, 0.36, 0.78, '#263a30', z_bottom=0.05, ragged=0.1, folds=8)
    hood((0, -0.02, 2.02), 0.44, '#2e4a3a')
    skull((0, -0.1, 1.98), 0.62, eye='#3dff8a', jaw_open=0.05)
    beard = mat('#b9c2b4', rough=0.7)
    for i in range(9):
        x = -0.14 + i * 0.035
        tube([(x, -0.34, 1.68), (x * 1.6, -0.46, 1.45), (x * 0.9, -0.44, 1.1 + abs(x))], [0.035, 0.025, 0.002], beard)
    wood = mat('#4a3020', rough=0.75, mottle='#24140c', scale=5, bump=0.6)
    tube([(0.82, -0.3, 0.05), (0.78, -0.35, 1.0), (0.86, -0.36, 1.8), (0.8, -0.36, 2.35)], [0.055, 0.06, 0.055, 0.075], wood)
    for a in (-1, 1):
        tube([(0.8, -0.36, 2.32), (0.8 + a * 0.2, -0.38, 2.5), (0.8 + a * 0.1, -0.38, 2.78)], [0.06, 0.04, 0.006], wood)
    ball((0.8, -0.38, 2.57), 0.13, glow('#2dff80', 5))
    for k in range(7):
        a = k / 7 * TAU
        ball((0.8 + math.cos(a) * 0.3, -0.4, 2.57 + math.sin(a) * 0.28), 0.022, glow('#8affbc', 8))
    skin = mat('#7d8a72', rough=0.6, bump=0.4)
    for d in (-1, 1):
        hand = (0.8, -0.42, 1.45) if d > 0 else (-0.72, -0.55, 1.5)
        tube([(d * 0.34, 0, 1.6), (d * 0.66, -0.1, 1.22), (hand[0] - d * 0.02, hand[1] + 0.12, hand[2] - 0.02)], [0.18, 0.13, 0.17], cloth('#263a30'))
        fuse([ball(hand, 0.11)], skin, voxel=0.018)
    for k in range(4):
        x = -0.72 + (k - 1.5) * 0.075
        tube([(x, -0.6, 1.55), (x - 0.02, -0.72, 1.7), (x - 0.03, -0.78, 1.66)], [0.028, 0.02, 0.004], skin)
    fire = mat('#14c45a', emit='#0fb050', emit_strength=1.4, alpha=0.85)
    fuse([ball((-0.72, -0.66, 1.95), 0.16), limb([(-0.72, -0.66, 2.0), (-0.66, -0.64, 2.25), (-0.76, -0.64, 2.42)], [0.11, 0.05, 0.005])],
         fire, voxel=0.02, lumps=0.09, lump_scale=0.12)
    skull((-0.72, -0.82, 1.93), 0.24, eye='#d0ffe0', jaw_open=0.05)
    gold = mat('#a8873a', rough=0.35, metal=1)
    tube([(-0.36, -0.22, 1.68), (0, -0.42, 1.2), (0.36, -0.22, 1.68)], 0.025, gold)
    ball((0, -0.45, 1.18), 0.09, glow('#2dff80', 2.5), scale=(1, 0.6, 1.3))


@monster('S11', '#ff8a1e', elev=4)
def headless_knight():
    steel = mat('#4b5058', rough=0.34, metal=1, mottle='#2a1d18', scale=2.5, bump=0.25)
    trim = mat('#8a6a2a', rough=0.35, metal=1)
    dark = mat('#0a0708', rough=0.9)
    cape = cloth('#5a0f14')
    sheet([(-0.55, 0.25, 1.9), (0.55, 0.25, 1.9), (1.15, 0.5, 0.15), (0.6, 0.45, 0.35), (0.2, 0.5, 0.1), (-0.3, 0.45, 0.3), (-1.15, 0.5, 0.15)],
          [(0, 1, 2, 3, 4, 5, 6)], cape, thickness=0.04)
    fuse([ball((0, 0, 1.55), 0.45, scale=(1.2, 0.8, 1.0)), ball((0, 0, 1.15), 0.32, scale=(1.1, 0.85, 1))], steel, voxel=0.025, smooth=3)
    cone((0, 0, 1.98), 0.25, 0.2, 0.2, trim)
    ball((0, 0, 2.08), 0.17, dark, scale=(1, 1, 0.4))
    # phantom flame rising from the empty neck
    fire = mat('#ff6a00', emit='#ff4a00', emit_strength=1.5, alpha=0.9)
    fuse([ball((0, 0, 2.2), 0.14), limb([(0, 0, 2.2), (0.08, 0, 2.46), (-0.06, 0, 2.72)], [0.12, 0.07, 0.008]),
          limb([(-0.06, 0, 2.2), (-0.18, 0, 2.38), (-0.14, 0, 2.52)], [0.07, 0.04, 0.005]),
          limb([(0.08, 0, 2.2), (0.2, 0, 2.34), (0.2, 0, 2.52)], [0.07, 0.035, 0.005])], fire, voxel=0.018, lumps=0.08, lump_scale=0.1)
    box((0, -0.36, 1.5), (0.07, 0.05, 0.55), trim)
    box((0, -0.36, 1.62), (0.32, 0.05, 0.07), trim)
    cone((0, 0, 0.82), 0.46, 0.32, 0.32, steel, verts=16, smooth=False)
    cone((0, 0, 0.98), 0.35, 0.35, 0.08, trim)
    for d in (-1, 1):
        for i in range(3):
            ball((d * (0.55 + i * 0.07), 0, 1.86 - i * 0.12), 0.25 - i * 0.035, steel, scale=(1.15, 1, 0.6), rot=(0, d * 0.35, 0))
        cone((d * 0.68, 0, 2.08), 0.07, 0.002, 0.28, trim, rot=(0, d * 0.45, 0), verts=12)
        tube([(d * 0.24, 0, 0.75), (d * 0.3, -0.04, 0.42), (d * 0.34, 0, 0.1)], [0.16, 0.13, 0.11], steel, smooth_path=False)
        ball((d * 0.3, -0.1, 0.45), 0.12, trim, scale=(1, 0.7, 1))
        box((d * 0.36, -0.12, 0.09), (0.25, 0.45, 0.17), steel, bevel=0.07)
    # arm holding the grinning pumpkin head
    tube([(-0.62, 0, 1.72), (-0.82, -0.12, 1.22), (-0.55, -0.5, 1.12)], [0.14, 0.12, 0.11], steel)
    pumpkin = mat('#d2650f', rough=0.5, mottle='#8a3606', scale=4, bump=0.3)
    px, py, pz = -0.55, -0.68, 1.22
    fuse([ball((px + math.cos(a) * 0.12, py + math.sin(a) * 0.12, pz), 0.21, scale=(1, 1, 1.15)) for a in [i / 8 * TAU for i in range(8)]],
         pumpkin, voxel=0.018, smooth=1)
    tube([(px, py, pz + 0.22), (px + 0.03, py, pz + 0.34), (px + 0.11, py, pz + 0.38)], [0.04, 0.03, 0.02], mat('#3a4a20', rough=0.8))
    face = glow('#ffd23a', 7)
    for d in (-1, 1):
        cone((px + d * 0.11, py - 0.34, pz + 0.06), 0.075, 0.003, 0.02, face, rot=(math.pi / 2, d * 0.3, 0), verts=3, smooth=False)
    for i in range(5):
        cone((px - 0.14 + i * 0.07, py - 0.335 + abs(i - 2) * 0.012, pz - 0.09 + abs(i - 2) * 0.022), 0.045, 0.003, 0.02, face,
             rot=(math.pi / 2, (i % 2) * math.pi, 0), verts=3, smooth=False)
    # great axe
    wood = mat('#3a2416', rough=0.7)
    tube([(0.62, 0, 1.72), (0.95, -0.15, 1.35), (0.92, -0.45, 1.25)], [0.14, 0.12, 0.11], steel)
    ball((0.92, -0.47, 1.25), 0.14, steel)
    tube([(0.95, -0.47, 0.15), (0.91, -0.47, 2.45)], 0.05, wood, smooth_path=False)
    blade = mat('#aab0ba', rough=0.25, metal=1, mottle='#6a2a20', scale=2)
    sheet([(0.93, -0.47, 2.32), (1.18, -0.47, 2.55), (1.45, -0.47, 2.2), (1.45, -0.47, 1.85), (1.18, -0.47, 1.65), (0.93, -0.47, 1.9)],
          [(0, 1, 2, 3, 4, 5)], blade, thickness=0.05)
    cone((0.9, -0.47, 2.58), 0.06, 0.002, 0.28, blade, verts=8)


@monster('S12', '#4de8ff', elev=3)
def banshee_queen():
    skin = mat('#9fd0cc', rough=0.45, emit='#1c5a60', emit_strength=0.25, mottle='#6aa0a6', scale=3)
    gold = mat('#d8b34a', rough=0.28, metal=1)
    hair = mat('#d9fbff', rough=0.4, emit='#4ab8d0', emit_strength=0.5)
    robe(1.55, 0.3, 0.95, '#1d5a66', z_bottom=0.08, ragged=0.28, folds=13)
    fuse([ball((0, 0.02, 1.45), 0.3, scale=(1.2, 0.8, 1)), limb([(0, 0, 1.55), (0, -0.02, 1.85)], [0.14, 0.09])], skin, voxel=0.02)
    fuse([ball((0, -0.05, 2.02), 0.3, scale=(0.92, 0.95, 1.08)), ball((0, -0.14, 1.84), 0.17, scale=(0.95, 0.9, 1.0))], skin, voxel=0.018, smooth=5)
    for i in range(26):
        a = -2.75 + i * 0.22
        sx, sz = math.sin(a), math.cos(a)
        wob = 0.12 if i % 2 else -0.08
        tube([(sx * 0.2, 0.08, 2.05 + sz * 0.24), (sx * 0.68, 0.14, 2.08 + sz * 0.55 + wob),
              (sx * 1.02, 0.12, 2.0 + sz * 0.62 - wob), (sx * 1.18, 0.1, 2.15 + sz * 0.6 + wob)],
             [0.085, 0.06, 0.035, 0.002], hair)
    dark = mat('#020a10', rough=0.6)
    for d in (-1, 1):
        ball((d * 0.11, -0.3, 2.07), 0.072, dark, scale=(1.1, 0.5, 0.8), rot=(0, d * -0.4, 0))
        ball((d * 0.11, -0.34, 2.07), 0.03, glow('#bffcff', 20))
        tube([(d * 0.11, -0.33, 2.0), (d * 0.13, -0.35, 1.88), (d * 0.14, -0.3, 1.78)], [0.012, 0.01, 0.002], dark)
    ball((0, -0.32, 1.84), 0.095, dark, scale=(0.9, 0.6, 1.45))
    for i in range(7):
        a = -0.9 + i * 0.3
        h = 0.42 if i == 3 else (0.3 if i % 2 else 0.22)
        cone((math.sin(a) * 0.27, -0.2 + abs(i - 3) * 0.04, 2.3 + math.cos(a) * 0.05 + h / 2), 0.045, 0.002, h, gold, rot=(0, a * 0.45, 0), verts=8)
    tube([(-0.27, -0.1, 2.24), (-0.16, -0.27, 2.3), (0, -0.31, 2.31), (0.16, -0.27, 2.3), (0.27, -0.1, 2.24)], 0.035, gold)
    ball((0, -0.34, 2.33), 0.048, glow('#40f0ff', 5))
    for d in (-1, 1):
        wrist = (d * 0.82, -0.5, 1.5)
        fuse([limb([(d * 0.3, 0, 1.55), (d * 0.66, -0.12, 1.28), wrist], [0.1, 0.06, 0.045]), ball(wrist, 0.07)], skin, voxel=0.016)
        for k in range(4):
            a = -0.3 + k * 0.38
            tube([wrist, (wrist[0] + d * math.sin(a) * 0.14, wrist[1] - 0.08, wrist[2] + math.cos(a) * 0.14),
                  (wrist[0] + d * math.sin(a) * 0.24, wrist[1] - 0.18, wrist[2] + math.cos(a) * 0.2)], [0.028, 0.018, 0.002], skin)
    ball((0, -0.26, 1.52), 0.08, glow('#40f0ff', 3), scale=(1, 0.6, 1.3))
    tube([(-0.2, -0.15, 1.68), (0, -0.27, 1.55), (0.2, -0.15, 1.68)], 0.022, gold)


@monster('S13', '#9a4dff', elev=3)
def lich_king():
    bone = mat('#cfc7b0', rough=0.45, mottle='#6e6450', scale=4, bump=0.3)
    gold = mat('#c69a34', rough=0.3, metal=1, mottle='#6a4a10', scale=3)
    armor = mat('#1c1428', rough=0.35, metal=0.8, bump=0.3)
    robe(1.6, 0.4, 0.9, '#341a52', z_bottom=0.05, ragged=0.18, folds=10)
    skull((0, -0.06, 2.12), 0.92, bone, eye='#b060ff', jaw_open=0.14)
    fuse([ball((0, 0.1, 1.45), 0.4, scale=(1.25, 0.75, 0.9))], armor, voxel=0.025)
    for i in range(3):
        for d in (-1, 1):
            tube([(d * 0.02, -0.2, 1.55 - i * 0.13), (d * 0.3, -0.27, 1.6 - i * 0.13), (d * 0.45, -0.12, 1.55 - i * 0.13)], 0.035, bone)
    ball((0, -0.3, 1.42), 0.11, glow('#a040ff', 7))
    for d in (-1, 1):
        ball((d * 0.62, 0.05, 1.78), 0.3, armor, scale=(1.2, 0.95, 0.75), rot=(0, d * 0.35, 0))
        for k in range(3):
            cone((d * (0.55 + k * 0.17), 0, 2.08 - k * 0.1), 0.06, 0.002, 0.34 - k * 0.06, bone, rot=(0, d * (0.2 + k * 0.3), 0), verts=10)
        skull((d * 0.68, -0.22, 1.76), 0.27, bone, eye='#b060ff', jaw_open=0.02)
        sheet([(d * 0.3, 0.2, 1.8), (d * 0.75, 0.35, 2.55), (d * 0.95, 0.4, 2.3), (d * 1.0, 0.3, 1.75)], [(0, 1, 2, 3)], cloth('#4a1f70'), thickness=0.04)
    # towering crown
    cone((0, -0.02, 2.55), 0.32, 0.36, 0.14, gold, verts=32)
    for i in range(10):
        a = i / 10 * TAU - math.pi / 2
        h = 0.5 if i == 0 else (0.3 if i % 2 else 0.38)
        cone((math.cos(a) * 0.34, -0.02 + math.sin(a) * 0.34, 2.6 + h / 2), 0.065, 0.002, h, gold,
             rot=(-math.sin(a) * 0.18, math.cos(a) * 0.18, 0), verts=6, smooth=False)
    ball((0, -0.4, 2.56), 0.07, glow('#c050ff', 6))
    for d in (-1, 1):
        hand = (d * 0.92, -0.45, 1.3)
        tube([(d * 0.55, 0, 1.6), (d * 0.85, -0.1, 1.25), (hand[0], hand[1] + 0.1, hand[2])], [0.19, 0.14, 0.18], cloth('#341a52'))
        ball(hand, 0.09, bone)
        for k in range(4):
            x = hand[0] + (k - 1.5) * 0.065
            tube([(x, hand[1] - 0.03, hand[2] + 0.03), (x, hand[1] - 0.14, hand[2] + 0.15), (x, hand[1] - 0.2, hand[2] + 0.1)], [0.025, 0.018, 0.004], bone)
        ball((hand[0], hand[1] - 0.14, hand[2] + 0.36), 0.14, glow('#8a30ff', 4))
        for k in range(6):
            a = k / 6 * TAU
            tube([(hand[0], hand[1] - 0.14, hand[2] + 0.36),
                  (hand[0] + math.cos(a) * 0.2, hand[1] - 0.14, hand[2] + 0.36 + math.sin(a) * 0.2),
                  (hand[0] + math.cos(a + 0.7) * 0.29, hand[1] - 0.14, hand[2] + 0.36 + math.sin(a + 0.7) * 0.29)],
                 [0.02, 0.01, 0.001], glow('#c080ff', 6))


def dragon_head(c, s, hide, horn, eye, teeth_m, mouth_glow=None, horns=True, open_=0.16):
    """A reptilian head facing the camera, centred on c."""
    x, y, z = c
    P = lambda dx, dy, dz: (x + dx * s, y + dy * s, z + dz * s)
    fuse([ball(P(0, 0.05, 0.08), 0.36 * s, scale=(1.08, 1, 0.82)),
          limb([P(0, -0.05, 0.05), P(0, -0.55, -0.06)], [0.25 * s, 0.16 * s]),
          ball(P(-0.1, -0.6, -0.01), 0.1 * s), ball(P(0.1, -0.6, -0.01), 0.1 * s),
          limb([P(-0.3, -0.16, 0.24), P(-0.1, -0.34, 0.14)], [0.1 * s, 0.06 * s]),
          limb([P(0.3, -0.16, 0.24), P(0.1, -0.34, 0.14)], [0.1 * s, 0.06 * s])], hide, voxel=0.024 * max(s, 0.6), smooth=3)
    fuse([limb([P(0, 0.0, -0.18), P(0, -0.3, -0.24 - open_), P(0, -0.5, -0.27 - open_ * 1.25)], [0.22 * s, 0.14 * s, 0.09 * s])],
         hide, voxel=0.024 * max(s, 0.6), smooth=3)
    ball(P(0, -0.24, -0.16 - open_ * 0.4), 0.15 * s, mouth_glow or mat('#3a0610', rough=0.3), scale=(1.15, 1.25, 0.55))
    teeth_row(x - 0.14 * s, x + 0.14 * s, y - 0.62 * s, z - 0.14 * s, 5, 0.15 * s, 0.032 * s, teeth_m, curve=0.1 * s, jitter=0.3)
    teeth_row(x - 0.11 * s, x + 0.11 * s, y - 0.52 * s, z - (0.24 + open_ * 1.2) * s, 4, 0.11 * s, 0.028 * s, teeth_m, down=False, curve=0.08 * s)
    for d in (-1, 1):
        ball(P(d * 0.2, -0.29, 0.13), 0.072 * s, glow(eye, 12), scale=(1.2, 0.7, 0.6), rot=(0, d * -0.45, 0))
        ball(P(d * 0.2, -0.345, 0.13), 0.022 * s, mat('#050203'), scale=(0.55, 0.5, 2.0))
        ball(P(d * 0.07, -0.69, 0.04), 0.028 * s, mat('#050203'))
        if horns:
            tube([P(d * 0.22, 0.08, 0.24), P(d * 0.45, 0.25, 0.55), P(d * 0.48, 0.5, 0.82), P(d * 0.42, 0.62, 1.05)],
                 [0.1 * s, 0.075 * s, 0.045 * s, 0.002], horn)
            tube([P(d * 0.3, 0.1, 0.05), P(d * 0.55, 0.22, 0.14), P(d * 0.72, 0.3, 0.32)], [0.065 * s, 0.035 * s, 0.002], horn)


@monster('S14', '#a045ff', elev=4, margin=1.02)
def shadow_dragon():
    hide = mat('#231a35', rough=0.34, metal=0.25, mottle='#0c0814', scale=4, bump=0.9, bump_scale=14)
    belly = mat('#4a2a6a', rough=0.4, bump=0.4)
    membrane = mat('#3a1458', rough=0.5, emit='#2a0a50', emit_strength=0.35, mottle='#17082a', scale=2)
    horn = mat('#8d80a0', rough=0.3, mottle='#4a4060', scale=5)
    teeth_m = mat('#e8e0f0', rough=0.2)
    fuse([ball((0, 0.55, 0.95), 0.72, scale=(1.05, 0.9, 1.05)),
          limb([(0, 0.35, 1.25), (0, 0.05, 1.8), (0, -0.2, 2.15)], [0.42, 0.26, 0.21])], hide, voxel=0.032, lumps=0.05, lump_scale=0.14)
    for i in range(9):
        z = 0.6 + i * 0.15
        yy = -0.12 if z < 1.2 else -0.12 - (z - 1.2) * 0.22
        ball((0, yy, z), 0.3 - i * 0.017, belly, scale=(1.15, 0.45, 0.4))
    dragon_head((0, -0.3, 2.34), 1.05, hide, horn, '#ff40d0', teeth_m, mouth_glow=glow('#8a20ff', 3.5), open_=0.2)
    for d in (-1, 1):
        bat_wing(d, (d * 0.4, 0.75, 1.55), 2.05, membrane, hide, lift=0.7, y=0.8)
        fuse([limb([(d * 0.55, 0.3, 1.05), (d * 0.82, -0.2, 0.62), (d * 0.7, -0.55, 0.16)], [0.27, 0.16, 0.13]),
              ball((d * 0.7, -0.66, 0.13), 0.17, scale=(1.1, 1.2, 0.7))], hide, voxel=0.028, lumps=0.03, lump_scale=0.1)
        claws((d * 0.7, -0.82, 0.13), (d * 0.1, -1, -0.1), horn, n=3, spread=0.11, length=0.24, r=0.05)
    for i in range(6):
        cone((0, 0.2 + i * 0.13, 2.0 - i * 0.14), 0.07, 0.002, 0.3, horn, rot=(-0.6 - i * 0.12, 0, 0), verts=8)
    tube([(0.4, 1.0, 0.45), (1.25, 0.8, 0.18), (1.5, 0.0, 0.14), (1.1, -0.65, 0.12), (1.35, -0.85, 0.4)], [0.28, 0.19, 0.12, 0.07, 0.02], hide)
    cone((1.4, -0.86, 0.52), 0.12, 0.002, 0.34, horn, rot=(0, 0.4, 0), verts=4, smooth=False)
    for i in range(30):
        ball((random.uniform(-1.6, 1.6), random.uniform(-0.6, 0.4), random.uniform(0.2, 3.0)), random.uniform(0.008, 0.024), glow('#c060ff', 7))


# ============================================================ CLUBS: beasts
@monster('C2', '#8cff3a', elev=12)
def ooze():
    jelly = mat('#63c232', rough=0.1, emit='#245c08', emit_strength=0.55, coat=1.0, alpha=0.86, mottle='#2f7a14', scale=1.6)
    parts = [ball((0, 0, 0.55), 0.82, scale=(1.15, 0.95, 0.78)), ball((0.1, 0.05, 1.05), 0.55, scale=(1, 0.9, 1.05)),
             ball((-0.08, -0.05, 1.42), 0.3), ball((0.75, -0.3, 0.2), 0.3, scale=(1.3, 1.1, 0.6)),
             ball((-0.82, -0.15, 0.18), 0.28, scale=(1.4, 1.1, 0.55)), ball((0.25, -0.75, 0.13), 0.24, scale=(1.3, 1.2, 0.5)),
             ball((-0.5, -0.55, 0.15), 0.22, scale=(1.3, 1.1, 0.55)),
             limb([(-0.55, -0.1, 0.9), (-0.95, -0.25, 1.05), (-1.05, -0.35, 0.78)], [0.2, 0.11, 0.13])]
    fuse(parts, jelly, voxel=0.032, smooth=10, lumps=0.09, lump_scale=0.45)
    for x, z, r in ((0.3, 1.14, 0.19), (-0.24, 1.0, 0.13)):
        ball((x, -0.55, z), r, mat('#e9ffd0', rough=0.1, coat=1), scale=(1, 0.75, 1))
        ball((x * 0.95, -0.55 - r * 0.72, z - 0.01), r * 0.42, mat('#081000', rough=0.05))
    tube([(-0.32, -0.76, 0.66), (0.0, -0.84, 0.54), (0.34, -0.76, 0.7)], [0.035, 0.075, 0.035], mat('#0b2004', rough=0.3))
    bone = bone_mat()
    skull((0.55, -0.62, 0.52), 0.3, bone, eye='#203000', jaw_open=0.0)
    tube([(-0.6, -0.6, 0.35), (-0.3, -0.85, 0.55)], 0.045, bone, smooth_path=False)
    ball((-0.29, -0.86, 0.56), 0.07, bone)
    for i in range(12):
        ball((random.uniform(-0.8, 0.8), random.uniform(-0.75, -0.5), random.uniform(0.25, 1.2)), random.uniform(0.02, 0.05), mat('#d6ffb0', rough=0.05, alpha=0.5, coat=1))


@monster('C3', '#8cff5a', elev=3)
def goblin():
    skin = mat('#6f9a38', rough=0.55, mottle='#41621f', scale=4, bump=0.4)
    leather = mat('#4a2c18', rough=0.7, mottle='#2a160a', scale=6, bump=0.5)
    bone = mat('#e3d6ad', rough=0.35)
    fuse([ball((0, -0.08, 1.55), 0.46, scale=(1.12, 0.95, 0.95)), ball((0, -0.28, 1.34), 0.25, scale=(1.3, 0.9, 0.8)),
          limb([(-0.34, -0.38, 1.66), (0, -0.52, 1.6), (0.34, -0.38, 1.66)], 0.09),
          limb([(0, -0.46, 1.55), (0, -0.74, 1.4), (0, -0.82, 1.28)], [0.09, 0.085, 0.025])], skin, voxel=0.022, smooth=3, lumps=0.02, lump_scale=0.15)
    body = [ball((0, 0.05, 0.85), 0.34, scale=(1.05, 0.8, 1.1))]
    for d in (-1, 1):
        body.append(limb([(d * 0.3, 0.02, 1.05), (d * 0.66, -0.15, 0.82), (d * 0.7, -0.5, 1.02)], [0.12, 0.08, 0.085]))
        body.append(ball((d * 0.71, -0.55, 1.05), 0.12))
        body.append(limb([(d * 0.18, 0.02, 0.6), (d * 0.42, -0.2, 0.35), (d * 0.36, -0.05, 0.09)], [0.13, 0.09, 0.07]))
        body.append(limb([(d * 0.36, -0.05, 0.08), (d * 0.45, -0.36, 0.06)], [0.09, 0.07]))
    fuse(body, skin, voxel=0.022, smooth=4)
    for d in (-1, 1):
        sheet([(d * 0.4, -0.02, 1.72), (d * 0.82, -0.02, 1.86), (d * 1.3, 0.05, 2.12), (d * 0.9, -0.02, 1.56), (d * 0.42, -0.02, 1.42)],
              [(0, 1, 2, 3, 4)], skin, thickness=0.07)
        sheet([(d * 0.46, -0.08, 1.66), (d * 0.82, -0.08, 1.77), (d * 1.12, -0.03, 1.97), (d * 0.82, -0.08, 1.6)], [(0, 1, 2, 3)],
              mat('#a5705a', rough=0.6), thickness=0.02)
    eyes(0.19, -0.48, 1.55, 0.095, '#ffd21e', 7, pupil='slit', squash=0.8)
    ball((0, -0.45, 1.25), 0.2, mat('#2a060a', rough=0.35), scale=(1.45, 0.6, 0.5))
    teeth_row(-0.22, 0.22, -0.56, 1.33, 6, 0.09, 0.028, bone, curve=0.1, jitter=0.6)
    teeth_row(-0.2, 0.2, -0.55, 1.18, 4, 0.1, 0.03, bone, down=False, curve=0.09, jitter=0.6)
    cone((0, 0.05, 0.63), 0.42, 0.3, 0.36, leather, verts=9, smooth=False)
    cone((0, 0.05, 0.82), 0.33, 0.33, 0.1, mat('#2a160a', rough=0.6))
    ball((0, -0.29, 0.82), 0.07, mat('#b8903a', rough=0.3, metal=1))
    tube([(-0.3, -0.22, 1.12), (0.28, -0.22, 0.78)], 0.045, leather)
    steel = mat('#8a8078', rough=0.42, metal=0.9, mottle='#7a3a18', scale=5, bump=0.5)
    # rusty fork
    tube([(0.71, -0.58, 0.4), (0.71, -0.58, 1.75)], 0.035, mat('#4a3020', rough=0.7), smooth_path=False)
    box((0.71, -0.58, 1.76), (0.36, 0.07, 0.07), steel)
    for k in (-1, 0, 1):
        tube([(0.71 + k * 0.15, -0.58, 1.76), (0.71 + k * 0.15, -0.58, 2.12), (0.71 + k * 0.13, -0.6, 2.24)], [0.035, 0.028, 0.002], steel)
    # crude dagger
    box((-0.72, -0.62, 1.34), (0.12, 0.035, 0.46), steel, rot=(0, -0.22, 0))
    cone((-0.785, -0.62, 1.63), 0.085, 0.002, 0.16, steel, rot=(0, -0.22, math.pi / 4), verts=4, smooth=False)


@monster('C4', '#d6ff3a', elev=14)
def pit_viper():
    hide = mat('#3f6a2a', rough=0.34, mottle='#14260e', scale=5, bump=1.0, bump_scale=20)
    belly = mat('#c8b860', rough=0.4)
    # coils
    for i, (r, z, th) in enumerate(((0.92, 0.2, 0.2), (0.7, 0.52, 0.19), (0.5, 0.82, 0.18))):
        pts = [(math.cos(a) * r, math.sin(a) * r * 0.8 + 0.1, z + 0.07 * math.sin(a * 2 + i)) for a in [TAU * k / 14 + i * 2.1 for k in range(14)]]
        tube(pts + pts[:2], th, hide)
    tube([(0.72, -0.35, 0.22), (1.2, -0.2, 0.16), (1.35, 0.3, 0.35), (1.25, 0.4, 0.65)], [0.15, 0.1, 0.05, 0.008], hide)
    tube([(0.1, 0.25, 0.9), (-0.35, 0.3, 1.35), (0.05, 0.25, 1.8), (0.05, -0.05, 2.1), (0, -0.3, 2.08)], [0.19, 0.18, 0.17, 0.15, 0.14], hide)
    for i in range(12):
        t = i / 11
        ball((0.02 - 0.3 * math.sin(t * math.pi), 0.1 - 0.18 * t, 0.95 + t * 0.85), 0.115, belly, scale=(1, 0.55, 0.5))
    fuse([ball((0, -0.34, 2.14), 0.24, scale=(1.3, 1, 0.75)), limb([(0, -0.4, 2.12), (0, -0.68, 2.06)], [0.17, 0.09]),
          ball((-0.2, -0.28, 2.1), 0.14), ball((0.2, -0.28, 2.1), 0.14)], hide, voxel=0.018, smooth=3)
    fuse([limb([(0, -0.25, 1.92), (0, -0.52, 1.72), (0, -0.66, 1.7)], [0.15, 0.09, 0.06])], belly, voxel=0.018)
    ball((0, -0.45, 1.9), 0.13, mat('#8a1a30', rough=0.3), scale=(1.2, 1.3, 0.75))
    fang = mat('#f4efd8', rough=0.15)
    for d in (-1, 1):
        tube([(d * 0.11, -0.66, 2.02), (d * 0.11, -0.72, 1.9), (d * 0.08, -0.69, 1.76)], [0.035, 0.022, 0.002], fang)
        tube([(d * 0.06, -0.6, 1.73), (d * 0.06, -0.63, 1.85)], [0.02, 0.002], fang)
        ball((d * 0.19, -0.52, 2.2), 0.07, glow('#ffd21e', 8), scale=(1, 0.7, 0.75))
        ball((d * 0.19, -0.575, 2.2), 0.025, mat('#050203'), scale=(0.5, 0.5, 2.0))
        tube([(d * 0.08, -0.46, 2.31), (d * 0.2, -0.55, 2.29), (d * 0.3, -0.4, 2.27)], [0.02, 0.04, 0.02], hide)
    tongue = mat('#c01830', rough=0.3, emit='#600010', emit_strength=0.6)
    tube([(0, -0.55, 1.86), (0, -0.82, 1.8), (0, -0.98, 1.62)], [0.028, 0.022, 0.018], tongue)
    for d in (-1, 1):
        tube([(0, -0.98, 1.62), (d * 0.09, -1.08, 1.52)], [0.018, 0.002], tongue)
    bone = bone_mat()
    skull((-0.72, -0.72, 0.3), 0.36, bone, eye='#101000', jaw_open=0.0)


@monster('C5', '#6aa8ff', elev=6, azim=-12)
def dire_wolf():
    fur = mat('#4a4650', rough=0.85, mottle='#1e1c24', scale=3.5, bump=1.0, bump_scale=34)
    pale = mat('#8a8690', rough=0.85, bump=0.8, bump_scale=40)
    bone = mat('#e8dfc4', rough=0.25)
    body = [ball((0, 0.55, 1.05), 0.55, scale=(0.95, 1.15, 1)), ball((0, 0.05, 1.18), 0.58, scale=(1.08, 0.85, 1)),
            limb([(0, -0.05, 1.3), (0, -0.4, 1.58)], [0.4, 0.3])]
    for d in (-1, 1):
        body.append(limb([(d * 0.4, -0.08, 1.0), (d * 0.46, -0.22, 0.55), (d * 0.46, -0.34, 0.12)], [0.22, 0.14, 0.12]))
        body.append(ball((d * 0.46, -0.42, 0.11), 0.16, scale=(1, 1.3, 0.7)))
        body.append(limb([(d * 0.35, 0.8, 1.0), (d * 0.52, 0.9, 0.55), (d * 0.5, 0.75, 0.12)], [0.28, 0.14, 0.11]))
    fuse(body, fur, voxel=0.032, smooth=3, lumps=0.09, lump_scale=0.12)
    fuse([ball((0, -0.52, 1.68), 0.37, scale=(1.1, 0.95, 0.95)), limb([(0, -0.62, 1.66), (0, -1.08, 1.52)], [0.2, 0.11]),
          limb([(-0.28, -0.74, 1.84), (-0.08, -0.86, 1.73)], [0.09, 0.05]), limb([(0.28, -0.74, 1.84), (0.08, -0.86, 1.73)], [0.09, 0.05])],
         fur, voxel=0.022, smooth=3, lumps=0.035, lump_scale=0.1)
    fuse([limb([(0, -0.55, 1.42), (0, -0.82, 1.22), (0, -1.0, 1.2)], [0.18, 0.11, 0.07])], pale, voxel=0.022)
    ball((0, -0.8, 1.35), 0.11, mat('#3a0610', rough=0.3), scale=(1.1, 1.7, 0.7))
    ball((0, -1.19, 1.56), 0.085, mat('#0a0808', rough=0.25), scale=(1.2, 0.9, 0.9))
    teeth_row(-0.11, 0.11, -1.05, 1.46, 6, 0.1, 0.028, bone, curve=0.14, jitter=0.2)
    teeth_row(-0.09, 0.09, -0.98, 1.24, 4, 0.11, 0.028, bone, down=False, curve=0.1)
    tube([(0, -0.85, 1.32), (0.02, -1.08, 1.22), (0.05, -1.1, 1.05)], [0.06, 0.05, 0.012], mat('#a83050', rough=0.35))
    for d in (-1, 1):
        cone((d * 0.3, -0.44, 2.1), 0.17, 0.004, 0.46, fur, rot=(0.05, d * 0.38, 0), verts=10)
        cone((d * 0.31, -0.52, 2.08), 0.09, 0.003, 0.34, mat('#6a3a44', rough=0.7), rot=(0.05, d * 0.38, 0), verts=10)
        for k in range(5):   # shaggy ruff
            cone((d * (0.36 + k * 0.03), -0.45 + k * 0.1, 1.55 - k * 0.14), 0.1, 0.002, 0.4, fur, rot=(0.3, d * (1.9 + k * 0.12), 0), verts=8)
        claws((d * 0.46, -0.6, 0.08), (0, -1, -0.1), bone, n=3, spread=0.09, length=0.13, r=0.03)
    for i in range(7):
        cone((0, -0.15 + i * 0.16, 1.86 - i * 0.07), 0.09, 0.002, 0.3, fur, rot=(-0.7, 0, 0), verts=8)
    eyes(0.17, -0.845, 1.76, 0.058, '#ffb000', 12, pupil='slit', squash=0.65)
    tube([(0, 1.1, 1.15), (0.55, 1.35, 1.35), (0.85, 1.2, 1.85)], [0.2, 0.19, 0.02], fur)


@monster('C6', '#ff7a2a', elev=26)
def giant_scorpion():
    shell = mat('#7a3416', rough=0.28, mottle='#2a0f08', scale=4, bump=0.4)
    dark = mat('#2a100a', rough=0.3)
    fuse([ball((0, -0.15, 0.62), 0.48, scale=(1.1, 1.05, 0.62))], shell, voxel=0.028, smooth=3)
    for i in range(4):
        ball((0, 0.25 + i * 0.22, 0.6), 0.44 - i * 0.05, shell, scale=(1.1, 0.55, 0.62))
    pts = [(0, 1.05, 0.62), (0, 1.45, 0.95), (0, 1.4, 1.55), (0, 0.95, 2.05), (0, 0.35, 2.2), (0, -0.05, 2.0)]
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        r = 0.22 - i * 0.022
        tube([a, b], [r * 0.85, r * 0.6], dark, smooth_path=False)
        ball((a + b) / 2, r, shell, scale=(1, 1, 1))
    ball((0, -0.07, 1.97), 0.19, shell, scale=(1, 1.1, 1))
    tube([(0, -0.18, 1.93), (0, -0.42, 1.72), (0, -0.38, 1.42)], [0.1, 0.06, 0.002], mat('#1a0805', rough=0.15, coat=1))
    ball((0, -0.38, 1.36), 0.05, glow('#8cff20', 5), scale=(1, 1, 1.5))
    for d in (-1, 1):
        sh, el, wr = (d * 0.4, -0.45, 0.62), (d * 1.0, -0.6, 0.85), (d * 0.82, -1.05, 0.82)
        tube([sh, el, wr], [0.13, 0.11, 0.1], shell, smooth_path=False)
        ball(el, 0.14, dark)
        fuse([ball((d * 0.8, -1.2, 0.85), 0.26, scale=(1, 1.15, 0.8))], shell, voxel=0.022)
        tube([(d * 0.92, -1.3, 0.88), (d * 0.9, -1.65, 1.02), (d * 0.66, -1.82, 0.98)], [0.13, 0.085, 0.003], shell)
        tube([(d * 0.66, -1.32, 0.78), (d * 0.5, -1.6, 0.74), (d * 0.6, -1.8, 0.9)], [0.085, 0.055, 0.003], dark)
        for i, yy in enumerate((-0.15, 0.2, 0.55, 0.9)):
            base = (d * 0.4, yy, 0.55)
            knee = (d * (1.05 + 0.03 * i), yy - 0.1 + i * 0.08, 0.88)
            foot = (d * (1.38 + 0.02 * i), yy - 0.18 + i * 0.14, 0.02)
            tube([base, knee], [0.09, 0.07], shell, smooth_path=False)
            tube([knee, foot], [0.07, 0.008], dark, smooth_path=False)
            ball(knee, 0.085, dark)
        ball((d * 0.13, -0.56, 0.84), 0.065, glow('#ffd000', 8))
        ball((d * 0.27, -0.52, 0.8), 0.038, glow('#ffd000', 8))
        tube([(d * 0.1, -0.6, 0.6), (d * 0.14, -0.78, 0.52), (d * 0.03, -0.8, 0.42)], [0.06, 0.04, 0.003], dark)


def brute_body(skin, width=1.0, voxel=0.03, lumps=0.025):
    body = [ball((0, 0.05, 1.45), 0.52, scale=(1.25 * width, 0.85, 0.95)), ball((0, 0.05, 1.0), 0.38, scale=(1.05 * width, 0.85, 1.0))]
    for d in (-1, 1):
        body.append(ball((d * 0.5 * width, 0.02, 1.62), 0.32))
        body.append(ball((d * 0.27, -0.3, 1.55), 0.25, scale=(1.15, 0.6, 0.85)))
        body.append(limb([(d * 0.62 * width, 0.02, 1.6), (d * 0.98 * width, -0.08, 1.1), (d * 0.98 * width, -0.42, 0.82)], [0.26, 0.18, 0.2]))
        body.append(ball((d * 0.98 * width, -0.48, 0.78), 0.22))
        body.append(limb([(d * 0.26, 0.05, 0.85), (d * 0.45, -0.1, 0.48), (d * 0.45, 0.0, 0.14)], [0.25, 0.17, 0.14]))
        body.append(ball((d * 0.46, -0.12, 0.13), 0.19, scale=(1.05, 1.4, 0.65)))
    return fuse(body, skin, voxel=voxel, smooth=4, lumps=lumps, lump_scale=0.25)


@monster('C7', '#ff6a3a', elev=3)
def orc_brute():
    skin = mat('#5d7a42', rough=0.55, mottle='#354a26', scale=3.2, bump=0.4)
    leather = mat('#3e2414', rough=0.7, mottle='#1e1008', scale=6, bump=0.5)
    iron = mat('#4a4c52', rough=0.4, metal=1, mottle='#4a2414', scale=4)
    bone = mat('#e8dcb4', rough=0.35)
    brute_body(skin)
    fuse([ball((0, -0.16, 2.08), 0.33, scale=(1.05, 1, 0.98)), ball((0, -0.32, 1.9), 0.25, scale=(1.2, 0.95, 0.75)),
          limb([(-0.24, -0.4, 2.17), (0, -0.5, 2.12), (0.24, -0.4, 2.17)], 0.085)], skin, voxel=0.022, smooth=3)
    ball((0, -0.5, 1.99), 0.085, skin, scale=(1.3, 1, 0.85))
    ball((0, -0.5, 1.87), 0.12, mat('#1e0608', rough=0.35), scale=(1.45, 0.55, 0.45))
    eyes(0.12, -0.46, 2.075, 0.048, '#ff3010', 11, squash=0.65)
    for d in (-1, 1):
        tube([(d * 0.15, -0.54, 1.83), (d * 0.2, -0.62, 1.93), (d * 0.19, -0.62, 2.05)], [0.05, 0.034, 0.003], bone)
        cone((d * 0.4, -0.12, 2.1), 0.085, 0.003, 0.3, skin, rot=(0, d * 1.2, 0), verts=12)
    tube([(0, -0.1, 2.38), (0, 0.1, 2.55), (0.05, 0.35, 2.3)], [0.06, 0.09, 0.02], mat('#140c08', rough=0.6))
    cone((0, 0.05, 0.87), 0.52, 0.4, 0.34, leather, verts=11, smooth=False)
    cone((0, 0.05, 1.04), 0.45, 0.45, 0.13, iron, verts=24)
    ball((0, -0.4, 1.02), 0.14, bone, scale=(1, 0.6, 1.1))
    for d in (-1, 1):
        ball((d * 0.66, 0, 1.85), 0.31, iron, scale=(1.1, 1, 0.7), rot=(0, d * 0.45, 0))
        cone((d * 0.76, 0, 2.12), 0.07, 0.002, 0.28, bone, rot=(0, d * 0.45, 0), verts=10)
        cone((d * 0.96, -0.33, 0.95), 0.19, 0.19, 0.24, leather, rot=(0.8, 0, 0))
    tube([(-0.56, -0.25, 1.82), (0.0, -0.48, 1.42), (0.5, -0.3, 1.05)], 0.055, leather)
    # spiked club
    wood = mat('#5a3a20', rough=0.75, mottle='#2e1a0c', scale=6, bump=0.8)
    tube([(0.9, -0.55, 0.55), (1.02, -0.58, 1.1), (1.22, -0.55, 1.75), (1.38, -0.5, 2.25)], [0.07, 0.085, 0.17, 0.23], wood)
    ball((1.39, -0.5, 2.28), 0.23, wood)
    for i in range(12):
        t = i / 12
        z = 1.75 + (i % 4) * 0.17
        a = i * 2.4
        cx = 1.22 + (z - 1.75) * 0.3
        cone((cx + math.cos(a) * 0.24, -0.53 + math.sin(a) * 0.24, z), 0.045, 0.002, 0.18, iron,
             rot=(-math.sin(a) * math.pi / 2, math.cos(a) * math.pi / 2, 0), verts=8)


@monster('C8', '#ffb24a', elev=4)
def cave_bear():
    fur = mat('#5a3a24', rough=0.9, mottle='#2a170c', scale=3.2, bump=1.0, bump_scale=38)
    muzzle = mat('#a07a50', rough=0.85, bump=0.6, bump_scale=40)
    bone = mat('#ece2c4', rough=0.25)
    body = [ball((0, 0.2, 1.2), 0.72, scale=(1.08, 0.9, 1.15)), ball((0, 0.2, 0.7), 0.58, scale=(1.15, 1, 0.85))]
    for d in (-1, 1):
        body.append(limb([(d * 0.55, 0.1, 1.55), (d * 1.02, -0.2, 1.45), (d * 1.0, -0.55, 1.88)], [0.3, 0.21, 0.2]))
        body.append(ball((d * 1.0, -0.6, 1.95), 0.25, scale=(1, 0.75, 1.05)))
        body.append(limb([(d * 0.45, 0.15, 0.7), (d * 0.66, -0.28, 0.35), (d * 0.66, -0.38, 0.14)], [0.33, 0.23, 0.2]))
    fuse(body, fur, voxel=0.034, smooth=3, lumps=0.1, lump_scale=0.13)
    fuse([ball((0, -0.3, 2.08), 0.45, scale=(1.08, 0.95, 0.95)), ball((-0.33, -0.2, 2.45), 0.16, scale=(1, 0.6, 1)),
          ball((0.33, -0.2, 2.45), 0.16, scale=(1, 0.6, 1))], fur, voxel=0.028, smooth=3, lumps=0.05, lump_scale=0.1)
    fuse([limb([(0, -0.6, 2.01), (0, -0.88, 1.95)], [0.22, 0.17])], muzzle, voxel=0.02, lumps=0.02, lump_scale=0.08)
    fuse([limb([(0, -0.5, 1.74), (0, -0.78, 1.62)], [0.17, 0.11])], muzzle, voxel=0.02)
    ball((0, -0.77, 1.79), 0.14, mat('#2e0408', rough=0.3), scale=(1.15, 1.1, 0.8))
    ball((0, -1.04, 2.03), 0.095, mat('#0c0807', rough=0.25), scale=(1.25, 0.9, 0.85))
    teeth_row(-0.13, 0.13, -0.97, 1.87, 5, 0.12, 0.033, bone, curve=0.09, jitter=0.35)
    teeth_row(-0.09, 0.09, -0.86, 1.68, 4, 0.1, 0.03, bone, down=False, curve=0.06, jitter=0.35)
    for d in (-1, 1):
        ball((d * 0.34, -0.31, 2.45), 0.08, mat('#8a5a48', rough=0.8), scale=(1, 0.5, 1))
        for k in range(4):
            x = d * 1.0 + (k - 1.5) * 0.11
            tube([(x, -0.72, 2.12), (x, -0.88, 2.24), (x, -0.98, 2.14)], [0.042, 0.028, 0.002], bone)
        ball((d * 1.0, -0.79, 1.9), 0.11, mat('#2a1a14', rough=0.55), scale=(1, 0.5, 0.9))
        claws((d * 0.68, -0.55, 0.1), (0, -1, -0.1), bone, n=4, spread=0.085, length=0.14, r=0.03)
        tube([(d * 0.07, -0.66, 2.3), (d * 0.3, -0.62, 2.34)], [0.055, 0.03], fur)
    eyes(0.17, -0.69, 2.2, 0.052, '#ff9a10', 10, squash=0.7)


@monster('C9', '#5affc8', elev=3)
def troll():
    skin = mat('#4f7f78', rough=0.65, mottle='#2a4a48', scale=2.6, bump=0.8, bump_scale=14)
    wart = mat('#6a958a', rough=0.6)
    moss = mat('#4a5a1c', rough=0.95, bump=1.0, bump_scale=50)
    bone = mat('#d8cc9c', rough=0.4)
    brute_body(skin, width=1.08, lumps=0.07)
    fuse([ball((0, -0.34, 1.95), 0.34, scale=(1.05, 1, 0.95)), ball((0, -0.5, 1.74), 0.3, scale=(1.2, 0.9, 0.72)),
          limb([(-0.27, -0.56, 2.1), (0, -0.66, 2.05), (0.27, -0.56, 2.1)], 0.08)], skin, voxel=0.024, smooth=3, lumps=0.03, lump_scale=0.16)
    tube([(0, -0.68, 1.92), (0, -0.83, 1.83), (0, -0.82, 1.72)], [0.045, 0.085, 0.05], wart)
    ball((0, -0.66, 1.63), 0.14, mat('#180606', rough=0.4), scale=(1.6, 0.6, 0.35))
    eyes(0.15, -0.71, 1.97, 0.07, '#ffd000', 8, pupil='round', squash=0.75)
    for d in (-1, 1):
        cone((d * 0.21, -0.69, 1.72), 0.055, 0.004, 0.22, bone, rot=(0.1, d * 0.2, 0), verts=10)
        sheet([(d * 0.3, -0.3, 2.08), (d * 0.66, -0.26, 2.2), (d * 0.86, -0.22, 1.96), (d * 0.6, -0.26, 1.8), (d * 0.32, -0.3, 1.82)],
              [(0, 1, 2, 3, 4)], skin, thickness=0.08)
        ball((d * 0.74, -0.1, 1.78), 0.24, moss, scale=(1.3, 1.1, 0.5), rot=(0, d * 0.55, 0))
        for k in range(3):
            ball((d * (1.05 + 0.04 * k), -0.3 - 0.05 * k, 1.2 - 0.14 * k), 0.05, wart)
        claws((d * 1.06, -0.66, 0.68), (0, -0.7, -0.7), bone, n=4, spread=0.085, length=0.16, r=0.035)
        claws((d * 0.46, -0.38, 0.1), (0, -1, -0.1), bone, n=3, spread=0.095, length=0.12, r=0.035)
    for i in range(22):
        a = -1.4 + i * 0.13
        tube([(math.sin(a) * 0.2, -0.35, 2.25), (math.sin(a) * 0.45, -0.2 + (i % 3) * 0.1, 2.3),
              (math.sin(a) * 0.56, -0.15 + (i % 2) * 0.2, 1.9 - (i % 4) * 0.08)], [0.02, 0.013, 0.001], mat('#2a2a14', rough=0.9))
    cone((0, 0.05, 0.82), 0.55, 0.42, 0.36, mat('#3a2a1a', rough=0.85, bump=0.6), verts=10, smooth=False)


@monster('C10', '#2ad8ff', elev=10)
def kraken():
    skin = mat('#8a2a52', rough=0.3, mottle='#4a1030', scale=3, bump=0.6, bump_scale=16, coat=0.4)
    sucker = mat('#e8a8a0', rough=0.35)
    fuse([ball((0, 0.25, 1.85), 0.62, scale=(0.95, 0.9, 1.3)), ball((0, 0.0, 1.25), 0.56, scale=(1.1, 0.9, 0.8))],
         skin, voxel=0.032, smooth=5, lumps=0.07, lump_scale=0.3)
    for d in (-1, 1):
        ball((d * 0.34, -0.42, 1.42), 0.21, skin, scale=(1.1, 0.8, 1))
        ball((d * 0.34, -0.55, 1.42), 0.13, glow('#ffd21e', 5), scale=(1.1, 0.7, 0.9))
        ball((d * 0.34, -0.635, 1.42), 0.05, mat('#050203', rough=0.1), scale=(1.8, 0.5, 0.55))
        tube([(d * 0.14, -0.52, 1.58), (d * 0.36, -0.6, 1.66), (d * 0.58, -0.42, 1.65)], [0.05, 0.075, 0.03], skin)
    arms = [
        [(0.3, -0.2, 0.95), (0.9, -0.55, 0.35), (1.55, -0.6, 0.5), (1.75, -0.5, 1.15), (1.45, -0.55, 1.4)],
        [(0.18, -0.35, 0.9), (0.45, -0.9, 0.22), (1.05, -1.1, 0.16), (1.35, -1.05, 0.5), (1.1, -1.0, 0.66)],
        [(0.45, 0.2, 1.0), (1.15, 0.35, 0.9), (1.35, 0.35, 1.75), (1.05, 0.3, 2.4), (1.35, 0.25, 2.65)],
        [(0.06, -0.4, 0.85), (0.12, -1.0, 0.3), (0.45, -1.3, 0.12), (0.62, -1.3, 0.36)],
    ]
    for d in (-1, 1):
        for n, a in enumerate(arms):
            pts = [(d * x, y, z + (0.08 if d < 0 else 0)) for x, y, z in a]
            radii = [0.24, 0.17, 0.11, 0.06, 0.008][-len(pts):] if len(pts) == 5 else [0.22, 0.15, 0.08, 0.008]
            tube(pts, radii, skin)
            for i in range(len(pts) - 1):
                for t in (0.15, 0.45, 0.75):
                    p = Vector(pts[i]).lerp(Vector(pts[i + 1]), t)
                    r = radii[i] + (radii[i + 1] - radii[i]) * t
                    if r > 0.03:
                        ball(p + Vector((0, -r * 0.9, 0.01)), r * 0.38, sucker, scale=(1, 0.5, 1))
    water = mat('#0e4a68', rough=0.08, alpha=0.7, emit='#06283c', emit_strength=0.8)
    for r, z in ((1.0, 0.1), (1.45, 0.06)):
        tube([(math.cos(a) * r, math.sin(a) * r * 0.65, z + 0.03 * math.sin(a * 6)) for a in [TAU * k / 24 for k in range(26)]], 0.045, water)


@monster('C11', '#ff4a2a', elev=2)
def minotaur():
    skin = mat('#7a4a30', rough=0.65, mottle='#432416', scale=3, bump=0.7, bump_scale=36)
    face = mat('#a87860', rough=0.55, bump=0.3)
    horn = mat('#e4d8b0', rough=0.3, mottle='#8a744a', scale=3)
    iron = mat('#54565e', rough=0.38, metal=1, mottle='#4a2414', scale=4)
    gold = mat('#d0a43a', rough=0.25, metal=1)
    brute_body(skin, width=1.02, lumps=0.02)
    fuse([ball((0, -0.3, 2.1), 0.35, scale=(1.05, 0.95, 1.02)), limb([(0, -0.45, 2.02), (0, -0.72, 1.82)], [0.25, 0.19]),
          limb([(-0.3, -0.54, 2.24), (0, -0.62, 2.18), (0.3, -0.54, 2.24)], 0.09),
          limb([(0, -0.1, 2.0), (0, 0.05, 1.7)], [0.33, 0.45])], skin, voxel=0.022, smooth=3, lumps=0.03, lump_scale=0.09)
    fuse([ball((0, -0.82, 1.77), 0.2, scale=(1.2, 0.85, 0.85))], face, voxel=0.018)
    for d in (-1, 1):
        ball((d * 0.09, -0.98, 1.8), 0.042, mat('#14080a', rough=0.5), scale=(1, 0.6, 1.3))
        tube([(d * 0.28, -0.3, 2.34), (d * 0.72, -0.32, 2.38), (d * 1.0, -0.42, 2.68), (d * 0.96, -0.52, 2.98)], [0.13, 0.1, 0.065, 0.003], horn)
        cone((d * 0.52, -0.22, 2.14), 0.09, 0.003, 0.32, skin, rot=(0, d * 1.75, 0), verts=12)
        ball((d * 0.66, 0, 1.85), 0.3, iron, scale=(1.1, 1, 0.68), rot=(0, d * 0.45, 0))
        cone((d * 0.98, -0.3, 0.98), 0.2, 0.2, 0.2, iron, rot=(0.8, 0, 0))
    tube([(-0.11, -0.95, 1.72), (-0.08, -1.02, 1.56), (0, -1.04, 1.52), (0.08, -1.02, 1.56), (0.11, -0.95, 1.72)], 0.032, gold)
    eyes(0.17, -0.62, 2.14, 0.05, '#ff2a10', 13, squash=0.65)
    for i in range(12):
        a = -1.1 + i * 0.2
        cone((math.sin(a) * 0.32, -0.3, 2.42 + math.cos(a) * 0.04), 0.07, 0.002, 0.28, mat('#1c0e08', rough=0.9), rot=(0.4, a * 0.5, 0), verts=8)
    cone((0, 0.05, 0.86), 0.52, 0.4, 0.36, mat('#5a1a14', rough=0.75, bump=0.5), verts=14, smooth=False)
    cone((0, 0.05, 1.05), 0.45, 0.45, 0.13, mat('#2a160a', rough=0.6), verts=24)
    ball((0, -0.4, 1.04), 0.11, gold, scale=(1.2, 0.5, 1))
    # double-bladed axe
    wood = mat('#3a2416', rough=0.7)
    tube([(1.0, -0.55, 0.12), (1.04, -0.55, 2.4)], 0.06, wood, smooth_path=False)
    blade = mat('#9aa0aa', rough=0.24, metal=1, mottle='#62241a', scale=2)
    for d in (-1, 1):
        sheet([(1.04, -0.55, 2.22), (1.04 + d * 0.22, -0.55, 2.42), (1.04 + d * 0.5, -0.55, 2.46), (1.04 + d * 0.62, -0.55, 2.05),
               (1.04 + d * 0.5, -0.55, 1.68), (1.04 + d * 0.22, -0.55, 1.72), (1.04, -0.55, 1.92)], [(0, 1, 2, 3, 4, 5, 6)], blade, thickness=0.05)
    cone((1.045, -0.55, 2.52), 0.07, 0.002, 0.26, blade, verts=8)


@monster('C12', '#d8ff2a', elev=12, azim=-10)
def basilisk():
    hide = mat('#5a7a24', rough=0.36, mottle='#26380c', scale=5, bump=1.0, bump_scale=16)
    belly = mat('#c8a84a', rough=0.45, bump=0.3)
    crest = mat('#b83a18', rough=0.45, emit='#601000', emit_strength=0.5)
    horn = mat('#d8c890', rough=0.3)
    teeth_m = mat('#f2ead0', rough=0.2)
    fuse([ball((0, 0.35, 0.72), 0.55, scale=(1.05, 1.25, 0.85)),
          limb([(0, 0.0, 0.85), (0, -0.32, 1.3), (0, -0.48, 1.55)], [0.42, 0.27, 0.24])], hide, voxel=0.028, lumps=0.05, lump_scale=0.12)
    for i in range(6):
        t = i / 5
        ball((0, -0.3 - 0.28 * t, 0.6 + t * 0.85), 0.24 - t * 0.04, belly, scale=(1.15, 0.6, 0.5))
    dragon_head((0, -0.66, 1.74), 1.0, hide, horn, '#f0ff20', teeth_m, mouth_glow=mat('#5a0a18', rough=0.3), horns=False, open_=0.15)
    for i in range(9):
        a = -1.35 + i * 0.34
        base = (math.sin(a) * 0.24, -0.52, 1.86 + math.cos(a) * 0.1)
        tip = (math.sin(a) * 0.8, -0.34, 1.84 + math.cos(a) * 0.68)
        tube([base, tip], [0.045, 0.004], horn, smooth_path=False)
    ring = [(math.sin(-1.35 + i * 0.34) * 0.73, -0.33, 1.84 + math.cos(-1.35 + i * 0.34) * 0.6) for i in range(9)]
    sheet([(0, -0.48, 1.8)] + ring, [(0, i, i + 1) for i in range(1, 9)], crest, thickness=0.02)
    for d in (-1, 1):
        for yy, sp in ((-0.05, 1.0), (0.75, 0.9)):
            fuse([limb([(d * 0.4, yy, 0.72), (d * 0.98 * sp, yy - 0.18, 0.62), (d * 1.02 * sp, yy - 0.4, 0.1)], [0.2, 0.12, 0.09]),
                  ball((d * 1.02 * sp, yy - 0.45, 0.09), 0.12, scale=(1.1, 1.2, 0.6))], hide, voxel=0.024)
            claws((d * 1.02 * sp, yy - 0.57, 0.08), (d * 0.15, -1, -0.1), horn, n=4, spread=0.08, length=0.16, r=0.032)
    tube([(0, 0.9, 0.65), (0.75, 1.25, 0.35), (1.55, 0.7, 0.18), (1.65, -0.1, 0.14), (1.4, -0.5, 0.2)], [0.34, 0.22, 0.13, 0.07, 0.01], hide)
    for i in range(7):
        cone((0, 0.0 + i * 0.16, 1.27 - i * 0.04), 0.08, 0.002, 0.32, crest, rot=(-0.35, 0, 0), verts=6, smooth=False)
    stone = mat('#8a8a86', rough=0.9, mottle='#5a5a58', scale=6, bump=0.8)
    for p, r in (((-1.3, -0.6, 0.16), 0.2), ((-1.5, -0.25, 0.1), 0.13), ((-1.05, -0.9, 0.09), 0.11)):
        ball(p, r, stone, scale=(1, 0.9, 0.8), sub=1)


@monster('C13', '#3affd0', elev=6)
def hydra():
    hide = mat('#1f6a5a', rough=0.34, mottle='#0a2a28', scale=5, bump=1.0, bump_scale=18)
    belly = mat('#b8c878', rough=0.45)
    horn = mat('#d8d0a0', rough=0.3)
    teeth_m = mat('#f4efd8', rough=0.2)
    fuse([ball((0, 0.45, 0.65), 0.72, scale=(1.3, 1, 0.9)), ball((0, 0.1, 0.55), 0.55, scale=(1.3, 0.9, 0.85))], hide, voxel=0.032, lumps=0.05, lump_scale=0.15)
    necks = [((0, 0.2, 0.9), (0.05, 0.4, 1.9), (0, -0.05, 2.75), 0.8),
             ((-0.4, 0.15, 0.85), (-1.15, 0.25, 1.45), (-1.02, -0.35, 2.15), 0.68),
             ((0.4, 0.15, 0.85), (1.15, 0.25, 1.45), (1.02, -0.35, 2.15), 0.68),
             ((-0.55, 0.0, 0.6), (-1.45, -0.05, 0.75), (-1.35, -0.6, 1.2), 0.58),
             ((0.55, 0.0, 0.6), (1.45, -0.05, 0.75), (1.35, -0.6, 1.2), 0.58),
             ((-0.2, 0.0, 0.75), (-0.5, -0.45, 1.05), (-0.34, -0.75, 1.42), 0.55),
             ((0.2, 0.0, 0.75), (0.5, -0.45, 1.05), (0.34, -0.75, 1.42), 0.55)]
    for base, mid, head, s in necks:
        fuse([limb([base, mid, (head[0], head[1] + 0.18, head[2] - 0.06)], [0.26 * s + 0.04, 0.2 * s, 0.17 * s])], hide, voxel=0.026, smooth=3)
        dragon_head(head, s, hide, horn, '#ffcf20', teeth_m, mouth_glow=mat('#6a0a20', rough=0.3), horns=s > 0.6, open_=0.14 + (s % 0.1))
        for i in range(4):
            p = Vector(base).lerp(Vector(mid), 0.35 + i * 0.2)
            ball(p + Vector((0, -0.2 * s, 0)), 0.13 * s, belly, scale=(1, 0.5, 0.7))
    for d in (-1, 1):
        fuse([limb([(d * 0.75, 0.0, 0.6), (d * 1.0, -0.45, 0.28), (d * 0.95, -0.65, 0.14)], [0.26, 0.17, 0.14])], hide, voxel=0.028)
        claws((d * 0.95, -0.78, 0.12), (d * 0.1, -1, -0.1), horn, n=3, spread=0.1, length=0.18, r=0.045)


@monster('C14', '#ff7a1a', elev=2)
def ancient_behemoth():
    hide = mat('#6a5048', rough=0.7, mottle='#31211f', scale=2.4, bump=1.0, bump_scale=10)
    rock = mat('#4a3a38', rough=0.8, mottle='#241a1a', scale=5, bump=1.0, bump_scale=14)
    horn = mat('#e0d2a8', rough=0.32, mottle='#7a6440', scale=3, bump=0.3)
    lava = glow('#ff6a00', 5)
    teeth_m = mat('#ece0b8', rough=0.25)
    body = [ball((0, 0.5, 1.45), 0.9, scale=(1.35, 1, 1.05)), ball((0, 0.2, 1.0), 0.62, scale=(1.2, 0.95, 0.9))]
    for d in (-1, 1):
        body.append(ball((d * 0.92, 0.35, 1.72), 0.55))
        body.append(limb([(d * 1.0, 0.2, 1.6), (d * 1.45, -0.25, 0.95), (d * 1.28, -0.6, 0.28)], [0.42, 0.28, 0.33]))
        body.append(ball((d * 1.28, -0.72, 0.24), 0.34, scale=(1.1, 1.15, 0.72)))
        body.append(limb([(d * 0.55, 0.65, 0.9), (d * 0.72, 0.45, 0.25)], [0.4, 0.28]))
    fuse(body, hide, voxel=0.038, smooth=3, lumps=0.09, lump_scale=0.2)
    fuse([ball((0, -0.45, 1.55), 0.55, scale=(1.18, 0.95, 0.88)),
          limb([(-0.48, -0.78, 1.82), (0, -0.95, 1.7), (0.48, -0.78, 1.82)], 0.15),
          ball((0, -0.84, 1.45), 0.3, scale=(1.25, 0.95, 0.75))], hide, voxel=0.028, smooth=3, lumps=0.045, lump_scale=0.14)
    fuse([limb([(-0.42, -0.5, 1.12), (0, -0.92, 0.82), (0.42, -0.5, 1.12)], [0.2, 0.24, 0.2])], hide, voxel=0.028, smooth=3, lumps=0.03, lump_scale=0.12)
    ball((0, -0.78, 1.14), 0.3, lava, scale=(1.3, 0.75, 0.55))
    teeth_row(-0.34, 0.34, -1.07, 1.34, 7, 0.2, 0.055, teeth_m, curve=0.2, jitter=0.45)
    teeth_row(-0.3, 0.3, -1.07, 0.97, 6, 0.22, 0.06, teeth_m, down=False, curve=0.2, jitter=0.45)
    eyes(0.25, -0.96, 1.66, 0.07, '#ffb000', 14, pupil='slit', squash=0.6)
    for d in (-1, 1):
        tube([(d * 0.42, -0.45, 1.92), (d * 0.95, -0.5, 2.15), (d * 1.35, -0.75, 2.5), (d * 1.28, -1.0, 2.98)], [0.21, 0.16, 0.1, 0.004], horn)
        tube([(d * 0.55, -0.62, 1.3), (d * 0.95, -0.95, 1.05), (d * 1.0, -1.3, 1.4)], [0.13, 0.09, 0.004], horn)
        claws((d * 1.28, -1.05, 0.2), (d * 0.05, -1, -0.1), horn, n=3, spread=0.2, length=0.3, r=0.085)
        for p in ((d * 1.02, 0.1, 2.24), (d * 0.7, 0.45, 2.45), (d * 1.32, 0.1, 1.95)):
            cone(p, 0.19, 0.01, 0.52, rock, rot=(0.15, d * 0.45, random.random()), verts=6, smooth=False)
        # molten cracks
        tube([(d * 0.2, -0.55, 2.02), (d * 0.45, -0.42, 2.14), (d * 0.62, -0.15, 2.2)], [0.018, 0.028, 0.008], lava, smooth_path=False)
        tube([(d * 1.28, -0.28, 1.5), (d * 1.5, -0.45, 1.25), (d * 1.43, -0.55, 0.98)], [0.01, 0.032, 0.008], lava, smooth_path=False)
        tube([(d * 1.46, -0.48, 1.22), (d * 1.66, -0.38, 1.12)], [0.022, 0.006], lava, smooth_path=False)
    cone((0, -0.95, 1.98), 0.11, 0.004, 0.46, horn, rot=(0.45, 0, 0), verts=12)
    for i, (y, z, h) in enumerate(((0.0, 2.3, 0.55), (0.45, 2.5, 0.75), (0.95, 2.35, 0.6))):
        cone((0, y, z + 0.1), 0.24, 0.01, h, rock, rot=(-0.25 * i, 0, i), verts=6, smooth=False)
