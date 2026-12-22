"""The corridor you walk down: renders a seamless loop of the camera moving one
arch forward.

    python scene.py            # all frames -> assets/art/walk/00.webp ...
    python scene.py 0          # just frame 0 (handy while tweaking)
"""
import math
import os
import random
import sys

import bpy
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import *  # noqa: E402,F401,F403

FRAMES = 16
L = 4.4            # distance between arches; the loop repeats every L
HALF = 2.7         # half corridor width
SPRING = 3.1       # height where the vault starts
SEGMENTS = 9
W, H = 540, 1100


def fogged(m, start=7.0, end=27.0):
    """Fade a material to black with distance so the corridor runs into the dark."""
    nt = m.node_tree
    out = nt.nodes['Material Output']
    surface = out.inputs['Surface'].links[0].from_socket
    cam = nt.nodes.new('ShaderNodeCameraData')
    rng = nt.nodes.new('ShaderNodeMapRange')
    rng.interpolation_type = 'SMOOTHSTEP'
    rng.inputs['From Min'].default_value = start
    rng.inputs['From Max'].default_value = end
    black = nt.nodes.new('ShaderNodeEmission')
    black.inputs['Color'].default_value = hex_rgb('#07050a')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(cam.outputs['View Distance'], rng.inputs['Value'])
    nt.links.new(rng.outputs['Result'], mix.inputs['Fac'])
    nt.links.new(surface, mix.inputs[1])
    nt.links.new(black.outputs['Emission'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    return m


def build():
    reset()
    stones = [fogged(mat(c, rough=0.85, mottle=d, scale=2.4, bump=0.9, bump_scale=9))
              for c, d in (('#6e6258', '#3c342e'), ('#5c5250', '#302a2a'), ('#7a6a58', '#43382c'), ('#4e4a4c', '#282628'))]
    floors = [fogged(mat(c, rough=0.6, mottle=d, scale=1.8, bump=0.7, bump_scale=8))
              for c, d in (('#564c46', '#2c2622'), ('#4a4446', '#26222a'), ('#615348', '#332a22'))]
    mortar = fogged(mat('#17120f', rough=1))
    iron = fogged(mat('#3a3a40', rough=0.45, metal=1, mottle='#3a2012', scale=8))
    wood = fogged(mat('#4a2e1a', rough=0.8))
    bone = fogged(mat('#cabc98', rough=0.6, mottle='#7a6a48', scale=6))
    banner = fogged(mat('#6e0f18', rough=0.9, mottle='#2a0508', scale=3))
    flame_o = fogged(mat('#ff5a08', emit='#ff4400', emit_strength=1.7), 14, 30)
    flame_i = fogged(mat('#ffb830', emit='#ffa820', emit_strength=2.6), 14, 30)

    torches = []
    for k in range(-1, SEGMENTS):
        y0 = k * L
        random.seed(42)      # identical segments make the walk loop seamlessly
        box((0, y0 + L / 2, -0.35), (HALF * 2 + 2, L, 0.6), mortar, bevel=0)
        # flagstones
        rows, yy = 4, y0
        for r in range(rows):
            d = L / rows
            x = -HALF - (0.3 if r % 2 else 0)
            while x < HALF:
                wdt = random.uniform(0.75, 1.35)
                box((x + wdt / 2, yy + d / 2, -0.1 + random.uniform(-0.015, 0.02)), (wdt - 0.06, d - 0.06, 0.16),
                    random.choice(floors), rot=(0, 0, random.uniform(-0.008, 0.008)), bevel=0.05)
                x += wdt
            yy += d
        for s in (-1, 1):
            box((s * (HALF + 0.55), y0 + L / 2, SPRING / 2 + 0.4), (0.5, L, SPRING + 1.4), mortar, bevel=0)
            z, row = 0.0, 0
            while z < SPRING + 0.9:
                hgt = 0.52
                y = y0 - (0.45 if row % 2 else 0)
                while y < y0 + L:
                    ln = random.uniform(0.7, 1.3)
                    a, b = max(y, y0), min(y + ln, y0 + L)
                    if b - a > 0.1:
                        box((s * (HALF + 0.22 + random.uniform(-0.03, 0.04)), (a + b) / 2, z + hgt / 2),
                            (0.36, b - a - 0.05, hgt - 0.05), random.choice(stones), bevel=0.055)
                    y += ln
                z += hgt
                row += 1
            # pillar with base and capital
            for i in range(6):
                box((s * (HALF - 0.08), y0, 0.28 + i * 0.5), (0.5, 0.62 - (i % 2) * 0.07, 0.47), stones[i % 3], bevel=0.07)
            box((s * (HALF - 0.12), y0, 0.14), (0.68, 0.82, 0.28), stones[1], bevel=0.07)
            box((s * (HALF - 0.12), y0, SPRING + 0.02), (0.68, 0.82, 0.24), stones[2], bevel=0.06)
            # torch
            tx = s * (HALF - 0.55)
            tube([(s * (HALF - 0.3), y0, 1.85), (tx, y0, 2.05)], 0.045, iron, smooth_path=False)
            tube([(tx, y0, 1.95), (tx, y0, 2.4)], [0.06, 0.09], wood, smooth_path=False)
            cone((tx, y0, 2.4), 0.1, 0.12, 0.12, iron)
            fuse([ball((tx, y0, 2.56), 0.12), limb([(tx, y0, 2.58), (tx + 0.04, y0, 2.76), (tx - 0.02, y0, 2.93)], [0.09, 0.05, 0.004])],
                 flame_o, voxel=0.022, lumps=0.07, lump_scale=0.1)
            ball((tx, y0 - 0.08, 2.55), 0.065, flame_i, scale=(1, 1, 1.5))
            torches.append((tx - s * 0.12, y0 - 0.15, 2.65))
        # vault: a rib at each pillar, rougher stone between
        n = 17
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            c, sn = math.cos(a), math.sin(a)
            box((c * (HALF - 0.05), y0, SPRING + sn * (HALF - 0.05) * 0.78), (0.45, 0.56, 0.52), stones[i % 2 + 1],
                rot=(0, -a + math.pi / 2, 0), bevel=0.07)
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            c, sn = math.cos(a), math.sin(a)
            box((c * (HALF + 0.62), y0 + L / 2, SPRING + sn * (HALF + 0.62) * 0.82), (0.85, L, 0.2), mortar,
                rot=(0, -a + math.pi / 2, 0), bevel=0)
        for j in range(5):
            for i in range(n):
                a = math.pi * (i + 0.5) / n
                c, sn = math.cos(a), math.sin(a)
                box((c * (HALF + 0.42), y0 + (j + 0.5) * L / 5, SPRING + sn * (HALF + 0.42) * 0.8),
                    (0.56, L / 5 - 0.05, 0.32), stones[(i * 3 + j) % 4], rot=(0, -a + math.pi / 2, 0), bevel=0.05)
        # litter: rubble, bones, a banner, chains
        for _ in range(14):
            s = random.choice((-1, 1))
            ball((s * random.uniform(HALF - 0.75, HALF - 0.1), y0 + random.uniform(0.4, L - 0.4), 0.03),
                 random.uniform(0.03, 0.12), random.choice(stones), scale=(1, 1.2, 0.7), sub=1)
        for _ in range(4):
            x, y = -HALF + random.uniform(0.3, 0.9), y0 + random.uniform(1.2, 2.2)
            a = random.uniform(0, 3.14)
            tube([(x, y, 0.04), (x + math.cos(a) * 0.4, y + math.sin(a) * 0.4, 0.05)], 0.028, bone, smooth_path=False)
            ball((x, y, 0.045), 0.045, bone)
        ball((-HALF + 0.55, y0 + 2.4, 0.13), 0.15, bone, scale=(1, 1.1, 0.9))
        for e in (-1, 1):
            ball((-HALF + 0.55 + e * 0.055, y0 + 2.265, 0.14), 0.038, mortar)
        bx = HALF - 0.02
        sheet([(bx, y0 + 1.7, 3.0), (bx, y0 + 2.7, 3.0), (bx, y0 + 2.7, 1.45), (bx, y0 + 2.45, 1.7), (bx, y0 + 2.2, 1.25), (bx, y0 + 1.95, 1.65), (bx, y0 + 1.7, 1.4)],
              [(0, 1, 2, 3, 4, 5, 6)], banner, thickness=0.03)
        tube([(bx - 0.05, y0 + 1.6, 3.02), (bx - 0.05, y0 + 2.8, 3.02)], 0.04, iron, smooth_path=False)
        for i in range(8):
            z = 3.55 - i * 0.14
            ring = [(-HALF + 0.12, y0 + 3.3 + math.cos(a) * (0.05 if i % 2 else 0.012), z + math.sin(a) * 0.09) for a in [TAU * m / 10 for m in range(11)]]
            tube(ring, 0.016, iron)

    lights = []
    for p in torches:
        li = bpy.data.lights.new('t', 'POINT')
        li.color = hex_rgb('#ffa862')[:3]
        li.shadow_soft_size = 0.18
        ob = bpy.data.objects.new('t', li)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = p
        lights.append(ob)

    cam = bpy.data.cameras.new('c')
    cam.sensor_fit = 'VERTICAL'
    cam.sensor_height = 36
    cam.lens = 21
    cam.shift_y = -0.085          # horizon sits above the middle, leaving floor for monsters
    co = bpy.data.objects.new('c', cam)
    bpy.context.scene.collection.objects.link(co)
    co.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.scene.camera = co

    world('#0c0a14', 1.0)
    settings(W, H, int(os.environ.get('ART_SAMPLES', 28)), transparent=False)
    bpy.context.scene.cycles.max_bounces = 4
    bpy.context.scene.render.use_persistent_data = True
    return co, lights


def main():
    frames = [int(a) for a in sys.argv[1:]] or range(FRAMES)
    out = os.path.join(HERE, 'out')
    dest = os.path.abspath(os.path.join(HERE, '..', '..', 'assets', 'art', 'walk'))
    os.makedirs(out, exist_ok=True)
    os.makedirs(dest, exist_ok=True)
    cam, lights = build()
    for f in frames:
        y = -2.6 + L * f / FRAMES
        cam.location = (0, y, 2.05)
        for ob in lights:
            # torches far ahead stay dim, so the far end falls away into black
            d = ob.location.y - y
            ob.data.energy = 150 * max(0.0, min(1.0, (22 - d) / 14))
        # a soft cool fill that travels with the adventurer
        if not hasattr(main, 'fill'):
            main.fill = area((0, 0, 3), (0, 6, 0), '#7f8cc8', 90, 2.5)
        main.fill.location = (0, y + 0.5, 3.4)
        look_at(main.fill, (0, y + 6, 0))
        png = os.path.join(out, 'walk%02d.png' % f)
        bpy.context.scene.render.image_settings.file_format = 'PNG'
        bpy.context.scene.render.filepath = png
        bpy.ops.render.render(write_still=True)
        Image.open(png).convert('RGB').save(os.path.join(dest, '%02d.webp' % f), quality=72, method=6)
        print('frame', f, flush=True)


if __name__ == '__main__':
    main()
