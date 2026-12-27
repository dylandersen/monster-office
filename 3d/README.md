# MonsterOffice 3D

[Open the office](https://dylandersen.github.io/monster-office/office/) · [3D Studio](https://dylandersen.github.io/monster-office/3d/) · [Chat demo](https://dylandersen.github.io/monster-office/3d/#chat-demo) · [Collection](https://dylandersen.github.io/monster-office/#collection)

**Downloads for 0.4.0** · [Standalone Studio](../downloads/monster-office-studio.html) · [Standalone workroom](../downloads/monster-office-workroom.html) · [3D source kit](monster-office-3d-kit.zip)

Save either HTML file and open it directly in a browser. Both include all 60 characters at two resolutions. The Studio lets you turn, tilt and download an individual model. The [workroom](../README.md#the-workroom) lets you arrange a team and furnish five floors.

Each GLB includes a four-second turntable clip sampled at 60 frames per second, with a full vertical-axis turn, two squash-and-stretch hops and blinks. The [seven activities](motion.js) and [keyboard gestures](../office/hands.js) run in JavaScript. The GLB contains the turntable animation only.

## Open in Blender

### Characters

Open [monster-office.blend](monster-office.blend) in Blender 5.3. The **Monster Office • Roster** scene shows all 60 characters. Switch to **Moss • Turntable** for a close-up studio camera and lighting setup. Press Space in the viewport to play the timeline.

The Outliner has one asset collection per character. Expand its **Anchor**, **Hop**, and **Spin** objects to edit the placement, bounce, and yaw. The eye meshes have individual blink actions. The sculpted bodies and accessories use a continuous rounded surface through the front, sides and back. The builder derives their thickness from the original outlines and keeps more triangles along tight curves. Ripple's body and tail form a single mesh with a painted color transition.

The clay has raised markings, shaded undersides and soft shadows where parts meet. The enamel eyes have two painted catchlights and pick up a moving reflection in the browser. Edit the **Pigment** color attribute in Blender or adjust the source palette and run the builder again. The floating droplet on Puddle and star on Eclipse are separate ornaments.

The [eight face variations](../preview/eyes-3d.png) use the `features` entries in [avatar/monsters.js](../avatar/monsters.js). The canvas illustrator and Blender builder share the eye radii, curvature, tilt, iris color and mouth paths. To change Flit’s fangs, for example, edit the `tooth` path in `features.flit` and rebuild the roster.

### Workroom

Open [workroom.blend](../office/workroom.blend) for a static, editable version of the original starter loft. Use the **Overview**, **Workstations**, **Chair**, **Sunroom** and **Flit** cameras to inspect the [whole loft](../preview/loft.png), [laptops and chairs](../preview/workstations.png) and [sofa](../preview/flit-sofa.png). [Open the seven neutral hand shapes](../office/hands.blend) for sculpting. The Outliner separates the architecture, furniture assemblies and seated characters. A layout saved in the browser is a JSON file for the office editor. The Blender project reflects the starter scene at build time.

The browser fits each character to its seat and measures the lowest points of its moving body against the cushion. At workstations, [seven Blender hand shapes](../preview/hands.png) use character-specific shoulder and reach settings. Thinking rests both hands on the keyboard, working alternates taps, and reading reaches with one hand. The arms withdraw in other activities.

[Headquarters](../office/headquarters.blend) contains the elevator, stair flights and seven new furniture assemblies. The code in [furniture.js](../office/furniture.js) combines their meshes with the walls, floors and small details. Edit the builders to regenerate the web and Android assets. The original workroom snapshot remains a separate, editable copy.

## Model formats and rendering

Each GLB contains three meshes and two materials. It keeps both blinking eyes independent. The web renderer batches those meshes into **one draw per avatar**, with the eyelid scales controlled by the original animation. The [shared vertex shader](acting.js) bends and twists the upper body, delays the tips, and moves the gaze and mouth. A fixed lower rim keeps seat contact stable. [Seating tests](../tests/seating.mjs) compare the deformed mesh against that shortcut. The optional stage shadow draws separately. Positions use 16 bits per axis and normals and colors use 8 bits per channel. The files use `KHR_mesh_quantization` and need no external textures. The Blender project keeps the individual pieces editable.

The [full portraits](models/) and [compact models](models/small/) include a **Spin & bounce** clip that starts and ends facing forward. The exporter removes redundant keys on holds and retains every spin sample. The office loads compact models first and can upgrade visible characters when you zoom in. Import a file from Blender’s **File → Import → glTF 2.0** menu, or load the same file in a browser or game engine. [Model sizes and rendering costs](../preview/performance.md)

## Try the chat demo

Open the [standalone Studio](../downloads/monster-office-studio.html) and choose **Chat demo**, or run `python3 3d/serve.py` from the repository root and open the [local chat demo](http://127.0.0.1:4173/3d/#chat-demo). While a reply is in progress, a tightly framed 36 px avatar and a short activity label appear directly below the latest message. The header shows the same character at 44 px. The demo steps through thinking, working and idle. Use the Studio pose controls to preview all seven activities.

On a Mac with Apple Intelligence available and the Swift compiler installed, the server compiles a small Foundation Models helper that streams replies on-device. The conversation stays in the current page and on the local Mac. **New chat** clears it, and changing the character starts a fresh conversation. A static host or a launch with `--guide-only` uses the built-in Studio guide.

## Embed a 3D avatar on your site

For React, see the [MonsterOffice package](../packages/monster-office/README.md).

For a standalone web component, copy `3d/element.js`, `3d/stage.js`, `3d/software.js`, `3d/clay.js`, `3d/model-source.js`, `3d/motion.js`, `3d/acting.js`, `3d/vendor/`, `3d/models/` and the sibling `avatar/` folder. The custom element switches between compact and full models when the larger dimension crosses 96 CSS pixels. Serve the files through your site's dev server or static host.

Interactive previews start immediately. Drag horizontally to turn and vertically to tilt, or use the arrow keys. Home restores the default view. If WebGL 2 is unavailable, the interactive Studio still rotates the compact model using a software renderer. Embedded chat avatars load on entering the viewport and fall back to illustrated portraits on browsers without WebGL.

```html
<script type="module" src="./3d/element.js"></script>
<monster-avatar-3d
  id="assistant-avatar"
  type="nori"
  size="44"
  inline
  state="idle"
  aria-hidden="true"
></monster-avatar-3d>
<span id="assistant-status" role="status">Ready</span>
```

Keep the avatar mounted and update its state with your chat app's activity events.

```js
const avatar = document.querySelector('#assistant-avatar');
const status = document.querySelector('#assistant-status');

const labels = {
  idle: 'Ready', listening: 'Listening…', thinking: 'Thinking…', reading: 'Reading…',
  working: 'Working…', waiting: 'Awaiting approval', celebrating: 'Task complete!',
};

function showActivity(state) {
  avatar.setAttribute('state', state);
  status.textContent = labels[state];
}
```

Call `showActivity('thinking')` when a request starts and while the app waits for a reply. Call `showActivity('working')` when a tool starts or answer text begins streaming. Return to `idle` on completion, cancellation, or failure. Handle the error message in your chat UI. Both the pose and adjacent text update through the same state change.

Thinking uses a held upward glance and asymmetric eyelids. Working uses a focused lean and short alternating hops. The browser blends between the current and next pose over 240 ms and evaluates the motion at each display refresh. Chat states use still poses when the device requests reduced motion. Offscreen and hidden-tab playback pauses.

Listening leans toward the speaker and nods twice. Reading scans two lines. Waiting shifts weight and checks to either side. Celebrating makes a quick hop, lands, and settles. Keep the state active while its corresponding event is in progress. For a single success animation, return to idle after 2.4 seconds. In the office, `seated: true` constrains body movement near furniture.

The `inline` attribute fits the character tightly into a transparent square and uses compact chat motion. For a larger transparent preview with full turntable motion, use `framing="portrait"`, omit `state`, and set `spin` and `bounce` independently. The GLB contains the authored turntable clip. Add `paused` to freeze the 3D pose, or `interactive tabindex="0"` to enable drag and arrow-key rotation. Character IDs match the [2D roster](../README.md#character-ids).

## Grok Bot’s avatar pattern

xAI describes using the avatar’s motion to show whether a bot is idle, thinking, working, waiting, blocked, or done. The current action can be revealed on hover when the user wants more detail. The published design write-up describes the behavior. It leaves the production embed and frame rate unspecified. [Designing Grok Bot](https://grok.com/news/designing-grok-bot#what-are-they-doing)

If your app uses xAI's API, its Responses SDK exposes `text` and `client_tool_call` events. Map those to `working` in your app's existing request lifecycle. Return to `idle` when the whole turn finishes, including any follow-up tool calls. [xAI TypeScript SDK streaming example](https://github.com/xai-org/xai-sdk-ts#tool-call-loop)

## Rebuild the assets

Run these commands from the repository root with Node.js 22.15+ and Blender 5.3. The builders overwrite generated files, so keep hand-edited Blender projects under separate names.

### Roster and models

Run `node 3d/build.mjs` to regenerate the roster project and both GLB sizes from the same character designs as the 2D gallery. Set `BLENDER_BIN` if Blender is installed in a custom location. In the commands below, use the path to that executable if `blender` is unavailable on your PATH.

Check the exported geometry, materials and four-second loop with a clean background Blender process. This also updates the [per-mesh triangle counts and dimensions](../preview/model-stats.csv). The last column gives the full character file size, repeated for each mesh.

```sh
blender --background --factory-startup --python-exit-code 1 --python 3d/check-models.py
```

### Hands, furnishings and loft

Rebuild the hand meshes and furniture parts if their Blender scripts changed. To save an editable set of the seven neutral hand sculpts, append `-- --blend /path/to/hands.blend` to the first command.

The snapshot script reads the starter layout and local GLBs, poses the team and writes the geometry for Blender. The room builder saves `office/workroom.blend` and renders three views beside the temporary JSON file. The catalog script uses that project to render the **Items** thumbnails.

```sh
blender --background --factory-startup --python-exit-code 1 --python office/build-hands.py -- --blend "$PWD/office/hands.blend"
blender --background --factory-startup --python-exit-code 1 --python office/build-fittings.py
workdir=$(mktemp -d)
node office/snapshot.mjs "$workdir/room.json"
blender --background --factory-startup --python-exit-code 1 --python office/build-room.py -- "$workdir/room.json"
blender --background office/workroom.blend --python-exit-code 1 --python office/build-catalog.py
```

### Headquarters

Run the scripts below with Blender 5.3.1 in a separate background process. The first builds both the editable collections and the runtime geometry. The second renders the catalog and contact sheets. The original workroom snapshot and the headquarters collections have separate builders.

```sh
blender --background --factory-startup --python-exit-code 1 --python office/build-headquarters.py
blender --background --factory-startup office/headquarters.blend --python-exit-code 1 --python office/headquarters-catalog.py
node 3d/proofs.mjs
```

### Standalone files and tests

Use Node.js 22.15+ and keep the tools outside the checkout. The Three.js runtime is vendored. Its existing build can be reused.

```sh
tools=$(mktemp -d)
npm install --prefix "$tools" esbuild jsdom @playwright/test gltf-validator
export NODE_PATH="$tools/node_modules"
node 3d/build-standalone.mjs
node office/build-standalone.mjs
node tests/validate-models.cjs
node tests/seating.mjs
node tests/routines.mjs
node tests/drop.mjs
node tests/headquarters.mjs
node tests/office-life.cjs
node tests/studio.cjs
node tests/office-startup.cjs
```

Run `python3 3d/serve.py --guide-only` in a second terminal. The following commands use Playwright, local Chrome and Chromium. Install Chromium with `"$tools/node_modules/.bin/playwright" install chromium` when needed. The video renderer also needs local FFmpeg.

```sh
node tests/browser.cjs
node tests/building.cjs
node tests/performances.cjs
node tests/benchmark.cjs
node tests/benchmark.cjs '?floor=0'
node preview/capture.cjs stills
node preview/capture.cjs movie
(cd packages/monster-office && npm pack --pack-destination ../../downloads)
npm install --prefix "$tools" ./downloads/monster-office-0.4.0.tgz react@19 react-dom@19
node tests/package.cjs
python3 3d/package-kits.py
```

The game is independent of the React package. [Build the native app](../android/README.md) separately after changing meshes, shared motions or layouts.

The 3D studio is at `/3d/` when the repository is served. Its WebGL runtime bundles Three.js 0.187.0 and GLTFLoader under the [Three.js MIT license](vendor/THREE-LICENSE.txt). The bundle entry is in `vendor/runtime-entry.mjs`.
