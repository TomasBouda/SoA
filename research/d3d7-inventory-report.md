# DirectDraw and Direct3D calls of Soldiers of Anarchy

Dump: `DDRAW_INV_BEGIN t=782934 keys=2862 dropped=0`

## Methods

Calls per interface method; "direct" subtracts the calls that came in through an older
interface of the same object (Wine forwards those to the newest one).

| method | calls | direct | distinct keys |
|---|---:|---:|---:|
| `d3d_device7_ApplyStateBlock` | 985447 | 985447 | 1 |
| `d3d_device7_GetTransform` | 561944 | 561944 | 3 |
| `d3d_device7_SetTexture` | 422148 | 422148 | 1 |
| `d3d_device7_DrawIndexedPrimitive` | 368336 | 368336 | 7 |
| `d3d_device7_SetTransform` | 196188 | 196188 | 3 |
| `d3d_device7_MultiplyTransform` | 168383 | 168383 | 1 |
| `d3d_device7_DrawIndexedPrimitiveVB` | 156902 | 156902 | 2 |
| `d3d_device7_SetRenderState` | 106181 | 106181 | 38 |
| `d3d_vertex_buffer7_Lock` | 94699 | 94699 | 236 |
| `d3d_vertex_buffer7_Unlock` | 94699 | 94699 | 1 |
| `d3d_vertex_buffer7_ProcessVertices` | 30533 | 30533 | 2 |
| `ddraw_surface3_Release` | 1 | 1 | 1 |
| `ddraw_surface4_Release` | 1 | 0 | 1 |
| `ddraw_surface1_Release` | 12051 | 12051 | 1 |
| `ddraw_surface7_Release` | 23707 | 11654 | 2 |
| `ddraw_surface3_AddRef` | 1 | 1 | 1 |
| `ddraw_surface4_AddRef` | 1 | 0 | 1 |
| `ddraw_surface1_AddRef` | 12050 | 12050 | 1 |
| `ddraw_surface7_AddRef` | 22782 | 10730 | 2 |
| `ddraw_surface1_GetAttachedSurface` | 12050 | 12050 | 1 |
| `ddraw_surface7_GetAttachedSurface` | 19583 | 7533 | 1 |
| `d3d_device7_SetTextureStageState` | 14486 | 14486 | 13 |
| `d3d_device7_DrawPrimitive` | 14073 | 14073 | 4 |
| `ddraw_surface7_Lock` | 8520 | 8520 | 4 |
| `ddraw_surface7_Unlock` | 8520 | 0 | 2 |
| `ddraw_surface1_Unlock` | 8520 | 8520 | 1 |
| `d3d_device7_GetRenderState` | 6516 | 6516 | 8 |
| `d3d_device7_Clear` | 6505 | 6505 | 3 |
| `d3d_device7_BeginScene` | 6505 | 6505 | 1 |
| `d3d_device7_EndScene` | 6503 | 6503 | 1 |
| `ddraw_surface7_Flip` | 6025 | 0 | 1 |
| `ddraw_surface1_Flip` | 6025 | 6025 | 1 |
| `d3d_device7_SetMaterial` | 5786 | 5786 | 1 |
| `d3d_device7_GetMaterial` | 4246 | 4246 | 1 |
| `ddraw_surface7_GetSurfaceDesc` | 3881 | 3881 | 1 |
| `ddraw7_AddRef` | 2507 | 2507 | 1 |
| `d3d_device7_DeleteStateBlock` | 2318 | 2318 | 1 |
| `d3d_device7_CreateStateBlock` | 2314 | 2314 | 1 |
| `ddraw_surface1_QueryInterface` | 2 | 2 | 2 |
| `ddraw_surface7_QueryInterface` | 1907 | 1905 | 3 |
| `ddraw1_CreateSurface` | 1 | 1 | 1 |
| `ddraw7_CreateSurface` | 1776 | 1775 | 1 |
| `d3d7_CreateVertexBuffer` | 1659 | 1659 | 1 |
| `d3d_device7_SetViewport` | 953 | 953 | 1 |
| `d3d_device7_SetRenderTarget` | 952 | 952 | 1 |
| `ddraw_surface7_Blt` | 862 | 0 | 4 |
| `ddraw_surface1_Blt` | 862 | 862 | 4 |
| `ddraw_surface7_AddAttachedSurface` | 477 | 477 | 1 |
| `d3d_device7_GetViewport` | 476 | 476 | 1 |
| `ddraw_surface7_DeleteAttachedSurface` | 476 | 476 | 1 |
| `d3d_device7_GetRenderTarget` | 476 | 476 | 1 |
| `ddraw7_Release` | 424 | 424 | 1 |
| `ddraw_surface7_SetPrivateData` | 236 | 236 | 1 |
| `ddraw_surface7_SetColorKey` | 162 | 162 | 1 |
| `d3d_device7_ValidateDevice` | 96 | 96 | 1 |
| `d3d_device7_BeginStateBlock` | 95 | 95 | 1 |
| `d3d_device7_EndStateBlock` | 95 | 95 | 1 |
| `d3d_device7_SetLight` | 39 | 39 | 1 |
| `d3d7_EvictManagedTextures` | 28 | 28 | 1 |
| `d3d_device7_GetLight` | 18 | 18 | 1 |
| `ddraw1_QueryInterface` | 1 | 1 | 1 |
| `ddraw7_QueryInterface` | 11 | 10 | 4 |
| `d3d_device7_GetTextureStageState` | 9 | 9 | 6 |
| `ddraw7_GetAvailableVidMem` | 8 | 8 | 1 |
| `d3d_device7_LightEnable` | 8 | 8 | 3 |
| `ddraw1_SetCooperativeLevel` | 1 | 1 | 1 |
| `ddraw7_SetCooperativeLevel` | 8 | 7 | 3 |
| `ddraw1_Initialize` | 1 | 1 | 1 |
| `ddraw7_Initialize` | 7 | 6 | 2 |
| `DirectDrawCreateEx` | 6 | 6 | 2 |
| `ddraw7_RestoreDisplayMode` | 6 | 6 | 1 |
| `DirectDrawEnumerateExA` | 4 | 4 | 4 |
| `d3d7_AddRef` | 4 | 4 | 1 |
| `ddraw7_GetDisplayMode` | 3 | 3 | 1 |
| `d3d7_EnumZBufferFormats` | 3 | 3 | 1 |
| `ddraw7_GetFourCCCodes` | 3 | 3 | 1 |
| `d3d_device7_AddRef` | 3 | 3 | 1 |
| `ddraw7_GetDeviceIdentifier` | 3 | 3 | 1 |
| `ddraw7_GetCaps` | 3 | 3 | 1 |
| `d3d7_EnumDevices` | 3 | 3 | 1 |
| `ddraw7_EnumDisplayModes` | 2 | 2 | 1 |
| `d3d7_Release` | 2 | 2 | 1 |
| `DirectDrawCreate` | 1 | 1 | 1 |
| `d3d7_CreateDevice` | 1 | 1 | 1 |
| `d3d_device7_GetLightEnable` | 1 | 1 | 1 |
| `ddraw7_SetDisplayMode` | 1 | 1 | 1 |
| `d3d_device7_EnumTextureFormats` | 1 | 1 | 1 |

