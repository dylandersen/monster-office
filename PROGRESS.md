# Living headquarters
Started Dec 27, 02:17 PST. Local branch feature/living-headquarters. No publishing.
- Before edits, tests/benchmark.cjs (NODE_PATH=/tmp/monster-tools/node_modules), Chrome 159, Apple M5 Max / ANGLE Metal, 1440×900, DPR 1. Original starter 12 actors, 240 frames. 16.74 ms / 59.75 fps, 17 median draws, 47,994 triangles, 2,504,115 encoded bytes, 39.1 MB JS heap. 4× CPU 16.67 ms / 60 fps, 18 draws, 46,816 triangles, 28.2 MB JS heap. Heap is a snapshot, excludes GPU allocations.
- Native first. Generate mesh buffers at build time from shared art, Kotlin runtime with GLES and Compose. Next verify two-floor slice on device and browser, then expand.
- 02:30. Native GLES 3 + Compose game built and launched on unfolded Pixel 9 Pro Fold. Corrected shader integer precision and exact trip endpoints. Two JVM tests pass. Shared full meshes, static color/depth, seat swaps, drag furniture, elevator, jump, portraits.
