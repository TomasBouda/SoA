"""Every picture of the interface, out of gui.ubn as whole pictures for
redrawing, with an index of what each one is - and back in.

The interface is 1452 PNGs and 395 TGAs in `gui.ubn`, but only 315 pictures:
a background, a room, a loading screen is cut into 256 by 256 tiles named
`<picture>_<column>_<row>` and the tiles are what the archive holds. This
joins them again, so that a picture can be looked at and redrawn as one, and
writes `index.md` beside them: the group, the size, the tiles, and what the
picture is, read off the folder names (which are German).

    python gui_catalog.py --extract <dir>       the pictures, joined, and index.md
    python gui_catalog.py --compose <dir>       redrawn pictures from <dir>/new back in

`--compose` takes any picture from `<dir>/new/<same path>.png` of the
original's shape, resizes it to the nearest whole multiple of the original
(two, three, four times), cuts it into tiles of the same multiple of 256,
gives it the original's transparency (scaled, and no more than the drawing's
own - `--own-alpha` for the drawing's alone), and writes the tiles as loose
files into `_patched`, where the game reads them in preference to the
archive and the package build takes them. The `.tga`
files (cursors, a few panels, the editor's previews) are listed but not
touched: the loader reads them as they are and no one has redrawn a cursor.
"""
import argparse
import io
import os
import re
import zipfile

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.environ.get('SOA_SOURCE', os.path.join(HERE, '..', '..', '_patched'))
TILE = 256
# A screen-sized background is 800 by 600 in 4 x 3 tiles of 256: the right
# 224 and bottom 168 pixels of the 1024 x 768 are black filling the game
# never shows. The catalog holds such a picture cropped to what is seen, and
# --compose pads a redrawn one back out.
SCREEN = (800, 600)

# The folder names, most of them German, in English - what a picture is.
WORDS = {
    'GUI_Bunker': 'the bunker (the base between missions)', 'GUI_Editor': 'the mission editor',
    'GUI_Load': 'the loading screens', 'GUI_Mission': 'the mission screen (the HUD)',
    'GUI_Shared': 'shared by several screens', 'GUI_Start': 'the start menu',
    'Ausruestungspanel': 'equipment panel', 'Backgrounds': 'room backgrounds',
    'ButtonsWelcome': 'the buttons of the welcome screen', 'Controls': 'buttons, arrows, check boxes',
    'Credits': 'the credits', 'Dialogpanel': 'the speech panel of a mission dialogue',
    'Einheiten_Bewaffnen': 'vehicles on the arming screen', 'Einheiten_Reparieren': 'vehicles on the repair screen',
    'Energy': 'the health and energy bars', 'Faces': 'the portraits', 'Fade': 'plain fills for fades',
    'FileDialog': 'the load and save dialog', 'GFXOptions': 'the graphics options', 'gfxoptions': 'the graphics options',
    'Handelspanel': 'the trade panel', 'Hangar': 'the hangar', 'IDWahl': 'the profile choice',
    'Iconsscript': 'icons drawn by script', 'Items': 'the item icons', 'Labor_Produktion': 'the lab, production',
    'Lager': 'the stock', 'Lazarett': 'the infirmary', 'Lazarettpanel': 'the infirmary panel',
    'Loadscreen': 'a loading screen', 'LoadscreenBunker': 'the loading screen of the bunker',
    'Logo': 'the logo', 'MainPanel': 'the main panel of the HUD', 'Menuebackground': 'the menu background',
    'MiniMap': 'the minimap frame', 'Missionfinalpanel': 'the mission complete and failed panels',
    'Missionshortinfo': 'the mission briefing panel', 'MouseCursor': 'the mouse cursors',
    'Multiplayer': 'multiplayer', 'Notizpanel': 'the note panel of the tactic room',
    'Objekte_Liste': 'the object lists', 'Objektinformation': 'the object information panel',
    'Options': 'the options', 'PanelChat': 'the chat panel', 'Panel_Fahrzeug_Bewaffnen': 'arming a vehicle',
    'Panel_Flugzeug_Bewaffnen': 'arming an aircraft', 'Panel_Units_Bewaffnen': 'arming units',
    'PicStory': 'the story pictures', 'Pics': 'pictures', 'Previews': 'previews', 'Previews_Clothes': 'clothing previews',
    'Questionspanel': 'the question box and the loot panel', 'SaveGamePreview': 'the save game preview frame',
    'SelectionPanel': 'the selection panel of the HUD', 'Sky': 'the sky', 'Specialskills': 'the special skills',
    'Taktik': 'the tactic room', 'Uebersichtspanel': 'the overview panel and the room tabs',
    'Units': 'units', 'Vegetations': 'vegetation', 'Videohintergrund': 'the video background',
    'Welcome': 'the welcome screen', 'WelcomeDemo': 'the welcome screen of the demo', 'Werkstatt': 'the workshop (garage)',
    'animation': 'animation frames', 'landscapeselection': 'the landscape choice',
    'Additionals': 'additional objects', 'Animals': 'animals', 'Buildings': 'buildings', 'Characters': 'characters',
    'Dummies': 'dummies', 'Tag': 'by day', 'Nacht': 'by night',
}


