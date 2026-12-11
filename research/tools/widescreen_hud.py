"""A HUD for wide screens: the exe side, and the layouts.

Every screen of the game is designed in an 800 by 600 space that the engine
maps onto the window with x * W / 800 and y * H / 600 - two scales, one per
axis, so on a 16:9 screen every panel is a third wider than it was drawn
and the minimap's compass is an ellipse. This tool gives the exe a design
space of the screen's own aspect, so the two scales are one scale and
nothing is stretched, and re-lays the mission's HUD out for it: the wider
the space, the more of the world is on screen beside the same panels.
1056x600 keeps the HUD at its stock size on a 16:9 screen (1056 is 600 *
16/9 rounded to a multiple of 32, which the mouse code needs; the picture
is stretched by one percent, which no eye sees); 1408x800 or 1920x1080
make it smaller.

The mission is the one screen whose art can follow a wider space. The
others - the start menu, the bunker, the loading screen, the editor - are
tiled and placed by code in 800 by 600 units, so they are centred instead,
at their stock size, with black beside them; how big they are on the
screen therefore follows the design height: with 600 they fill it, the way
a 4:3 monitor would, with 1080 they take a little over half of it.

What the exe patch touches, each explained at its constants below: the two
mapping floats, the sites that mean the design size by the reverse
constants 800.0 and 600.0, the font sizes, the mouse conversion in the
window procedure, the UIContainer constructor (a cave that centres every
screen but the mission's), the panels sized to the whole space, the fade
rectangle, and the frame's clear flags.

    python widescreen_hud.py --exe <soa.exe> --design 1056x600     patch the exe
    python widescreen_hud.py --exe <soa.exe> --default              back to 800x600
    python widescreen_hud.py --layouts <game dir> --design 1056x600  write the re-laid-out .lay files
"""
import argparse
import os
import re
import struct

import capstone

import lay

HERE = os.path.dirname(os.path.abspath(__file__))
UBN = os.path.join(HERE, '..', '..', '_patched', 'data.ubn')
IMAGE_BASE = 0x400000
DESIGN_W, DESIGN_H = 800, 600

