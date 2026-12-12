import { avatarPNG, getMonster, monsterList, stateLabels } from './avatar/index.js';

const icons = {
  download: '<path d="M12 3v12m-4-4 4 4 4-4M5 16v4h14v-4"/>',
  down: '<path d="M12 4v15m-6-6 6 6 6-6"/>',
  up: '<path d="M12 20V5m-6 6 6-6 6 6"/>',
  northeast: '<path d="M7 17 17 7M8 7h9v9"/>',
  sparkles: '<path d="M12 2l2.3 7.7L22 12l-7.7 2.3L12 22l-2.3-7.7L2 12l7.7-2.3L12 2Z"/>',
  face: '<circle cx="12" cy="12" r="8.5"/><path d="M9 11v.2m6-.2v.2M9.5 14.5q2.5 2.6 5 0"/>',
  thought: '<path d="M8 14a4.5 4.5 0 0 1 .3-9 5.5 5.5 0 0 1 9.2 3 3 3 0 0 1-.5 6z"/><circle cx="8" cy="18" r="1"/><path d="M5 21h.1"/>',
  bolt: '<path d="m13.2 2-8 12h6.3l-.8 8 8.1-12h-6.2l.6-8Z"/>',
  moon: '<path d="M19.7 15.4A8 8 0 0 1 8.6 4.3 8.4 8.4 0 1 0 19.7 15.4Z"/>',
  copy: '<rect x="8" y="8" width="11" height="12" rx="1.7"/><path d="M15 8V6a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h1"/>',
  check: '<path d="m5 12 4.5 4.5L19 7"/>',
  close: '<path d="m6 6 12 12M18 6 6 18"/>',
};

