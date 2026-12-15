# MonsterOffice

![MonsterOffice. Moss, Orbit, Bloom, Pinch and Lumen pose on pastel stands.](preview/monster-office-hero.png)

Give your chat agent a face that shows what it’s doing. Ripple glances up while thinking, scans two lines while reading and lands a small hop when the task is done. In the workroom, you can seat a whole team at laptops, around a meeting table or in the sunroom.

MonsterOffice includes **30 original characters**, seven activities, a React component, transparent 2D portraits and editable Blender projects. Created by [Dylan Andersen](https://github.com/dylandersen) and released under the [MIT License](LICENSE).

[Open the office](https://dylandersen.github.io/monster-office/office/) · [3D Studio](https://dylandersen.github.io/monster-office/3d/) · [Chat demo](https://dylandersen.github.io/monster-office/3d/#chat-demo) · [Collection](https://dylandersen.github.io/monster-office/#collection)

**Downloads for 0.3.0** · [Download the workroom](downloads/monster-office-workroom.html) · [Download the 3D Studio and chat demo](downloads/monster-office-studio.html) · [Get the full 3D kit](3d/monster-office-3d-kit.zip)

Save either HTML file and open it directly in a browser. Each file includes the renderer, fonts and both sizes of all 30 models. The [npm package](https://www.npmjs.com/package/monster-office) is still on an earlier release.

[Install](#install) · [Chat states](#show-what-your-agent-is-doing) · [Character IDs](#character-ids) · [The workroom](#the-workroom) · [Customize a monster](#customize-a-monster)

## Install

For React 18 or 19, save the [0.3.0 preview tarball](downloads/monster-office-0.3.0.tgz) in your app directory and install it locally.

```sh
npm install ./monster-office-0.3.0.tgz
```

```jsx
import { MonsterOffice } from 'monster-office';

export function AgentAvatar({ busy }) {
  return <MonsterOffice type="ripple" state={busy ? 'working' : 'default'} size={36} />;
}
```

That gives you a transparent, 36 px animated avatar. The component loads its renderer and selected model on demand when it enters the viewport. It switches from the compact model to the full one above 96 CSS pixels. The package includes the assets and TypeScript declarations. It also works on server-rendered React pages, reserving the avatar’s space before hydration. Browsers without WebGL show the matching 2D illustration.

## Show what your agent is doing

Keep one avatar mounted and change its state as a request progresses. The component blends between chat poses and follows the viewer’s reduced-motion preference.

| State | When to use it | What you’ll see |
| --- | --- | --- |
| `default` or `idle` | Ready for a message | Gentle breathing and an occasional blink |
| `listening` | Receiving a request | A lean toward the speaker and two nods |
| `thinking` | Planning a response | A tilted head, upward glance and uneven eyelids |
| `reading` | Reviewing a document or tool result | A two-line scan with a quick glance back to the margin |
| `working` | Running a tool or streaming an answer | A focused forward lean and little alternating hops |
| `waiting` | Awaiting approval or another service | A shift in weight and a glance to one side |
| `celebrating` | Marking a successful task | A quick hop, landing and settle |
| `turntable` | Showing a character in a picker or profile | A four-second 360° spin with two bounces, authored at 60 fps |

Activities repeat until you change the state. For a single celebration, switch back to `idle` after 2.4 seconds. Pair the avatar with a short label so people can follow the task with animation turned off.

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
| `type` | `"moss"` | Any of the 30 character IDs below |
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
| `bloom` | `boba` | `flit` | `pinch` |
| — | `miso` | — | `lumen` |

[Compare the 2D portraits](preview/roster.png) · [See the eight new expressions](preview/eyes-3d.png)

Nori, Orbit, Dumpling, Pebble, Bloom, Boba, Flit and Pinch have individual eye and mouth shapes in both illustrations and 3D. Look for Orbit’s star reflections, Flit’s paired fangs and Boba’s round mouth.

## Try the studio

Open the [standalone Studio](downloads/monster-office-studio.html), pick a character and drag sideways to turn it or vertically to tilt it. With the portrait focused, use the arrow keys to rotate and **Home** to reset. Try any of the seven activities, or choose **Turntable** to control spin and bounce independently. If WebGL 2 is unavailable, the Studio can still rotate the compact model in software.

To run the gallery, Studio and workroom together, start the local server from the root of this checkout with Python 3.

```sh
python3 3d/serve.py --guide-only
```

- **Collection** lets you browse by habitat, compare portraits at 32, 64 and 120 px, and export a transparent PNG. [Open the local collection](http://127.0.0.1:4173/#collection)
- **Ripple** has a continuous 2D outline from the wings to the tail tip. [Open Ripple's local preview](http://127.0.0.1:4173/?type=ripple) · [Inspect the tail in four poses](preview/ripple-2d.png)
- **3D Studio** can open on a specific character and activity. [Try Flit reading](https://dylandersen.github.io/monster-office/3d/?type=flit&state=reading)
- **Chat demo** shows the small thinking and working indicator beneath the latest message. Guide mode uses built-in replies. On a supported Mac with Apple Intelligence enabled and Swift installed, omit `--guide-only` to use on-device replies. [Open the local chat](http://127.0.0.1:4173/3d/#chat-demo)

For a look at the motion, [download Moss’s 60 fps turntable clip](preview/moss-turntable.mp4). [Compare model sizes and rendering performance](preview/performance.md).

## The workroom

![The loft, a cutaway office with workstations, a meeting table, an atrium and a sunroom](preview/loft.png)

[Open the office](https://dylandersen.github.io/monster-office/office/) · [Download the standalone office](downloads/monster-office-workroom.html) · [Edit the loft in Blender](office/workroom.blend)

The loft starts with 12 monsters and 35 seats, enough for all 30 characters. There are 20 workstations, six chairs around the meeting table, four sofas and an ottoman. The [office editor](office/) runs separately from the React component and simulates each character’s activity.

### Office breaks

Up to three monsters take spontaneous breaks at once. Everyone in the room gets a turn, including teammates at the meeting table and on the sofas. The loft shuffles activities and favors monsters with fewer turns. It skips busy partners, reserved seats and blocked routes. Pause freezes the action.

Drop a monster from the roster or a seat anywhere in the 3D loft. A monster dropped on a tabletop slides off, tumbles, gets back up and shakes off the landing. It then looks around and walks to a reserved seat. In a full room a seated monster can return to its original chair. New arrivals can stand on the floor if no chair is reachable.

| Event | What happens |
| --- | --- |
| Coffee run | Pick up a mug, take a sip and carry it back. |
| Ask a question | Visit a coworker. A question mark appears, then the coworker turns and answers. |
| Power nap | Hop onto a free sofa cushion, close both eyes and snooze for a few seconds. |
| Water the bonsai | Tip a cup over the pot and sprinkle the roots. |
| Pick a record | Head to the turntable and dance to the beat. |
| Brainstorm | Ponder the whiteboard and jump when an idea strikes. |
| Borrow a book | Browse the shelf and bring back an open book. |
| Tea break | Visit the tea service for a cup of green tea. |
| Give a compliment | Send a star to a coworker and get a heart back. |
| Smell the flowers | Lean in for a sniff by a floor plant. |
| Stretch break | Go to a rug and stretch from side to side. |
| Check in with the team | Exchange a nod with someone at the meeting table. |
| Sketch the bonsai | Open a sketchbook and draw the tree. |
| Share a joke | Visit a desk and bounce with laughter together. |
| Meditate | Close both eyes and hover above the ottoman. |
| Juggle three balls | Put on a little circus act on the rug. |
| Pollen sneeze | Sniff a plant and sneeze in a cloud of petals. |
| Disco tornado | Spin to the music in a burst of confetti. |
| Espresso hiccups | Get a case of the hiccups at the espresso machine. |
| Copycat challenge | Visit a teammate who mimics each wiggle a beat later. |

[Watch two Blender animation studies](preview/office-breaks.mp4) · [See the juniper up close](preview/bonsai.png)

To preview a specific break first, add `?event=coffee`, `?event=chat`, `?event=sleep` or a URL-encoded event name to the office URL. The live 3D room animates each route from the current layout.

### Look around

Start in **Whole office** or jump to a view such as **Workstations** or **Bonsai**. Drag the floor to rotate. Scroll, pinch or use **−** and **+** to zoom from 65% to 800%. Above 100%, drag to pan and Shift-drag to rotate. **Fit room** restores the starting view. Select a seated monster and choose **Zoom to** for a close-up.

### Place the team

In **Monsters**, drag a character onto a seat or tap the character and then the seat. With a keyboard, press Enter on a monster, Tab to the desired seat and press Enter again. Drag between occupied seats to swap them. Select a seated monster to change its activity, move it or return it to the roster.

**Team scenes** rearranges the current team and assigns activities in one step. **Focus** fills the workstations first, **Stand-up** gathers the team around the meeting table, and **Wrap-up** gives priority to the lounge. **Clear seats** returns everyone to the roster and leaves the furniture in place. Use **Undo** to restore the previous scene.

At a workstation, a thinking monster rests both hands on the keyboard. Working alternates taps, reading uses one hand and the other activities draw the arms back. Seven Blender hand shapes include fins for Ripple and leaf-like fingers for Moss. [Inspect the hands](preview/hands.png) · [See the chair close-up](preview/chair.png) · [Visit the sunroom](preview/sunroom.png) · [See the workstations](preview/workstations.png) · [See Flit on the sofa](preview/flit-sofa.png)

### Furnish the room

Drag furniture directly in the loft from either tab. Click an item to edit it. Open **Items** to add furniture from 14 types. Click a thumbnail to add an item nearby or drag it into place. The 3D view keeps each object at its current scale as you drag. A workstation moves with its laptop, chair and occupant. Select a desk, bookshelf, coffee bar or plant to change its accessories or style. Rugs slide underneath furniture. Walls and built-in fixtures stay fixed.

| Action | Controls |
| --- | --- |
| Change the finish | Select an item and choose one of 12 swatches. |
| Reposition | Drag or use the arrow keys. Hold Shift for larger steps. |
| Turn 45° | Select **Rotate** or press R. |
| Copy or remove | Select **Duplicate** or **Delete**. Deleting furniture returns its occupants to the roster. |
| Undo or redo | Use the toolbar, Ctrl/⌘+Z or Ctrl/⌘+Shift+Z. |

The browser remembers furniture, occupants and activities when local storage is available. **Save layout** downloads a JSON file. Use **Load** to restore it or move it between the standalone and server versions, which have separate storage. **Reset room** returns to the starter layout.

If the WebGL 2 renderer cannot start, an illustrated seating view keeps placements and activities available. Select **Retry 3D** to reload. For build instructions and offline checks, see the [3D guide](3d/README.md#rebuild-the-assets).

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

The first command regenerates the roster Blender project and the GLBs. Save hand-sculpted edits in a separate blend file before running it. If Blender is installed in a custom location, set `BLENDER_BIN` to its executable. The pack command rebuilds the React package from those exports. Install your own build in an app with `npm install /path/to/monster-office/downloads/monster-office-0.3.0.tgz`.

**Change a silhouette.** Each `body` is an SVG-style path in a 100 × 100 design space. Ripple also uses `silhouette` to draw the entire 2D ray and tail together. Use `back` and `front` for layered features, `marks` for spots or stripes, and `face` for the eyes’ horizontal center, vertical anchor and spacing. To add a character, copy a definition under a new lowercase ID. The React package generates its character type from the roster. Add the ID to the optional 2D React wrapper if you use it. [Character definitions](avatar/monsters.js) · [2D React wrapper](avatar/react.tsx)

**Change a gesture.** The browser’s seven activities are defined in JavaScript. For a slower thinking glance, extend the hold in `thinkingKeys`. Run the pack command to include the change. For the authored spin, bounce, or blink, edit the timeline in Blender or the keyframes in the Blender builder. [Chat motion](3d/motion.js) · [Blender project](3d/monster-office.blend) · [Blender builder](3d/build.py)

## Use the assets outside React

| What you need | Where to start |
| --- | --- |
| A 3D avatar in plain HTML | Follow the [3D web component example](3d/README.md#embed-a-3d-avatar-on-your-site). |
| An animated model for another renderer | Import a [character GLB](3d/models/) with its baked `Spin & bounce` clip. |
| A lightweight 2D avatar | Copy the [avatar directory](avatar/), then use the example below. The 2D renderer also supports `sleeping`. |
| An editable Blender scene | Open the [roster project](3d/monster-office.blend) for individual characters or the [workroom project](office/workroom.blend) for the furnished loft. [Blender guide](3d/README.md#open-in-blender) |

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