# The mapping: x * W * (1/800), y * H * (1/600), inlined in eighty places
# (Y2KMinimap 44, SelectorUI 10, Y2KMission 8, DXFX 4, DXAppMain 4, ...),
# all reading these two floats.
FLOATS = {0x7D059C: 'inv_w', 0x7D0598: 'inv_h'}
# The reverse constants 800.0 (0x7C6DCC) and 600.0 (0x7C6954) have two kinds
# of user: code that means the design space - the cursor's conversion
# (DXAppMain.cpp), the clamps that keep a popup or a hint on the screen
# (UIContainer.cpp, AddHint.cpp, Combo.cpp), the camera's edge scrolling
# (Y2KCamera.cpp), the track list's slide (MissionTrackListPanel.cpp), the
# bitmap font's scale (Y2KApp.cpp) - and code that means its own 4:3 screen
# (the credits, the single player start panel, the loading screen, the
# editor). The constants stay; the first kind is repointed at two floats of
# the design size in the .text padding, the disp32 of a six-byte x87 memory
# instruction.
DESIGN_FLOATS = 0x7B4F80                     # f32 dw, dh, dw-1, dh-1, dw/2, 2/dw, dh/2, 2/dh
REVERSE_W_SITES = [0x629601, 0x6AB5AC, 0x6AB5B9, 0x6B8A6B, 0x6DA3D0]
REVERSE_H_SITES = [0x4E3322, 0x629556, 0x69ACED, 0x6AB5E9, 0x6B8A8D, 0x6DA3C0, 0x6DDF8A, 0x6DE086, 0x6DE890, 0x6DE986]
REVERSE_W, REVERSE_H = 0x7C6DCC, 0x7C6954
# The camera asks whether the cursor is inside the screen, 0..799 by 0..599
# (Y2KCamera.cpp, ten `fcomp` against 799.0 at 0x7D32A0 and 599.0 at
# 0x7D329C): on a wider space the right third of the screen counted as
# outside, so those two go to dw-1 and dh-1 the same way.
EDGE_W_SITES = [0x6DDEA2, 0x6DE1E6, 0x6DE73D, 0x6DE7D1, 0x6DEA11]
EDGE_H_SITES = [0x6DDEC8, 0x6DDFF7, 0x6DE763, 0x6DE7AF, 0x6DE8F9]
EDGE_W, EDGE_H = 0x7D32A0, 0x7D329C
# The screen's centre, 400.0 (0x7D10BC) and 300.0 (0x7D10B4), with their
# inverses 1/400 (0x7D10B8) and 1/300 (0x7D10B0): the terrain pick turns the
# cursor into a ray with (x - 400) / 400 and (300 - y) / 300 (Y2KLandscape.cpp,
# four functions), the selection markers and the hints go the other way
# (SelectorUI.cpp, AddHint.cpp), and the camera asks which half of the screen
# the cursor is in (Y2KCamera.cpp). In a wider space a click landed a third
# further right than the cursor. Those go to dw/2, 2/dw, dh/2, 2/dh; the
# other users of the same constants (a distance in Y2KKIUnit.cpp, a factor in
# a script) mean the numbers and stay.
HALF_W_SITES = [0x6864FA, 0x68694A, 0x686DBB, 0x6872CA, 0x6B8A38, 0x6C9818, 0x6DDF10, 0x6DE00C, 0x6DE818, 0x6DE90E]
INV_HALF_W_SITES = [0x686500, 0x686950, 0x686DC1, 0x6872D0]
HALF_H_SITES = [0x68650A, 0x68695A, 0x686DCB, 0x6872DA, 0x6B8A4C, 0x6C9828, 0x6DE104, 0x6DE1FB, 0x6DE9F9, 0x6DEA22]
INV_HALF_H_SITES = [0x686517, 0x686967, 0x686DD8, 0x6872E7]
HALF_W, INV_HALF_W, HALF_H, INV_HALF_H = 0x7D10BC, 0x7D10B8, 0x7D10B4, 0x7D10B0
# The font sizes: n * min(W/800, H/600), as `mov eax, imm32` multipliers
# 2^40/800 (0x51EB851F) and 2^38/600 (0x1B4E81B5) with the product shifted
# right afterwards (Y2KApp.cpp 0x6DA3E6..0x6DA4C1). The immediate follows
# the opcode.
FONT_W_SITES = [0x6DA3E6, 0x6DA421, 0x6DA44F, 0x6DA480, 0x6DA4AB]
FONT_H_SITES = [0x6DA409, 0x6DA433, 0x6DA461, 0x6DA492, 0x6DA4C1]
FONT_W_SHIFT, FONT_H_SHIFT = 40, 38
# The frame routine clears only the depth buffer (DXAppDirectDraw.cpp
# 0x624BA7, `push 2` = D3DCLEAR_ZBUFFER) - the scene covers the whole window
# every frame, so it never had to. A centred 4:3 screen covers only its
# middle, and what is beside it would be whatever was drawn there last; the
# flags become D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, black beside the screen.
CLEAR_SITE = 0x624BA7


def values(dw, dh):
    return {'inv_w': struct.pack('<f', 1.0 / dw), 'inv_h': struct.pack('<f', 1.0 / dh),
            'w': struct.pack('<f', float(dw)), 'h': struct.pack('<f', float(dh)),
            'font_w': struct.pack('<I', int(round((1 << FONT_W_SHIFT) / dw))),
            'font_h': struct.pack('<I', int(round((1 << FONT_H_SHIFT) / dh)))}


