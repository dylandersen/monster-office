# Monster Office 3D

All 24 Monster Office avatars have editable Blender meshes and animated glTF exports sampled at 60 fps. Each four-second turntable loop has a full vertical-axis turn with eased starts and stops, two squash-and-stretch hops, and blinks.

## Open in Blender

Open `monster-office.blend` in Blender 5.3. The **Monster Office • Roster** scene shows all 24 characters. Switch to **Moss • Turntable** for a close-up studio camera and lighting setup. Press Space in the viewport to play the timeline.

The Outliner has one asset collection per character. Expand its **Anchor**, **Hop**, and **Spin** objects to edit the placement, bounce, and yaw. The eye meshes have individual blink actions. The sculpted bodies and accessories use a continuous rounded surface through the front, sides and back. The builder derives their thickness from the original outlines and keeps more triangles along tight curves. Ripple's body and tail form a single mesh with a painted color transition.

The `models/` folder contains one GLB per character. Each includes a single **Spin & bounce** animation clip that starts and ends facing forward. Import a file from Blender's **File → Import → glTF 2.0** menu, or load the same file in a browser or game engine.

## Try the chat demo

Run `python3 3d/serve.py` from the repository root and open the [Studio chat demo](http://127.0.0.1:4173/3d/#chat-demo). While a reply is in progress, a tightly framed 36 px avatar and a short activity label appear directly below the latest message. The header shows the same character at 44 px. The demo holds each active phase briefly so the motion is easy to see.

On a Mac with Apple Intelligence available and the Swift compiler installed, the server compiles a small Foundation Models helper that streams replies on-device. The conversation stays in the current page and on the local Mac. **New chat** clears it, and changing the character starts a fresh conversation. A static host or a launch with `--guide-only` uses the built-in Studio guide.

## Embed a 3D avatar on your site

For React, see the [MonsterOffice package](../packages/monster-office/README.md).

For a standalone web component, copy `3d/element.js`, `3d/stage.js`, `3d/model-source.js`, `3d/motion.js`, `3d/vendor/`, `3d/models/` and the sibling `avatar/` folder. The custom element loads its model when it enters the viewport and falls back to the matching 2D portrait on browsers without WebGL. Serve the files through your site's dev server or static host.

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

const labels = { idle: 'Ready', thinking: 'Thinking…', working: 'Working…' };

function showActivity(state) {
  avatar.setAttribute('state', state);
  status.textContent = labels[state];
}
```

Call `showActivity('thinking')` when a request starts and while the app waits for a reply. Call `showActivity('working')` when a tool starts or answer text begins streaming. Return to `idle` on completion, cancellation, or failure. Handle the error message in your chat UI. Both the pose and adjacent text update through the same state change.

Thinking uses a held upward glance and asymmetric eyelids. Working uses a focused lean and short alternating hops. The browser blends between the current and next pose over 240 ms and evaluates the motion at each display refresh. Chat states use still poses when the device requests reduced motion. Offscreen and hidden-tab playback pauses.

The `inline` attribute fits the character tightly into a transparent square and uses compact chat motion. For a larger transparent preview with full turntable motion, use `framing="portrait"`, omit `state`, and set `spin` and `bounce` independently. The GLB contains the authored turntable clip. Add `paused` to freeze the 3D pose, or `interactive tabindex="0"` to enable drag and arrow-key rotation. Character IDs match the [2D roster](../README.md#character-ids).

## Grok Bot’s avatar pattern

xAI describes using the avatar’s motion to show whether a bot is idle, thinking, working, waiting, blocked, or done. The current action can be revealed on hover when the user wants more detail. The published design write-up describes the behavior. It leaves the production embed and frame rate unspecified. [Designing Grok Bot](https://grok.com/news/designing-grok-bot#what-are-they-doing)

If your app uses xAI's API, its Responses SDK exposes `text` and `client_tool_call` events. Map those to `working` in your app's existing request lifecycle. Return to `idle` when the whole turn finishes, including any follow-up tool calls. [xAI TypeScript SDK streaming example](https://github.com/xai-org/xai-sdk-ts#tool-call-loop)

## Rebuild the assets

Run `node 3d/build.mjs` from the repository root. The script reads the same character designs as the 2D gallery and uses your local Blender installation to regenerate the project and GLBs. Set the `BLENDER_BIN` environment variable if Blender is installed in a custom location.

The 3D studio is at `/3d/` when the repository is served. Its WebGL runtime bundles Three.js 0.187.0 and GLTFLoader under the [Three.js MIT license](vendor/THREE-LICENSE.txt). The bundle entry is in `vendor/runtime-entry.mjs`.
