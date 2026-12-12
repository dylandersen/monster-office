// Each creature is drawn in a 100 × 100 design space. Parts are painted from
// back to front. The first three colors are light, body, and shadow.
const path = (outline, color = 'body') => [outline, color];
const mark = (outline, color = 'light', opacity = 0.65) => [outline, color, opacity];
const dot = (x, y, r, color, opacity) =>
  mark(`M${x - r} ${y}a${r} ${r} 0 1 0 ${r * 2} 0a${r} ${r} 0 1 0 ${-r * 2} 0Z`, color, opacity);

const designs = {
  moss: {
    name: 'Moss', family: 'Garden', description: 'Keeper of the tiny things that grow between the cracks.',
    colors: ['#dcf28a', '#a6ce54', '#527626'], accent: '#377e57', tile: '#e9f0ce',
    body: 'M18 41C15 33 17 24 24 22C31 20 37 26 41 29C48 26 56 26 64 30C69 24 77 22 82 26C87 30 85 39 81 45C86 51 89 58 88 68C87 84 70 91 48 91C26 91 10 83 10 68C10 56 13 49 18 41Z',
    back: [
      path('M48 37C46 27 40 19 32 14C38 10 49 11 54 23C57 15 67 10 76 12C76 23 64 29 55 33L54 40Z', 'accent'),
    ],
    face: [49, 57, 12], mouth: 'tooth',
    marks: [dot(26, 65, 2.8, 'accent'), dot(31, 71, 1.7, 'accent'), dot(72, 64, 2.3, 'accent'), dot(77, 69, 1.5, 'accent'), mark('M27 37Q35 29 44 34Q35 35 28 40Z')],
  },
  pip: {
    name: 'Pip', family: 'Pantry', description: 'A pocket-sized heat source with a very short attention span.',
    colors: ['#ffd98c', '#ff9a50', '#d0533d'], accent: '#c64450', tile: '#fbe7d4',
    body: 'M14 71C13 57 22 43 33 38C33 28 39 20 49 16C47 24 53 31 59 34C66 30 72 24 72 17C83 22 88 36 80 47C87 54 90 63 88 73C85 86 71 91 52 91C30 91 16 85 14 71Z',
    face: [52, 59, 11], mouth: 'smile',
    marks: [mark('M19 71Q23 62 31 64Q34 66 31 71Q24 76 19 71ZM72 66Q80 62 84 70Q82 77 75 74Q70 71 72 66Z', 'accent', 0.55), mark('M43 40C45 32 49 31 53 29C51 36 58 38 60 44C55 43 50 43 43 45Z', 'light', 0.8)],
  },
  nori: {
    name: 'Nori', family: 'Tidepool', description: 'A little axolotl who reads the tide like a to-do list.',
    colors: ['#b1f3d6', '#69d8bd', '#268f8d'], accent: '#aa6cc5', tile: '#dff3ea',
    body: 'M19 62C18 46 28 33 43 30C62 25 81 37 83 56C86 71 76 85 52 88C30 90 22 81 19 62Z',
    back: [
      path('M23 65C16 64 6 63 5 57C4 53 10 51 16 53C11 50 3 43 7 39C11 34 18 40 22 44C18 35 18 30 22 28C28 26 34 37 30 49L30 63ZM77 62C85 66 95 63 95 57C96 52 89 52 84 53C92 49 97 42 93 39C88 35 83 41 80 45C84 34 81 29 77 29C70 30 69 41 72 49Z', 'accent'),
    ],
    face: [51, 56, 12], mouth: 'smile',
    marks: [dot(30, 64, 2.5, 'accent'), dot(35, 68, 1.6, 'accent'), dot(72, 64, 2.5, 'accent'), dot(67, 68, 1.6, 'accent'), mark('M33 43Q43 34 55 37Q47 38 36 46Z')],
  },
  mallow: {
    name: 'Mallow', family: 'Pantry', description: 'A strawberry marshmallow who always has room for one more.',
    colors: ['#ffe0ee', '#f5a4ca', '#bc568b'], accent: '#ed7098', tile: '#f9e4ee',
    body: 'M13 55C13 41 23 31 33 33C37 19 58 17 66 29C79 26 87 40 85 52C93 56 94 68 89 75C86 79 80 81 73 79C68 88 56 88 50 81C42 90 30 88 26 81C16 82 10 75 11 67C11 62 12 59 13 55Z',
    face: [51, 54, 12], mouth: 'tooth',
    marks: [mark('M26 53a3.3 6 0 1 0 0 12a3.3 6 0 1 0 0-12ZM76 56a3.3 6 0 1 0 0 12a3.3 6 0 1 0 0-12Z', 'accent', 0.64), mark('M39 34C41 26 54 24 59 30C54 30 48 32 43 36Z', 'light', 0.9), dot(19, 68, 1.7, 'light'), dot(80, 71, 1.7, 'light')],
  },
  orbit: {
    name: 'Orbit', family: 'Space', description: 'A helpful little planet with its own sense of direction.',
    colors: ['#d4c9ff', '#9e88f3', '#5d42ab'], accent: '#f8ce79', tile: '#eee7fc',
    body: 'M16 55C16 34 30 18 51 18C72 18 86 32 86 55C86 75 70 91 49 91C28 91 16 75 16 55Z',
    back: [
      path('M8 63C2 58 8 50 20 45L22 49C12 54 9 59 16 62C25 65 44 65 64 57C83 50 91 42 87 39C85 37 81 37 79 37L76 32C87 30 96 33 97 38C101 50 77 64 58 70C37 77 15 78 8 70C6 68 6 66 8 63Z', 'accent'),
    ],
    front: [
      path('M8 62C12 69 36 69 59 62C75 57 88 50 96 42C94 52 77 65 58 71C37 78 15 78 8 70C6 68 6 65 8 62Z', 'accent'),
    ],
    face: [51, 46, 11], mouth: 'smile',
    marks: [mark('M28 39C30 29 42 24 50 25C47 31 37 36 30 41Z'), dot(69, 35, 3.2, 'dark', 0.22), dot(74, 43, 1.8, 'dark', 0.22)],
  },
  dumpling: {
    name: 'Dumpling', family: 'Pantry', description: 'A steamed bun who takes snack breaks very seriously.',
    colors: ['#fff0b9', '#f2c777', '#bd8240'], accent: '#eb895a', tile: '#fbefcf',
    body: 'M13 68C12 57 20 47 30 42C35 39 37 32 46 28C52 24 51 18 56 19C63 19 70 29 70 37C83 42 90 54 89 69C87 85 72 89 51 89C31 89 15 84 13 68Z',
    face: [51, 61, 12], mouth: 'smile',
    marks: [mark('M29 47C43 41 41 35 51 33C46 39 47 46 33 50ZM51 48C61 46 62 40 63 36C66 43 62 48 56 51Z', 'dark', 0.35), mark('M27 68a5 3.3 0 1 0 0 6a5 3.3 0 1 0 0-6ZM75 68a5 3.3 0 1 0 0 6a5 3.3 0 1 0 0-6Z', 'accent', 0.61)],
  },
  fig: {
    name: 'Fig', family: 'Garden', description: 'A soft purple fig with an unexpectedly big sweet tooth.',
    colors: ['#f0c2f0', '#b981c4', '#764278'], accent: '#b6d366', tile: '#f1e4f3',
    body: 'M14 67C14 53 25 43 34 36C44 28 42 20 48 17C54 14 57 24 64 30C70 37 84 48 87 64C91 81 73 91 51 91C28 91 14 81 14 67Z',
    back: [path('M50 27C47 13 59 8 71 10C67 20 57 22 50 27Z', 'accent')],
    face: [51, 59, 12], mouth: 'smile',
    marks: [mark('M27 57C29 50 38 46 39 42C43 45 40 52 34 56C31 59 29 59 27 57Z'), dot(30, 70, 3, 'light'), dot(37, 76, 1.7, 'light'), dot(73, 69, 3, 'light'), dot(67, 76, 1.7, 'light')],
  },
  pebble: {
    name: 'Pebble', family: 'Garden', description: 'A small stone who brings a steady presence to every project.',
    colors: ['#d8e3df', '#9eb5b1', '#597f7c'], accent: '#7c985c', tile: '#e8eeeb',
    body: 'M11 65C12 54 22 51 27 40C32 30 43 27 56 29C71 31 78 42 82 50C92 55 92 66 87 73C81 84 44 88 27 82C15 78 10 73 11 65Z',
    face: [51, 60, 12], mouth: 'smile',
    marks: [mark('M37 35C45 30 57 31 63 36C56 34 51 42 44 41C40 45 32 49 29 44Z', 'accent', 0.83), mark('M19 71C30 77 40 76 46 78C34 83 24 77 19 74Z', 'dark', 0.38), dot(70, 72, 2.3, 'light'), dot(78, 69, 1.6, 'light')],
  },
  ripple: {
    name: 'Ripple', family: 'Tidepool', description: 'A smiling skate who prefers to go with the flow.',
    colors: ['#b8e8ff', '#75bde7', '#4671bc'], accent: '#6b6dc8', tile: '#e1f0fb',
    body: 'M10 59C17 57 24 51 29 43C35 32 46 32 53 36C66 31 75 36 81 46C88 54 93 54 96 58C99 64 90 71 77 73C69 81 59 85 53 83C46 84 37 79 28 75C17 75 8 69 8 64C8 62 9 61 10 59Z',
    // One outline for illustration. Blender welds the two different depths at the same root.
    silhouette: 'M10 59C17 57 24 51 29 43C35 32 46 32 53 36C66 31 75 36 81 46C88 54 93 54 96 58C99 64 90 71 77 73Q73 77 68 79C75 85 81 89 86 85C90 81 93 79 96 81C100 89 89 98 80 96C67 95 61 83 53 83C46 84 37 79 28 75C17 75 8 69 8 64C8 62 9 61 10 59Z',
    back: [path('M47 71C57 67 62 74 69 80C75 86 80 89 85 86C89 84 92 79 96 81C101 89 89 98 80 96C68 96 61 86 53 84C49 82 44 79 47 71Z', 'accent')],
    face: [52, 54, 12], mouth: 'smile',
    marks: [mark('M13 62Q25 66 34 57Q32 67 21 68ZM70 58Q85 64 93 59Q89 67 77 68Z', 'light', 0.78), dot(39, 46, 2, 'light'), dot(65, 45, 1.7, 'light')],
  },
  dot: {
    name: 'Dot', family: 'Garden', description: 'A friendly ladybird who double-checks everything.',
    colors: ['#ffb596', '#f66f68', '#b73556'], accent: '#663457', tile: '#f9e2e1',
    body: 'M13 64C13 45 29 28 49 26C71 25 87 40 88 63C89 80 76 91 50 91C26 91 13 83 13 64Z',
    back: [
      path('M33 40C32 34 25 26 21 23C16 23 13 18 16 14C19 10 27 13 27 18C32 22 37 28 38 36ZM64 36C65 29 69 24 73 19C72 13 79 11 82 15C86 19 82 24 77 24C74 27 71 33 70 39Z', 'accent'),
    ],
    face: [51, 58, 12], mouth: 'smile',
    marks: [dot(27, 50, 6.4, 'accent'), dot(72, 44, 5.2, 'accent'), dot(77, 67, 6, 'accent'), dot(25, 72, 4.3, 'accent'), mark('M45 35Q50 32 55 34L55 43Q50 39 45 41Z', 'light', 0.8)],
  },
  nova: {
    name: 'Nova', family: 'Space', description: 'A lopsided little star that lights up when there’s work to do.',
    colors: ['#fff19a', '#ffd256', '#d69037'], accent: '#e57853', tile: '#faf0ce',
    body: 'M39 29C43 23 44 10 51 10C59 12 56 25 63 31C71 37 87 27 92 35C98 45 81 52 81 60C81 69 88 80 83 86C76 92 63 79 55 79C47 79 34 94 26 87C19 82 28 69 25 62C23 56 6 54 7 45C7 33 32 39 39 29Z',
    face: [52, 53, 11], mouth: 'smile',
    marks: [mark('M42 35Q49 30 51 19Q55 28 57 33Q53 37 44 38Z'), dot(32, 61, 3.2, 'accent'), dot(73, 61, 3.2, 'accent'), dot(40, 66, 1.6, 'accent'), dot(65, 66, 1.6, 'accent')],
  },
  truffle: {
    name: 'Truffle', family: 'Garden', description: 'A shy mushroom who comes out whenever it rains.',
    colors: ['#fff1d1', '#e6c5a3', '#b79077'], accent: '#bf6e5c', tile: '#f3e9db',
    body: 'M25 54C25 43 38 38 50 39C64 40 76 45 76 55L77 69C79 84 70 91 50 91C31 91 21 83 24 71Z',
    front: [path('M9 49C12 38 27 20 42 17C61 13 77 23 88 38C96 50 91 59 79 59C67 59 59 52 50 55C32 61 6 62 9 49Z', 'accent')],
    face: [51, 67, 11], mouth: 'smile',
    marks: [dot(33, 40, 5.4, 'cream', 0.85), dot(48, 28, 3.8, 'cream', 0.85), dot(67, 39, 6.2, 'cream', 0.84), dot(78, 48, 3, 'cream', 0.75), dot(32, 75, 2, 'accent', 0.65), dot(70, 75, 2, 'accent', 0.65)],
  },
  taffy: {
    name: 'Taffy', family: 'Pantry', description: 'A twist-wrapped troublemaker with a soft center.',
    colors: ['#ffd3f4', '#e597d7', '#a756a5'], accent: '#d577a8', tile: '#f5e4f4',
    body: 'M21 55C21 37 33 28 51 28C72 28 82 40 82 56C82 73 68 85 51 85C32 85 21 74 21 55Z',
    back: [path('M26 49C17 47 9 34 5 36C0 38 6 46 5 52C4 60 5 64 10 64C16 64 20 60 27 61ZM76 49C84 48 91 35 96 37C101 40 96 47 96 52C96 60 98 64 92 65C84 65 82 60 75 61Z', 'accent')],
    face: [51, 54, 11], mouth: 'smile',
    marks: [mark('M26 48C30 36 39 34 46 33C41 38 37 39 33 52C30 60 28 65 26 65C24 58 24 54 26 48ZM68 36C79 41 83 58 76 69C72 76 66 79 61 80C69 70 72 66 73 59C74 50 70 43 68 36Z', 'light', 0.73), dot(33, 64, 2.1, 'accent'), dot(69, 64, 2.1, 'accent')],
  },
  kelp: {
    name: 'Kelp', family: 'Tidepool', description: 'A seaweed collector with a remarkably tidy knot.',
    colors: ['#c9e9a8', '#7cbd84', '#397a63'], accent: '#448e75', tile: '#e2efdd',
    body: 'M24 65C22 52 28 41 33 38C42 31 57 30 68 37C76 42 77 55 80 65C85 80 70 90 48 90C28 90 18 80 24 65Z',
    back: [path('M31 66C28 61 18 59 12 51C6 43 9 36 6 27C13 29 19 33 21 43C21 48 28 50 34 53ZM47 42C37 33 45 28 40 22C35 17 33 12 38 6C40 13 48 12 51 17C56 24 48 30 55 36ZM68 62C74 52 82 54 84 45C87 36 91 34 97 32C95 39 98 47 93 54C88 62 79 66 73 72Z', 'accent')],
    face: [51, 58, 11], mouth: 'smile',
    marks: [mark('M34 46C44 43 45 40 52 39C51 44 48 47 42 49Z'), mark('M32 71Q37 66 43 72Q39 77 34 76ZM67 72Q72 67 76 72Q72 78 67 76Z', 'dark', 0.25)],
  },
  wisp: {
    name: 'Wisp', family: 'Space', description: 'A moonlit ghost who remembers where you left things.',
    colors: ['#f0f4ff', '#c0c9ed', '#7986bf'], accent: '#9d89d0', tile: '#ebeaf9',
    body: 'M15 64C14 48 21 34 34 29C44 26 53 29 57 20C59 13 55 8 59 7C67 6 75 17 71 28C70 32 68 33 67 34C82 41 87 52 83 63C80 71 75 73 79 81C82 85 80 91 75 92C66 94 60 86 55 84C49 82 47 93 39 92C30 91 36 81 31 78C25 74 20 82 15 77C12 74 14 68 15 64Z',
    face: [49, 55, 12], mouth: 'surprise',
    marks: [mark('M28 45C33 33 47 32 52 34C48 37 42 37 35 43C32 46 29 47 28 45Z', 'cream', 0.8), dot(27, 64, 3.4, 'accent'), dot(72, 63, 3.4, 'accent')],
  },
  puddle: {
    name: 'Puddle', family: 'Tidepool', description: 'A puddle with places to be and a very relaxed way of getting there.',
    colors: ['#a2f2f7', '#6dd8eb', '#3a95b8'], accent: '#4197cc', tile: '#def3f8',
    body: 'M7 73C7 65 16 60 24 60C24 46 32 35 47 34C62 33 69 44 71 54C76 51 85 55 84 63C92 65 96 68 96 74C95 84 75 87 49 87C21 87 7 84 7 73Z',
    front: [path('M69 33C70 27 77 22 79 17C85 24 88 31 84 36C80 43 69 40 69 33Z', 'accent')],
    face: [48, 58, 11], mouth: 'smile',
    marks: [mark('M29 49Q34 39 47 39Q45 43 38 45Q32 51 29 49Z', 'cream', 0.7), mark('M12 74C18 72 25 72 31 77C25 80 18 79 12 76ZM67 78Q82 69 90 73Q81 80 67 79Z', 'light', 0.66)],
  },
  fizz: {
    name: 'Fizz', family: 'Space', description: 'A comet with a fizzy streak and ears tuned to faraway signals.',
    colors: ['#b9e8ff', '#79adf6', '#5256ad'], accent: '#7a60cf', tile: '#e4edfc',
    body: 'M15 61C15 44 31 31 48 28C62 25 80 31 85 45C91 62 82 80 65 87C45 94 15 81 15 61Z',
    back: [path('M24 69C13 71 9 64 4 63C7 58 13 56 21 58C12 55 10 49 6 46C12 40 21 43 28 47ZM60 35C59 23 65 17 67 12C72 11 79 15 79 20C78 25 74 27 70 26L68 35Z', 'accent')],
    face: [52, 55, 12], mouth: 'smile',
    marks: [mark('M24 65C30 47 42 39 54 35Q49 41 43 44C36 49 32 57 28 65C26 68 24 67 24 65Z'), dot(73, 67, 3.1, 'accent'), dot(67, 72, 1.5, 'accent'), dot(74, 39, 2.4, 'light')],
  },
  bramble: {
    name: 'Bramble', family: 'Garden', description: 'A wide-eared bat who listens first and speaks second.',
    colors: ['#d8bbef', '#a47ccc', '#63498b'], accent: '#e493b5', tile: '#efe6f6',
    body: 'M19 68C17 56 21 49 25 42C17 38 13 28 16 19C19 12 31 18 41 34C46 32 53 31 63 34C71 22 83 15 88 18C96 24 87 38 79 44C85 52 88 61 85 73C80 88 62 91 49 90C30 90 22 83 19 68Z',
    face: [51, 57, 12], mouth: 'fang',
    marks: [mark('M21 22C25 21 33 28 36 36L29 38C24 35 21 29 21 22ZM73 36C77 29 83 23 88 23C87 29 83 36 78 39Z', 'accent', 0.83), dot(30, 67, 2.9, 'accent'), dot(73, 67, 2.9, 'accent')],
  },
  crumb: {
    name: 'Crumb', family: 'Pantry', description: 'A cookie who keeps showing up with fresh ideas.',
    colors: ['#ffe1ab', '#dc9c63', '#a96249'], accent: '#8f5748', tile: '#fae9d8',
    body: 'M13 62C13 38 29 21 50 21C57 21 63 23 67 26C62 32 65 40 72 40C75 47 81 48 86 45C90 53 91 61 88 70C84 84 71 91 52 91C30 91 13 81 13 62Z',
    face: [51, 58, 12], mouth: 'smile',
    marks: [dot(33, 40, 4.3, 'accent', 0.83), dot(51, 31, 3.3, 'accent', 0.83), dot(23, 59, 2.8, 'accent', 0.8), dot(37, 77, 4.1, 'accent', 0.78), dot(72, 73, 4.1, 'accent', 0.8), dot(78, 59, 2.4, 'accent', 0.7)],
  },
  inky: {
    name: 'Inky', family: 'Tidepool', description: 'An octopus who always takes the time to wave.',
    colors: ['#c7b6fa', '#8e72d9', '#4e3b86'], accent: '#eaa0c5', tile: '#eae3f7',
    body: 'M20 58C19 45 26 32 38 26C53 19 73 25 80 38C85 46 86 56 83 61C93 58 96 66 92 73C88 80 78 81 74 79C74 88 62 91 56 83C50 92 39 91 35 83C28 90 17 85 19 77C10 78 5 73 7 67C8 61 15 65 20 58Z',
    face: [52, 52, 12], mouth: 'surprise',
    marks: [mark('M29 41C34 31 46 28 52 31C48 34 39 35 34 43Z'), dot(28, 62, 3, 'accent', 0.71), dot(74, 62, 3, 'accent', 0.71), dot(21, 71, 2.6, 'accent', 0.78), dot(44, 81, 2.8, 'accent', 0.78), dot(65, 81, 2.8, 'accent', 0.78), dot(83, 71, 2.5, 'accent', 0.78)],
  },
  beacon: {
    name: 'Beacon', family: 'Space', description: 'A tiny scout who sends a friendly ping before making contact.',
    colors: ['#cbefd8', '#7cc09f', '#448478'], accent: '#f9c970', tile: '#e3f0e7',
    body: 'M24 35C32 29 67 27 77 35C87 43 91 63 85 74C79 85 24 86 17 74C12 65 15 42 24 35Z',
    back: [path('M41 35C40 28 42 22 48 18C46 14 46 10 50 7C55 3 61 6 63 10C66 17 60 23 54 22C51 26 50 30 51 36Z', 'accent'), path('M17 48C6 47 4 61 8 68C11 73 17 74 21 70ZM84 48C95 47 98 62 93 69C90 73 84 74 80 70Z', 'accent')],
    face: [50, 54, 12], mouth: 'smile',
    marks: [mark('M25 51C28 41 38 39 50 39C68 39 75 43 77 53C79 69 71 74 51 74C32 74 22 67 25 51Z', 'light', 0.71), mark('M29 50Q32 42 43 42Q35 44 32 51Z', 'cream', 0.77)],
  },
  sorbet: {
    name: 'Sorbet', family: 'Pantry', description: 'A scoop of raspberry and orange with a sunny disposition.',
    colors: ['#ffd0b6', '#ef967e', '#c45d72'], accent: '#e77da1', tile: '#fae5df',
    body: 'M19 67C17 56 23 49 26 39C31 25 44 23 52 23C64 22 75 31 79 42C82 53 89 56 89 68C89 80 81 85 71 83C65 92 52 91 48 85C41 91 33 89 29 84C21 83 17 76 19 67Z',
    back: [path('M46 32L33 16C30 11 33 5 38 8L60 24Z', 'accent')],
    face: [52, 56, 12], mouth: 'smile',
    marks: [mark('M29 47C33 35 46 29 56 31Q52 37 44 39Q40 47 32 49Z', 'cream', 0.65), mark('M23 65C32 60 41 70 48 71C58 73 64 62 75 62C80 62 85 64 88 67L86 76Q82 84 72 80Q59 91 49 82Q39 90 30 81Q22 80 21 72Z', 'accent', 0.46), dot(34, 61, 2.8, 'light'), dot(71, 60, 2.8, 'light')],
  },
  scallop: {
    name: 'Scallop', family: 'Tidepool', description: 'A little shell who likes to keep your secrets safe.',
    colors: ['#ffe9c9', '#ecb7a4', '#bd7a83'], accent: '#c77886', tile: '#f7ebe2',
    body: 'M21 67C11 59 7 46 13 39C17 34 22 34 26 37C24 27 35 21 42 26C48 16 59 16 64 26C72 23 81 30 80 38C86 34 94 39 94 46C94 60 81 73 69 77C65 88 55 91 48 90C35 90 30 82 28 77Z',
    face: [51, 58, 12], mouth: 'smile',
    marks: [mark('M17 44Q21 39 26 44L36 55Q22 51 17 44ZM36 32Q41 29 43 35L46 47Q40 45 36 32ZM52 25Q57 23 60 29L56 46Q51 40 52 25ZM71 33Q76 33 76 39L66 50Q65 45 71 33ZM85 43Q91 43 88 50L75 56Q79 48 85 43Z', 'light', 0.91), mark('M36 76Q50 82 67 75Q62 85 50 86Q42 86 36 76Z', 'accent', 0.53)],
  },
  eclipse: {
    name: 'Eclipse', family: 'Space', description: 'A shy crescent moon who does its best work after dark.',
    colors: ['#b9b5eb', '#7c75c5', '#423974'], accent: '#eed38b', tile: '#eae7f5',
    body: 'M83 22C86 26 82 29 77 29C68 29 63 34 63 41C63 52 73 55 81 52C88 50 93 51 92 60C90 77 73 91 50 92C26 93 12 81 10 62C7 42 19 25 38 19C56 13 75 13 83 22Z',
    front: [path('M79 32Q80 40 89 41Q82 44 80 51Q78 45 71 43Q78 41 79 32Z', 'accent')],
    face: [45, 55, 11], mouth: 'smile',
    marks: [mark('M23 44Q30 28 47 25Q41 32 33 37Q27 44 23 44Z', 'light', 0.81), dot(24, 69, 3, 'accent', 0.76), dot(65, 68, 3, 'accent', 0.76), dot(33, 80, 1.9, 'light'), dot(70, 79, 1.7, 'light')],
  },
  bloom: {
    name: 'Bloom', family: 'Garden', description: 'A zinnia who wakes up a petal at a time.',
    colors: ['#fff2a1', '#ffbd32', '#b46329'], accent: '#f45c84', tile: '#ffe0df',
    body: 'M23 51C23 34 35 24 50 24C67 24 78 37 77 52C77 68 64 78 49 78C34 78 22 67 23 51Z',
    back: [path('M35 19C38 0 62 0 65 19C81 8 94 25 82 37C101 36 104 60 84 64C96 78 78 94 65 82C64 101 36 102 35 82C21 94 5 77 16 64C-3 60 0 37 18 37C7 23 23 8 35 19Z', 'accent')],
    face: [50, 50, 10], mouth: 'smile',
    marks: [mark('M32 39Q36 30 48 30Q42 32 36 40Z'), dot(32, 56, 3.5, 'accent', 0.72), dot(68, 56, 3.5, 'accent', 0.72), dot(47, 38, 1.5, 'dark', 0.6), dot(52, 35, 1.6, 'dark', 0.6), dot(55, 39, 1.1, 'dark', 0.6)],
  },
  boba: {
    name: 'Boba', family: 'Pantry', description: 'A milk tea who counts in tapioca pearls.',
    colors: ['#ffedce', '#eab080', '#603144'], accent: '#428e8d', tile: '#f8e7d3',
    body: 'M17 38C16 30 25 30 50 30C74 30 84 30 83 38L76 81C75 91 65 94 50 94C35 94 25 91 24 81Z',
    back: [path('M54 31L65 6Q67 2 73 5Q80 7 78 12L66 36Z', 'accent')],
    front: [path('M14 34C13 23 27 21 50 21C73 21 87 23 86 34C85 40 73 37 50 37C27 37 15 40 14 34Z', 'accent')],
    face: [50, 55, 11], mouth: 'smile',
    marks: [mark('M24 32Q25 26 42 26Q32 29 30 32Z', 'cream', 0.85), mark('M25 46Q26 42 30 43L31 54Q30 57 27 55Z'), dot(34, 76, 4, 'dark', 0.94), dot(46, 83, 4.3, 'dark', 0.94), dot(56, 75, 4.2, 'dark', 0.94), dot(66, 81, 3.6, 'dark', 0.94)],
  },
  flit: {
    name: 'Flit', family: 'Space', description: 'A little moon bat who hears the stars hum.',
    colors: ['#c5bafc', '#8871d8', '#48368d'], accent: '#583da4', tile: '#e5def9',
    body: 'M25 48C19 38 21 20 26 16C31 13 40 25 43 32Q50 30 57 32C61 25 69 13 74 16C79 20 81 38 75 48C86 71 70 86 50 86C30 86 14 71 25 48Z',
    back: [path('M30 58Q17 34 3 38C11 47 1 56 3 65Q12 62 16 73Q24 69 32 78ZM70 58Q83 34 97 38C89 47 99 56 97 65Q88 62 84 73Q76 69 68 78Z', 'accent')],
    face: [50, 58, 11], mouth: 'fang',
    marks: [mark('M28 26Q33 28 36 37L29 42Q26 35 28 26ZM72 26Q67 28 64 37L71 42Q74 35 72 26Z', 'light', 0.95), mark('M50 35Q51 41 56 42Q51 43 50 48Q49 43 44 42Q49 41 50 35Z', 'cream', 0.95), dot(31, 63, 2.7, 'light', 0.9), dot(69, 63, 2.7, 'light', 0.9)],
  },
  pinch: {
    name: 'Pinch', family: 'Tidepool', description: 'A shore crab who applauds with both claws.',
    colors: ['#ffbd83', '#fb6853', '#c83b44'], accent: '#e83e49', tile: '#ffded6',
    body: 'M17 61C18 42 32 34 50 34C68 34 82 42 83 61C84 77 67 83 50 83C33 83 16 77 17 61Z',
    back: [
      path('M26 64Q17 63 12 50C0 47 0 29 7 20Q12 18 16 34Q22 24 27 25C34 29 29 43 21 48L32 55ZM74 64Q83 63 88 50C100 47 100 29 93 20Q88 18 84 34Q78 24 73 25C66 29 71 43 79 48L68 55Z', 'accent'),
      path('M34 64C17 61 6 69 10 77Q13 80 23 73Q15 84 21 87Q25 89 36 75ZM66 64C83 61 94 69 90 77Q87 80 77 73Q85 84 79 87Q75 89 64 75Z', 'accent'),
    ],
    face: [50, 57, 12], mouth: 'tooth',
    marks: [mark('M30 47Q36 39 48 40Q40 42 35 48Z'), dot(29, 62, 2.6, 'cream', 0.87), dot(34, 66, 1.5, 'cream', 0.8), dot(71, 62, 2.6, 'cream', 0.87), dot(66, 66, 1.5, 'cream', 0.8)],
  },
  miso: {
    name: 'Miso', family: 'Pantry', description: 'A sesame rice ball wrapped in a snug seaweed scarf.',
    colors: ['#ffffff', '#fff3da', '#254a49'], accent: '#ff8990', tile: '#ddede1',
    body: 'M13 64C20 48 32 15 50 15C68 15 80 48 87 64C97 87 77 90 50 90C23 90 3 87 13 64Z',
    face: [50, 52, 11], mouth: 'smile',
    marks: [mark('M37 86L37 73Q37 69 41 69H59Q63 69 63 73L63 86Q52 89 37 86Z', 'dark', 1), mark('M39 34Q40 29 44 30Q44 34 39 34ZM50 24Q54 25 53 30Q49 29 50 24ZM56 35Q58 30 61 32Q61 36 56 35Z', 'dark', 0.96), dot(28, 59, 4.1, 'accent', 0.87), dot(72, 59, 4.1, 'accent', 0.87)],
  },
  lumen: {
    name: 'Lumen', family: 'Tidepool', description: 'A lantern jelly who lights the way home through the kelp.',
    colors: ['#b0fff1', '#36cecf', '#147eac'], accent: '#7561d8', tile: '#d2f4f2',
    body: 'M10 55C10 31 27 12 50 12C73 12 90 31 90 55C90 70 77 75 69 67C64 77 56 75 50 70C44 75 36 77 31 67C23 75 10 70 10 55Z',
    back: [path('M25 59C27 72 17 84 27 88C36 92 42 73 39 65L43 64C47 79 39 93 49 96C61 99 60 76 56 65L61 64C60 75 66 92 76 87C84 83 73 75 75 58Z', 'accent')],
    face: [50, 45, 12], mouth: 'surprise',
    marks: [mark('M24 36Q30 20 49 19Q36 24 32 36Z', 'light', 0.88), dot(59, 25, 3.2, 'cream', 0.85), dot(66, 30, 1.8, 'cream', 0.8), dot(27, 52, 3.6, 'accent', 0.68), dot(73, 52, 3.6, 'accent', 0.68), mark('M16 59Q23 65 31 60Q41 68 50 63Q59 68 69 60Q77 65 84 59Q81 71 69 64Q61 74 50 67Q39 74 31 64Q19 71 16 59Z', 'light', 0.83)],
  },
};

