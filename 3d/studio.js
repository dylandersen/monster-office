import { getMonster, monsterList } from '../avatar/index.js';
import { avatarStates } from './motion.js';
import { modelURL } from './model-source.js';
import './element.js';
import { setupChat } from './chat.js';

const icons = {
  download: '<path d="M12 3v12m-4-4 4 4 4-4M5 16v4h14v-4"/>',
  orbit: '<path d="M4 10a8 8 0 0 1 14-3l2 3m0-6v6h-6M20 14a8 8 0 0 1-14 3l-2-3m0 6v-6h6"/>',
  bounce: '<path d="M4 18c2.3-7.4 4.1-7.4 7 0 2.2-12 4.3-13 8-3M4 21h16"/>',
  reset: '<path d="M4 11a8 8 0 1 1 1.7 6M4 5v6h6"/>',
  down: '<path d="M12 4v15m-6-6 6 6 6-6"/>',
  send: '<path d="m4 12 15-7-4 15-3.5-6.5L4 12Zm7.5 1.5L19 5"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
};
for (const target of document.querySelectorAll('[data-icon]')) {
  target.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[target.dataset.icon]}</svg>`;
}

const shelf = document.querySelector('#shelf');
const turntable = document.querySelector('#turntable');
const portrait = document.querySelector('#portrait');
const title = document.querySelector('#character-title');
const family = document.querySelector('#character-family');
const description = document.querySelector('#character-description');
const download = document.querySelector('#model-download');
const downloadLabel = document.querySelector('#model-download-label');
const status = document.querySelector('#preview-status');
const modes = document.querySelector('#avatar-modes');
const motionControls = document.querySelector('#turntable-controls');
const chat = document.querySelector('#chat-avatar-preview');
const chatAvatar = chat.querySelector('monster-avatar-3d');
const chatLabel = document.querySelector('#chat-avatar-label');
const modeLabels = {
  idle: 'Ready', listening: 'Listening to your request', thinking: 'Thinking…',
  reading: 'Reading a document', working: 'Working…', waiting: 'Waiting for approval',
  celebrating: 'Task complete!',
};
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
const controls = ['spin', 'bounce'].map((name) => ({ name, button: document.querySelector(`#toggle-${name}`) }));
const chatDemo = setupChat();
const reset = document.querySelector('#reset-view');
const retry = document.querySelector('#preview-retry');
const hint = document.querySelector('#gesture-hint');

portrait.addEventListener('monster-preview', ({ detail }) => {
  const ready = detail.state === 'ready';
  const unavailable = detail.state === 'fallback';
  status.textContent = unavailable ? 'The 3D model could not load. You’re seeing the illustration.' :
    detail.state === 'loading' ? 'Loading 3D model…' : detail.software ? 'Using the compact 3D renderer.' : '';
  portrait.setAttribute('aria-busy', String(detail.state === 'loading'));
  hint.hidden = !ready;
  retry.hidden = !unavailable;
  for (const { button } of controls) button.disabled = !ready;
  reset.disabled = !ready;
});
reset.addEventListener('click', () => portrait.resetView());
retry.addEventListener('click', () => location.reload());

// Stop auto-rotation at the current angle when the user grabs the model.
portrait.addEventListener('monster-turn', () => {
  if (!portrait.hasAttribute('state') && portrait.hasAttribute('spin')) {
    setMotion('spin', controls[0].button, false);
  }
});

function setMotion(name, button, enabled) {
  button.setAttribute('aria-pressed', String(enabled));
  portrait.toggleAttribute(name, enabled);
}

for (const { name, button } of controls) {
  setMotion(name, button, !reduceMotion.matches);
  button.addEventListener('click', () => setMotion(name, button, button.getAttribute('aria-pressed') !== 'true'));
}
reduceMotion.addEventListener('change', ({ matches }) => {
  for (const { name, button } of controls) setMotion(name, button, !matches);
});

const cards = monsterList.map((monster) => {
  const button = document.createElement('button');
  button.className = 'shelf-character';
  button.type = 'button';
  button.dataset.character = monster.id;
  button.dataset.family = monster.family;
  button.setAttribute('aria-pressed', 'false');
  button.innerHTML = `<span><bot-avatar type="${monster.id}" size="42" inline paused aria-hidden="true"></bot-avatar></span>${monster.name}`;
  return button;
});
shelf.append(...cards);

function select(monster) {
  for (const button of cards) {
    button.setAttribute('aria-pressed', String(button.dataset.character === monster.id));
  }
  title.textContent = monster.name;
  family.textContent = monster.family;
  description.textContent = monster.description;
  download.href = modelURL(monster.id);
  downloadLabel.textContent = `Download ${monster.name} GLB`;
  portrait.setAttribute('type', monster.id);
  chatAvatar.setAttribute('type', monster.id);
  chatDemo.setCharacter(monster);
}

function selectMode(mode) {
  for (const button of modes.querySelectorAll('[data-mode]')) {
    button.setAttribute('aria-pressed', String(button.dataset.mode === mode));
  }
  const turntableMode = mode === 'turntable';
  motionControls.hidden = !turntableMode;
  chat.hidden = turntableMode;
  if (turntableMode) {
    portrait.removeAttribute('state');
    return;
  }
  portrait.setAttribute('state', mode);
  chatAvatar.setAttribute('state', mode);
  chatLabel.textContent = modeLabels[mode];
}

function selectFromURL() {
  const params = new URL(window.location.href).searchParams;
  select(getMonster(params.get('type')));
  const mode = params.get('state');
  selectMode(avatarStates.includes(mode) ? mode : 'turntable');
}

selectFromURL();
window.addEventListener('popstate', selectFromURL);

modes.addEventListener('click', (event) => {
  const button = event.target.closest('[data-mode]');
  if (!button) return;
  const mode = button.dataset.mode;
  selectMode(mode);
  const url = new URL(window.location.href);
  if (mode === 'turntable') url.searchParams.delete('state');
  else url.searchParams.set('state', mode);
  history.replaceState(null, '', url);
});

shelf.addEventListener('click', (event) => {
  const button = event.target.closest('[data-character]');
  if (!button) return;
  select(getMonster(button.dataset.character));
  const url = new URL(window.location.href);
  url.searchParams.set('type', button.dataset.character);
  history.replaceState(null, '', url);
  if (event.detail > 0 && turntable.getBoundingClientRect().bottom < 140) {
    turntable.scrollIntoView({ block: 'start', behavior: reduceMotion.matches ? 'instant' : 'smooth' });
  }
});

const filter = document.querySelector('#shelf-filter');
const shelfStatus = document.querySelector('#shelf-status');
filter.addEventListener('click', (event) => {
  const button = event.target.closest('button[data-family]');
  if (!button) return;
  for (const item of filter.querySelectorAll('button')) item.setAttribute('aria-pressed', String(item === button));
  for (const card of cards) card.hidden = button.dataset.family !== 'All' && card.dataset.family !== button.dataset.family;
  shelfStatus.textContent = `${cards.filter((card) => !card.hidden).length} monsters shown.`;
});
