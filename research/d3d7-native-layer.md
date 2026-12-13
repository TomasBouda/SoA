# A native DirectDraw 7 / Direct3D 7 layer for the browser: how it would plug in

Step 2 of the plan in [browser.md](browser.md#next-less-emulation-between-the-game-and-webgl).
[d3d7-inventory.md](d3d7-inventory.md) says what the layer has to do. This note is about where it
would live and how the game would reach it, read from Boxedwine `master` at `0fa70a8`
(`F:\Root\Build\Boxedwine`). The skeleton of step 1 runs; see [Status](#status).

## How Boxedwine hands OpenGL to the host today

**The guest side is a stub library.** The `libGL.so` in the Linux file system is
`tools/fs_passthrough/opengl/gl.c`: every GL function is an `int $0x99` followed by a 32-bit function number, nothing else. The
stub runs on the application's own call frame, so the engine reads the arguments straight from
the guest stack and writes the result to `EAX`.

**The CPU decodes `int 0x99` as an instruction of its own.** `DecodeIntIb` in
`source/emulation/cpu/decoder.cpp` reads the number after it as part of the instruction (`Int99`;
`0x9A` is Vulkan the same way, `0x9B` X11 with the number on the stack). The wasm JIT compiles it
to a direct call of `wasmHelper_int99` (`jitWasmCodeGen.cpp`), which calls `callOpenGL` and moves
`EIP` past the instruction: one helper call per GL function, no interpreter.

**The engine looks the number up in a table.** `callOpenGL` (`source/opengl/glcommon.cpp`) sets
`marshalIndex`, checks that the calling thread has a WebGL context of its own (or forwards the
call to the main thread) and calls `int99Callback[index](cpu)`. Each callback reads its arguments
with `ARG1`... (`cpu->peek32(n)`, `glcommon.h`). Guest pointers become host pointers with
`getLinearRamPtr` / `getRamPtr` (`glMarshal.h`) when the range is contiguous, or are copied.

**Every guest thread that draws has its own WebGL 2 context** on an `OffscreenCanvas`
(`createWebGLContextForTarget`, `source/opengl/sdl/sdlgl.cpp`; no antialiasing, no alpha, stencil
on). `glXSwapBuffers` (`gl_common_XSwapBuffers`) finds the X drawable and calls `glSwapBuffers`,
which ends in `boxedwinePresentCurrentWebGLFrame`: `transferToImageBitmap` on the worker, posted
to the page's `boxedwinePresentFrame`, drawn into the visible canvas.

**Wine finds the WebGL DLLs by a file-system link.** For the web build `startupArgs.cpp` adds
`WINEDLLOVERRIDES=ddraw,d3d9,d3d8,dxgi,wined3d,...=n,b` and links each DLL of
`drive_c/webgl` into `system32`. That folder is what `overlay=wine.zip` replaces. A different
`ddraw.dll` in the overlay is therefore all it takes for the game to load it; the engine needs no
change to load the DLL.

## The proposal

The same pattern as `libGL.so`, one level higher: a `ddraw.dll` of stubs on the Windows side,
and DirectDraw 7 and Direct3D 7 implemented in the engine, in C++ compiled to wasm, drawing with
WebGL 2.

**The guest DLL** (i686 MinGW, built like the WineD3D DLLs) exports `DirectDrawCreate`,
`DirectDrawCreateEx` and `DirectDrawEnumerateExA`. A COM object is a small block in guest memory:
the vtable pointer and the engine's handle. Every vtable entry is a stub, `int $0x99`, the
function number, `ret $n` (the COM methods are stdcall, so the stub pops its arguments). The
vtables can be generated from Wine's `ddraw.h`, every method included: the ones the game does not
call return `DDERR_UNSUPPORTED` and log, so a surprise is visible instead of a crash.

**The engine side** gets its own range of `int 0x99` numbers above `GL_FUNC_COUNT`, a module of
its own (`source/d3d7/`) and:

- the objects: ddraw, surfaces (with their attachment chains and the four interface versions
  the game uses), the device, vertex buffers, state blocks;
- a device state struct (render states, stage 0, transforms, material, lights, viewport), so
  `ApplyStateBlock`, `GetTransform` and `MultiplyTransform` are copies and matrix products;
- one family of GLSL ES 3.0 shaders, chosen by vertex format class (pre-transformed or not,
  normal, diffuse, specular, texture coordinates), lighting, vertex fog, alpha test and the stage-0
  combination; compiled once each and cached;
- `ProcessVertices` (transform, lighting, clipping) on the CPU in native code;
- textures as WebGL textures with the surface memory kept in guest memory, so `Lock` returns a
  guest pointer without a copy and `Unlock`/`Blt` mark what to upload;
- render targets as framebuffer objects, the two back-buffer read-backs as `readPixels`;
- present: `Flip` uses the swap path GLX uses, with the X window Wine keeps as a window property
  of the game's `HWND` (`whole_window_prop`, `dlls/winex11.drv/window.c`).

## Questions to settle in a prototype

1. **Guest memory for surfaces and buffers.** The engine has to hand the game pointers it can
   write to. Either the stub DLL allocates (`HeapAlloc`) and passes the block to the engine, or
   the engine maps pages into the process the way its `mmap` does. The first is simpler; the second
   keeps the DLL thinner.
2. **Which thread draws.** With `soa-csmt.exe` the mission loader runs on a thread of its own and
   creates and fills textures while the main thread draws the loading screen. The engine has to
   do all GL work on the drawing thread: textures are created and uploaded when first bound, not
   when the loader makes them. Then the "one context per thread" problem of the CSMT notes does
   not come back.
3. **Direct3D 7's own conventions in a WebGL shader:** depth 0 to 1 against GL's -1 to 1 (no clip
   control in WebGL 2, so in the shader), the half-pixel offset of pre-transformed vertices,
   `XYZRHW` with perspective-correct texturing, BGRA vertex colours, fog from the specular
   alpha for pre-transformed vertices, the lighting model and its material sources.
4. **The start-up queries** (`EnumDevices`, `GetCaps`, the format enumerations) must give answers
   that make the game choose the path it takes on Wine today: the HAL device, 32-bit textures,
   a 16-bit z buffer.
5. **The cost of a call.** One `int 0x99` is one helper call from compiled code. In the counted
   run there were about 500 calls a frame on average (3.4 million over 6,505 frames), so even at a
   microsecond each it is about half a millisecond a frame, against the 60 % of the game's thread
   that ddraw and WineD3D take now.

## Order of work

1. The stub DLL and an engine skeleton: create, cooperative level, display mode, the primary
   chain, `Flip` presenting a cleared frame. A test program shows a colour (done), then the
   game gets through its Direct3D start-up into its drawing loop (done).
2. Textures, `Lock`/`Unlock`/`Blt`, pre-transformed `DrawIndexedPrimitive`, alpha blending: the
   menu, which draws only pre-transformed geometry (done).
3. Transforms, lighting, fog, vertex buffers, `ProcessVertices`, state blocks, render targets: the
   mission (done).
4. Against the current build, alternating in the same hour as in the CSMT notes: frames a second
   in the menu and at the B8_V2 start, and a screenshot comparison of the same view. (done)

Wine's ddraw stays available: the overlay decides which `ddraw.dll` the page loads, so a page can
switch between the two with one URL parameter.

**Not chosen:** keeping Wine's ddraw and replacing only WineD3D below it. Most of the calls the
game makes (state blocks, transforms, reference counting) are ddraw's own work in emulated x86, so
that would leave much of the cost where it is.

## Status

**Step 1, the skeleton, works with a test program** (2026-12-12). `d3d7test.exe` makes a
full-screen flipping chain through the native `ddraw.dll`, fills the back buffer with a colour
that changes every second and a white square that moves along the top edge, and flips 600 times.
In headless Chrome it ran at 47 frames a second (the program sleeps 15 ms a frame), the square
stays at the top (the picture is the right way up), and the reference counts came back to 0.

![d3d7test in the browser](tools/web/d3d7/skeleton.png)

What exists:

- [tools/web/d3d7/gen_stubs.py](tools/web/d3d7/gen_stubs.py) reads Wine's `ddraw.h` and `d3d.h`
  and writes the guest stubs (`guest/stubs.S`, 211 stubs for 7 interfaces and the engine's own
  functions) and the engine's method table (`source/d3d7/d3d7_methods.h`).
- [tools/web/d3d7/guest](tools/web/d3d7/guest): `guest.c` (the exports, IIDs as numbers, the X
  window of an HWND, `VirtualAlloc` when the engine asks for memory), the test program, and
  `build.sh` for the `winebuild` container.
- Boxedwine branch `soa/d3d7-native` (worktree `F:\Root\Build\Boxedwine-d3d7`, on `47b0128`,
  the engine the site ships): `source/d3d7/d3d7.cpp` and an eight-line hook at the top of
  `callOpenGL`. Implemented: `DirectDrawCreate(Ex)`, `QueryInterface`/`AddRef`/`Release`,
  `SetCooperativeLevel`, `SetDisplayMode`, `CreateSurface` for the primary chain,
  `GetAttachedSurface`, `GetSurfaceDesc`, colour-fill `Blt` and `Flip`. Every other method
  returns `E_NOTIMPL` and is named once in the log.

How it was run:

    bash guest/build.sh <out>                       # in the winebuild container
    py tools/web/d3d7/make_overlay.py <out> <site>/d3d7.zip
    # engine: tools/web/boxedwine/build.sh on the soa/d3d7-native worktree
    soa.html?app=soa&p=/home/username/.wine/drive_c/d3d7/d3d7test.exe&overlay=d3d7.zip&resolution=800x600&storage=memory&sound=false

The test program sits in its own folder: the game's folder is the mounted `soa.zip`, which
hides files the overlay puts there.

Learned on the way: the engine makes the WebGL context on the game's thread the way
`glXMakeCurrent` does (`glCreateWindow`, `glCreateContext`, `glMakeCurrent` of `KOpenGL`, then
`thread->currentContext`), and `glSwapBuffers` presents it; no change to the GL code was needed.
The guest memory pool never reuses freed blocks yet, and only one thread may draw.

**Step 1b: the game reaches its drawing loop** (2026-12-12). With `p=csmt-off.bat` (soa.exe,
which loads missions on its main thread) and the overlay, the game checks the DirectX version
(`DirectDrawCreate`, `IDirectDraw2`, `IDirectDrawSurface3/4`), creates its `IDirectDraw7`, picks
the HAL device with an attached z-buffer as it does on Wine, loads for about half a minute and
then calls `DrawPrimitive` and `DrawIndexedPrimitive` while flipping at 32 frames a second. The
picture stays black: drawing is step 2. No other method was missing on the way.

Added for it:

- `gen_stubs.py`: the version 2 and 4 DirectDraw and version 3 and 4 surface interfaces (12
  interfaces, 349 stubs) and `guest/ifaces.h`, the interface numbers for `guest.c`.
- `guest.c`: the descriptions and enumerations in C with the MinGW structures (`GetCaps`,
  `EnumDisplayModes`, `GetDeviceIdentifier`, `GetAvailableVidMem`, `EnumDevices` with Wine's
  device names and order, `EnumZBufferFormats`, `EnumTextureFormats`, the device caps,
  `CreateDevice`).
- The engine: one handler per family for all DirectDraw and surface versions; flip and mip
  chains, z-buffers as render buffers attached to a render target's framebuffer, guest memory
  for `Lock` (reused when freed), colour keys, private data, colour fills and copies in guest
  memory; the device state (render and texture stage states, transforms, viewport, material,
  lights, textures) with state blocks recorded and applied as Wine's ddraw does, `Clear`; vertex
  buffers with guest memory. Draws, `ProcessVertices`, read-backs of drawn surfaces and copies
  to or from them are logged once and do nothing yet.

An engine build takes a minute and a half when only `source/d3d7` changes.

**Step 2: the menus are drawn** (2026-12-12). The welcome ring, the options screen and the
profile choice look as they do on Wine ([menu.png](tools/web/d3d7/menu.png),
[options.png](tools/web/d3d7/options.png)); no method was reported missing on the way.

- **Where pixels live.** A surface has guest memory (given out by `Lock`) and, once Direct3D uses
  it, a WebGL texture. Two flags say which is newer: `Lock` without `READONLY` and copies in
  memory mark the memory, draws, clears and GPU copies mark the texture. The other side catches up
  when it is next needed: an upload converts the pixel format to RGBA8 (the colour key becomes
  alpha 0 when keying is on), a read-back does `glReadPixels` and converts back. Mip levels upload
  into the levels of their top surface's texture.
- **`Flip`** swaps the contents of the flip chain as Direct3D does, so the back buffer then holds
  the frame before last, and shows the new front buffer.
- **`Blt`** onto a surface Direct3D draws into is a textured quad on the GPU (stretched, keyed
  with a discard); between memory surfaces it stays a copy in memory.
- **Drawing** is one shader for the whole fixed-function pipeline, driven by uniforms:
  pre-transformed vertices at Direct3D's pixel centres, or world-view-projection with up to eight
  lights (directional, point, spot; material sources from the vertex colours), vertex and table
  fog, two texture stages with all DirectX 7 operations (a texture argument without a texture
  falls back to the current colour as in Wine), alpha test, colour key. Depth, blending, culling
  (Direct3D's winding is GL's mirrored, so `CW` culls GL's front faces) and the depth bias are GL
  state. Uniforms and GL state are set again only after the device state changed; textures are
  checked on every draw. Vertices are copied from guest memory into a stream buffer for each draw;
  vertex buffers upload when they were locked since.

The same headless Chrome runs the menu at 32 frames a second with either `ddraw.dll`, so the menu
is bound by the game's own emulated work, not by drawing; the comparison that matters is the
mission (step 3). Still missing: `ProcessVertices` (the mission's terrain goes through it),
stencil, texture transforms and texture coordinate generation, copies within one surface, keys
given with a `Blt` call, and reading back the depth buffer.

**Step 3: the mission is drawn, three and a half times as fast** (2026-12-12). The B8_V2 save,
loaded from the menu, shows the same picture as on Wine ([mission.png](tools/web/d3d7/mission.png)
after a move order, [mission-wine.png](tools/web/d3d7/mission-wine.png) on Wine at the same start),
and selecting a soldier and ordering a move works. No method was reported missing on the way.

| Same headless Chrome, B8_V2 start | Frames a second |
| --- | --- |
| Wine's ddraw and WineD3D (`csmt-on.bat`, `wine.zip`, as the site runs) | 5–9, about 7 |
| Native layer, first working version | 7–9, about 7.3 |
| Native layer with the GL state cache | 23–28, about 25.5 |

- **`ProcessVertices`** runs in the engine: world, view and projection, the viewport mapping to
  screen coordinates with `1/w`, lighting as Wine does it for an `IDirectDraw7` device (material
  sources, specular only with `SPECULARENABLE`), the vertex fog factor in the specular alpha, and
  normals and texture coordinates copied. Like Wine it does not clip. The game sends about 5,200
  vertices a frame through it, which costs 0.4 ms.
- **Normals** are transformed with the inverse transpose of the world-view matrix and normalised
  only with `NORMALIZENORMALS`, as in Wine.
- **The GL state cache.** A mission frame makes about 3,650 calls into the layer and 405 draws.
  Every GL call leaves wasm for WebGL, and on the game's thread it is handed to the browser's main
  thread, so the first version spent 137 ms a frame. The draw path now goes through a cache of the
  GL state (capabilities, depth, blending, culling, viewport, program, framebuffer, texture units,
  buffers, vertex attributes) and of the program's uniforms, and calls GL only for what changed;
  the framebuffer is checked only when its attachments change. Blits, clears, flips and read-backs
  call GL directly and reset the cache. A frame now takes 39 ms.
- The layer logs a line every 200 flips: frames a second, the time of a frame and of
  `ProcessVertices` in it, calls, draws and processed vertices a frame.

The menu still runs at 32 frames a second with either `ddraw.dll`. Loading the mission takes about
five minutes either way: the game's own emulated work. Still missing: stencil, texture transforms
and texture coordinate generation, copies within one surface, keys given with a `Blt` call, and
reading back the depth buffer; the mission did not ask for any of them at this start.

**Step 4: measured against the current build** (2026-12-12, afternoon). One headless Chrome,
alternating the two `ddraw.dll`s, each run a fresh page load through the main menu: the Wine path
as the site runs it (`csmt-on.bat`, `wine.zip`) and the native layer (`csmt-off.bat`, `d3d7.zip`).
Eight runs in this order: native fight, Wine fight, native B8_V2, Wine B8_V2, native fight, Wine
B8_V2, native B8_V2, Wine fight. Frames a second are the page's counter, sampled every 5 s.

| Frames a second | Wine | Native layer | Native / Wine |
| --- | --- | --- | --- |
| Main menu (all eight runs) | 31–33 | 31–33 | 1 |
| B8_V2 start, 60 s | 14.2, 14.2 | 37.1, 35.8 | 2.5 |
| M34Test, the squad walking to the village (two orders) | 6.8 and 5.4; 6.1 and 5.1 | 26.5 and 24.2; 38.4 and 42.4 | 4–8 |
| M34Test, the fight (first 50 s of it) | 4.9 (lowest 4); 3.9 (lowest 3) | 16.6 (lowest 9); 35.6 (lowest 29) | 3.4–9 |

- **The fight** is the M34Test save with a scripted course: centre on the squad, select it with a
  box, two move orders up the road, a third into the village, where some ten soldiers and two
  vehicles attack and the mission fails a minute later. Both paths play it the same way
  ([fight.png](tools/web/d3d7/fight.png) native, [fight-wine.png](tools/web/d3d7/fight-wine.png)
  Wine, the same moment). There the game makes about 7,000 calls and 810 draws a frame into the
  native layer, and `ProcessVertices` handles 7,000 vertices in 0.5 ms.
- **The first native fight run was half as fast as the second**, and in the morning (step 3) both
  paths were slower at B8_V2 (25.5 and 7). Something else on the machine changes the numbers from
  hour to hour; within one pair of adjacent runs the native layer was always ahead by the factors
  above.
- **The picture.** The B8_V2 start differs between the two paths as much as between two runs of
  the same path: 0.26–0.29 against 0.23–0.26 mean difference per channel, 0.35–0.39 % of the
  pixels off by more than 24, all in the animated minimap rings, the cursor and the walking units
  ([b8-diff.png](tools/web/d3d7/b8-diff.png), the difference eight times brighter).
- **Loading** takes as long either way (227–247 s from the click on the save to the mission), and
  the menu stays at 32: both are the game's own emulated work.
- **The heap** at the B8_V2 start: 1482 MB native, 1584 MB on Wine (one run each); after the
  fight 1772 and 1774 MB.

**What the site would need to switch.**

1. The engine of the `soa/d3d7-native` branch. The layer only answers calls made through its own
   `ddraw.dll`, so the same engine still runs the Wine path.
2. `overlay=d3d7.zip` instead of `wine.zip`. The site's launcher (`csmt-on.bat`, the loader on its
   own thread) can stay: the layer now takes the loader thread's calls too (below), so the loading
   screen is no longer black.
3. The gaps nothing has asked for yet: stencil, texture transforms and coordinate generation,
   copies within one surface, keys given with a `Blt` call, reading back the depth buffer.

Not measured: a whole mission, a second mission or a reload in one session, the full-screen
in-game screens, another browser, a page with a visible GPU-backed canvas rather than headless
Chrome.

**The loader thread** (2026-12-12). SoA loads a mission on a thread of its own while the main
thread draws the loading screen; the WebGL context belongs to the main thread and other threads
cannot use it. Started with `csmt-on.bat` (`soa-csmt.exe`, the loader on its own thread), the
loader makes thousands of calls into the layer: creating and locking surfaces and vertex buffers,
state blocks, transforms, which need no GL, and at the end of the load `SetRenderTarget`, `Clear`,
draws and read-backs, which do. At that point the main thread waits for the loader in the kernel,
so it does not come into the layer.

- **GL work goes to the GL thread.** The parts that need GL (draws, clears, GPU blits, flips,
  read-backs) are handed to the thread that owns the context, and the caller waits for them with
  the layer unlocked; everything else runs on the calling thread as before. The GL thread runs
  the work at its next call into the layer.
- **Also while it waits in the kernel.** The layer wakes the condition the GL thread is blocked on
  (`KThread::waitingCond`); `BoxedWineCondition::wait` and `waitWithTimeout`
  (`source/util/synchronization.cpp`) run the waiting work with the condition unlocked and return
  as from a spurious wakeup, so the caller checks its condition again. A first try that woke every
  2 ms to look for work lost wakeups and hung the start.
- If the GL thread still does not come within two seconds (busy in the game's own code), the
  caller falls back to guest memory: colour fills and clears into memory (the z-buffer is cleared
  when its target is next bound), blits as memory copies, read-backs skipped, draws dropped, each
  logged. It did not happen in these runs. Skipping the draws alone was not enough: the game then
  stops with its own error `0x8876031D`.

Load times from the click on the save to the mission, the same engine alternating launchers:

| B8_V2 | Loader on its own thread (`csmt-on.bat`) | Loader on the main thread (`csmt-off.bat`) |
| --- | --- | --- |
| Load | 223 s, 207 s | 218 s, 218 s |
| What the screen shows | the loading screen moving at 9–10 frames a second for about 2 minutes, then still for 70 s | black |
| Mission afterwards | 36–39 | 35–40 |

[loading.png](tools/web/d3d7/loading.png) is the loading screen on the native layer. M34Test
loads the same way (218 s), and the fight ran at 27–44 frames a second.

**A mission through, saves, Firefox** (2026-12-13). The site's launcher (`csmt-on.bat`) with
`overlay=d3d7.zip`, the same engine, `storage=memory`.

- **Headless Chrome 158** (ANGLE on Direct3D 11). B8_V2 loaded in 275 s and ran at 29–36 frames
  a second. The `endlessmunition` cheat typed on the chat line worked. Saving from the in-mission
  menu took 90 s with the picture standing still; the same save through Wine took 108 s, so the
  time goes to the game's own serialiser, not the layer. Loading that save from the in-mission menu
  took 281 s with the loading screen moving ([reload.png](tools/web/d3d7/reload.png)), and the
  mission went on at 32. `winmission` brought up *Mission Complete*
  ([mission-complete.png](tools/web/d3d7/mission-complete.png)), the loot screen at 41–46, then the
  base after 45 s at 33, and *Start Mission* loaded the next mission in 364 s
  ([next-mission.png](tools/web/d3d7/next-mission.png)), which runs at 14–17 with its armour and
  helicopters (not compared with Wine). The engine's memory stood at 1774 MB after the three loads,
  of 3072 MB it may grow to. No fallback of the loader thread was logged.
- **Headless Firefox 162** (ANGLE on Direct3D 11, driven over WebDriver BiDi by
  [tools/web/bidi.mjs](tools/web/bidi.mjs)). The native layer draws the same picture
  ([firefox.png](tools/web/d3d7/firefox.png)): B8_V2 at 14–15 frames a second against 5–7 through
  Wine, half of what Chrome manages on either path. Two problems that do not depend on the layer,
  both paths have them:
  - at the end of every mission load a worker of the engine stops with `out of memory`, at
    1.2 GB of engine memory, so it is the wasm JIT's compiled code and not the heap (the engine's
    JIT has OOM handling for compiling modules, this one gets past it); the game goes on, slower
    afterwards, and stopped in one run hours later;
  - a second start of the game in the same tab, after going to another page, fails at once with
    `out of memory`: Firefox has not given the first run's memory back.
- **The desktop app's own browser pane** (Chromium 156, RTX 3080 Ti): B8_V2 loads and draws
  correctly and the engine runs at 31–34 frames a second. The pane was hidden during the run, so
  what reached the screen was throttled to about one frame a second; how it looks on screen in a
  visible window was not seen.

The computer slept twice during the Firefox runs, so the Firefox load times are not given.

**Live** (2026-12-13). Web 0.2.0 on https://soa.tomlabs.xyz starts the game with `overlay=d3d7.zip`
on the engine from `soa/d3d7-native` ef033a9. In headless Chrome against the live site B8_V2 loaded
in 294 s behind the moving loading screen and ran at 36–39 frames a second
([live.png](tools/web/d3d7/live.png)).
