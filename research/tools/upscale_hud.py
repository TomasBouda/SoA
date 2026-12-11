"""The mission interface, enlarged and easier to read, without repacking anything.

The heads-up display of a 2002 game was drawn for 800 by 600 and its sheets
are magnified two to three times on a modern screen - the panels went muddy
and soft at once: the art is dark, the contrast is low, the small type on
the buttons sinks into the background, and every edge is a stair of pixels.
The pictures themselves are ordinary PNG files inside `gui.ubn`, the engine
reads a loose file next to the game in preference to the archive, and a
larger sheet is read at its own size and drawn proportionally - proven with
the portraits, see upscale.md - so they can be replaced without touching the
archive at all.

Two things are done to each sheet, in this order:

* **doubled** through Real-ESRGAN, the model for drawn content, the alpha
  carried round the outside (it is what gives a panel its shape, and no
  model has seen it) - the same way the portraits were done, and for the
  same reason: the engine was stretching 126 pixels of panel over 300 of
  screen, and now has 252 to stretch;
* **pulled apart** - `--contrast` spreads the dark and the light around mid
  grey and `--brightness` lifts the whole thing, both mild by default. The
  item icons and the minimap are doubled but not pulled apart; the icons go
  through the model one by one, by their rectangles in Items.gui.

    python upscale_hud.py --list                  what would be touched
    python upscale_hud.py --preview before.png    see it before deciding
    python upscale_hud.py --apply                 write the loose files
    python upscale_hud.py --apply --no-upscale    the contrast alone, no torch needed
    python upscale_hud.py --off                   take them away again

Written into `_patched`, not into the built package: every build wipes the
output folder and copies it again from there. Point `--game` at a built
package's Game folder to try it there without a rebuild. Undoing it is
deleting files, which is why this is the safest kind of change the game
takes; the portraits (upscale_faces.py) sit in the same folder and are left
alone.
"""
import argparse
import io
import os
import sys
import zipfile

from PIL import Image

