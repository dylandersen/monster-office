# MonsterOffice

Drop a friendly, transparent 3D monster into a React chat. All 60 characters share the same component and animation states. The default avatar is Moss at 64 px.

[Open the 3D Studio](https://dylandersen.github.io/monster-office/3d/) · [Try the chat demo](https://dylandersen.github.io/monster-office/3d/#chat-demo) · [Meet the cast and customize the models](https://github.com/dylandersen/monster-office#readme).

## Installation

```sh
npm install monster-office
```

## Usage

```jsx
import { MonsterOffice } from 'monster-office';

export function AgentAvatar({ busy }) {
  return <MonsterOffice type="ripple" state={busy ? 'working' : 'default'} size={36} />;
}
```

React 18 and 19 are supported. The package includes TypeScript declarations, the 3D renderer and two resolutions of every character. With code splitting enabled, avatars load the selected model when they enter the viewport. Avatars up to 96 CSS pixels use compact models. Enlarging an avatar switches it to the full model. Browsers without WebGL display the matching illustrated avatar.

| Prop | Default | Values |
| --- | --- | --- |
| `type` | `moss` | Any character ID below |
| `state` | `default` | `default`, `idle`, `listening`, `thinking`, `reading`, `working`, `waiting`, `celebrating` or `turntable` |
| `size` | `64` | Pixels as a number, or a CSS length such as `"2.5rem"` |
| `paused` | `false` | Freeze the current pose |

The component accepts a ref, `className`, `style`, and standard HTML and ARIA attributes. Use `aria-hidden="true"` when nearby text already describes the activity. Server-rendered pages reserve space for the avatar and activate it after hydration.

Use `listening` while receiving a request, `thinking` while planning, `reading` while reviewing a document and `working` during execution. Choose `waiting` when an approval or external result is pending. Play `celebrating` for 2.4 seconds to acknowledge a successful task before returning to `idle`. All activities loop until you change the state.

## Characters

| Garden | Pantry | Space | Tidepool |
| --- | --- | --- | --- |
| moss | pip | orbit | nori |
| fig | mallow | nova | ripple |
| pebble | dumpling | wisp | kelp |
| dot | taffy | fizz | puddle |
| truffle | crumb | beacon | inky |
| bramble | sorbet | eclipse | scallop |
| bloom | boba | flit | pinch |
| — | miso | — | lumen |

| Weather | Workshop | Woodland |
| --- | --- | --- |
| `cirrus` | `spool` | `sprig` |
| `gale` | `socket` | `chestnut` |
| `sol` | `rivet` | `pollen` |
| `nimbus` | `quill` | `bark` |
| `drift` | `bell` | `fern` |
| `kite` | `sprocket` | `bram` |
| `halo` | `pixel` | `morel` |
| `glimmer` | `lens` | `velvet` |
| `breeze` | `thimble` | `scoot` |
| `aurora` | `skein` | `nutmeg` |

Created by Dylan Andersen. The artwork and code are MIT licensed. The bundled Three.js runtime includes its MIT license in `dist/3d/vendor/`.
