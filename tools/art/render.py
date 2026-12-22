"""Render the game art with Blender.

    python render.py                 # everything (needs `pip install bpy pillow`)
    python render.py S14 C3 W10      # just these
    blender -b -P render.py -- S14   # or through an installed Blender

PNG masters go to tools/art/out/, game-ready WebP files to assets/art/.
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, 'out')
ART = os.path.abspath(os.path.join(HERE, '..', '..', 'assets', 'art'))


def registry():
    import bpy  # noqa: F401  (must load before mathutils)
    from monsters import MONSTERS
    table = dict(MONSTERS)
    try:
        from items import ITEMS
        table.update(ITEMS)
    except ImportError:
        pass
    return table


def ground(im):
    """Stand a monster on the bottom edge of its sprite so it meets the floor."""
    from PIL import Image
    box = im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox()
    if not box:
        return im
    crop = im.crop(box)
    out = Image.new('RGBA', im.size)
    out.paste(crop, ((im.width - crop.width) // 2, im.height - crop.height - im.height // 100))
    return out


def save_sprite(key, png):
    from PIL import Image
    im = Image.open(png).convert('RGBA')
    if key[0] in 'SC':
        im = ground(im)
    im.save(os.path.join(ART, key + '.webp'), quality=84, method=6)


def render_one(key):
    import kit
    fn, view = registry()[key]
    kit.reset()
    fn()
    size = int(os.environ.get('ART_SIZE', 512))
    png = os.path.join(OUT, key + '.png')
    kit.portrait(png, size=size, samples=int(os.environ.get('ART_SAMPLES', 40)), **view)
    save_sprite(key, png)
    print('rendered', key, flush=True)
    return key


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ART, exist_ok=True)
    keys = args or list(registry())
    jobs = int(os.environ.get('ART_JOBS', 1))
    if jobs > 1:
        # Blender isn't fork-safe, so each parallel render gets a fresh Python.
        def run(k):
            subprocess.run([sys.executable, __file__, k], check=True, env={**os.environ, 'ART_JOBS': '1'})
        with ThreadPoolExecutor(jobs) as pool:
            list(pool.map(run, keys))
    else:
        for k in keys:
            render_one(k)