// Small inlays share the same paths in the illustration and the sculpt.
const glint = (x, y, r = 1) => dot(x, y, r, 'cream', 0.9);
const sparkle = (x, y, r) => mark(
  `M${x} ${y-r}q0 ${r} ${r} ${r}q${-r} 0 ${-r} ${r}q0 ${-r} ${-r} ${-r}q${r} 0 ${r} ${-r}Z`, 'cream', 0.95,
);
const inlays = {
  moss: [mark('M39 15Q47 15 51 24ZM56 25Q60 17 70 15Z', 'light', .68), dot(22, 71, 1.2, 'accent'), glint(74, 59, 1.4)],
  pip: [mark('M27 43Q39 38 38 30Q40 40 35 44Z'), glint(29, 47, 1.6), dot(25, 68, 1.3, 'cream'), glint(78, 69)],
  nori: [mark('M10 41Q16 43 21 51Q12 46 10 41ZM90 41Q84 43 80 51Q88 46 90 41Z'), glint(30, 48, 1.5), dot(52, 39, 1.6, 'accent', .44)],
  mallow: [mark('M26 58L28 56L27 61L25 62ZM76 61L78 59L77 64L75 65Z','cream',.82), glint(34, 37, 1.7)],
  orbit: [sparkle(36, 53, 3), glint(30, 50), glint(59, 28, 1.5), dot(64, 76, 3.2, 'dark', .33), dot(69, 72, 1.6, 'dark', .42)],
  dumpling: [mark('M49 43Q55 35 56 28Q59 37 49 43Z','cream',.76), glint(31, 52, 1.6), glint(28, 70), glint(74, 70)],
  fig: [mark('M56 20Q59 14 66 12Z','cream',.83), mark('M48 26Q53 35 49 46Q51 37 48 26Z','dark',.45), glint(26, 62, 1.5), glint(70, 76)],
  pebble: [dot(39, 38, 2.3, 'light'), glint(44, 36), mark('M57 38Q67 41 68 51Q64 43 57 38Z','cream',.75), dot(26, 62, 1.8, 'dark', .36)],
  ripple: [mark('M19 55Q27 51 34 43Q28 54 19 55ZM70 42Q77 51 86 54Q75 53 70 42Z'), glint(30, 54, 1.5), glint(73, 54, 1.5)],
  dot: [mark('M50 27Q52 31 51 39L49 39Z','dark',.62), glint(25, 47, 1.8), glint(70, 42, 1.5), glint(75, 65, 1.4)],
  nova: [sparkle(27, 46, 4), glint(34, 43, 1.4), sparkle(72, 47, 2.8), glint(68, 72)],
  truffle: [dot(23, 50, 2.4, 'cream'), glint(41, 34, 1.3), dot(57, 26, 1.6, 'cream'), glint(74, 33), dot(54, 44, 3, 'cream', .79)],
  taffy: [mark('M9 44L21 54L10 50ZM93 44L81 54L92 50ZM9 60L20 56L12 61ZM93 60L82 56L90 61Z','cream',.61), glint(45, 37, 1.8)],
  kelp: [mark('M12 34Q14 48 21 51Q16 46 12 34ZM91 40Q90 54 82 57Q89 48 91 40ZM41 15Q49 18 48 27Z'), glint(33, 49, 1.4), glint(37, 71), glint(71, 71)],
  wisp: [sparkle(65, 40, 4.1), glint(58, 36, 1.3), sparkle(40, 76, 2.7), dot(62, 72, 1.7,'cream')],
  puddle: [mark('M73 34Q71 29 79 24Q76 33 73 34Z','cream',.87), glint(81, 35), dot(68, 63, 2.3, 'accent', .7), glint(73, 60, 1.2)],
  fizz: [sparkle(64, 39, 3.4), dot(67, 33, 1.5, 'cream'), glint(69, 18, 1.9), mark('M9 47L21 50L16 51Z')],
  bramble: [mark('M24 26Q25 32 32 35Q27 34 24 26ZM85 27Q84 33 78 36Q83 35 85 27Z','cream',.69), glint(36, 68, 1.35), glint(66, 68, 1.35)],
  crumb: [dot(42, 35, 1.4, 'dark'), dot(28, 49, 1.3, 'dark'), glint(29, 52), dot(47, 79, 1.1, 'dark'), dot(68, 48, 1.4, 'dark'), glint(65, 71), glint(55, 39, 1.6)],
  inky: [glint(27, 45, 1.5), dot(64, 33, 2.3, 'light'), glint(69, 37, 1.15), dot(34, 77, 1.4,'cream'), dot(76, 74, 1.4,'cream')],
  beacon: [glint(53, 10, 2.1), mark('M41 33H58V35H41Z', 'dark', .55), dot(64, 34, 1.55,'accent',1), glint(69, 35)],
  sorbet: [mark('M37 10L44 13L37 18L35 16ZM44 22L49 17L52 19L46 24Z','cream',.9), dot(62, 37, 1.8, 'accent', .9), glint(67, 41, 1.3)],
  scallop: [glint(40, 36, 1.4), glint(56, 31, 1.6), glint(72, 37, 1.3), dot(32, 65, 2.6, 'accent'), dot(71, 65, 2.6, 'accent')],
  eclipse: [sparkle(38, 34, 3.8), glint(47, 27, 1.55), dot(38, 74, 1.25, 'cream'), sparkle(57, 80, 3.3)],
  bloom: [mark('M47 10Q50 6 53 10L50 20ZM12 48Q8 51 12 54L20 51ZM88 48Q92 51 88 54L80 51ZM47 90Q50 94 53 90L50 81Z','light',.68), glint(31, 55), glint(67, 55)],
  boba: [mark('M64 10L76 15L74 19L62 14Z','cream',.92), glint(33, 75, 1.28), glint(45, 82, 1.28), glint(55, 74, 1.2), glint(65, 80), dot(72, 65, 1.7,'light')],
  flit: [mark('M9 42Q20 45 23 61Q17 48 9 42ZM91 42Q80 45 77 61Q83 48 91 42Z'), sparkle(13, 55, 3.5), sparkle(87, 55, 3.5)],
  pinch: [mark('M7 26Q5 38 12 40Q8 35 7 26ZM93 26Q95 38 88 40Q92 35 93 26Z','cream',.84), glint(19, 40, 1.6), glint(81, 40, 1.6)],
  miso: [mark('M41 83L41 73Q46 71 53 73L44 75ZM47 39L50 35Q53 38 47 39Z','light',.51), glint(27, 58, 1.4), glint(71, 58, 1.4)],
  lumen: [mark('M28 77Q26 82 29 85L30 78ZM48 78Q46 89 50 92L51 80ZM71 76L71 85Q75 80 71 76Z','light',.78), glint(22, 42, 1.4), glint(74, 34, 1.5)],
};

