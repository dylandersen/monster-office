export { getMonster, monsterList, monsters } from './monsters.js';
export { avatarPNG, drawAvatar, states, stateLabels } from './render.js';
export { registerBotAvatar } from './element.js';

import { registerBotAvatar } from './element.js';

if (typeof window !== 'undefined') registerBotAvatar();