def describe(path):
    parts = path.split('/')[1:-1]
    out = []
    for p in parts:
        m = re.match(r'Typ_(\d+)_(Tag|Nacht)$', p)
        if m:
            out.append('variant %s, %s' % (m.group(1), WORDS[m.group(2)]))
        elif re.match(r'(LoadScreen\d+|picture\d+|screen\d+|partei_\d+)$', p):
            out.append(p.lower().replace('partei_', 'party ').replace('loadscreen', 'loading screen ').replace('picture', 'picture ').replace('screen', 'screen '))
        else:
            out.append(WORDS.get(p, p))
    return ' / '.join(out)


def pictures(game=SOURCE):
    """{picture path without extension: {'tiles': {(c, r): member} or None, 'ext': ...}}"""
    with zipfile.ZipFile(os.path.join(game, 'gui.ubn')) as z:
        out = {}
        for n in z.namelist():
            if n.endswith('/'):
                continue
            base, ext = os.path.splitext(n)
            m = re.match(r'(.*)_(\d+)_(\d+)$', base)
            if m and ext.lower() == '.png':
                out.setdefault(m.group(1), {'tiles': {}, 'ext': ext})['tiles'][(int(m.group(2)), int(m.group(3)))] = n
            else:
                out[base] = {'tiles': None, 'ext': ext, 'member': n}
    return out


def joined(z, entry):
    """One picture: the tiles laid out, columns first."""
    if entry['tiles'] is None:
        return Image.open(io.BytesIO(z.read(entry['member'])))
    tiles = entry['tiles']
    cols = max(c for c, r in tiles) + 1
    rows = max(r for c, r in tiles) + 1
    first = Image.open(io.BytesIO(z.read(next(iter(tiles.values()))))).convert('RGBA')
    out = Image.new('RGBA', (cols * first.width, rows * first.height))
    for (c, r), member in tiles.items():
        out.paste(Image.open(io.BytesIO(z.read(member))).convert('RGBA'), (c * first.width, r * first.height))
    return out


def extract(out, game=SOURCE):
    rows = []
    with zipfile.ZipFile(os.path.join(game, 'gui.ubn')) as z:
        for path, entry in sorted(pictures(game).items()):
            rel = path[len('gui/'):]
            if entry['ext'].lower() != '.png':
                rows.append((rel + entry['ext'], '', '', describe(path) + ' (tga, listed only)'))
                continue
            im = joined(z, entry)
            screen = im.size == (4 * TILE, 3 * TILE)
            if screen:
                im = im.crop((0, 0) + SCREEN)
            target = os.path.join(out, 'pictures', *rel.split('/')) + '.png'
            os.makedirs(os.path.dirname(target), exist_ok=True)
            im.save(target)
            tiles = '' if entry['tiles'] is None else '%d x %d tiles' % (max(c for c, r in entry['tiles']) + 1, max(r for c, r in entry['tiles']) + 1)
            rows.append((rel + '.png', '%d x %d' % im.size, tiles + (', a screen' if screen else ''), describe(path)))
    lines = ['# The pictures of the interface', '',
             'Out of `gui.ubn`, the tiles joined; %d pictures. A redrawn picture goes to `new/<path>.png` at a whole' % sum(1 for r in rows if r[1]),
             'multiple of its size (two, three or four times), and `gui_catalog.py --compose` puts it back into the game.',
             'Keep the layout: the game draws each element of a sheet by its rectangle, so a button that moves on the',
             'sheet moves out of its frame in the game. Transparency is taken from the original unless the new picture',
             'brings its own. A screen-sized background (4 x 3 tiles, 1024 x 768 in the archive) is shown on an',
             '800 x 600 screen and its right 224 and bottom 168 pixels are black filling nobody sees: it is here',
             'cropped to 800 x 600, and a redrawn one is a multiple of 800 x 600 - the filling is put back.', '',
             '| picture | size | tiles | what it is |', '|---|---|---|---|']
    for rel, size, tiles, what in rows:
        lines.append('| `%s` | %s | %s | %s |' % (rel, size, tiles, what))
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('%d pictures under %s, index.md beside them' % (sum(1 for r in rows if r[1]), os.path.join(out, 'pictures')))


