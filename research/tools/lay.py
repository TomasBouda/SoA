"""The .lay files: where every element of a screen sits, in design units.

    16 B  magic (0x41...)
    u32   version (2; two editor layouts are 1 and have no flag)
    u32   record count
          for each: u32 ordinal, str name, u32 id, u32 flag,
                    float left, float top, float right, float bottom

Strings carry a one-byte length. A record is a rectangle by its edges, not a
size, in the screen's design space - 800 by 600 - which the engine maps onto
the window with x * W / 800 and y * H / 600 (the two constants at 0x7D059C
and 0x7D0598, used in eighty places). A *_MAIN layout places the panels of a
screen; a panel's own layout is relative to its rectangle. See
architecture.md, "A HUD for wide screens".

    python lay.py <archive.ubn> [pattern]      print every layout, or those matching
    python lay.py <file.lay>                    one file
    python lay.py --check <archive.ubn>         read and write every layout back, byte for byte

`load` and `dump` are what the transformer (widescreen_hud.py) is built on.
"""
import io
import struct
import sys
import zipfile

MAGIC_FIRST = 0x41


def _rstr(f):
    n = f.read(1)[0]
    return f.read(n).decode('latin-1')


def _wstr(out, s):
    b = s.encode('latin-1')
    out.append(bytes([len(b)]) + b)


def parse(data):
    """The header and the records of one layout."""
    f = io.BytesIO(data)
    magic = f.read(16)
    if magic[0] != MAGIC_FIRST:
        raise ValueError('not a layout: first byte 0x%02X' % magic[0])
    version, count = struct.unpack('<II', f.read(8))
    rows = []
    for _ in range(count):
        ordinal = struct.unpack('<I', f.read(4))[0]
        name = _rstr(f)
        if version >= 2:
            ident, flag, x, y, w, h = struct.unpack('<IIffff', f.read(24))
        else:                                   # two editor layouts: no flag
            ident, x, y, w, h = struct.unpack('<Iffff', f.read(20))
            flag = None
        rows.append({'ordinal': ordinal, 'name': name, 'id': ident, 'flag': flag,
                     'left': x, 'top': y, 'right': w, 'bottom': h})
    tail = f.read()
    return {'magic': magic, 'version': version, 'rows': rows, 'tail': tail}


def dump(lay):
    out = [lay['magic'], struct.pack('<II', lay['version'], len(lay['rows']))]
    for r in lay['rows']:
        out.append(struct.pack('<I', r['ordinal']))
        _wstr(out, r['name'])
        if lay['version'] >= 2:
            out.append(struct.pack('<IIffff', r['id'], r['flag'], r['left'], r['top'], r['right'], r['bottom']))
        else:
            out.append(struct.pack('<Iffff', r['id'], r['left'], r['top'], r['right'], r['bottom']))
    out.append(lay['tail'])
    return b''.join(out)


def load(path, member=None):
    if path.lower().endswith('.ubn'):
        with zipfile.ZipFile(path) as z:
            return parse(z.read(member))
    with open(path, 'rb') as f:
        return parse(f.read())


def members(archive):
    with zipfile.ZipFile(archive) as z:
        return [n for n in z.namelist() if n.lower().endswith('.lay')]


def show(name, lay):
    print('=== %s (%d records, version %d)' % (name, len(lay['rows']), lay['version']))
    for r in lay['rows']:
        print('  %3d %-62s id %5d flag %s  (%5.1f, %5.1f) - (%5.1f, %5.1f)'
              % (r['ordinal'], r['name'], r['id'], r['flag'], r['left'], r['top'], r['right'], r['bottom']))


def check(archive):
    bad = 0
    names = members(archive)
    with zipfile.ZipFile(archive) as z:
        for n in names:
            data = z.read(n)
            if dump(parse(data)) != data:
                bad += 1
                print('differs:', n)
    print('%d layouts, %d come back different' % (len(names), bad))
    return bad == 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(1)
    if sys.argv[1] == '--check':
        raise SystemExit(0 if check(sys.argv[2]) else 1)
    src = sys.argv[1]
    if src.lower().endswith('.ubn'):
        pattern = sys.argv[2].lower() if len(sys.argv) > 2 else ''
        for n in members(src):
            if pattern in n.lower():
                show(n, load(src, n))
    else:
        show(src, load(src))
