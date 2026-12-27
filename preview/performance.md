# Monster Office 0.4.0 preview

## Browser measurements

On December 27, 2026, the 40-resident building ran at **60.00 fps** normally and **59.26 fps at 4× CPU throttling**. The targets were 60 and 30 fps. The baseline was captured on the original 12-resident loft before changes. The new loft row isolates the change in the same starting room.

| View | CPU | Mean frame | p95 | FPS | Draws | Triangles | Encoded bytes | JS heap, bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original loft, 12 | 1× | 16.74 ms | 16.7 ms | 59.75 | 17 | 47,994 | 2,504,115 | 39,054,325 |
| Original loft, 12 | 4× | 16.67 ms | 16.7 ms | 60.00 | 18 | 46,816 | 2,504,115 | 28,234,913 |
| Updated loft, 12 | 1× | 16.67 ms | 16.7 ms | 60.00 | 20 | 57,036 | 2,745,985 | 30,924,610 |
| Updated loft, 12 | 4× | 16.74 ms | 16.8 ms | 59.75 | 21 | 52,126 | 2,745,985 | 34,850,268 |
| Headquarters, 40 | 1× | 16.67 ms | 16.8 ms | 60.00 | 54 | 189,522 | 4,123,417 | 71,385,104 |
| Headquarters, 40 | 4× | 16.87 ms | 16.7 ms | 59.26 | 54 | 188,250 | 4,123,417 | 69,224,393 |

[Benchmark](../tests/benchmark.cjs) runs installed headless Chrome 159 on macOS with the Apple M5 Max via ANGLE Metal. The viewport is 1440 × 900 at DPR 1. It records 240 rendered animation frames at each CPU rate after a four-second warmup. Chrome DevTools Protocol applies CPU throttling to the same loaded page. FPS is the reciprocal of the average animation frame interval. Draws and triangles are medians counted at the WebGL 2 entry points, including instanced draws. Encoded size sums navigation and resource body sizes after warmup. JS heap is a point sample, excludes GPU allocations and varies with garbage collection. The frame cap is about 60 Hz. These samples cover a stationary camera with the simulation running. Dragging, zooming and floor changes rebuild the room cache.

To repeat, run `python3 3d/serve.py --guide-only`, then `node tests/benchmark.cjs` and `node tests/benchmark.cjs '?floor=0'` from the checkout with `@playwright/test` available via `NODE_PATH`. See the [build guide](../3d/README.md#standalone-files-and-tests).

## Models and loading

| Model set | GLB bytes | Triangles | Largest mesh set per character | Body draws |
| --- | ---: | ---: | ---: | ---: |
| 60 full | 8,447,460 | 523,935 | 14,573 | 1 |
| 60 compact | 2,921,076 | 140,604 | 3,819 | 1 |

[Per-mesh measurements](model-stats.csv) come from the Blender round trip. The web office loads compact models for visible floors first. A direct Garden opening fetched only seven compact GLBs. Zoomed portraits request full geometry. The static room is rendered into color and depth textures. Animated characters, moving props and lighting reuse that cache. Hidden documents stop submitting frames. The standalone office is **17,300,267 bytes** and Studio is **16,192,986 bytes**, including both model sets, typefaces and runtime.

## Checks

- Khronos validation reported zero warnings and errors across 120 GLBs. The browser checked both sizes for clipping and one body draw. The seating sweep tested 2,234,400 poses covering all 60 characters, two sizes, 35 loft seats, seven activities and 76 samples. The lowest contact gap remained 0.008 world units.
- The [headquarters regression](../tests/headquarters.mjs) checks 160 elevator and 66 stair round trips. Five half-hour simulations observed 1,116 errands with a minimum simultaneous walker separation of 1.642 units. The combined building ran a further simulated half hour with 35 visits and 251 errands, peaking at four travelers. These tests compare moving characters and detect stuck trips in the starter layouts. They do not prove clearance for every custom layout.
- The [browser scenario](../tests/building.cjs) checked legacy save migration, floor shortcuts, sound, weather, lighting, photo output, an elevator visit and both offline downloads. Mobile placement, keyboard access, reduced motion, first-frame recovery and the illustrated fallback have separate tests.
- The [Android game](../android/README.md) passed seven JVM tests. Android lint reported zero errors and four dependency update suggestions. The browser numbers above do not measure Android performance.

## Historical browser measurements

Tests used headless Chromium 147 with SwiftShader, a 1× pixel ratio and a 1440 × 850 viewport on the same Mac. Each portrait value is the median of three 3-second samples after a 600 ms warmup. The test counted paint calls on the visible Pinch avatar and instrumented WebGL indexed draws. The Studio reached the browser's refresh ceiling in both versions.

| Preview | 0.2.0 fps | 0.2.1 fps |
| --- | ---: | ---: |
| Studio at 440 px | 120.0 | 120.0 |
| Chat at 44 px | 92.6 | 120.0 |

The **0.2.1 office** averaged 85.6 fps during one three-second sample with six occupants, a stationary camera and the roster visible. The [0.3.0 loft](loft.png) starts with 12 occupants, 37 movable pieces and a different layout. It needs a fresh browser benchmark. Frame rates depend on the browser, hardware, viewport and current load.