# --- the screens ---------------------------------------------------------------
# Every screen - the start menu, the bunker, the loading screen, the editor,
# the mission - is a UIContainer whose constructor writes its rectangle,
# (0, 0, 800, 600), in place (UIContainer.cpp 0x6AA3E5), and every panel of
# the screen is placed relative to it. The 4:3 screens' art is tiled and
# placed by code in 800 by 600 units and cannot follow a wider space, so
# their containers are centred instead: the two writes become a call into a
# cave that writes ((dw-800)/2, (dh-600)/2, 800, 600), and each 4:3 screen
# sits in the middle of the wide screen at its stock size. The cave tells
# the mission's container apart by the constructor's return address
# (Y2KMission.cpp 0x5E83F8) and gives it (0, 0, dw, dh): the mission's
# panels are placed by LAY_MISSION_MAIN, re-laid out below, and its
# full-space panels - the HUD root and the panel behind it (Y2KMission.cpp),
# the trigger overlay (Trigger.cpp), the container's catch-all
# (UIContainer.cpp) - are sized dw by dh at the `push 600.0; push 800.0;
# SetSize` sites below, and so is the rectangle the render control fades in
# from black and dims behind a dialog (UIRenderControl.cpp). The other
# fifteen SetSize sites of that shape belong to the 4:3 screens and keep
# 800 by 600. (The bunker's rooms are rendered into a texture that is shown
# as an 800 by 600 image, so the bunker stays a 4:3 screen too; its 3D
# base is rendered across the whole window behind it.)
CONTAINER_SITE = 0x6AA3E5                      # mov [esi+0x6c], 800.0; mov [esi+0x70], 600.0
CONTAINER_ORIG = bytes.fromhex('C7466C00004844C7467000001644')
CONTAINER_CAVE = 0x7B4F00                      # .text padding, after the font names and the render cave
FILL_CTOR_RETS = [0x5E83F8]                    # Y2KMission.cpp: at the cave, [esp+0x20] is the constructor's return address
FILL_SITES = [0x5EE803, 0x5EE84A, 0x6AA81D, 0x6AADEC]                       # Y2KMission x2, Trigger, UIContainer
KEEP_SITES = [0x412FA1, 0x4200B1, 0x4283D1, 0x434C6E, 0x439177, 0x445051,   # Bunker*AreaPanel: the rooms
              0x517317,                                                     # Y2KBunker
              0x4F5B74, 0x4F6949, 0x502E97, 0x503C87, 0x5067B7, 0x50C0E3,   # Slider, Start*Panel
              0x5FB7DC, 0x6093CC]                                           # Y2KMissionLoad, Y2KStart
# the rectangle the render control fades and dims, `mov [esp+..], 800.0 / 600.0` (UIRenderControl.cpp)
FADE_SITES = {0x6AC5FA: 'w', 0x6AC60A: 'h'}
# A dragged item follows the cursor by SetPos(mouse - grab) on a child of the
# container (UIContainer.cpp 0x6AAC24 and 0x6AAC34, `fsub [esi+0x12c]` and
# `fsub [esi+0x128]`): the mouse is absolute, the position relative, and in
# a centred container the item rode (dw-800)/2 to the right of the cursor.
# Each fsub becomes a call into a cave that subtracts the container's own
# left or top (+0x64, +0x68) as well.
DRAG_SITES = {0x6AAC24: (bytes.fromhex('D8A62C010000'), 0x68), 0x6AAC34: (bytes.fromhex('D8A628010000'), 0x64)}
DRAG_CAVES = {0x6AAC24: 0x7B4FA0, 0x6AAC34: 0x7B4FB0}


def offset(dw, dh):
    return (dw - DESIGN_W) / 2, (dh - DESIGN_H) / 2


def rect_writes(left, top, width, height):
    """mov dword ptr [esi+field], value for the position (+0x5C), the absolute left/top (+0x64) and the size (+0x6C)."""
    out = b''
    for field, value in ((0x5C, left), (0x60, top), (0x64, left), (0x68, top), (0x6C, width), (0x70, height)):
        out += bytes((0xC7, 0x46, field)) + struct.pack('<f', value)
    return out


