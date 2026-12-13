# What the game asks of DirectDraw and Direct3D 7

Step 1 of the plan in [browser.md](browser.md#next-less-emulation-between-the-game-and-webgl):
before writing a DirectDraw7/Direct3D7 layer of our own over WebGL, find out how much of the API
the game really uses. The full generated report is
[d3d7-inventory-report.md](d3d7-inventory-report.md).

## How it was counted

[ddraw_inventory.py](tools/web/wine/ddraw_inventory.py) (diagnostic step 20, on top of the step-19
Wine tree) turns every `TRACE` in Wine's ddraw into a counted call. The key is the function and its
message, with pointers printed as `P` and counts, sizes and rectangle coordinates as `#`, so a key
says which method was called with which states, flags and formats. Created surfaces add their caps
and pixel format. Every 60 s the table goes to Wine's debug output. A page hook posts those lines
to the diagnostic server (`diag-server.mjs` in `site-diag`, outside the repository), and
[inventory_report.py](tools/web/wine/inventory_report.py) turns a dump into Markdown, with
Direct3D 7 names for states, vertex formats and flags.

The run: the site's page with `p=csmt-on.bat&overlay=wine-inventory.zip`, start, the main menu,
Load Saved Game, B8_V2 (loading screen, mission start), the camera moved, zoomed and turned.
About 13 minutes, 6,500 frames. The counting is expensive: the mission ran at about 1 frame a
second. The dump is kept as
[inventory/b8_v2-load-and-start.txt.gz](tools/web/wine/inventory/b8_v2-load-and-start.txt.gz).

**Not covered yet:** a fight (explosions, smoke, tracers), the in-game screens (inventory, map,
briefing, trading), saving, the campaign's first mission and its loader thread, multiplayer. Their
states were probably recorded already, because the game builds its state blocks while it loads
(below), but a second run should confirm it.

## The interfaces

| interface | used for |
|---|---|
| `IDirectDraw` (v1) | created first (`DirectDrawCreate`), one surface, then `QueryInterface` to v7 |
| `IDirectDraw7` | display mode (800x600x32, exclusive full screen), capability queries, `CreateSurface` |
| `IDirect3D7` | `CreateDevice` with the HAL device (`IID_IDirect3DHALDevice`, not the T&L one), `CreateVertexBuffer`, `EvictManagedTextures`, the enumerations |
| `IDirect3DDevice7` | all drawing, states, transforms, state blocks, lights, materials, render targets |
| `IDirect3DVertexBuffer7` | `Lock`/`Unlock` and `ProcessVertices` |
| `IDirectDrawSurface` (v1) | the frame: `Flip`, `Blt`, `Lock`/`Unlock`, `GetAttachedSurface` |
| `IDirectDrawSurface7` | textures and their mip levels, `SetColorKey`, `SetPrivateData` |

**Not used at all:** palettes, clippers, `GetDC` (no GDI text: the game draws its text as
textures), `BltFast`, overlays, gamma, execute buffers, viewports and lights of the old
interfaces, `DrawPrimitiveStrided`, `DrawPrimitiveVB` without indices, stages above 0.

88 entry points are called at all (each interface version counted on its own), and about 25 of
them thousands of times, on every frame or nearly. Most of the rest are start-up queries
(`EnumDevices`, `EnumZBufferFormats`, `EnumTextureFormats`, `GetCaps`, `GetDeviceIdentifier`,
`GetFourCCCodes`, `GetAvailableVidMem`, `EnumDisplayModes`): a layer of our own has to answer them
the way Wine does now, so the game picks the same path.

## Calls a frame

Totals over the run (6,505 scenes, the menu included):

| call | total | what it is |
|---|---:|---|
| `ApplyStateBlock` | 985,447 | switching between prepared sets of states |
| `GetTransform` | 561,944 | reading back world, view, projection |
| `SetTexture` (stage 0) | 422,148 | |
| `DrawIndexedPrimitive` (user memory) | 368,336 | |
| `SetTransform` | 196,188 | |
| `MultiplyTransform` (world) | 168,383 | |
| `DrawIndexedPrimitiveVB` | 156,902 | |
| `SetRenderState` | 106,181 | |
| vertex buffer `Lock` + `Unlock` | 94,699 each | |
| `ProcessVertices` | 30,533 | software transform and lighting |
| `SetTextureStageState` | 14,486 | |
| `DrawPrimitive` | 14,073 | |
| surface `Lock` + `Unlock` | 8,520 each | |

In Wine each of these is an emulated x86 function with a lock and state tracking, which is why
Direct3D took about 60 % of the game's thread. Most of them would be a few native instructions:
a state block is a copy of a small struct, a transform is a 4x4 matrix.

## States

**Render states** (38 different values set): `ZENABLE`, `ZWRITEENABLE`, `ZFUNC` (LESSEQUAL,
ALWAYS, LESS), `ALPHABLENDENABLE` with `SRCBLEND`/`DESTBLEND` SRCALPHA/INVSRCALPHA and ONE/ONE
(additive), `ALPHATESTENABLE` with `ALPHAFUNC` GREATER and `ALPHAREF`, `FOGENABLE` with
`FOGVERTEXMODE` EXP2, `FOGDENSITY`, `FOGCOLOR`, `LIGHTING`, `AMBIENT`, `NORMALIZENORMALS`,
`CLIPPING`, `FILLMODE` SOLID, `DITHERENABLE`, `TEXTUREPERSPECTIVE`. Read back with
`GetRenderState`: the z states, `FOGCOLOR`, the alpha states.

**Texture stages:** stage 0 only. Colour: `MODULATE` (texture times diffuse, the default) or
`SELECTARG1` of `DIFFUSE`; alpha: `SELECTARG1` of `TEXTURE` or `MODULATE` with `DIFFUSE`. Filters
linear with linear mip filter. One fixed-function combiner covers all of it.

**State blocks:** 95 recorded with `BeginStateBlock`/`EndStateBlock` while loading, and 2,314
`CreateStateBlock(D3DSBT_ALL)` with as many `DeleteStateBlock`: the game saves the whole state
around some drawing and restores it.

**Transforms:** world, view and projection only. **Lights and materials:** `SetLight` (39),
`LightEnable` (a handful), `SetMaterial` 5,786, `GetMaterial` 4,246.

## Geometry

Vertex formats:

| format | draws | |
|---|---:|---|
| `XYZRHW\|DIFFUSE\|TEX1` | 247k indexed + 474 strips | transformed by the game itself |
| `XYZ\|NORMAL\|TEX1` | 101k indexed + 9k strips | lit by Direct3D |
| `XYZ\|DIFFUSE\|TEX1` | 16k indexed | |
| `XYZRHW\|DIFFUSE\|SPECULAR\|TEX1` | 4k strips | |
| `XYZ\|NORMAL\|DIFFUSE\|TEX2` | 4k indexed | second coordinate set, stage 0 only |
| `XYZRHW\|DIFFUSE\|TEX0`, `XYZ\|DIFFUSE\|TEX0` | lines, a few strips | untextured |
| `XYZ\|NORMAL\|DIFFUSE\|TEX0`, `XYZRHW\|DIFFUSE\|SPECULAR\|TEX2` | a handful | |

Primitives: triangle lists, triangle strips, line lists. Vertex buffers: 1,659 created, locked with
`NOOVERWRITE` or `DISCARDCONTENTS` (dynamic), drawn with `DrawIndexedPrimitiveVB`. About 1 % of
the buffer locks pass flag bits that mean nothing for a vertex buffer (`0x4`, `0x8`, `0x40`), which
looks like an uninitialised variable in the game; Wine ignores them and so must the new layer.
`ProcessVertices` with `TRANSFORM|LIGHT` and `TRANSFORM|LIGHT|CLIP`: software vertex
processing on the CPU, which native code does fast.

## Surfaces

- **Textures:** 32-bit ARGB and XRGB, with full mip chains that the game fills level by level
  (`GetAttachedSurface`, `Lock`). Built in system memory and copied to managed textures with
  full-surface `Blt` (715 of the 862 Blts), or managed directly (`TEXTUREMANAGE`).
- **24-bit RGB** system-memory textures (68): WebGL has no such upload format from a 4-byte
  stride, so these need a conversion.
- One **2400 by 2400** texture (within WebGL 2's limits).
- **Render targets:** 30 textures of 256x256 and one of 128x128 with `3DDEVICE`,
  `SetRenderTarget` 952 times, 474 clears to grey `0x80808080`, with their own 16-bit depth
  buffers. Probably the shadows.
- **Depth:** 16-bit z buffers. `Clear` is z only on almost every frame.
- **The frame:** a flipping primary chain, `Flip(WAIT|NOVSYNC)`.
- **Read back:** 2,227 surface locks are `READONLY`, all while loading (below), almost all of
  them system-memory textures.
- `SetColorKey(DDCKEY_SRCBLT)` on 162 surfaces, but no Blt uses a key and `COLORKEYENABLE` is
  never set.

## Read-backs

A read-back from a surface the GPU drew would cost a WebGL `readPixels` each time, so the
`READONLY` locks were followed up. The diagnostic ddraw also records, for each of them, the
surface and the return address into the game (`lock_readonly` keys). A second run of the same
path, this time in a headless Chrome of its own driven through
[cdp.mjs](tools/web/cdp.mjs) (the browser pane stalls the game when it is hidden), dump
[inventory/b8_v2-readback.txt.gz](tools/web/wine/inventory/b8_v2-readback.txt.gz):

| locks | surface | caller in `soa.exe` |
|---:|---|---|
| 2,225 | system-memory textures and every level of their mip chains (`SYSTEMMEMORY\|TEXTURE\|MIPMAP`, 32 and 24 bits, 1x1 to 256x256) | `0x6353CC`, in `commonCode\DirectX7\Utils\DDUtilities.cpp` |
| 2 | the back buffer, 800x600 | `0x64DAA8`, in `commonCode\DirectX7\TextureRender\DXATextureRender.cpp` |

A run that loaded the other save, M9_V2, before the hidden pane stalled it, also read a 128x128
system-memory `OFFSCREENPLAIN` surface from `0x664C38` (`source\landscape\Y2K_LS_AreaDetails.cpp`),
twice. The files are the source paths the engine's assertions carry, found next to the call sites.

Both runs of B8_V2 count exactly 2,225 locks on textures, all between the menu and the end of the mission
load; in the 2,600 frames of the mission after it there was **not one**. So the game copies its
textures level by level when it loads them, from system memory, which a native layer keeps in
wasm memory anyway: no GPU read-back at all. The only real one is the back buffer, twice a
load, probably a screenshot for a texture; a `readPixels` of 800x600 that often costs nothing
that matters.

## What it means for step 2

The layer is small: one device, one texture stage, a dozen render states, eight vertex formats,
three primitive types, fixed-function lighting with a few lights, vertex fog, 32-bit textures,
a few render targets. That fits one generated shader family (lit or not, fog or not, alpha test
or not, textured or not) and a state cache. Before designing it:

1. A second inventory with a fight and the in-game screens.

The read-backs are settled (above): system memory while loading, and the back buffer twice. How
the layer would plug into Boxedwine is in [d3d7-native-layer.md](d3d7-native-layer.md).