function icon(name) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[name]}</svg>`;
}

for (const target of document.querySelectorAll('[data-icon]')) {
  target.innerHTML = icon(target.dataset.icon);
}

function selectButton(group, attribute, value) {
  for (const button of group.querySelectorAll('button')) {
    button.setAttribute('aria-pressed', String(button.dataset[attribute] === value));
  }
}

function bindButtons(group, attribute, onSelect) {
  group.addEventListener('click', (event) => {
    const button = event.target.closest(`button[data-${attribute}]`);
    if (!button) return;
    const value = button.dataset[attribute];
    selectButton(group, attribute, value);
    onSelect(value);
  });
}

const grid = document.querySelector('#monster-grid');
const collectionStatus = document.querySelector('#collection-status');
const galleryStates = document.querySelector('#states');
const gallerySizes = document.querySelector('#sizes');
let galleryState = 'default';
let gallerySize = '120';

const cards = monsterList.map((monster) => {
  const card = document.createElement('button');
  card.type = 'button';
  card.className = 'monster-card';
  card.dataset.monster = monster.id;
  card.setAttribute('aria-haspopup', 'dialog');
  card.setAttribute('aria-label', `Preview ${monster.name}`);
  card.innerHTML = `
    <span class="card-art">
      <bot-avatar type="${monster.id}" size="${gallerySize}" state="${galleryState}" inline aria-hidden="true"></bot-avatar>
      <span class="card-arrow">${icon('northeast')}</span>
    </span>
    <span class="card-caption"><strong>${monster.name}</strong><small>${monster.family}</small></span>`;
  return card;
});
grid.append(...cards);

bindButtons(document.querySelector('#filters'), 'family', (family) => {
  let count = 0;
  for (const card of cards) {
    card.hidden = family !== 'All' && getMonster(card.dataset.monster).family !== family;
    if (!card.hidden) count += 1;
  }
  collectionStatus.textContent = `${count} avatars shown${family === 'All' ? '' : ` in ${family}`}.`;
});

bindButtons(galleryStates, 'state', (state) => {
  galleryState = state;
  for (const avatar of grid.querySelectorAll('bot-avatar')) avatar.setAttribute('state', state);
  collectionStatus.textContent = `Previewing ${stateLabels[state].toLowerCase()} avatars.`;
});

bindButtons(gallerySizes, 'size', (size) => {
  gallerySize = size;
  for (const avatar of grid.querySelectorAll('bot-avatar')) avatar.setAttribute('size', size);
  collectionStatus.textContent = `Previewing ${size} pixel avatars.`;
});

function snippet(language, monster, state) {
  if (language === 'react') {
    return `import { BotAvatar } from './avatar/react';\n\n<BotAvatar type="${monster}" state="${state}" size={64} inline />`;
  }
  return `<script type="module" src="./avatar/index.js"></script>\n<bot-avatar type="${monster}" state="${state}" size="64" inline></bot-avatar>`;
}

async function copyText(value) {
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(value);
      return;
    } catch {
      // Browser policy can reject the clipboard API even on localhost.
    }
  }

  const field = document.createElement('textarea');
  const focus = document.activeElement;
  field.value = value;
  field.style.cssText = 'position:fixed;left:-9999px;top:0;';
  const container = focus?.closest('dialog') ?? document.body;
  container.append(field);
  field.select();
  const copied = document.execCommand('copy');
  field.remove();
  focus?.focus();
  if (!copied) throw new Error('Clipboard unavailable');
}

function setupCodeBox(box, currentExample) {
  let language = 'html';
  let feedbackTimer = 0;
  const code = box.querySelector('code');
  const feedback = box.querySelector('.code-status');
  const button = box.querySelector('.copy');

  function update() {
    const { monster, state } = currentExample();
    code.textContent = snippet(language, monster, state);
  }

  bindButtons(box.querySelector('.code-switch'), 'language', (value) => {
    language = value;
    update();
  });

  button.addEventListener('click', async () => {
    clearTimeout(feedbackTimer);
    try {
      await copyText(code.textContent);
      button.innerHTML = icon('check');
      feedback.textContent = 'Copied';
    } catch {
      button.innerHTML = icon('copy');
      feedback.textContent = 'Select and copy the displayed code.';
    }
    feedbackTimer = window.setTimeout(() => {
      button.innerHTML = icon('copy');
      feedback.textContent = '';
    }, 2500);
  });

  update();
  return update;
}

setupCodeBox(document.querySelector('.quick-start .code-box'), () => ({ monster: 'moss', state: 'working' }));

const dialog = document.querySelector('#monster-dialog');
const detailArt = dialog.querySelector('#detail-art');
const detailAvatars = detailArt.querySelectorAll('bot-avatar');
const detailStates = dialog.querySelector('#detail-states');
const download = dialog.querySelector('#download-png');
const view3D = dialog.querySelector('#view-3d');
const downloadStatus = dialog.querySelector('#download-status');
let activeMonster = getMonster('moss');
let detailState = 'default';

const updateDetailCode = setupCodeBox(dialog.querySelector('.code-box'), () => ({
  monster: activeMonster.id, state: detailState,
}));

function setDetailState(state) {
  detailState = state;
  selectButton(detailStates, 'state', state);
  for (const avatar of detailAvatars) avatar.setAttribute('state', state);
  updateDetailCode();
}

function openMonster(monster) {
  activeMonster = monster;
  dialog.querySelector('.detail-family').textContent = monster.family;
  dialog.querySelector('#detail-title').textContent = monster.name;
  dialog.querySelector('.detail-description').textContent = monster.description;
  view3D.href = `./3d/?type=${monster.id}`;
  downloadStatus.textContent = '';
  for (const avatar of detailAvatars) avatar.setAttribute('type', monster.id);
  setDetailState(galleryState);
  dialog.showModal();
}

grid.addEventListener('click', (event) => {
  const card = event.target.closest('[data-monster]');
  if (card) openMonster(getMonster(card.dataset.monster));
});

bindButtons(detailStates, 'state', setDetailState);
const requested = new URL(location.href).searchParams.get('type');
const initial = monsterList.find(({ id }) => id === requested);
if (initial) openMonster(initial);
dialog.querySelector('.close-dialog').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', (event) => {
  if (event.target === dialog) dialog.close();
});

download.addEventListener('click', async () => {
  const { id, name } = activeMonster;
  const state = detailState;
  download.disabled = true;
  try {
    const blob = await avatarPNG(id, { state, size: 512, inline: true });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `monster-office-${id}-${state}.png`;
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    downloadStatus.textContent = `${name} PNG downloaded.`;
  } catch {
    downloadStatus.textContent = 'The PNG could not be downloaded. Please try again.';
  } finally {
    download.disabled = false;
  }
});