def fitted(picture, size):
    """The redrawn picture at a whole multiple of the original's size: the
    nearest one, with the picture resized to it (a drawing tool rarely gives
    exactly 4x; 1254 for 256 is 5x, 1448 for 800 is 2x). The aspect has to be
    the original's."""
    ratio = picture.width / size[0]
    if abs(picture.height / size[1] - ratio) > 0.02 * ratio:
        return None
    times = max(1, int(round(ratio)))
    want = (size[0] * times, size[1] * times)
    if picture.size != want:
        picture = picture.resize(want, Image.LANCZOS)
    return picture, times


def with_alpha(picture, original, own):
    """The transparency the game gets. The original's shape is what the
    rectangles of the screen were cut for, so by default the alpha is the
    original's, scaled - and where the redrawn picture is transparent
    itself, that too (the smaller of the two), so nothing black fills a gap
    the drawing left. An opaque original stays opaque whatever the drawing
    says. --own-alpha takes the drawing's alpha as it is."""
    if own:
        return picture
    theirs = original.getchannel('A').resize(picture.size, Image.LANCZOS)
    if theirs.getextrema()[0] == 255:
        picture.putalpha(255)
    else:
        picture.putalpha(ImageChops.darker(theirs, picture.getchannel('A')))
    return picture


def compose(folder, game=SOURCE, own_alpha=False):
    """Every redrawn picture under <folder>/new (or <folder>/new/pictures,
    the catalog's own layout) back into the game as tiles."""
    roots = [os.path.join(folder, 'new', 'pictures'), os.path.join(folder, 'new')]
    done = 0
    with zipfile.ZipFile(os.path.join(game, 'gui.ubn')) as z:
        for path, entry in sorted(pictures(game).items()):
            if entry['ext'].lower() != '.png':
                continue
            rel = path[len('gui/'):]
            src = next((os.path.join(r, *rel.split('/')) + '.png' for r in roots
                        if os.path.exists(os.path.join(r, *rel.split('/')) + '.png')), None)
            if src is None:
                continue
            original = joined(z, entry).convert('RGBA')
            picture = Image.open(src).convert('RGBA')
            screen = original.size == (4 * TILE, 3 * TILE)
            fit = fitted(picture, SCREEN if screen else original.size)
            if fit is None:
                print('   %s is %dx%d, not the shape of the original (%dx%d) - skipped'
                      % (rel, picture.width, picture.height, *(SCREEN if screen else original.size)))
                continue
            picture, times = fit
            if screen:                         # a redrawn screen: black filling round it
                padded = Image.new('RGBA', (original.width * times, original.height * times), (0, 0, 0, 255))
                padded.paste(picture, (0, 0))
                picture = padded
            picture = with_alpha(picture, original, own_alpha)
            if entry['tiles'] is None:
                targets = {(0, 0): entry['member']}
                size = original.size
            else:
                targets = entry['tiles']
                size = (TILE, TILE)
            for (c, r), member in targets.items():
                tile = picture.crop((c * size[0] * times, r * size[1] * times, (c + 1) * size[0] * times, (r + 1) * size[1] * times))
                target = os.path.join(game, *member.split('/'))
                os.makedirs(os.path.dirname(target), exist_ok=True)
                tile.save(target)
            done += 1
            print('   %s at %dx' % (rel, times))
    print('%d pictures written into %s' % (done, os.path.join(game, 'gui')))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default=SOURCE)
    ap.add_argument('--extract', metavar='DIR')
    ap.add_argument('--compose', metavar='DIR')
    ap.add_argument('--own-alpha', action='store_true', help="the drawing's own transparency, not the original's")
    args = ap.parse_args()
    if args.extract:
        extract(args.extract, args.game)
    elif args.compose:
        compose(args.compose, args.game, args.own_alpha)
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
