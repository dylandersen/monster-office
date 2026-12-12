# MonsterOffice 0.3.0 preview

**No live browser frame rates have been measured for 0.3.0.** The model totals below come from the local GLBs. The browser measurements at the end of this page cover earlier releases.

## Model cost

Each row covers the same 30 characters. Sizes are GLB file bytes before HTTP compression, summed across the roster. The triangle counts include the body and both eyes. The draw column describes how the WebGL renderer submits a single portrait.

| Models | Total bytes | Total triangles | Largest mesh set in triangles | Web draws per portrait |
| --- | ---: | ---: | ---: | ---: |
| 0.2.0 | 5,882,728 | 316,645 | 16,355 | 3 |
| 0.2.1 full | 3,984,964 | 244,545 | 12,874 | 1 |
| 0.2.1 compact | 1,389,916 | 65,481 | 3,376 | 1 |
| **0.3.0 full** | **3,989,660** | **244,831** | **12,913** | **1** |
| **0.3.0 compact** | **1,391,748** | **65,588** | **3,372** | **1** |

The 0.3.0 compact set uses **65% fewer bytes and 73% fewer triangles** than the full set. Individual compact GLBs range from 37,728 to 63,000 bytes. The [eight new expressions](eyes-3d.png) added 4,696 bytes to the full set and 1,832 bytes to the compact set compared with 0.2.1. [Per-mesh dimensions, materials and triangle counts](model-stats.csv)

## Rendering and loading

- The [WebGL renderer](../3d/clay.js) combines the clay body and two blinking eyes into one mesh per portrait. A vertex shader moves the eyelids. The optional stage shadow draws separately.
- Embedded portraits load on entering the viewport. The compact model covers sizes up to 96 CSS pixels. The [standalone Studio](../downloads/monster-office-studio.html) and [standalone office](../downloads/monster-office-workroom.html) each include both sizes of all characters for offline use. Their file sizes include the full model library.
- The [office](../office/world.js) uses one WebGL context. It loads compact models first and requests full models for visible characters at close range. All visible [keyboard hands](hands.png) share one additional draw.
- The office caches the room’s color and depth between camera and layout changes. Depth keeps the laptop screen in front of the typing hands as they move. Camera moves refresh this cache. Layout changes also rebuild furniture and refresh shadows. While dragging, the renderer draws the selected model or furniture group separately with the same orthographic camera. The static room updates at pickup and drop. Hidden tabs stop requesting frames.

## Current checks

All 60 GLBs passed Khronos glTF Validator with zero errors and warnings. Blender 5.3 imported both sizes, checked dimensions and materials, and sampled the spin, hop and blink over the four-second loop.

The [seating test](../tests/seating.mjs) samples 30 characters at two resolutions in seven activities across the 19 starter seats. Each combination includes a still pose and five seconds of motion at 15 samples per second. All **606,480 body poses** cleared the bounds of their furniture, including the laptop and sofa back, with a 0.008-unit gap above the seat reference height. The combined motion bounds also stayed separate for all 171 pairs of seats. This test covers body geometry. The keyboard hands use a separate animated mesh.

The [Studio test](../tests/studio.cjs) exercises the software triangle renderer and camera controls. The [office startup test](../tests/office-startup.cjs) uses a simulated graphics device to exercise editing and recovery. See [build and test commands](../3d/README.md#rebuild-the-assets) for these offline checks and the separate [browser tests](../tests/browser.cjs).

## Historical browser measurements

Tests used headless Chromium 147 with SwiftShader, a 1× pixel ratio and a 1440 × 850 viewport on the same Mac. Each portrait value is the median of three 3-second samples after a 600 ms warmup. The test counted paint calls on the visible Pinch avatar and instrumented WebGL indexed draws. The Studio reached the browser's refresh ceiling in both versions.

| Preview | 0.2.0 fps | 0.2.1 fps |
| --- | ---: | ---: |
| Studio at 440 px | 120.0 | 120.0 |
| Chat at 44 px | 92.6 | 120.0 |

The **0.2.1 office** averaged 85.6 fps during one three-second sample with six occupants, a stationary camera and the roster visible. The [0.3.0 loft](loft.png) starts with 12 occupants, 37 movable pieces and a different layout. It needs a fresh browser benchmark. Frame rates depend on the browser, hardware, viewport and current load.
