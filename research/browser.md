# Soldiers of Anarchy in a browser

The question was whether the game could run in a web page, the way
[vietcong.live](https://vietcong.live/) runs Vietcong. That site's response
headers say how: `script-src 'wasm-unsafe-eval'`, workers, and
cross-origin isolation (COOP/COEP, which multi-threaded WebAssembly needs for
`SharedArrayBuffer`), with a WebSocket back to the server for multiplayer. The
game runs in the visitor's browser, not as a video stream. Whether they
recompiled the exe or emulate it is not visible from outside.

## The prototype: Boxedwine

[Boxedwine](https://github.com/danoon2/Boxedwine) is Wine with its own x86
emulator, compiled to WebAssembly. Its `master` (the unreleased 26R2) adds a
WebAssembly JIT and Direct3D-to-WebGL through a patched WineD3D, for games up
to Direct3D 9; the released 26R1 does not have it.

What was built, outside this repository (`F:\Root\Build`):

* Boxedwine `master` at `0fa70a8`, targets `multiThreadedJit` and `jit`, with
  Emscripten **6.0.13** in the `emscripten/emsdk` Docker image. Emscripten
  7.0.3 fails to link (`undefined symbol: glClearDepth`). A second
  `multiThreadedJit` build with `WEBGL_COUNTERS=1` exports per-call GL
  counters (`Module._boxedwine_gl_counter_*`).
* The Wine filesystem for the web, v48:
  `https://boxedwine.org/v2/48/TinyCore15Wine11.0-web.zip`, served as
  `boxedwine.zip`.
* `soa.zip` from the package, made by
  [tools/web/make_soa_zip.py](tools/web/make_soa_zip.py): the exe in its
  shipped full-screen, 800 by 600 state with the mission loaded on the main
  thread ([tools/web/sync_load.py](tools/web/sync_load.py), below), the
  archives stored (not deflated), no dgVoodoo (Wine's own DirectDraw draws
  through WebGL), no enlarged textures, two saves. 630 MB, fetched whole into
  the page. The launcher's keys (the camera on WASD) come along as `keys.reg`
  ([tools/web/key_bindings.py](tools/web/key_bindings.py)), imported by the
  batch files, so a page that starts `soa.exe` directly has the game's own.
* Served by Boxedwine's `server.mjs`, which sends the COOP/COEP headers.
* `soa.html`: Boxedwine's `boxedwine.html` titled "Soldiers of Anarchy" with
  [tools/web/soa-fps.js](tools/web/soa-fps.js) loaded before `fsfs.js`. The
  script fills in the URL parameters when there are none and shows an
  overlay: frames the game presents a second (it wraps
  `Module.boxedwinePresentFrame`) and frames the page paints a second.

The page (`overlay=wine.zip` for the measurements below, `overlay=d3d7.zip` for the native
layer the site uses since web 0.2.0):

    soa.html?app=soa&p=csmt-on.bat&overlay=wine.zip&resolution=800x600&sound=true&auto=true&audioFreq=22050

## How it was measured

Not in the Claude desktop app's browser pane: it paints this page one to
five times a second however fast the game runs (the menu presented 26 frames
a second there and the pane showed 1 to 5), which is what Boxedwine's author
saw with MechCommander 2 too. The numbers below are from Chrome 158 headless
(`--headless=new --use-angle=d3d11 --enable-gpu`, hardware WebGL: ANGLE
Direct3D 11 on an RTX 3080 Ti), muted, with its own profile, driven through
the DevTools protocol ([tools/web/cdp.mjs](tools/web/cdp.mjs): `nav`,
`click x y`, `shot file`, `eval js`, `key Enter`, `type text`) so nothing touches the desktop's
mouse. [tools/web/bidi.mjs](tools/web/bidi.mjs) does the same for a headless Firefox over
WebDriver BiDi, plus `log pattern` for its console.
[tools/web/gl-rates.js](tools/web/gl-rates.js), evaluated in the page, gives
GL calls a second over five seconds from the counters build.

## What works

* The menus at full speed: the welcome ring 25 seconds after opening the
  page, **45 frames a second** with the page painting at 165.
* **A mission**, rendered in 3D through WebGL: B8_V2 loads in about three
  and a half minutes and shows the scene, the HUD, the minimap, the unit bar.
* Clicks land.
* Music and spoken lines, with [add_mp3.py](tools/web/wine/add_mp3.py) applied to
  the filesystem (see Music below). Sound starts with the first click on the page.

## One WebGL context per thread, and the loader thread

The multi-threaded engine gives every guest thread that draws its own WebGL
context, in its own worker. WebGL contexts cannot share objects, so this
holds only while one thread does all the Direct3D work, and Boxedwine's
WebGL WineD3D runs without a command-stream thread (its map patch says "the
immediate WebGL context executes commands synchronously"; the `csmt`
registry value is read and logged but changes nothing): each thread that
calls Direct3D makes its own GL calls.

SoA loads a mission on a thread of its own: `CDXAStateApp` (`DXAStateApp.cpp`)
starts it at `0x645BB4` with `CreateThread`, procedure `0x645C70`, and the
main loop polls it with `WaitForSingleObject(h, 0)` and `GetExitCodeThread`.
That thread draws with shaders the main thread compiled, so Emscripten
throws `attachShader: parameter 2 is not of type 'WebGLShader'`. Logging
`glCreateShader`/`glAttachShader` per worker showed it exactly: shader 270
made by the menu's thread, attached by another thread whose context had
created one shader of its own.

Two ways round it:

* `em-env=%22BOXEDWINE_WEBGL_THREAD_CANVAS:0%22` (quoted, or the shell
  ignores it): all GL goes to one context on the page's thread. The mission
  loads, but every GL call from the game's threads becomes a synchronous hop
  to the page: **35,000 a second** in the mission (about 7,000 a frame), and
  the game presents **4 to 5 frames a second**. MechCommander 2 uses this
  switch.
* **[sync_load.py](tools/web/sync_load.py)**, now in `make_soa_zip.py` by
  default (`--load-thread` leaves it out): the `call [CreateThread]` goes to a
  cave at `0x7B4FC0` that runs the loader in place and then starts a stub
  thread whose exit code is the loader's result, and waits for it, so the
  caller still holds a finished thread's handle and reads the same exit code.
  All Direct3D stays on the main thread, the default per-thread contexts work,
  and the mission loads with **no hops to the page's thread at all**. The
  loading screen stays black while it loads.

With WineD3D's command stream thread (`webgl_csmt`, see below) neither is
needed: every GL call is then made by that one thread, whoever calls Direct3D,
so the game's own loader thread works. The command stream launchers
(`csmt-on.bat` and the others from
[add_launchers.py](tools/web/wine/add_launchers.py)) start `soa-csmt.exe`, the
exe with sync_load taken out again, and the loading screen comes back: the
tips and the turning gears at about 10 frames a second. M34Test loaded in 219
and 226 s that way, and in 252 and 232 s with the loader on the main thread
(from the click on the save to the mission's first frames, alternating runs).
The launchers without the command stream thread, and `soa.exe` started
directly, still need sync_load.

**The launchers need the rebuilt DLLs.** The first site (web 0.1.0) started
`csmt-on.bat` without `overlay=`, so the game ran on Boxedwine's own DLLs:
no command stream thread, but `soa-csmt.exe`'s loader thread. New Campaign →
Normal then stopped about a minute into the first mission's loading screen
with the same `attachShader: parameter 2 is not of type 'WebGLShader'`. The
sign is the start of the log: only the DLLs that read `webgl_csmt` print
"Allowing the command stream thread for the WebGL-compatible profile." Logged
per worker, a new thread made a context and one shader of its own and then
attached shader 270 from the menu's thread, as before sync_load. With
`overlay=wine-step19.zip` the same mission loaded behind the game's loading
screen and the briefing ran at 16 frames a second. Web 0.1.1 went back to
`csmt-off.bat` before the cause was clear; since 0.1.2 the site serves the
step-17 DLLs as `wine.zip` (the DLLs the last measurements used; 18 and 19
only add diagnostics) and the launcher starts `csmt-on.bat&overlay=wine.zip`. Since 0.2.0
it starts `overlay=d3d7.zip`, the native DirectDraw 7 layer ([d3d7-native-layer.md](d3d7-native-layer.md)),
and `wine.zip` is the field kit's "Draw through Wine".

## Where the time goes now

With the loader on the main thread the mission still presents **5 to 7
frames a second**. GL calls a second in the mission (the same with either
way round):

| call | a second |
|---|---|
| `glBindBuffer` | 10,800 |
| `glVertexAttribPointer` | 6,800 |
| `glUniformMatrix4fv` | 5,000 |
| `glBufferSubData` | 4,400 |
| `glDrawElements`, `glGetIntegerv` | 2,100 each |
| `glBindTexture`, `glActiveTexture` | 1,500 each |

That is about 350 draws a frame, with a buffer upload for two of every
three: the game hands Direct3D 7 its vertices from the CPU each frame. No
`glReadPixels`: the readback guessed at before is not there.

The GPU is not the limit. Over ten seconds in the mission Chrome's GPU
process used 0.9 s of CPU, the page's renderer process 11.3 s, and of that
**one thread 9.98 s**: the worker running the game's main thread, at 100 %.
Everything on that thread is emulated x86 - the game's own work and all of
Wine's Direct3D-to-GL translation (WineD3D is x86 code in the emulator too);
only the final WebGL calls are native. So the game is as fast as the JIT runs
one thread, and the GL counters say what that thread spends its frames on:
350 draws, each with WineD3D's state work in emulation.

## The detail options do not change that

`soa.zip` carries two launchers that write the detail settings into Wine's
registry and start the game: `p=low.bat` (shadows off, all twenty effects
off, texture and object detail reduced by 2, `GeometryDetail` 10.0, the
slider's least) and `p=high.bat` (the package's settings: all on, 0, 0,
1.0). Same save, same start of B8_V2, `storage=memory` so nothing carries
over between runs:

| launcher | mission, frames a second | draws a frame | menu |
|---|---|---|---|
| `high.bat` | 5 - 6 | about 360 | 41 |
| `low.bat` | 7 - 8 | about 340 | 39 |

The low settings show (blurred ground, no road detail) and buy about a
third, from a frame every 180 ms to one every 135 ms; the number of draws
barely moves. Both have the same dip to 2 frames a second every half minute
or so. So the cost is not in what the options remove but in the frame's
fixed work - the game's own simulation and WineD3D's handling of each of the
~350 draws - and emulation makes that 135 ms. Playable would need four to
five times that speed, which no game setting gives.

## Against the game on Windows

The same save, the same start of B8_V2, the package's detail settings, on
the same machine natively: a copy of the package's Game folder, windowed at
1920 by 1080 (a wider view than the browser's 800 by 600, so if anything
more to draw), muted, driven by `menu_bot.py`. Frames counted from the
display kernel's own trace, which needs no hook in the game - the user is in
Performance Log Users, so `logman` may record it:

    logman start soadxg -p "Microsoft-Windows-DxgKrnl" 0x1 4 -ets -o dxg.etl
    logman stop soadxg -ets
    tracerpt dxg.etl -o dxg.csv -of CSV

DxgKrnl event 184 (a present) from soa.exe's process id, over ten seconds,
with the threads' CPU time read before and after:

| | frames a second | main thread | CPU a frame |
|---|---|---|---|
| Windows | 48 | 2.1 s of 10 (21 %) | about 4.4 ms |
| browser, `high.bat` | 5.5 | 10 s of 10 (100 %) | about 180 ms |
| browser, `low.bat` | 7.5 | 10 s of 10 (100 %) | about 135 ms |

So in the browser a frame costs about **forty times** what it costs natively
(thirty even with the details at their least), and natively the game is not
CPU-bound at all: four-fifths of the main thread is idle. Native here includes
Windows' own DirectDraw and driver time; in the browser all of that is Wine's
x86 code in the emulator, which is the point - the frame's work has nowhere
native to go except the final WebGL calls. A playable 25 frames a second
would need the emulator about five times faster on this load.

One finding on the way: the package's dgVoodoo `DDRAW.dll` (2.8x, 4.7.1.3000)
crashed in `DirectDrawCreate` on 2026-12-08 at every start (fault offset
`0x49B0A`, null pointer), with `Adapters = 1` and with
`OutputAPI = d3d11_fl11_0` as well, on a desktop of four monitors; Windows'
event log has no such crash before that day. The measurement used Windows' own
DirectDraw instead (the copy without `DDRAW.dll` and `D3DImm.dll`).

## A command-stream thread in WineD3D

The frame's Direct3D work can leave the game's thread. WineD3D has a
command-stream thread (CSMT): the application thread records state changes
and draws into a queue and a second thread makes the GL calls. Boxedwine's
WebGL profile turns it off, and with one WebGL context per thread nothing
stops it being on: the command-stream thread is then the only one that draws.
The game's thread only has to stop waiting for it.

The DLLs were rebuilt for it: Wine 11.0 at `db11d0fe` with Boxedwine's 80
WebGL patches (v58, applied in the order of
`tools/testing/wine/webgl-patch-inventory-v58.json`, from
`tools/d3dToWebGL` and `tools/buildWine/patches`), built with its
`build-boxedwine-webgl-dlls.sh` (MinGW, i686) in a Docker container, then
the scripts in [tools/web/wine/](tools/web/wine/) applied in this order, each
`py <script> <wine source>`; [webgl-csmt.patch](tools/web/wine/webgl-csmt.patch)
is all of them as one diff against that tree.
[rebuild.sh](tools/web/wine/rebuild.sh) remakes the eight DLLs,
[make_overlay.py](tools/web/wine/make_overlay.py) packs them as a Boxedwine
overlay (`&overlay=wine.zip` on the page's URL replaces the DLLs in
`drive_c/webgl`), and [add_launchers.py](tools/web/wine/add_launchers.py)
adds `csmt-on.bat`, `csmt-off.bat` and `csmt-prof.bat` to `soa.zip`.

1. [csmt.py](tools/web/wine/csmt.py): a registry value `webgl_csmt` under
   `HKCU\Software\Wine\Direct3D` (or the environment) keeps the
   command-stream thread for the WebGL profile. Alone it changes little: the
   game's thread still waits for the other one at almost every draw.
2. [async_upload.py](tools/web/wine/async_upload.py): the vertices and
   indices the game passes from memory (`DrawPrimitive` with user pointers go
   through WineD3D's streaming buffer) are copied into a block of their own
   and the upload is queued, instead of mapping the buffer through the
   command stream and waiting. Slower at first: the queued copy went through
   a GL buffer map, which WebGL emulates with a `glGetBufferSubData`
   readback.
3. [async_sysmem.py](tools/web/wine/async_sysmem.py): the queued copy goes
   into the buffer's system-memory copy instead, as a WebGL map does, and only
   that range is marked for upload.
4. [profile_waits.py](tools/web/wine/profile_waits.py), diagnostic: times
   the remaining waits (`wined3d_cs_mt_finish` per queue, and
   `wined3d_resource_wait_idle` before a map) into Boxedwine's
   `BOXEDWINE_WEBGL_PROFILE` buckets, printed through Wine's error channel
   once a second with `csmt-prof.bat`. It showed about **3,000 buffer locks
   a second** in the mission, each map and unmap a round trip to the
   command-stream thread: 5,000 to 9,000 waits a second, 230 to 290 ms of
   every second on the game's thread.
5. [direct_map.py](tools/web/wine/direct_map.py): a WebGL buffer is always
   mapped through its system-memory copy. Once the command stream no longer
   uses the buffer (`wined3d_resource_wait_idle`, which is cheap here) and
   that copy is current, the lock returns a pointer into it on the game's
   thread, and the unlock queues "this range changed" without waiting. The
   streaming uploads now also mark the buffer as in use, so that wait sees
   them. What still goes through the command stream: about 1,800 waits a
   second, 30 ms.

Same save, same start of B8_V2, the package's detail settings
(`csmt-on.bat`), `storage=memory`:

| | mission, frames a second | menu |
|---|---|---|
| Boxedwine's DLLs, no command-stream thread | 5 - 6 | 41 - 45 |
| step 1, the thread alone | about 6 | |
| steps 1 - 3 | 10 - 11 | 46 |
| steps 1 - 5 | **13 - 14** | 48 |

The first run of steps 1 - 3 showed the menu at 20 frames a second; the
runs after it (with step 4's timing, and with step 5) all showed 46 to 48, so
that one is not explained but did not come back. The picture is the same in
each. With all five the game's thread is still at
100 % and the command-stream thread at about 70 %: the frame now costs about
75 ms instead of 180, and what is left on the game's thread is the game's own
work and WineD3D's recording of each draw, both in emulation.

## What the game's thread spends its frame on

More diagnostic steps, all printed with `csmt-prof.bat`:

6. [profile_api.py](tools/web/wine/profile_api.py): ddraw takes
   `wined3d_mutex_lock()` at the start of almost every call and releases it
   at the end, so the time between the two on the game's thread is the time
   it spends in Direct3D.
7. [profile_callers.py](tools/web/wine/profile_callers.py): the same time by
   the ddraw function that took the lock (its return address, resolved
   against the built `ddraw.dll` with
   [resolve_callers.py](tools/web/wine/resolve_callers.py) and
   `i686-w64-mingw32-nm -n`). Printed only with
   `BOXEDWINE_WEBGL_PROFILE_CALLERS=1`: looking up the module names stalls
   the game for most of a second every time.
8. [nested_map.py](tools/web/wine/nested_map.py), a fix: `ProcessVertices`
   maps its source buffer once for every vertex element it reads, so every
   map after the first went back to the command stream. A buffer mapped on
   the game's thread is now mapped again there; the waits on the map queue
   went from about 1,500 a second to 2. Also times `ProcessVertices`.
9. [profile_draw.py](tools/web/wine/profile_draw.py): times the per-draw
   work and the wake-ups of the command-stream thread.

In the mission, a second of the game's thread with all of these on (eight
frames a second; the timing itself costs about one):

| | calls | ms |
|---|---|---|
| everything inside ddraw and WineD3D | about 30,000 | about 720 |
| `ProcessVertices` (about 290 vertices each, no lighting) | 140 | 120 - 150 |
| sending the changed states before each draw (`wined3d_device_apply_stateblock`) | 3,400 | 80 - 110 |
| `ApplyStateBlock` | 5,000 | 40 |
| recording the draw | 3,000 | 17 - 46 |
| waking the command-stream thread | 200 | 5 |

So about **60 % of the frame is Direct3D** and the rest the game's own code.
Within Direct3D nothing dominates: the software vertex transform is the
largest single item, and about 300 ms are spread over some 25,000 small
calls (`SetTransform`, `GetTransform`, `MultiplyTransform`, `SetTexture`,
`SetRenderState`) of about 10 µs each, every one an x86 function in the
emulator with its locking and state tracking.

The frame rates of the afternoon did not repeat the morning's: the same
step-5 DLLs gave 13 - 14 frames a second before noon and 8.8 to 11.3 after
it (each a mean over 60 s, in a newly started Chrome), with the machine busy
with other work. Step 8 measured 9.0 and 8.6 alternating with those, so its
gain (about 3 % of the frame by the timing) is below that noise. Comparisons
of builds have to alternate in the same hour.

## ProcessVertices on the command-stream thread

10. [async_process_vertices.py](tools/web/wine/async_process_vertices.py):
    the per-vertex loop of `process_vertices_strided()` moves, unchanged,
    into a function of its own. The game's thread prepares the call
    (matrices, viewport, lights, material, colour sources) and queues it; the
    command-stream thread runs the loop straight into the destination
    buffer's system-memory copy.
11. [pv_snapshot.py](tools/web/wine/pv_snapshot.py): the queued call
    carries a copy of its source vertices (about 10 KB). Reading the source
    buffers later made the game wait: it fills one source buffer, transforms
    it and fills it again for the next object.
12. [async_vb_draw.py](tools/web/wine/async_vb_draw.py): Boxedwine's WebGL
    ddraw makes every vertex buffer a system-memory buffer, so
    `DrawIndexedPrimitiveVB` maps it and copies the vertices on the game's
    thread - right after the queued transform that fills it. A new export,
    `wined3d_streaming_buffer_upload_from_buffer()`, queues that copy
    instead (with ddraw's RHW 0 fix for WebGL).
13. [async_vb_draw_busy.py](tools/web/wine/async_vb_draw_busy.py): only for
    a buffer the command stream still owes; an idle one is copied at once
    as before.
14. - 16. Diagnostics: waits by ddraw function
    ([profile_wait_callers.py](tools/web/wine/profile_wait_callers.py)), the
    caller table without its module lookups
    ([profile_callers_fast.py](tools/web/wine/profile_callers_fast.py)), and
    whether waiting maps hit transform destinations
    ([profile_pv_waits.py](tools/web/wine/profile_pv_waits.py), one line a
    second). Printing many lines stalls the game by itself: every line goes
    through the page's console, which slows as it grows.
17. [cpu_buffer_unmap.py](tools/web/wine/cpu_buffer_unmap.py): the waits
    left were not on transform destinations but about 15 a second of 10 ms
    each on other buffers. Step 5 queued a "this range changed" command on
    every unlock, which marked the buffer in use, so the next lock of the
    same buffer waited for the command stream to work through its whole
    queue - longer once the transform ran there. Buffers without GPU access,
    which all of ddraw's are here, have nothing to mark and now unlock
    without a command. The waits went from about 190 to 20 ms a second.

Steps 10 to 13 alone measured no gain (8.7 against 8.9 and 8.6 against 9.1
frames a second, alternating with step 8): the waits ate it. With step 17,
eight runs alternating in the order 17, 8, 8, 17, 17, 8, 8, 17, each a mean
over 60 s in a newly started Chrome
([tools/web/measure_avg.sh](tools/web/measure_avg.sh)):

| | frames a second |
|---|---|
| step 8 | 9.2, 9.3, 9.2, 9.0 |
| steps 10 - 17 | 16.8, 9.2, 11.6, 15.8 |

The picture is the same. Step 8 is steady; the full set is about 45 %
faster on average and never slower, but varies from run to run for a reason
not yet found - with the transform on it, the command-stream thread is near
its own limit (79 % in a run measured while the waits were still there), so
which of the two threads holds the frame may change with timing.

## Why the frame rate swings: the other half of the core

The swing is not in the game, Wine or Boxedwine but in where Windows puts
the two busy threads. Logged every 10 s instead of as one mean
([thread_cpu.ps1](tools/web/thread_cpu.ps1) for the threads' CPU time), the
same build jumps within a run between about 13 and 23 frames a second, with
both threads - the game's and the command stream's - at 95 to 100 % in both.
What was ruled out on the way:

* Dropped frames: Boxedwine's present drops a frame while the page has not
  taken the one before, and the page's counter only sees frames that arrive.
  Counted in the worker (a patched `boxedwine.js`, not kept): no frame
  dropped in four runs.
* Waiting between the threads: WineD3D's game-side waits spin with
  `NtDelayExecution(0)`, which Boxedwine turns into `std::this_thread::yield`,
  and a guest futex is a plain condition variable - no fixed sleep or poll
  interval on either path. Gemini read Boxedwine's thread, futex and JIT code
  for this and found nothing that would switch between two speeds.
* The command-stream thread itself: two diagnostic steps, kept in the patch,
  time its idle stretches and print the profile every 10 s instead of every
  second (the per-second lines slowed the page until the game ran at 1 to 2
  frames a second):
  18. [profile_cs_idle.py](tools/web/wine/profile_cs_idle.py): `cs_idle`,
      from the first empty look at both queues to the next command.
  19. [profile_interval.py](tools/web/wine/profile_interval.py): the
      10-second print interval.

  In slow stretches the command-stream thread is idle about 30 % of the
  time: the game's thread holds the frame, not the other one.

The machine is a Ryzen 9 5950X (16 cores, two dies of 8, two hardware
threads a core), with other programs using about two cores' worth of CPU in
the background. With [pin_threads.ps1](tools/web/pin_threads.ps1) the two
busy threads were pinned to chosen CPUs during one mission, 20 s each, with
the load on the other hardware thread of each of the two cores read alongside:

| the two threads on | load on the cores' other halves | frames a second |
|---|---|---|
| two cores, other halves idle | 1 - 3 % | 18.4, 18.9 |
| two cores, other halves lightly used | 10 - 25 % | 16.9, 17.5 |
| two cores, other halves busier | 20 - 50 % | 14.3 - 16.3 |
| two cores, one other half busy | 77 % | 12.8 |
| one core, both halves | - | 8.0, 9.9 |
| Windows' choice | | 11.3 - 13.3 |

The two dies make no difference (13.2 - 13.6 across them, 13.5 - 13.8 on one
die, at the same moment). What matters is whether each thread has a core to
itself: a thread sharing its core with a busy one runs at about 60 %, so the
frame rate depends on what else the machine is doing and where Windows puts
it, and changes while a run goes on. Step 8 probably swung less because it had one
busy thread, not two, which Windows can more easily give a core of its own.
A page cannot set thread affinity, so for a player this is not fixable from
here; the cure is less work a frame. For comparing builds it means alternating
runs in the same hour is not enough - pinning both threads to two quiet
cores gives the steadier measure.

## Boxedwine's JIT: blocks that call each other

Boxedwine compiles each block of x86 code to a wasm function, and after every
block the function returned to a dispatcher (`wasmStartJITOp`) that looked up
the next one. In a profile the dispatcher was 33 % of the game's thread and
20 % of the command stream's. The changes are a patch on upstream `0fa70a8`,
[direct-chaining.patch](tools/web/boxedwine/direct-chaining.patch), built with
[build.sh](tools/web/boxedwine/build.sh):

* **A shorter dispatcher**: work that cannot change between blocks moved out
  of its loop. No measurable gain alone (16.2, 11.5, 15.6, 15.6 against 14.2 -
  16.7 frames a second).
* **`yield` never cleared**: `SwapBuffers` sets `cpu->yield` to leave compiled
  code, and only the single-threaded scheduler cleared it. In the
  multi-threaded build a thread that had presented once therefore went back
  to the run loop after every block: counted in the mission, the command
  stream's thread ran 1.0 block for each entry to the dispatcher and runs 32,
  the dispatcher's limit, with the fix. The game's thread does not present and
  was at 32 already. `platformThreadBrowserTick` now clears it. The fix alone is [yield-fix.patch](tools/web/boxedwine/yield-fix.patch),
  offered upstream as
  [danoon2/Boxedwine#187](https://github.com/danoon2/Boxedwine/pull/187).
* **Direct chaining**: a block ends with a tail call (`return_call_indirect`)
  to the next one through the function table, up to 64 in a row, if the target
  is compiled and installed on this worker and no yield, bailout or thread
  exit is pending. Counted on the two threads that reported: 58 and 63 blocks
  chained for each dispatcher call.

Two traps on the way. The chaining code repeated at every exit made the
average module 60 % larger and ran the heap into its 3 GiB limit, where the
JIT retries a failed allocation forever at 0 frames a second; there is now
one copy per function. And nearly all blocks are merged into group modules,
which may only be called while the thread advertises an owner hazard, so
chaining has to work under that hazard or it never happens.

Both threads pinned, the three builds alternating, means over 60 s:

| | frames a second |
|---|---|
| before | 16.2, 14.3, 8.1 |
| `yield` fix | 19.3, 17.2, 14.3 |
| `yield` fix, shorter dispatcher and chaining | 25.9, 20.3, 19.1 |

The 8.1 is an outlier; seven earlier pinned runs of the same build gave 14.2 -
16.7. Against those, chaining is about 35 % faster. The fix alone is within
the spread.

Without pinning, which is what a player gets, four runs in the order new, old,
old, new, with one unit sent to and fro by three orders a minute
([tools/web/soak.sh](tools/web/soak.sh)), minutes 3 to 15:

| | mean | per minute | heap |
|---|---|---|---|
| before | 12.1, 10.5 | 9.1 - 16.2 | 2061 to 2255 MB |
| with all three changes | 17.0, 17.2 | 13.3 - 27.5 | 2273 to 2469 MB |

That is about 50 % faster on average, with the swing still there. Chaining
costs about 210 MB of heap. The growth during the mission is the same 195 MB in
both builds, in two steps, and then nothing for the 3 to 8 minutes left of each
run; the limit is 3072 MB. No run crashed and the picture
is the same. Played by hand, fights do not crash it but the frame rate drops in
them. Not tried: a whole mission, a second mission in the same session, another
browser.

Exporting Boxedwine's JIT cache from the multi-threaded build hung the page
for two hours, probably in a deadlock on the main thread, and was dropped.

## A fight

Traced with every compiled block named after its module and address (an engine
built with `WASM_PROFILING=1`, [trace_cpu.mjs](tools/web/trace_cpu.mjs),
[trace_by_source.mjs](tools/web/trace_by_source.mjs)), in the save M34Test:
nine soldiers walk up to a village and are attacked by some ten soldiers and
two vehicles. The same view, 34 s of the fight against 6 s right after it, on
the game's thread:

| ms a frame | fight, 4.5 frames a second | after, 7.2 |
|---|---|---|
| `soa.exe` | 85 | 46 |
| `wined3d.dll` and `ddraw.dll` | 66 | 49 |
| Boxedwine itself and the browser | 30 | 16 |
| the C library and `ntdll.dll` | 33 | 24 |

About half of what a fight adds is the game's own code, and it is spread out:
the units (`quell`) 12 ms, the landscape 10, objects, effects and AI 2 to 3 each.
The largest single function, `0x6C34A0` in or next to `ItemRegion.cpp`, is 7 ms of
a frame of 220. So there is no one thing to fix; only faster emulation helps.
The view matters as much: looking at the village runs at 7 to 8 frames a second
before a shot is fired, where the start of the mission has 13 (all with the
profiling engine, which is slower).

The engine's own overheads around that code are small. Calls into the emulated
kernel take about 4 % of the game thread's time (in 55 s: `sched_yield` 672 ms,
`getrusage` 342 ms, everything else about 790 ms), and the clock queries about
3 %. The JIT's memory fences for guest threads are off in the game (on only in
the test build). The rest is the x86 code the JIT generates, which is a large
project, not a switch.

## The heap limit

M34Test froze the profiling engine a few seconds into the mission: the heap was
at its 3072 MB limit and both busy threads were in the JIT's failed allocation,
again and again. That engine needs more memory for the names, but the normal one
also reached 2839 MB after one fight, so a long mission could get there.
[heap-4gib.patch](tools/web/boxedwine/heap-4gib.patch) raises the limit to 4 GiB,
the most wasm32 has and what the JIT's modules already declare. With it the
profiling engine played on at 3726 MB, and Boxedwine's
`testJitHighMemory.mjs` passes. That moved the wall; the next
section moves the heap away from it.

## What fills the heap

Mostly the JIT, not the game. A sampling profiler linked into the engine
([memprof](tools/web/boxedwine/memprof/memprof.cpp), read with
[heap_profile.mjs](tools/web/heap_profile.mjs)) keeps the call stack of every
256th KB allocated until it is freed. M34Test after the first fight, in MB:

| | before | after the fix |
|---|---|---|
| compiled blocks, as wasm modules (the rest of the total) | about 1570 | about 650 |
| the RAM of the game and Wine | 721 | 720 |
| decoded x86 instructions and their page tables | about 275 | about 275 |
| memory maps, one for each Wine process | 144 | 144 |
| allocated in all | 2713 | 1789 |
| **the heap** | **2838** | **1875** |

The JIT keeps the bytes of every module, so that another thread can install it
too: here 114,000 blocks in 9,800 modules. It kept them twice, once as the
module and once as the copy to patch for a process, though modules made at run
time are never patched. The saving is more than half, so the first copy
probably also carried unused capacity.
[share-group-bytes.patch](tools/web/boxedwine/share-group-bytes.patch) shares one
buffer, trimmed to its size. On plain upstream with only this change all 985 tests
of `testMultiThreadedJit` pass.

Twenty minutes of walking around after that fight added 39 MB, nearly all of it
newly compiled blocks. The frame rate is the same: 15 to 21 with the patch and 12
to 21 without, in two runs of each on fixed cores. The spread between runs of one
engine is larger than any difference.

## Music

The game plays its music and spoken lines as MP3 through DirectShow, and in
the browser it was silent: winegstreamer reported "GStreamer doesn't support
MP3 audio decoding". A trace (`WINEDEBUG=+quartz`) shows how the game builds
the graph. It does not hand Wine a file name. It adds a source filter of its
own, which reads the mp3 out of `sounds.ubn` as a byte stream, creates the MPEG
Layer-3 Decoder itself (`{38BE3000-DBF4-11D0-860E-00A024CFEF6D}`) and renders
the source pin. On Windows that becomes: source, MPEG-I Stream Splitter, the
decoder, DirectSound. So the music cannot simply be converted to another
format: the game picks the decoder.

Wine 11 does both the splitter and the decoder with GStreamer, and the
filesystem's GStreamer 1.16 has neither an MPEG audio parser nor an mp3
decoder (TinyCore's gst-plugins-good has no mpg123 plugin, and gst-libav's
ffmpeg is built without mp3 decoders). Wine has another decoder, though:
`l3codeca.acm`, its ACM codec on the mpg123 it bundles, behind quartz's ACM
Wrapper filter. [add_mp3.py](tools/web/wine/add_mp3.py) changes
`boxedwine.zip`:

* a `TreatAs` key makes the decoder's class the ACM Wrapper
  (`{6A08CF80-0E18-11CF-A24D-0020AFD79767}`); Wine's `CoCreateInstanceEx`
  follows it;
* `libgstaudioparsers.so` (mpegaudioparse) for the splitter, and
  `libgstid3demux.so`, because the menu's track (CD Track 28) and CD Track 29
  start with an ID3v2 tag. Both come from TinyCore 15's
  `gst-plugins-good.tcz`, with pinned hashes.

The graph then builds and runs: the splitter gives MP3 audio (`0x55`), the ACM
Wrapper gives PCM, DirectSound plays it. Measured in the page, at the engine's
AudioWorklet: before, the menu sent only silence (not one sample other than
zero in 45 seconds); after, about 45 % of the samples in the menu and 75 % in
M34Test are not zero. M34Test ran at 17 to 23 frames a second with sound on,
as without it.

Two things to know when testing it. Boxedwine turns sound on only at the
first mouse click (the browser's autoplay rule), so a test that never clicks
gets silence, whatever the game does. And Boxedwine's page asks for 11,025 Hz
output by default, which makes the music dull; the engine also takes 22050, so
[soa-fps.js](tools/web/soa-fps.js) adds `audioFreq=22050` to a URL that does not
set `audioFreq` itself. It costs nothing measurable: two rounds of each, sound
on and clicked, gave 47.5 to 48.1 frames a second in the menu and 16.9 to
17.3 in M34Test at either rate.

## The site

[tools/web/site](tools/web/site) is the launcher (`index.html`) and the game
page (`soa.html`) around Boxedwine's shell, which keeps the element ids the
shell looks for. The launcher remembers the sound, sound quality and frame
counter settings and the renderer, and builds the game's URL from them (`p=csmt-on.bat`,
`overlay=d3d7.zip` or with "Draw through Wine" `overlay=wine.zip`, sound on at 22,050 Hz); the game page shows the real download in megabytes, then
"Starting Windows and the game" until the first frame. The pictures in
`site/art` are the game's intro pictures from `gui.ubn`.

It runs at https://soa.tomlabs.xyz: nginx serves a release folder, deployed
by `/azure-pipelines-web.yml` on a `web-v<version>` tag. The 740 MB of
inputs (engine, `boxedwine.zip`, `wine.zip`, `d3d7.zip`, `soa.zip`) are not in the pipeline: they are
uploaded once by [deploy/publish_inputs.ps1](tools/web/deploy/publish_inputs.ps1)
and named by their hash, and `site/inputs.json` says which ones a release
links. The decisions are in [tools/web/docs/decisions](tools/web/docs/decisions).

    py tools/web/site/build_site.py --record <folder with the inputs>   # after a new engine or zip
    .\tools\web\deploy\publish_inputs.ps1 -Inputs <that folder> -Key <codexdeploy key>
    git tag web-v0.1.0 && git push origin web-v0.1.0                    # the pipeline deploys

## Next: less emulation between the game and WebGL

There is no source code, so the game itself cannot be ported. What can change
is the stack under it: the game's x86 code, Boxedwine's JIT, Linux and Wine
emulated, Wine's ddraw and WineD3D (emulated x86 too), OpenGL, WebGL. In the
mission about 60 % of the game's thread is Direct3D (above), some 30,000
small calls a second, each an emulated x86 function with Wine's locking. In
order of gain for the work:

1. **Inventory** the DirectDraw7 and Direct3D7 calls the game makes, and the
   values it passes ([d3d7-inventory.md](d3d7-inventory.md), diagnostic step
   20). Done for the menu, a mission load and a mission start: one device, one
   texture stage, a dozen render states, eight vertex formats, fixed-function
   lighting, vertex fog, 32-bit textures and a few render targets. A fight and
   the in-game screens are still to count.
2. **A native DirectDraw7/Direct3D7 layer over WebGL** in the engine, the way
   Boxedwine already hands OpenGL to the host. It removes the emulated
   Direct3D work (at most about double the game thread's frame rate, less in
   practice), the one-context-per-thread problem and the command stream
   thread. Direct3D 7 is fixed-function and the game uses part of it. How it
   would plug in, the same way Boxedwine's `libGL.so` reaches the host
   (`int 0x99`): [d3d7-native-layer.md](d3d7-native-layer.md).
   **Built and measured** (2026-12-12): the menu, B8_V2 and a fight draw as on
   Wine; the B8_V2 start runs 2.5 times as fast (36 against 14 frames a
   second), a fight 3.4 to 9 times (17–36 against 4–5). That is more than the
   profile above promised; where the rest comes from is not measured yet.
   The game's loader thread works with it too, so the loading screen stays.
   A mission played through to its end (saves, loads, the base, the next mission) works; in
   Firefox both paths lose the wasm JIT to `out of memory` at the end of a load, see the layer's
   notes.
3. **Compile `soa.exe` ahead of time** to wasm, with the JIT kept for targets
   the compiler did not foresee: no compile stalls, and most of the ~650 MB of
   compiled blocks gone.
4. **A thin Win32 layer instead of Wine** (as retrowin32 does), only the calls
   the game makes. The largest and riskiest step; to be evaluated after 3.

A full decompilation to C is not planned: years of work, and legally the most
sensitive way.

Smaller items:

* A whole mission with chaining.
* The loading screen without the command stream thread: with the loader on
  the main thread it stays black for about four minutes. Pumping a frame from
  the loader's progress callback would bring it back.
