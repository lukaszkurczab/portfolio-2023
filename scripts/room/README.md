# The room

A Blender scene of one evening room with Kraków outside the window. It makes every picture in `public/room/` and the camera data in `src/room/*.json`.

1. Install `bpy` 5.3, `numpy` and `pillow` in a Python environment and point to it: `export BLENDER_PYTHON=/path/to/python`.
2. `$BLENDER_PYTHON tex.py` draws the paper, `$BLENDER_PYTHON lut.py` prepares the screens from `screens/`, `./city.sh` builds the town. Repeat `lut.py` after changing a screenshot.
3. `./render.sh` renders everything into `out/` and writes the site's files. It takes about three hours on an Apple M1. Finished pictures are skipped: after an interruption run it again, and to redo a picture delete it from `out/` first.

For a quick look, render small: `$BLENDER_PYTHON room.py D 480 8 hero t1:0-35/6`. `D` is landscape, `M` portrait. `shots.py` holds the camera, `furniture.py`, `rest.py` and `things.py` the objects, `city.py` and `krakow.py` the town, `mesh.py` the simple model the page moves the pictures on. `sheet.py` puts frames side by side.

The number of frames per move is set in `room.py`; the length of the scroll in `app/page.module.scss`. The pictures live in a folder named after their contents (`version.py`), so browsers can keep them for good.