## Values per method

### `d3d_device7_ApplyStateBlock` (985447 calls)

- 985447: iface P, stateblock #.

### `d3d_device7_GetTransform` (561944 calls)

- 338367: state VIEW
- 180642: state WORLD
- 42935: state PROJECTION

### `d3d_device7_SetTexture` (422148 calls)

- 422148: iface P, stage 0, texture P.

### `d3d_device7_DrawIndexedPrimitive` (368336 calls)

- 246749: iface P, TRIANGLELIST, XYZRHW|DIFFUSE|TEX1, vertices P, vertex_count #, indices P, index_count #, flags 0.
- 101194: iface P, TRIANGLELIST, XYZ|NORMAL|TEX1, vertices P, vertex_count #, indices P, index_count #, flags 0.
- 15893: iface P, TRIANGLELIST, XYZ|DIFFUSE|TEX1, vertices P, vertex_count #, indices P, index_count #, flags 0.
- 4069: iface P, TRIANGLELIST, XYZ|NORMAL|DIFFUSE|TEX2, vertices P, vertex_count #, indices P, index_count #, flags 0.
- 409: iface P, LINELIST, XYZRHW|DIFFUSE|TEX0, vertices P, vertex_count #, indices P, index_count #, flags 0.
- 18: iface P, TRIANGLELIST, XYZ|NORMAL|DIFFUSE|TEX0, vertices P, vertex_count #, indices P, index_count #, flags 0.
- 4: iface P, TRIANGLELIST, XYZRHW|DIFFUSE|SPECULAR|TEX2, vertices P, vertex_count #, indices P, index_count #, flags 0.

### `d3d_device7_SetTransform` (196188 calls)

- 177699: state WORLD
- 15783: state VIEW
- 2706: state PROJECTION

### `d3d_device7_MultiplyTransform` (168383 calls)