def container_cave(dw, dh):
    dx, dy = offset(dw, dh)
    screen = rect_writes(dx, dy, DESIGN_W, DESIGN_H) + bytes.fromhex('C3')
    mission = rect_writes(0, 0, dw, dh) + bytes.fromhex('C3')
    tests = b''
    for i, ret in enumerate(FILL_CTOR_RETS):                                 # cmp dword ptr [esp+0x20], ret; je fill
        rest = (len(FILL_CTOR_RETS) - 1 - i) * 10 + len(screen)
        tests += bytes.fromhex('817C2420') + struct.pack('<I', ret) + bytes((0x74, rest))
    return tests + screen + mission


def call_to(site, cave, length):
    return bytes.fromhex('E8') + struct.pack('<i', cave - (site + 5)) + bytes.fromhex('90') * (length - 5)


def patch_screens(data, dw, dh):
    def put(va, payload):
        data[va - IMAGE_BASE:va - IMAGE_BASE + len(payload)] = payload

    def put_pair(va, w, h):
        off = va - IMAGE_BASE
        assert data[off] == 0x68 and data[off + 5] == 0x68, hex(va)
        data[off + 1:off + 5] = struct.pack('<f', float(h))
        data[off + 6:off + 10] = struct.pack('<f', float(w))
    for va in FILL_SITES:
        put_pair(va, dw, dh)
    for va in KEEP_SITES:
        put_pair(va, DESIGN_W, DESIGN_H)
    for va, key in FADE_SITES.items():
        assert data[va - IMAGE_BASE - 4] == 0xC7, hex(va)
        put(va, struct.pack('<f', float(dw if key == 'w' else dh)))
    stock = (dw, dh) == (DESIGN_W, DESIGN_H)
    cave = container_cave(dw, dh)
    put(CONTAINER_CAVE, bytes(len(cave)) if stock else cave)
    put(CONTAINER_SITE, CONTAINER_ORIG if stock else call_to(CONTAINER_SITE, CONTAINER_CAVE, len(CONTAINER_ORIG)))
    for site, (orig, field) in DRAG_SITES.items():
        cave = orig + bytes((0xD8, 0xA6, field, 0, 0, 0)) + bytes.fromhex('C3')     # fsub [esi+grab]; fsub [esi+field]; ret
        put(DRAG_CAVES[site], bytes(len(cave)) if stock else cave)
        put(site, orig if stock else call_to(site, DRAG_CAVES[site], len(orig)))


# --- the mouse ---------------------------------------------------------------
# The window procedure turns a mouse message's pixels into design units on its
# own, with integers: x * 800 / W as `lea eax,[eax+eax*4]; lea edx,[eax+eax*4];
# shl edx,5` and y * 600 / H as `lea eax,[eax+eax*2]`, two more leas and
# `shl 3` - once per message, eleven times each (DXAppMain.cpp 0x628849..0x628E3F),
# with other instructions between the leas here and there. Each lea is three
# bytes, the same as `imul reg, eax, imm8`, so a chain of leas becomes a chain
# of multiplies by factors of the design size, with the shift left rewritten
# to whatever power of two is left: 1056 is 3 * 11 * 32, 900 is 15 * 15 * 4.
MOUSE_X = [0x628849, 0x62894A, 0x628A4E, 0x628AC3, 0x628B38, 0x628BAD, 0x628C22, 0x628C97, 0x628D0C, 0x628D81, 0x628DF3]
MOUSE_Y = [0x628892, 0x62897B, 0x628A80, 0x628AF5, 0x628B6A, 0x628BDF, 0x628C54, 0x628CC9, 0x628D3E, 0x628DB3, 0x628E25]
REG = {'eax': 0, 'ecx': 1, 'edx': 2}