// Local face coordinates are shared by the canvas and the Blender sculpt.
// rx/ry are enamel radii, tilt raises the outside corners when negative,
// and bow curves the upper and lower lids together.
const features = {
  nori: {
    eye: { rx: 4.7, ry: 4.15, power: 1, tilt: .35, bow: -.45, iris: '#3499a8' },
    smile: 'M-7 8.6 Q-3.2 11.8 0 10 Q3.2 11.8 7 8.6 C8.2 8.3 8.4 9.9 7.3 10.7 Q3.8 13.8 0 12.2 Q-3.8 13.8 -7.3 10.7 C-8.4 9.9 -8.2 8.3 -7 8.6Z',
  },
  orbit: {
    eye: { rx: 4.15, ry: 5.15, power: .93, tilt: 0, bow: 0, iris: '#7961ca', star: true },
    smile: 'M-4.5 9.7 Q.8 12.3 4.5 7.3 C5.4 6.2 6.6 7.2 6 8.4 Q2.2 15 -5.1 11.5 C-6.1 10.8 -5.7 9.2 -4.5 9.7Z',
  },
  dumpling: {
    eye: { rx: 4.3, ry: 2.65, power: .82, tilt: .35, bow: 2.25, iris: '#905958' },
    smile: 'M-3.8 8 Q0 10.2 3.8 8 C5 7.6 5.3 8.8 4.7 9.8 Q0 16 -4.7 9.8 C-5.3 8.8 -5 7.6 -3.8 8Z',
  },
  pebble: {
    eye: { rx: 4.2, ry: 3.45, power: .63, tilt: 0, bow: -.7, iris: '#5b8290' },
    smile: 'M-3.4 9.6 Q.6 9.9 3.5 8.4 C4.8 7.8 5.5 9.4 4.2 10.3 Q1.6 12.2 -3.6 11.7 C-5 11.5 -4.9 9.5 -3.4 9.6Z',
  },
  bloom: {
    eye: { rx: 3.4, ry: 4.5, power: 1, tilt: .95, bow: .65, iris: '#b06139' },
    smile: 'M-5 8.3 Q0 7.2 5 8.3 C5.6 11.3 2.8 15.4 0 15.4 C-2.8 15.4 -5.6 11.3 -5 8.3Z',
    tongue: 'M-3.2 12.8 Q0 10.6 3.2 12.8 Q0 16.8 -3.2 12.8Z',
  },
  boba: {
    eye: { rx: 4.45, ry: 4.55, power: 1, tilt: 0, bow: 0, iris: '#b16c43' },
    smile: 'M-2.6 8.5 C-2.6 5.6 2.5 5.6 2.5 8.5 L2.5 9.8 C2.5 12.8 -2.6 12.8 -2.6 9.8Z',
  },
  flit: {
    eye: { rx: 3.85, ry: 4.9, power: 1.12, tilt: -2, bow: -.8, iris: '#9164e1' },
    smile: 'M-6.2 8.2 Q0 10.7 6.2 8.2 C5.7 13.5 3.5 15.4 0 15.4 C-3.5 15.4 -5.7 13.5 -6.2 8.2Z',
    tooth: 'M-5 9.6 L-2 10.1 L-3.4 13.2Z M5 9.6 L2 10.1 L3.4 13.2Z',
    tongue: 'M-2.3 14 Q0 11.8 2.3 14 Q0 15.9 -2.3 14Z',
  },
  pinch: {
    eye: { rx: 3.65, ry: 5.6, power: .56, tilt: -.95, bow: 0, iris: '#a65362' },
    smile: 'M-6.4 8.6 Q0 9.1 6.4 8.6 C6.4 12 3.8 14.5 0 14.5 C-3.8 14.5 -6.4 12 -6.4 8.6Z',
    tooth: 'M-3.5 9.5 L2 9.5 L1.9 11.1 Q1.7 12 -1 12 Q-3.3 12 -3.5 11.1Z',
  },
};

export const monsters = Object.freeze(Object.fromEntries(
  Object.entries(designs).map(([id, design]) => [id, Object.freeze({
    id, ...design, inlays: inlays[id] ?? [], features: features[id],
  })]),
));

export const monsterList = Object.freeze(Object.values(monsters));

export function getMonster(type) {
  return Object.hasOwn(monsters, type) ? monsters[type] : monsters.moss;
}