- 168383: state WORLD

### `d3d_device7_DrawIndexedPrimitiveVB` (156902 calls)

- 156493: iface P, TRIANGLELIST, vb P, start_vertex #, vertex_count #, indices P, index_count #, flags 0.
- 409: iface P, LINELIST, vb P, start_vertex #, vertex_count #, indices P, index_count #, flags 0.

### `d3d_device7_SetRenderState` (106181 calls)

- 7329: ALPHABLENDENABLE = 0x1
- 6642: ZENABLE = 0
- 6641: ZWRITEENABLE = 0
- 6639: LIGHTING = 0
- 6631: FOGENABLE = 0x1
- 5787: CLIPPING = 0
- 5190: ALPHATESTENABLE = 0
- 5189: ALPHABLENDENABLE = 0
- 5119: ALPHATESTENABLE = 0x1
- 4510: ZWRITEENABLE = 0x1
- 4510: LIGHTING = 0x1
- 4510: ZENABLE = 0x1
- 4428: DESTBLEND = INVSRCALPHA
- 4427: SRCBLEND = SRCALPHA
- 4420: FOGENABLE = 0
- 4302: FOGCOLOR = 0x7198b2
- 2299: CLIPPING = 0x1
- 2211: FOGDENSITY = 0x3ba3d70a
- 2211: ZFUNC = LESSEQUAL
- 2211: FOGVERTEXMODE = EXP2
- 2210: NORMALIZENORMALS = 0
- 2210: ZFUNC = ALWAYS
- 2210: NORMALIZENORMALS = 0x1
- 2210: FILLMODE = SOLID
- 2091: FOGCOLOR = 0
- 9: ALPHAFUNC = GREATER
- 7: SRCBLEND = ONE
- 6: DESTBLEND = ONE
- 6: ZFUNC = LESS
- 4: ALPHAREF = 0x19
- 3: ALPHAREF = 0
- 3: AMBIENT = 0xff7f7f7f
- 1: SRCBLEND = ZERO
- 1: ALPHAREF = 0x3f
- 1: ALPHAREF = 0x1f
- 1: DITHERENABLE = 0x1
- 1: DESTBLEND = SRCCOLOR
- 1: TEXTUREPERSPECTIVE = 0x1

### `d3d_vertex_buffer7_Lock` (94699 calls)