def split(target, count):
    """target = f1 * ... * f_count * 2^n with every f in 1..127 and n as large as possible, or None."""
    import itertools
    if (target, count) == (DESIGN_W, 2):          # the stock chains, so --default restores the stock bytes
        return (5, 5), 5
    if (target, count) == (DESIGN_H, 3):
        return (3, 5, 5), 3
    for n in range(12, -1, -1):
        if target % (1 << n):
            continue
        rest = target >> n
        for fs in itertools.product(range(1, 128), repeat=count - 1):
            prod = 1
            for f in fs:
                prod *= f
            if rest % prod == 0 and rest // prod <= 127:
                return fs + (rest // prod,), n
    return None


def patch_mouse(data, dw, dh):
    cs = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    stock = (dw, dh) == (DESIGN_W, DESIGN_H)
    for sites, target, count in ((MOUSE_X, dw, 2), (MOUSE_Y, dh, 3)):
        parts = split(target, count)
        if parts is None:
            raise SystemExit('%d cannot be reached by the mouse code' % target)
        factors, shift = parts
        for first in sites:
            code = bytes(data[first - IMAGE_BASE:first - IMAGE_BASE + 0x30])
            found = []
            for ins in cs.disasm(code, first):
                is_lea = ins.mnemonic == 'lea' and re.match(r'e\wx, \[eax \+ eax\*\d\]$', ins.op_str)
                is_imul = ins.mnemonic == 'imul' and re.match(r'e\wx, eax, ', ins.op_str)
                if is_lea or is_imul:
                    assert ins.size == 3, hex(ins.address)
                    found.append(ins)
                elif ins.mnemonic == 'shl':
                    assert len(found) == count, (hex(first), [(i.mnemonic, i.op_str) for i in found])
                    for lea, factor in zip(found, factors):
                        reg = lea.op_str.split(',')[0]
                        off = lea.address - IMAGE_BASE
                        if stock:      # lea reg, [eax + eax*(factor-1)]
                            data[off:off + 3] = bytes((0x8D, 0x04 | (REG[reg] << 3), {3: 0x40, 5: 0x80}[factor]))
                        else:          # imul reg, eax, factor
                            data[off:off + 3] = bytes((0x6B, 0xC0 | (REG[reg] << 3), factor))
                    data[ins.address - IMAGE_BASE + 2] = shift
                    break
            else:
                raise SystemExit('no shift after %X' % first)


def patch_exe(path, dw, dh):
    data = bytearray(open(path, 'rb').read())
    want = values(dw, dh)
    stock = (dw, dh) == (DESIGN_W, DESIGN_H)
    patch_mouse(data, dw, dh)
    patch_screens(data, dw, dh)
    for va, key in FLOATS.items():
        off = va - IMAGE_BASE
        data[off:off + 4] = want[key]
    for va, value in ((REVERSE_W, DESIGN_W), (REVERSE_H, DESIGN_H)):      # the constants themselves stay stock
        data[va - IMAGE_BASE:va - IMAGE_BASE + 4] = struct.pack('<f', float(value))
    off = DESIGN_FLOATS - IMAGE_BASE
    block = want['w'] + want['h'] + struct.pack('<6f', dw - 1, dh - 1, dw / 2, 2 / dw, dh / 2, 2 / dh)
    data[off:off + len(block)] = bytes(len(block)) if stock else block
    for sites, const, at in ((REVERSE_W_SITES, REVERSE_W, DESIGN_FLOATS), (REVERSE_H_SITES, REVERSE_H, DESIGN_FLOATS + 4),
                             (EDGE_W_SITES, EDGE_W, DESIGN_FLOATS + 8), (EDGE_H_SITES, EDGE_H, DESIGN_FLOATS + 12),
                             (HALF_W_SITES, HALF_W, DESIGN_FLOATS + 16), (INV_HALF_W_SITES, INV_HALF_W, DESIGN_FLOATS + 20),
                             (HALF_H_SITES, HALF_H, DESIGN_FLOATS + 24), (INV_HALF_H_SITES, INV_HALF_H, DESIGN_FLOATS + 28)):
        for va in sites:
            off = va - IMAGE_BASE + 2
            assert struct.unpack_from('<I', data, off)[0] in (const, at), hex(va)
            data[off:off + 4] = struct.pack('<I', const if stock else at)
    for sites, key in ((FONT_W_SITES, 'font_w'), (FONT_H_SITES, 'font_h')):
        for va in sites:
            off = va - IMAGE_BASE + 1
            assert data[off - 1] == 0xB8, hex(va)
            data[off:off + 4] = want[key]
    assert data[CLEAR_SITE - IMAGE_BASE] == 0x6A
    data[CLEAR_SITE - IMAGE_BASE + 1] = 2 if stock else 3
    open(path, 'wb').write(data)


def design_of(path):
    data = open(path, 'rb').read()
    inv_w = struct.unpack('<f', data[0x7D059C - IMAGE_BASE:0x7D059C - IMAGE_BASE + 4])[0]
    inv_h = struct.unpack('<f', data[0x7D0598 - IMAGE_BASE:0x7D0598 - IMAGE_BASE + 4])[0]
    # the float32 the exe would hold for the width, not a rounded print of it
    return struct.unpack('<f', struct.pack('<f', 1 / inv_w))[0], struct.unpack('<f', struct.pack('<f', 1 / inv_h))[0]


# --- the layouts -----------------------------------------------------------
# LAY_MISSION_MAIN.lay places the mission's panels by absolute rectangles
# (a panel's own layout is relative to it and moves along). A rectangle
# keeps its size. One at an edge keeps its distance to that edge - the left
# column stays left, the unit bar at the bottom, the mission's name at the
# right; any other moves by the growth of the space times where its centre
# was, so the dialogs keep their place in the picture. A rectangle that
# spans the space (the movie stripes, the quick selection bar) is stretched
# with it. Every other layout is relative to a rectangle this one places, or
# belongs to a centred 4:3 screen, and needs no change.

EDGE = 16     # a rectangle this close to an edge is anchored to it


def anchor(lo, hi, size, new_size):
    if hi - lo >= size * 0.9:
        return lo * new_size / size, hi * new_size / size
    if lo <= EDGE:
        return lo, hi
    if hi >= size - EDGE:
        return lo + new_size - size, hi + new_size - size
    d = (new_size - size) * ((lo + hi) / 2) / size
    return lo + d, hi + d


def relayout(rows, dw, dh):
    out = []
    for r in rows:
        r = dict(r)
        r['left'], r['right'] = anchor(r['left'], r['right'], DESIGN_W, dw)
        r['top'], r['bottom'] = anchor(r['top'], r['bottom'], DESIGN_H, dh)
        out.append(r)
    return out


ROOTS = {'LAY_MISSION_MAIN': relayout}


def roots():
    out = []
    for member in lay.members(UBN):
        base = os.path.basename(member)
        stem = base[:base.rfind('.')].upper()
        if stem in ROOTS:
            out.append((member, ROOTS[stem]))
    return out


def write_layouts(out_dir, dw, dh):
    """The re-laid-out layouts as loose files under <game dir>\\Data\\GUIData\\Layouts, which override the archive."""
    for member, arrange in roots():
        l = lay.load(UBN, member)
        l['rows'] = arrange(l['rows'], dw, dh)
        target = os.path.join(out_dir, 'Data', *member.split('/')[1:])
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, 'wb').write(lay.dump(l))
        print('wrote', target)


