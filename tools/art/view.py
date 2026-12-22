"""Open one of the game's models in the Blender app, to look around and tinker.

    blender --python tools/art/view.py -- C8      (C8 = Cave Bear)

Keys are suit + value: S14 = Shadow Dragon, D10 = Holy Avenger, H10 = Elixir.
Once it opens: hold Z and choose "Material Preview" to see colours, drag with
the middle mouse button to orbit, and scroll to zoom.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import ITEMS  # noqa: E402
from monsters import MONSTERS  # noqa: E402

key = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'C8'
for ob in list(bpy.data.objects):      # clear the default cube, light and camera
    bpy.data.objects.remove(ob)
{**MONSTERS, **ITEMS}[key][0]()
print('built', key, '-', len(bpy.data.objects), 'objects')