- 72103: iface P, flags WAIT|WRITEONLY|NOOVERWRITE, data P, data_size P.
- 8879: iface P, flags WAIT|WRITEONLY|NOSYSLOCK|DISCARDCONTENTS, data P, data_size P.
- 8123: iface P, flags WAIT|WRITEONLY|DISCARDCONTENTS, data P, data_size P.
- 2211: iface P, flags WAIT, data P, data_size P.
- 1848: iface P, flags WAIT|NOSYSLOCK|DISCARDCONTENTS, data P, data_size P.
- 187: iface P, flags READONLY, data P, data_size P.
- 85: iface P, flags EVENT|0x4, data P, data_size P.
- 84: iface P, flags WAIT|EVENT|READONLY|WRITEONLY|0x4, data P, data_size P.
- 81: iface P, flags READONLY|WRITEONLY|0x8, data P, data_size P.
- 81: iface P, flags EVENT|WRITEONLY|0x8, data P, data_size P.
- 80: iface P, flags WRITEONLY|0x4c, data P, data_size P.
- 76: iface P, flags WAIT|EVENT|READONLY|WRITEONLY|0x40, data P, data_size P.
- 74: iface P, flags EVENT|0x108, data P, data_size P.
- 58: iface P, flags 0x4, data P, data_size P.
- 51: iface P, flags WAIT|0x80, data P, data_size P.
- 45: iface P, flags EVENT|READONLY|0x88, data P, data_size P.
- 43: iface P, flags READONLY|WRITEONLY|0xc0, data P, data_size P.
- 30: iface P, flags WAIT|EVENT|READONLY|0x88, data P, data_size P.
- 30: iface P, flags 0x8, data P, data_size P.
- 26: iface P, flags WAIT|EVENT|0x80, data P, data_size P.
- 24: iface P, flags WRITEONLY, data P, data_size P.
- 22: iface P, flags EVENT|READONLY|WRITEONLY|0xc0, data P, data_size P.
- 17: iface P, flags READONLY|0x4, data P, data_size P.
- 12: iface P, flags READONLY|0x8c, data P, data_size P.
- 11: iface P, flags WAIT|EVENT|0xc, data P, data_size P.
- 10: iface P, flags EVENT|READONLY|0x4, data P, data_size P.
- 10: iface P, flags EVENT|READONLY, data P, data_size P.
- 8: iface P, flags 0xc, data P, data_size P.
- 8: iface P, flags WAIT|READONLY|WRITEONLY|0xc0, data P, data_size P.
- 7: iface P, flags READONLY|0x40, data P, data_size P.
- 7: iface P, flags READONLY|0xc, data P, data_size P.
- 7: iface P, flags WRITEONLY|0x4, data P, data_size P.
- 6: iface P, flags READONLY|0x8, data P, data_size P.
- 6: iface P, flags EVENT|READONLY|WRITEONLY|0x8c, data P, data_size P.
- 6: iface P, flags 0x40, data P, data_size P.
- 6: iface P, flags WAIT|0x84, data P, data_size P.
- 6: iface P, flags EVENT|READONLY|WRITEONLY, data P, data_size P.
- 5: iface P, flags EVENT|WRITEONLY|0x44, data P, data_size P.
- 5: iface P, flags 0x140, data P, data_size P.
- 5: iface P, flags READONLY|0x44, data P, data_size P.
- 5: iface P, flags READONLY|WRITEONLY|0xc, data P, data_size P.
- 5: iface P, flags READONLY|0x104, data P, data_size P.
- 5: iface P, flags WAIT|EVENT|WRITEONLY|0x40, data P, data_size P.
- 5: iface P, flags READONLY|WRITEONLY|0x4c, data P, data_size P.
- 4: iface P, flags READONLY|0xc0, data P, data_size P.
- 4: iface P, flags EVENT|0xc, data P, data_size P.
- 4: iface P, flags READONLY|0x4c, data P, data_size P.
- 4: iface P, flags 0x8c, data P, data_size P.
- 4: iface P, flags WAIT|EVENT|0x4c, data P, data_size P.
- 4: iface P, flags WRITEONLY|0x48, data P, data_size P.
- 4: iface P, flags 0x48, data P, data_size P.
- 4: iface P, flags EVENT|WRITEONLY|0xc, data P, data_size P.
- 4: iface P, flags EVENT|READONLY|0xc, data P, data_size P.
- 4: iface P, flags WRITEONLY|0x44, data P, data_size P.
- 4: iface P, flags EVENT|WRITEONLY|0x4, data P, data_size P.
- 3: iface P, flags WRITEONLY|0xc0, data P, data_size P.
- 3: iface P, flags 0x200, data P, data_size P.
- 3: iface P, flags WRITEONLY|0xcc, data P, data_size P.
- 3: iface P, flags EVENT|WRITEONLY, data P, data_size P.
- 3: iface P, flags WAIT|WRITEONLY|0xcc, data P, data_size P.
- ... 176 more keys, 237 calls

### `d3d_vertex_buffer7_Unlock` (94699 calls)

- 94699: iface P.

### `d3d_vertex_buffer7_ProcessVertices` (30533 calls)

- 26965: iface P, vertex_op 0x405, dst_idx #, count #, src_buffer P, src_idx #, device P, flags 0.
- 3568: iface P, vertex_op 0x401, dst_idx #, count #, src_buffer P, src_idx #, device P, flags 0.

### `ddraw_surface7_Release` (23707 calls)

- 21776: iface P decreasing refcount to #.
- 1931: (other values)

### `ddraw_surface7_AddRef` (22782 calls)

- 20775: iface P increasing refcount to #.
- 2007: (other values)

### `ddraw_surface7_GetAttachedSurface` (19583 calls)

- 19583: iface P, caps P, attachment P.

### `d3d_device7_SetTextureStageState` (14486 calls)

- 5782: stage 0 ALPHAARG1 = TEXTURE
- 2894: stage 0 ALPHAOP = SELECTARG1
- 2892: stage 0 ALPHAARG2 = DIFFUSE
- 2890: stage 0 ALPHAOP = MODULATE
- 7: stage 0 COLOROP = SELECTARG1
- 7: stage 0 COLORARG1 = DIFFUSE
- 3: stage 0 COLORARG2 = DIFFUSE
- 3: stage 0 COLOROP = MODULATE
- 3: stage 0 COLORARG1 = TEXTURE
- 2: stage 0 ALPHAARG1 = DIFFUSE
- 1: stage 0 MAGFILTER = LINEAR
- 1: stage 0 MINFILTER = LINEAR
- 1: stage 0 MIPFILTER = LINEAR

### `d3d_device7_DrawPrimitive` (14073 calls)

