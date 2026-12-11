"""The six room tabs of the bunker - Drill Yard, Tactic Room, Stock, Garage,
Hangar, Lab - out of their sheet for redrawing, and back in.

The tabs along the bottom of the bunker are `GUI_Bunker/Uebersichtspanel/
Bunker_buttons.png` and `Bunker_buttons_selected.png`: two 256 by 256 sheets,
each a grid of two by three frames, a 114 by 51 picture of the room in each.
On a 1440 screen a tab is drawn 300 pixels wide, so the picture is stretched
two and a half times and no upscaler makes a real picture of 5800 pixels.
This takes the pictures out at their true size for somebody to make new
ones, and puts new ones back in behind the game's own frames:

    python bunker_tabs.py --extract <dir>     the six pictures, the frames, and a README
    python bunker_tabs.py --compose <dir>     new pictures from <dir> into the sheets, at 4x

`--compose` wants six PNGs in <dir> named drill_yard, tactic_room, stock,
garage, hangar and lab, any size, any aspect near 114:51 (a wider or taller
one is cropped to it around its centre). It builds the sheets four times the
shipped size - the frames doubled twice through the drawn-content model, the
pictures resized to 456 by 204 - and writes them into `_patched`, where the
package build takes them, over what upscale_hud.py made of the same two
sheets. The build runs it when <dir> is `_research/bunker-tabs/new`.
"""
import argparse
import io
import os
import sys
import zipfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.environ.get('SOA_SOURCE', os.path.join(HERE, '..', '..', '_patched'))
NEW = os.path.join(HERE, '..', 'bunker-tabs', 'new')
FOLDER = 'gui/GUI_Bunker/Uebersichtspanel/'
SHEETS = ('Bunker_buttons.png', 'Bunker_buttons_selected.png')
TIMES = 4

# The cells of the grid (left, top) in the sheet, in the order of the bar,
# and the picture inside a cell as a polygon: a rectangle with the top left
# corner and the bottom right one cut by the frame's bevel.
NAMES = ('drill_yard', 'tactic_room', 'stock', 'garage', 'hangar', 'lab')
CELLS = ((1, 0), (128, 0), (1, 85), (128, 85), (1, 170), (128, 170))
PICTURE = [(9, 7), (120, 7), (120, 50), (112, 58), (6, 58), (6, 10)]
BOX = (6, 7, 120, 58)                  # the polygon's bounds: 114 by 51


def sheet(name, game=SOURCE):
    with zipfile.ZipFile(os.path.join(game, 'gui.ubn')) as z:
        return Image.open(io.BytesIO(z.read(FOLDER + name))).convert('RGBA')


def mask(times):
    m = Image.new('L', ((BOX[2] - BOX[0]) * times, (BOX[3] - BOX[1]) * times), 0)
    ImageDraw.Draw(m).polygon([((x - BOX[0]) * times, (y - BOX[1]) * times) for x, y in PICTURE], fill=255)
    return m


def extract(out):
    os.makedirs(out, exist_ok=True)
    base = sheet(SHEETS[0])
    for name, (l, t) in zip(NAMES, CELLS):
        base.crop((l + BOX[0], t + BOX[1], l + BOX[2], t + BOX[3])).save(os.path.join(out, name + '.png'))
        base.crop((l, t, l + 127, t + 84)).save(os.path.join(out, name + '_with_frame.png'))
    for s in SHEETS:
        sheet(s).save(os.path.join(out, s))
    open(os.path.join(out, 'README.txt'), 'w', encoding='utf-8').write(
        'The six room tabs of the bunker, in the order of the bar, at the size the game ships them:\n'
        '  drill_yard, tactic_room, stock, garage, hangar, lab - the picture alone, 114 x 51\n'
        '  *_with_frame - the same inside its frame, as a reference for the crop\n'
        '  Bunker_buttons.png, Bunker_buttons_selected.png - the whole sheets\n\n'
        'New pictures: six PNGs with the same six names, landscape, aspect near 114:51 (2.24:1),\n'
        'at least 456 x 204; a different aspect is cropped to it around the centre. Put them in\n'
        '_research/bunker-tabs/new and run   python bunker_tabs.py --compose _research/bunker-tabs/new\n'
        '(the package build does the same when the folder is there).\n')
    print('wrote %d pictures to %s' % (len(NAMES), out))


def fitted(image, size):
    """The picture resized to size, cropped around its centre to that aspect first."""
    image = image.convert('RGBA')
    want = size[0] / size[1]
    have = image.width / image.height
    if have > want:
        w = int(round(image.height * want))
        x = (image.width - w) // 2
        image = image.crop((x, 0, x + w, image.height))
    elif have < want:
        h = int(round(image.width / want))
        y = (image.height - h) // 2
        image = image.crop((0, y, image.width, y + h))
    return image.resize(size, Image.LANCZOS)


def enlarged_frames(name, times):
    """The sheet at times its size, through the model when it is at hand."""
    base = sheet(name)
    try:
        sys.path.insert(0, HERE)
        import upscale_faces
        return upscale_faces.through_model(base, times, 'anime')
    except Exception as e:                    # no torch: plain resampling
        print('   (frames resampled, not modelled: %s)' % e)
        return base.resize((base.width * times, base.height * times), Image.LANCZOS)


def compose(folder, game=SOURCE, times=TIMES):
    pictures = {}
    for name in NAMES:
        path = os.path.join(folder, name + '.png')
        if not os.path.exists(path):
            raise SystemExit('%s is missing' % path)
        pictures[name] = fitted(Image.open(path), ((BOX[2] - BOX[0]) * times, (BOX[3] - BOX[1]) * times))
    m = mask(times)
    for s in SHEETS:
        out = enlarged_frames(s, times)
        for name, (l, t) in zip(NAMES, CELLS):
            out.paste(pictures[name], ((l + BOX[0]) * times, (t + BOX[1]) * times), m)
        target = os.path.join(game, *(FOLDER + s).split('/'))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        out.save(target)
        print('wrote', target)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default=SOURCE, help='the package source')
    ap.add_argument('--extract', metavar='DIR')
    ap.add_argument('--compose', metavar='DIR')
    args = ap.parse_args()
    if args.extract:
        extract(args.extract)
    elif args.compose:
        compose(args.compose, args.game)
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