# --- the launcher's table --------------------------------------------------------
# The launcher cannot run this script, so it carries the outcome: for each
# aspect of screen and each HUD size, the bytes of every site this patch
# writes and the re-laid-out layout, generated into WidescreenData.cs. The
# sites are the union of what any variant changes against the exe as
# shipped, so one table of offsets serves them all, and the stock bytes of
# the same sites are what the launcher writes to turn the HUD back off.
# The heights are the HUD sizes offered; the width of a variant is the
# height times the aspect, at the nearest number the mouse code can reach.
ASPECTS = [('4:3', 4 / 3), ('5:4', 5 / 4), ('3:2', 3 / 2), ('16:10', 16 / 10), ('16:9', 16 / 9),
           ('21:9', 2.38), ('32:9', 32 / 9)]
HEIGHTS = [600, 720, 900, 1080]
STOCK_EXE = os.path.join(HERE, '..', '..', '_patched', 'soa.exe.orig')


def width_for(ratio, dh):
    want = dh * ratio
    for d in range(0, 40):
        for dw in (int(round(want)) + d, int(round(want)) - d):
            if split(dw, 2) is not None:
                return dw
    raise SystemExit('no reachable width near %g' % want)


def variants():
    out = []
    for aspect, ratio in ASPECTS:
        for dh in HEIGHTS:
            dw = width_for(ratio, dh)
            if dw < DESIGN_W or (dw, dh) == (DESIGN_W, DESIGN_H):     # narrower than the 4:3 screens, or the stock space
                continue
            out.append((aspect, dw, dh))
    return out