- 9289: iface P, TRIANGLESTRIP, XYZ|NORMAL|TEX1, vertices P, vertex_count #, flags 0.
- 4238: iface P, TRIANGLESTRIP, XYZRHW|DIFFUSE|SPECULAR|TEX1, vertices P, vertex_count #, flags 0.
- 474: iface P, TRIANGLESTRIP, XYZRHW|DIFFUSE|TEX1, vertices P, vertex_count #, flags 0.
- 72: iface P, TRIANGLESTRIP, XYZ|DIFFUSE|TEX0, vertices P, vertex_count #, flags 0.

### `ddraw_surface1_Release` (12051 calls)

- 12051: iface P decreasing refcount to #.

### `ddraw_surface1_GetAttachedSurface` (12050 calls)

- 12050: iface P, caps P, attachment P.

### `ddraw_surface1_AddRef` (12050 calls)

- 12050: iface P increasing refcount to #.

### `ddraw_surface7_Lock` (8520 calls)

- 6105: iface P, rect (null), surface_desc P, flags WAIT|WRITEONLY, h P.
- 2225: iface P, rect (null), surface_desc P, flags WAIT|READONLY, h P.
- 188: iface P, rect (#,#)#(#,#), surface_desc P, flags WAIT|WRITEONLY, h P.
- 2: iface P, rect (null), surface_desc P, flags WAIT|READONLY|NOSYSLOCK, h P.

### `ddraw_surface7_Unlock` (8520 calls)

- 8332: iface P, rect (null).
- 188: iface P, rect (#,#)#(#,#).

### `ddraw_surface1_Unlock` (8520 calls)

- 8520: iface P, data P.

### `d3d_device7_GetRenderState` (6516 calls)

- 2210: ZENABLE = P
- 2210: ZWRITEENABLE = P
- 2091: FOGCOLOR = P
- 1: ZFUNC = P
- 1: ALPHATESTENABLE = P
- 1: ALPHAREF = P
- 1: ALPHAFUNC = P
- 1: ALPHABLENDENABLE = P

### `d3d_device7_Clear` (6505 calls)

- 6027: iface P, count #, rects P, flags ZBUFFER, color 0x00000000, z 1.00000000e+00, stencil 0.
- 474: iface P, count #, rects P, flags ZBUFFER, color 0x80808080, z 1.00000000e+00, stencil 0.
- 4: iface P, count #, rects P, flags TARGET|ZBUFFER, color 0x00000000, z 1.00000000e+00, stencil 0.

### `d3d_device7_BeginScene` (6505 calls)

- 6505: iface P.

### `d3d_device7_EndScene` (6503 calls)

- 6503: iface P.

### `ddraw_surface7_Flip` (6025 calls)

- 6025: iface P, src P, flags WAIT|NOVSYNC.

### `ddraw_surface1_Flip` (6025 calls)

- 6025: iface P, src P, flags WAIT|NOVSYNC.

### `d3d_device7_SetMaterial` (5786 calls)

- 5786: iface P, material P.

### `d3d_device7_GetMaterial` (4246 calls)

- 4246: iface P, material P.

### `ddraw_surface7_GetSurfaceDesc` (3881 calls)

- 3881: iface P, surface_desc P.

### `ddraw7_AddRef` (2507 calls)

- 2507: (other values)

### `d3d_device7_DeleteStateBlock` (2318 calls)

- 2318: iface P, stateblock #.

### `d3d_device7_CreateStateBlock` (2314 calls)

- 2314: iface P, type 0x1, stateblock P.

### `ddraw_surface7_QueryInterface` (1907 calls)

- 1905: iface P, riid {06675a80-3b9b-11d2-b92f-00609797ea5b}, object P.
- 1: iface P, riid {da044e00-69b2-11d0-a1d5-00aa00b8dfbb}, object P.
- 1: iface P, riid {0b2b8630-ad35-11d0-8ea6-00609797ea5b}, object P.

### `ddraw7_CreateSurface` (1776 calls)

- 1776: iface P, surface_desc P, surface P, outer_unknown P.

### `d3d7_CreateVertexBuffer` (1659 calls)

- 1659: iface P, desc P, vertex_buffer P, flags 0.

### `d3d_device7_SetViewport` (953 calls)

- 953: iface P, viewport P.

### `d3d_device7_SetRenderTarget` (952 calls)

- 952: iface P, target P, flags 0.

### `ddraw_surface7_Blt` (862 calls)

- 715: iface P, dst_rect (null), src_surface P, src_rect (null), flags ASYNC|WAIT, fx P.
- 100: iface P, dst_rect (#,#)#(#,#), src_surface P, src_rect (#,#)#(#,#), flags ASYNC|WAIT, fx P.
- 45: iface P, dst_rect (null), src_surface P, src_rect (#,#)#(#,#), flags ASYNC|WAIT, fx P.
- 2: iface P, dst_rect (null), src_surface P, src_rect (null), flags ASYNC|COLORFILL|WAIT, fx P.

### `ddraw_surface1_Blt` (862 calls)

- 715: iface P, dst_rect (null), src_surface P, src_rect (null), flags ASYNC|WAIT, fx P.
- 100: iface P, dst_rect (#,#)#(#,#), src_surface P, src_rect (#,#)#(#,#), flags ASYNC|WAIT, fx P.
- 45: iface P, dst_rect (null), src_surface P, src_rect (#,#)#(#,#), flags ASYNC|WAIT, fx P.
- 2: iface P, dst_rect (null), src_surface P, src_rect (null), flags ASYNC|COLORFILL|WAIT, fx P.

### `ddraw_surface7_AddAttachedSurface` (477 calls)

- 477: iface P, attachment P.

### `d3d_device7_GetViewport` (476 calls)

- 476: iface P, viewport P.

### `ddraw_surface7_DeleteAttachedSurface` (476 calls)

- 476: iface P, flags 0, attachment P.

### `d3d_device7_GetRenderTarget` (476 calls)

- 476: iface P, target P.

### `ddraw7_Release` (424 calls)

- 424: (other values)

### `ddraw_surface7_SetPrivateData` (236 calls)

- 236: iface P, tag {0ab3f936-9362-11d1-9a2b-080000300512}, data P, data_size #, flags 0.

### `ddraw_surface7_SetColorKey` (162 calls)

- 162: iface P, flags 0x8, color_key P.

### `d3d_device7_ValidateDevice` (96 calls)

- 96: iface P, pass_count P.

### `d3d_device7_BeginStateBlock` (95 calls)

- 95: iface P.

### `d3d_device7_EndStateBlock` (95 calls)

- 95: iface P, stateblock P.

### `d3d_device7_SetLight` (39 calls)

- 39: iface P, light_idx #, light P.

### `d3d7_EvictManagedTextures` (28 calls)

- 28: iface P!

### `d3d_device7_GetLight` (18 calls)

- 18: iface P, light_idx #, light P.

### `ddraw7_QueryInterface` (11 calls)

- 6: iface P, riid {15e65ec0-3b9c-11d2-b92f-00609797ea5b}, out P.
- 3: iface P, riid {f5049e77-4861-11d2-a407-00a0c90629a8}, out P.
- 1: iface P, riid {b3a6f3e0-2b43-11cf-a2de-00aa00b93356}, out P.
- 1: iface P, riid {6c14db80-a733-11ce-a521-0020af0be560}, out P.

### `d3d_device7_GetTextureStageState` (9 calls)

- 2: stage 0 COLORARG2 = P
- 2: stage 0 COLORARG1 = P
- 2: stage 0 COLOROP = P
- 1: stage 0 ALPHAARG1 = P
- 1: stage 0 ALPHAARG2 = P
- 1: stage 0 ALPHAOP = P

### `ddraw7_GetAvailableVidMem` (8 calls)

- 8: iface P, caps P, total P, free P.

### `d3d_device7_LightEnable` (8 calls)

- 6: iface P, light_idx #, enabled 0.
- 1: iface P, light_idx #, enabled 0x1.
- 1: iface P, light_idx #, enabled 0x80.

### `ddraw7_SetCooperativeLevel` (8 calls)

- 6: iface P, window P, flags NORMAL.
- 1: iface P, window P, flags FULLSCREEN|ALLOWREBOOT|EXCLUSIVE|ALLOWMODEX|SETDEVICEWINDOW|MULTITHREADED|FPUSETUP.
- 1: iface P, window P, flags SETFOCUSWINDOW.

### `ddraw7_Initialize` (7 calls)

- 4: iface P, guid (null).
- 3: iface P, guid {aeb2cdd4-6e41-43ea-941c-8361cc760781}.

### `DirectDrawCreateEx` (6 calls)

- 3: driver_guid (null), ddraw P, interface_iid {15e65ec0-3b9c-11d2-b92f-00609797ea5b}, outer P.
- 3: driver_guid {aeb2cdd4-6e41-43ea-941c-8361cc760781}, ddraw P, interface_iid {15e65ec0-3b9c-11d2-b92f-00609797ea5b}, outer P.

### `ddraw7_RestoreDisplayMode` (6 calls)

- 6: iface P.

### `DirectDrawEnumerateExA` (4 calls)

- 1: callback P, context P, flags 0x7.
- 1: Default interface: DirectDraw HAL
- 1: End of enumeration
- 1: Enumerating ddraw interfaces

### `d3d7_AddRef` (4 calls)

- 4: iface P.

### `ddraw7_GetDisplayMode` (3 calls)

- 3: iface P, surface_desc P.

### `d3d7_EnumZBufferFormats` (3 calls)

- 3: iface P, device_iid {84e63de0-46aa-11cf-816f-0000c020156e}, callback P, context P.

### `ddraw7_GetFourCCCodes` (3 calls)

- 3: iface P, codes_count P, codes P.

### `d3d_device7_AddRef` (3 calls)

- 3: iface P.

### `ddraw7_GetDeviceIdentifier` (3 calls)

- 3: iface P, device_identifier P, flags 0.

### `ddraw7_GetCaps` (3 calls)

- 3: iface P, driver_caps P, hel_caps P.

### `d3d7_EnumDevices` (3 calls)

- 3: iface P, callback P, context P.

### `ddraw_surface1_QueryInterface` (2 calls)

- 1: iface P, riid {0b2b8630-ad35-11d0-8ea6-00609797ea5b}, object P.
- 1: iface P, riid {da044e00-69b2-11d0-a1d5-00aa00b8dfbb}, object P.

### `ddraw7_EnumDisplayModes` (2 calls)

- 2: iface P, flags 0x3, surface_desc P, context P, callback P.

### `d3d7_Release` (2 calls)

- 2: iface P.

### `ddraw1_Initialize` (1 calls)

- 1: iface P, guid (null).

### `ddraw_surface3_Release` (1 calls)

- 1: iface P decreasing refcount to #.

### `ddraw_surface4_Release` (1 calls)

- 1: iface P decreasing refcount to #.

### `DirectDrawCreate` (1 calls)

- 1: driver_guid (null), ddraw P, outer P.

### `ddraw1_CreateSurface` (1 calls)

- 1: iface P, surface_desc P, surface P, outer_unknown P.

### `ddraw_surface3_AddRef` (1 calls)

- 1: iface P increasing refcount to #.

### `ddraw1_SetCooperativeLevel` (1 calls)

- 1: iface P, window P, flags NORMAL.

### `d3d7_CreateDevice` (1 calls)

- 1: iface P, riid {84e63de0-46aa-11cf-816f-0000c020156e}, surface P, device P.

### `d3d_device7_GetLightEnable` (1 calls)

- 1: iface P, light_idx #, enabled P.

### `ddraw1_QueryInterface` (1 calls)

- 1: iface P, riid {b3a6f3e0-2b43-11cf-a2de-00aa00b93356}, object P.

### `ddraw7_SetDisplayMode` (1 calls)

- 1: iface P, width #, height #, bpp 32, refresh_rate 0, flags 0.

### `d3d_device7_EnumTextureFormats` (1 calls)

- 1: iface P, callback P, context P.

### `ddraw_surface4_AddRef` (1 calls)

- 1: iface P increasing refcount to #.

## Surfaces created

- 1072: caps COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP; caps2 0; ALPHAPIXELS|RGB 32 bits, masks a 0xff000000 r 0xff0000 g 0xff00 b 0xff
- 394: caps COMPLEX|TEXTURE|MIPMAP; caps2 HINTSTATIC|TEXTUREMANAGE; ALPHAPIXELS|RGB 32 bits, masks a 0xff000000 r 0xff0000 g 0xff00 b 0xff
- 177: caps COMPLEX|TEXTURE|MIPMAP; caps2 HINTSTATIC|TEXTUREMANAGE; RGB 32 bits, masks a 0 r 0xff0000 g 0xff00 b 0xff
- 68: caps COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP; caps2 0; RGB 24 bits, masks a 0 r 0xff0000 g 0xff00 b 0xff
- 31: caps COMPLEX|TEXTURE|3DDEVICE|VIDEOMEMORY|MIPMAP|LOCALVIDMEM; caps2 0; RGB 32 bits, masks a 0 r 0xff0000 g 0xff00 b 0xff
- 28: caps COMPLEX|TEXTURE|VIDEOMEMORY|MIPMAP|LOCALVIDMEM; caps2 0; RGB 32 bits, masks a 0 r 0xff0000 g 0xff00 b 0xff
- 2: caps VIDEOMEMORY|ZBUFFER|LOCALVIDMEM; caps2 0; ZBUFFER 16 bits, masks a 0 r 0 g 0xffff b 0
- 1: caps TEXTURE; caps2 HINTSTATIC|TEXTUREMANAGE; ALPHAPIXELS|RGB 32 bits, masks a 0xff000000 r 0xff0000 g 0xff00 b 0xff
- 1: caps VIDEOMEMORY|ZBUFFER; caps2 0; ZBUFFER 16 bits, masks a 0 r 0 g 0xffff b 0
- 1: caps TEXTURE; caps2 HINTSTATIC|TEXTUREMANAGE; RGB 32 bits, masks a 0 r 0xff0000 g 0xff00 b 0xff
- 1: caps PRIMARYSURFACE; caps2 0; display format
- 1: caps COMPLEX|FLIP|PRIMARYSURFACE|3DDEVICE; caps2 0; display format

### Sizes

- 646: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 256x256, mipmaps 1.
- 252: COMPLEX|TEXTURE|MIPMAP, 256x256, mipmaps 1.
- 142: COMPLEX|TEXTURE|MIPMAP, 256x256, mipmaps 9.
- 142: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 256x256, mipmaps 9.
- 126: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 64x64, mipmaps 1.
- 105: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 128x128, mipmaps 1.
- 49: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 128x128, mipmaps 8.
- 49: COMPLEX|TEXTURE|MIPMAP, 128x128, mipmaps 8.
- 39: COMPLEX|TEXTURE|MIPMAP, 64x64, mipmaps 1.
- 36: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 32x32, mipmaps 1.
- 30: COMPLEX|TEXTURE|3DDEVICE|VIDEOMEMORY|MIPMAP|LOCALVIDMEM, 256x256, mipmaps 1.
- 28: COMPLEX|TEXTURE|MIPMAP, 128x128, mipmaps 1.
- 28: COMPLEX|TEXTURE|VIDEOMEMORY|MIPMAP|LOCALVIDMEM, 32x32, mipmaps 1.
- 26: COMPLEX|TEXTURE|MIPMAP, 32x32, mipmaps 1.
- 26: COMPLEX|TEXTURE|MIPMAP, 64x64, mipmaps 7.
- 26: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 64x64, mipmaps 7.
- 6: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 16x16, mipmaps 1.
- 4: COMPLEX|SYSTEMMEMORY|TEXTURE|MIPMAP, 32x32, mipmaps 6.
- 4: COMPLEX|TEXTURE|MIPMAP, 32x32, mipmaps 6.
- 3: COMPLEX|TEXTURE|MIPMAP, 16x16, mipmaps 1.
- 2: COMPLEX|TEXTURE|MIPMAP, 512x512, mipmaps 1.
- 1: VIDEOMEMORY|ZBUFFER|LOCALVIDMEM, 256x256, mipmaps 0.
- 1: TEXTURE, 64x64, mipmaps 0.
- 1: COMPLEX|TEXTURE|3DDEVICE|VIDEOMEMORY|MIPMAP|LOCALVIDMEM, 128x128, mipmaps 1.
- 1: VIDEOMEMORY|ZBUFFER|LOCALVIDMEM, 128x128, mipmaps 0.
- 1: TEXTURE, 2400x2400, mipmaps 0.
- 1: VIDEOMEMORY|ZBUFFER, 800x600, mipmaps 0.

## Wine internals (not called by the game)

- 1717918: `ddraw_find_decl`
- 17040: `surface_lock`
- 13462: `ddraw_surface_release_iface`
- 12052: `ddraw_surface_add_iface`
- 8295: `d3d_vertex_buffer_create`
- 7603: `device_parent_texture_sub_resource_created`
- 6866: `ddraw_texture_init`
- 6026: `ddraw_surface_update_frontbuffer`
- 3801: `ddraw_surface_cleanup`
- 3801: `ddraw_surface_set_palette`
- 3801: `ddraw_surface_wined3d_object_destroyed`
- 1780: `wined3dformat_from_ddrawformat`
- 1777: `ddraw_surface_create`
- 1410: `ddraw_texture_wined3d_object_destroyed`
- 477: `ddraw_surface_attach_surface`
- 476: `ddraw_surface_delete_attached_surface`
- 21: `ddraw_destroy_swapchain`
- 17: `ddraw_set_cooperative_level`
- 17: `ddraw_attach_d3d_device`
- 7: `device_parent_wined3d_device_created`
- 7: `DDRAW_Create`
- 3: `ddraw_get_d3dcaps`
- 3: `d3d_device_inner_AddRef`
- 2: `d3d_device_create`
- 1: `ddraw_enumerate_secondary_devices`