SOURCE = os.environ.get('SOA_SOURCE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '_patched'))
GAME = SOURCE

# What counts as the interface: the mission's, the shared panels the mission
# screen borrows (the inventory lists and the item icons are drawn from
# GUI_Shared), and the bunker's panels. The bunker's room backgrounds (552
# tiles, 43 MB), the start menu and the loading screens are what would make
# the loose files 300 MB, and are not here.
FOLDERS = ('gui/GUI_Mission/', 'gui/GUI_Shared/', 'gui/GUI_Bunker/')

# Left alone altogether: the faces have a tool of their own, the fades are
# plain fills, the backgrounds are too much.
SKIP = ('Faces/', 'Fade/', 'Lazarettpanel/faces', 'Backgrounds/')
# Enlarged but not pulled apart: the minimap's frame and compass, whose
# colours are the map's, the item icons, the vehicles of the repair and
# arming screens and the room tabs of the bunker, which are pictures.
NO_CONTRAST = ('MiniMap/', 'Items/', 'Einheiten_', 'Bunker_buttons')
# The bunker's six room tabs are 120 by 50 pictures drawn 300 wide on a 1440
# screen, so those two sheets are quadrupled rather than doubled.
FOUR = ('Bunker_buttons',)
# The item icons are packed by hand on six sheets, 104 of them, each with
# its rectangle in Items.gui - and each goes through the model on its own,
# the way the faces do, so that a neighbour's barrel is not context for
# this one's stock. (The M34's tool draws its icon into the doubled fourth
# sheet at build time, at the doubled size; see m34_icon.py.)
ITEMS = 'gui/GUI_Shared/Items/'


def wanted(name):
    if not name.lower().endswith('.png'):
        return False
    if not any(name.startswith(f) for f in FOLDERS):
        return False
    return not any(s in name for s in SKIP)


def archive(game=GAME):
    return zipfile.ZipFile(os.path.join(game, 'gui.ubn'))


def names(game=GAME):
    with archive(game) as z:
        return sorted(n for n in z.namelist() if wanted(n))


def curve(value, contrast, brightness):
    """One channel, 0 to 255, pulled apart around mid grey and then lifted."""
    x = (value - 128.0) * contrast + 128.0 + brightness
    return 0 if x < 0 else 255 if x > 255 else int(x + 0.5)


def stronger(image, contrast, brightness):
    """The same picture with more contrast, its alpha exactly as it was."""
    image = image.convert('RGBA')
    table = [curve(v, contrast, brightness) for v in range(256)]
    r, g, b, a = image.split()
    r = r.point(table)
    g = g.point(table)
    b = b.point(table)
    return Image.merge('RGBA', (r, g, b, a))


def item_records(game=GAME):
    """The icons' rectangles, by sheet: {'gui/GUI_Shared/Items/items_1.png': [(l, t, r, b), ...]}."""
    import struct
    with zipfile.ZipFile(os.path.join(game, 'data.ubn')) as z:
        d = z.read('data/GUIData/Items.gui')
    pos = 24
    for _ in range(2):                         # set id, resource root
        pos += 1 + d[pos]
    sheets = struct.unpack_from('<I', d, pos)[0]
    pos += 4
    for _ in range(sheets):
        pos += 4
        pos += 1 + d[pos]
        pos += 16
    pos += 4                                   # the record count
    out = {}
    while pos < len(d):
        pos += 8                               # a zero, the ordinal
        pos += 1 + d[pos]                      # the name
        pos += 4
        rect = struct.unpack_from('<4f', d, pos)
        pos += 16 + 16
        sheet = struct.unpack_from('<I', d, pos)[0]
        pos += 4
        out.setdefault('%sitems_%d.png' % (ITEMS, sheet - 5000 + 1), []).append(tuple(int(v) for v in rect))
    return out


def bigger(image, how, cells=(), times=2):
    """The sheet enlarged: through the model, or with Lanczos, or not at all.
    With cells, each rectangle goes through the model on its own and is laid
    over the whole sheet's result."""
    if how == 'none':
        return image
    if how == 'lanczos':
        return image.resize((image.width * times, image.height * times), Image.LANCZOS)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import upscale_faces
    out = upscale_faces.through_model(image.convert('RGBA'), times, how)
    for l, t, r, b in cells:
        cell = image.crop((l, t, r, b))
        if cell.getchannel('A').getbbox() is None:
            continue
        out.paste(upscale_faces.through_model(cell, times, how), (l * times, t * times))
    return out


def treated(name, image, contrast, brightness, how, cells=()):
    out = bigger(image, how, cells, 4 if any(s in name for s in FOUR) else 2)
    if not any(s in name for s in NO_CONTRAST):
        out = stronger(out, contrast, brightness)
    return out


def on_a_board(image):
    """Alpha does not show on its own, so put the picture on a checkerboard."""
    board = Image.new('RGBA', image.size)
    light, dark = (90, 90, 96, 255), (60, 60, 66, 255)
    pixels = board.load()
    for y in range(image.size[1]):
        for x in range(image.size[0]):
            pixels[x, y] = light if ((x // 8) + (y // 8)) % 2 else dark
    return Image.alpha_composite(board, image)


def preview(path, contrast, brightness, how, game=GAME, which=None):
    """A sheet of before and after, so it can be judged before it is deployed."""
    picked = [n for n in names(game) if which is None or which.lower() in n.lower()]
    if not picked:
        raise SystemExit('nothing matches')
    picked = picked[:6]
    cell = 256
    sheet = Image.new('RGBA', (cell * 2 + 30, cell * len(picked) + 10 * len(picked) + 10),
                      (24, 26, 32, 255))
    items = item_records(game)
    with archive(game) as z:
        for row, name in enumerate(picked):
            before = Image.open(io.BytesIO(z.read(name))).convert('RGBA')
            after = treated(name, before, contrast, brightness, how, items.get(name, ()))
            y = 10 + row * (cell + 10)
            # both shown at the size the screen draws them, so the gain is the one a player sees
            sheet.paste(on_a_board(before).resize((cell, cell), Image.BILINEAR), (10, y))
            sheet.paste(on_a_board(after).resize((cell, cell), Image.BILINEAR), (20 + cell, y))
    sheet.convert('RGB').save(path)
    print('wrote %s - left is the game, right is %s, %s contrast %+d brightness'
          % (path, how, contrast, brightness))
    for n in picked:
        print('   %s' % n)


def apply(contrast, brightness, how, game=GAME):
    written = 0
    items = item_records(game)
    with archive(game) as z:
        for name in names(game):
            target = os.path.join(game, *name.split('/'))
            folder = os.path.dirname(target)
            if not os.path.isdir(folder):
                os.makedirs(folder)
            treated(name, Image.open(io.BytesIO(z.read(name))).convert('RGBA'),
                    contrast, brightness, how, items.get(name, ())).save(target)
            written += 1
    print('wrote %d loose pictures under %s (%s)' % (written, os.path.join(game, 'gui'), how))
    print('the game reads these in preference to gui.ubn; --off takes them away')
    print('build the package for them to reach it')


def off(game=GAME):
    removed = 0
    for name in names(game):
        target = os.path.join(game, *name.split('/'))
        if os.path.exists(target):
            os.remove(target)
            removed += 1
    for root, dirs, files in os.walk(os.path.join(game, 'gui'), topdown=False):
        if not os.listdir(root):
            os.rmdir(root)
    print('removed %d pictures; the game is back on the archive for them' % removed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default=GAME,
                    help='where to write - the package source by default, so a '
                         'rebuild keeps it')
    ap.add_argument('--contrast', type=float, default=1.35,
                    help='how far apart to pull dark and light (1.0 changes nothing)')
    ap.add_argument('--brightness', type=int, default=10,
                    help='how much to lift the whole picture, in levels')
    ap.add_argument('--model', default='anime', choices=('anime', 'photo'),
                    help='the Real-ESRGAN weights; anime keeps the shapes of drawn things')
    ap.add_argument('--lanczos', action='store_true', help='double by resampling, no model')
    ap.add_argument('--no-upscale', action='store_true', help='the contrast alone, at the shipped size')
    ap.add_argument('--list', action='store_true', help='what would be touched')
    ap.add_argument('--preview', metavar='FILE', help='write a before and after sheet')
    ap.add_argument('--only', help='limit the preview to names containing this')
    ap.add_argument('--apply', action='store_true', help='write the loose pictures')
    ap.add_argument('--off', action='store_true', help='remove them again')
    args = ap.parse_args()
    how = 'none' if args.no_upscale else 'lanczos' if args.lanczos else args.model

    if args.off:
        off(args.game)
    elif args.list:
        found = names(args.game)
        print('%d pictures would be replaced:' % len(found))
        for n in found:
            print('   %s' % n)
    elif args.preview:
        preview(args.preview, args.contrast, args.brightness, how, args.game, args.only)
    elif args.apply:
        apply(args.contrast, args.brightness, how, args.game)
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
