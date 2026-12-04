# MonsterOffice

![MonsterOffice. Moss, Nova, Orbit, Nori and Pip pose on pastel stands.](preview/monster-office-hero.png)

Give your chat agent a face that can tell you what it’s doing. Ripple glances up while it thinks, leans into a hop while it works, and settles down when the reply arrives. Swap one prop to give the same gestures to a ladybird, a steamed bun, or a tiny ringed planet.

MonsterOffice includes **24 original characters**, a React component, transparent 2D portraits, and editable Blender models. Created by [Dylan Andersen](https://github.com/dylandersen) and released under the [MIT License](LICENSE).

**[Open the 3D Studio](https://dylandersen.github.io/monster-office/3d/) · [Try the chat demo](https://dylandersen.github.io/monster-office/3d/#chat-demo)**

[Install](#install) · [Chat states](#show-what-your-agent-is-doing) · [Character IDs](#character-ids) · [Customize a monster](#customize-a-monster)

## Install

Install [monster-office](https://www.npmjs.com/package/monster-office) in a React 18 or 19 app.

```sh
npm install monster-office
```

```jsx
import { MonsterOffice } from 'monster-office';

export function AgentAvatar({ busy }) {
  return <MonsterOffice type="ripple" state={busy ? 'working' : 'default'} size={36} />;
}
```

That gives you a transparent, 36 px animated avatar. The component loads its renderer and selected model on demand when it enters the viewport. The package includes the assets and TypeScript declarations. It also works on server-rendered React pages, reserving the avatar’s space before hydration. Browsers without WebGL show the matching 2D illustration.

## Show what your agent is doing

Keep one avatar mounted and change its state as a request progresses. The component blends between chat poses and follows the viewer’s reduced-motion preference.

| State | When to use it | What you’ll see |
| --- | --- | --- |
| `default` or `idle` | Ready for a message | Gentle breathing and an occasional blink |
| `thinking` | Waiting for a reply to begin | A tilted head, upward glance and uneven eyelids |
| `working` | Running a tool or streaming an answer | A focused forward lean and little alternating hops |
| `turntable` | Showing a character in a picker or profile | A four-second 360° spin with two bounces, authored at 60 fps |

For an inline activity indicator, pair the motion with a short label. The label tells people what’s happening even with animation turned off.

```tsx
import { MonsterOffice, type MonsterState } from 'monster-office';

export function AgentActivity({ state, label }: { state: MonsterState; label: string }) {
  return (
    <span role="status" style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
      <MonsterOffice type="nori" state={state} size={36} aria-hidden="true" />
      {label}
    </span>
  );
}

// <AgentActivity state="working" label="Checking flight options…" />
```

| Prop | Default | Accepts |
| --- | --- | --- |
| `type` | `"moss"` | Any of the 24 character IDs below |
| `state` | `"default"` | Any state in the table above |
| `size` | `64` | A pixel count or CSS length such as `"2.5rem"` |
| `paused` | `false` | Set to `true` to freeze the pose |

You can also pass a ref, `className`, `style`, or an accessible name such as `aria-label="Nori is thinking"`. TypeScript exports include `MonsterType`, `MonsterState`, and `MonsterOfficeProps`.

## Character IDs

![The full MonsterOffice cast, rendered from the Blender project](preview/roster-3d.png)

| Garden | Pantry | Space | Tidepool |
| --- | --- | --- | --- |
| `moss` | `pip` | `orbit` | `nori` |
| `fig` | `mallow` | `nova` | `ripple` |
| `pebble` | `dumpling` | `wisp` | `kelp` |
| `dot` | `taffy` | `fizz` | `puddle` |
| `truffle` | `crumb` | `beacon` | `inky` |
| `bramble` | `sorbet` | `eclipse` | `scallop` |

## Try the studio

Pick a character and drag to rotate it in the [live 3D Studio](https://dylandersen.github.io/monster-office/3d/). In the [chat demo](https://dylandersen.github.io/monster-office/3d/#chat-demo), send a message to see the avatar shift from thinking to working and back to idle. The hosted demo uses the built-in Studio guide.

To run the same demo locally, clone the project and start it with Python 3.

```sh
git clone https://github.com/dylandersen/monster-office.git
cd monster-office
python3 3d/serve.py --guide-only
```

- **Collection** lets you browse by habitat, compare portraits at 32, 64 and 120 px, and export a transparent PNG. [Open the local collection](http://127.0.0.1:4173/#collection)
- **3D Studio** lets you drag a model around, switch poses and toggle spin and bounce independently. [Open the local studio](http://127.0.0.1:4173/3d/)
- **Chat demo** shows the small thinking and working indicator beneath the latest message. Guide mode uses built-in replies. On a supported Mac with Apple Intelligence enabled and Swift installed, omit `--guide-only` to use on-device replies. [Open the local chat](http://127.0.0.1:4173/3d/#chat-demo)

For a look at the motion before cloning, [download Moss’s 60 fps turntable clip](https://raw.githubusercontent.com/dylandersen/monster-office/v0.1.0/preview/moss-turntable.mp4).

## Customize a monster

**Change a palette.** The 2D illustrator and 3D builder read the same character definitions. For example, open [avatar/monsters.js](avatar/monsters.js), find `moss`, and replace its `colors` and `accent` values. These give Moss a lavender body and plum leaves.

```js
colors: ['#eee6ff', '#bc9ae7', '#735698'],
accent: '#79568c',
```

Reload the local collection to see the 2D change. To bring it into 3D and make an installable package from your edit, run the following from the repository root with Node.js 22.12+ and Blender 5.3 installed.

```sh
node 3d/build.mjs
cd packages/monster-office
npm pack --pack-destination ../../downloads
```

The first command regenerates the Blender project and the GLBs. Save hand-sculpted edits in a separate blend file before running it. If Blender is installed in a custom location, set `BLENDER_BIN` to its executable. The second command rebuilds the React package from those exports. Install your own build in an app with `npm install /path/to/monster-office/downloads/monster-office-0.1.0.tgz`.

**Change a silhouette.** Each `body` is an SVG-style path in a 100 × 100 design space. Use `back` and `front` for layered features, `marks` for spots or stripes, and `face` for the eyes’ horizontal center, vertical anchor and spacing. To add a character, copy a definition under a new lowercase ID. The React package generates its character type from the roster. Add the ID to the optional 2D React wrapper if you use it. [Character definitions](avatar/monsters.js) · [2D React wrapper](avatar/react.tsx)

**Change a gesture.** The browser’s thinking and working poses are keyframed in JavaScript. For a slower thinking glance, extend the hold in `thinkingKeys`. Run the pack command to include the change. For the authored spin, bounce, or blink, edit the timeline in Blender or the keyframes in the Blender builder. [Chat motion](3d/motion.js) · [Blender project](3d/monster-office.blend) · [Blender builder](3d/build.py)

## Use the assets outside React

| What you need | Where to start |
| --- | --- |
| A 3D avatar in plain HTML | Follow the [3D web component example](3d/README.md#embed-a-3d-avatar-on-your-site). |
| An animated model for another renderer | Import a [character GLB](3d/models/) with its baked `Spin & bounce` clip. |
| A lightweight 2D avatar | Copy the [avatar directory](avatar/), then use the example below. The 2D renderer also supports `sleeping`. |
| An editable Blender scene | Open the [roster project](3d/monster-office.blend) and select a named character collection. [Blender guide](3d/README.md#open-in-blender) |

```html
<script type="module" src="./avatar/index.js"></script>
<bot-avatar type="orbit" state="thinking" size="40" inline></bot-avatar>
```

For a still image, import `avatarPNG` from the same module. It returns a transparent PNG blob.

```js
import { avatarPNG } from './avatar/index.js';

const portrait = await avatarPNG('orbit', { state: 'thinking', size: 512, inline: true });
```

## Credits and license

MonsterOffice code and character artwork are released under the MIT License by **Dylan Andersen**. You can use, modify and redistribute them, including in commercial projects, with the copyright and license notice included. [MIT License](LICENSE)

The eye style was inspired by Jakub Antalik’s [bot-avatars](https://github.com/Jakubantalik/Libraries.dev/tree/main/packages/bot-avatars). The 3D renderer bundles Three.js under its [MIT license](3d/vendor/THREE-LICENSE.txt). The gallery typefaces are distributed under the SIL Open Font License. [Young Serif](fonts/young-serif-OFL.txt) · [Bricolage Grotesque](fonts/bricolage-grotesque-OFL.txt) · [DM Sans](fonts/dm-sans-OFL.txt)