def patched_copy(stock, dw, dh):
    import tempfile
    work = os.path.join(tempfile.gettempdir(), 'soa-widescreen.exe')
    open(work, 'wb').write(stock)
    patch_exe(work, dw, dh)
    data = open(work, 'rb').read()
    os.remove(work)
    return data


def sites_of(stock, data, gap=8):
    """(offset, length) runs where data differs from stock, runs closer than gap merged."""
    runs = []
    i = 0
    while i < len(stock):
        if stock[i] != data[i]:
            j = i + 1
            while j < len(stock) and any(stock[k] != data[k] for k in range(j, min(j + gap, len(stock)))):
                j += 1
            runs.append((i, j - i))
            i = j
        else:
            i += 1
    return runs


def write_variants(path):
    import base64
    stock = open(STOCK_EXE, 'rb').read()
    table = []
    covered = bytearray(len(stock))
    for aspect, dw, dh in variants():
        data = patched_copy(stock, dw, dh)
        for off, n in sites_of(stock, data):
            covered[off:off + n] = bytes((1,)) * n
        l = lay.load(UBN, [m for m, _ in roots()][0])
        l['rows'] = relayout(l['rows'], dw, dh)
        table.append((aspect, dw, dh, data, base64.b64encode(lay.dump(l)).decode('ascii')))
    sites = sites_of(bytes(covered), bytes(len(covered)), gap=1)    # the union, as runs of covered bytes
    lines = ['// Generated by widescreen_hud.py --variants: the sites of the wide screen HUD patch,',
             '// their bytes as shipped, and the bytes and the mission layout of each variant.',
             '// Do not edit by hand.',
             'internal static class WidescreenData',
             '{',
             '    /// File offsets and lengths of the sites every variant writes, in order.',
             '    public static readonly int[] Offsets = { %s };' % ', '.join('0x%X' % o for o, n in sites),
             '    public static readonly int[] Lengths = { %s };' % ', '.join(str(n) for o, n in sites),
             '    /// The sites as shipped, concatenated.',
             '    public const string Stock = "%s";' % b''.join(stock[o:o + n] for o, n in sites).hex().upper(),
             '    public static readonly HudVariant[] Variants =',
             '    {']
    for aspect, dw, dh, data, layout in table:
        lines.append('        new HudVariant("%s", %d, %d, "%s",' % (aspect, dw, dh, b''.join(data[o:o + n] for o, n in sites).hex().upper()))
        lines.append('            "%s"),' % layout)
    lines += ['    };', '}', '']
    open(path, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(lines))
    return len(table), len(sites), sum(n for o, n in sites)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--exe')
    ap.add_argument('--design', default='800x600', help='WxH of the design space')
    ap.add_argument('--default', action='store_true', help='back to 800x600')
    ap.add_argument('--layouts', metavar='DIR', help='write the re-laid-out layouts under DIR (the game folder)')
    ap.add_argument('--variants', metavar='CS', help="write the launcher's table (WidescreenData.cs)")
    args = ap.parse_args()
    dw, dh = (DESIGN_W, DESIGN_H) if args.default else [int(v) for v in args.design.lower().split('x')]
    if args.exe:
        print('was %.2f x %.2f' % design_of(args.exe))
        patch_exe(args.exe, dw, dh)
        print('now %.2f x %.2f' % design_of(args.exe))
    if args.layouts:
        write_layouts(args.layouts, dw, dh)
    if args.variants:
        print('%d variants, %d sites, %d bytes each -> %s' % (write_variants(args.variants) + (args.variants,)))


if __name__ == '__main__':
    main()
