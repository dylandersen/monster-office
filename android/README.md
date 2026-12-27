# Monster Office for Android

A Kotlin game with an OpenGL ES 3.0 renderer and Material 3 Expressive controls in Jetpack Compose. It works offline. Room layouts and teammates are saved locally on the device.

[Phone](../preview/android-phone.png) · [Unfolded Pixel 9 Pro Fold](../preview/android-fold.png) · [Pixel Tablet](../preview/android-tablet.png)

## Build

Open this directory in Android Studio or use the Gradle wrapper. The tested setup uses JDK 21, the Android SDK 37.1 platform and Node.js 22.15 or later on PATH. Set `ANDROID_HOME` or use Android Studio to write `local.properties`. Gradle downloads its build dependencies on the first build. From the repository root run

```sh
cd android
./gradlew :app:assembleDebug test lintDebug
```

Use Android Studio's Run action or install `app/build/outputs/apk/debug/app-debug.apk`. The app requires Android 10 or later and OpenGL ES 3.0. This is a debug build for local use. It requests no network permission.

## Play

- Use **All floors**, then tap a floor, or press **0** for the building and **1–5** for individual floors. Pinch or scroll to zoom, drag to pan, and tap a character or portrait for a close-up.
- **Invite** opens all seven families. Choose a new teammate to take a free seat or visit one who already has a seat. Select **Activity** for one of the seven looping poses.
- **Follow** tracks an excursion and returns the passenger to the original seat. Alternate trips take the stairs. **Elevator** moves the selected teammate to the next level permanently. The automatic visits leave saved seats unchanged.
- **Perform** plays a signature, **Cheer** cues a celebration, and each floor offers two group performances. **Pause** freezes the scene. **More** controls lighting, weather and optional sound. **Save photo** writes a clean PNG to Pictures/Monster Office.
- Under **Edit**, drag a piece or move a monster onto another seat. **Restore furniture** returns the room's pieces to their starting positions. The web editor also offers adding or deleting items, finishes, rotation, undo, drop physics and JSON transfer. Android has its own save.

The compact layout puts the controls below the stage. Wide screens get a second pane. A separating vertical hinge divides the stage and controls, and a tabletop hinge places the controls below the fold. The app respects disabled system animations for ambient motion.

## Assets and tests

Gradle runs [sculpt.mjs](sculpt.mjs) to compile art into binary mesh buffers, instance batches, portraits and motion tracks. Node.js runs only at build time. The Kotlin renderer loads geometry on demand, caches static color and depth, and uses the shared vertex shader for gaze, secondary motion and body deformation. On the single loft, 5,590 static instances are grouped into 33 draws per refresh.

Walking to and from the lift and stairs uses the current room geometry. The 20 classic breaks use 70 recorded routes. The player skips a route if edited furniture blocks it or if a required seat or destination moved. The roof dance uses its seated choreography if the original floor formation is unavailable. The web version also simulates simultaneous errands, conversations and deliveries between floors.

Seven JVM tests exercise the 160 possible starter visits to other levels, stair direction, furniture, endpoint and door timing, and the recorded paths. Android 16 emulators used for visual checks were Pixel 9 Pro, unfolded Pixel 9 Pro Fold and Pixel Tablet. Hardware performance and partially folded postures are unverified.

## Dependencies

Original art and game code use the repository's [MIT license](../LICENSE). The Android app uses Kotlin, AndroidX Activity, Compose, Material 3 and WindowManager. These projects and the Gradle wrapper use the Apache License 2.0. See the wrapper [license](gradle/wrapper/LICENSE) and [notices](gradle/wrapper/NOTICE). The offline art compiler uses the existing [Three.js runtime](../3d/vendor/THREE-LICENSE.txt). No third-party art or audio was added.
