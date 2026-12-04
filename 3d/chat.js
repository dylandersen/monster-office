import { getMonster, monsterList } from '../avatar/index.js';

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const activity = { idle: 'Idle', thinking: 'Thinking…', working: 'Working…' };

function replyActivity(prompt) {
  if (/\b(welcome|greeting)\b/i.test(prompt)) return 'Drafting a welcome';
  if (/\b(pick|recommend|suggest)\b.*\b(monsters?|avatars?|team|teammates)\b/i.test(prompt)) return 'Picking teammates';
  if (/\b(chat states?|avatar states?|thinking and working)\b/i.test(prompt)) return 'Explaining avatar states';
  if (/\b(summarize|summarise|recap)\b/i.test(prompt)) return 'Putting together a summary';
  return 'Writing a reply';
}

function guideReply(prompt, character, history) {
  const query = prompt.toLowerCase();
  const named = monsterList.find(({ id }) => query.split(/\W+/).includes(id));
  const subject = named ?? character;

  if (/think|working|idle|embed|state|integrat|animation|size/.test(query)) {
    return 'Put a small transparent avatar beside the activity label below the latest message. Show Thinking when a message is sent and update the label when work begins. Keep the avatar mounted so it can blend between poses.';
  }
  if (/draft|welcome|greet|one.line/.test(query)) {
    return `“Hi, I’m ${character.name}. Tell me what you’re trying to do and we’ll figure it out together.”`;
  }
  if (/pick|team|recommend|suggest/.test(query)) {
    return 'I’d pair Nori with Orbit. Nori can be the calm face of support, while Orbit’s bright ring makes it easy to spot as the product team’s scout. Try them at 44 px side by side.';
  }
  if (/who|what|color|look|about|tell me/.test(query) || named) {
    return `${subject.name} is from the ${subject.family}. ${subject.description} You can try ${subject.name} in this chat using the character picker.`;
  }
  if (/^(hey|hi|hello|thanks|thank you)\b/.test(query)) {
    return `Hi from ${character.name}! I can help you pick avatars, draft a welcome, or put chat states together. What are you building?`;
  }
  if (history.length) {
    return 'Give me the role you want this bot to play, or ask me to draft a welcome for it. I can help choose a character and show how its chat states fit together.';
  }
  return `I'm ${character.name}, your Studio guide. Try asking me to draft a welcome, pick two teammates, or explain the chat states.`;
}

async function* guideSnapshots(prompt, character, history, signal) {
  const words = guideReply(prompt, character, history).match(/\S+\s*/g);
  let text = '';
  for (let i = 0; i < words.length; i += 2) {
    signal.throwIfAborted();
    text += words.slice(i, i + 2).join('');
    yield text;
    await wait(58);
  }
}

async function* nativeSnapshots(endpoint, payload, signal) {
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
    signal,
  });
  if (!response.ok || !response.body || !response.headers.get('Content-Type')?.includes('ndjson')) {
    throw new Error('The local model is unavailable.');
  }

  const reader = response.body.getReader();
  const decode = new TextDecoder();
  let buffer = '';
  let complete = false;
  try {
    while (true) {
      const { done, value } = await reader.read();
      buffer += decode.decode(value, { stream: !done });
      const lines = buffer.split('\n');
      buffer = lines.pop();
      for (const line of lines) {
        if (!line.trim()) continue;
        const event = JSON.parse(line);
        if (event.type === 'snapshot' && event.text) yield event.text;
        if (event.type === 'done') complete = true;
        if (event.type === 'error' || event.type === 'unavailable') throw new Error(event.text);
      }
      if (done) break;
    }
  } finally {
    reader.releaseLock();
  }
  if (!complete) throw new Error('The local reply was interrupted.');
}

export function setupChat() {
  const section = document.querySelector('#chat-demo');
  const byId = (id) => section.querySelector(`#${id}`);
  const avatar = byId('chat-demo-avatar');
  const name = byId('chat-name');
  const engine = byId('chat-engine');
  const chooser = byId('chat-character');
  const indicator = byId('chat-activity');
  const conversation = byId('chat-messages');
  const progress = byId('chat-progress');
  const progressAvatar = byId('chat-progress-avatar');
  const progressLabel = byId('chat-progress-label');
  const announcement = byId('chat-announcement');
  const form = byId('chat-composer');
  const input = byId('chat-input');
  const send = byId('chat-send');
  const stop = byId('chat-stop');
  const endpoint = document.querySelector('meta[name="monster-chat-endpoint"]')?.content;
  let character = getMonster('moss');
  let history = [];
  let pending;

  for (const monster of monsterList) {
    chooser.add(new Option(monster.name, monster.id));
  }

  function setPhase(phase, label = activity[phase]) {
    avatar.setAttribute('state', phase);
    indicator.dataset.phase = phase;
    indicator.textContent = activity[phase];
    const busy = phase !== 'idle';
    progress.hidden = !busy;
    if (busy) {
      progressAvatar.setAttribute('state', phase);
      progressLabel.textContent = label;
      announcement.textContent = label;
    }
    send.hidden = busy;
    stop.hidden = !busy;
  }

  function append(role, text, hidden = false) {
    const row = document.createElement('li');
    row.className = 'chat-message';
    row.dataset.role = role;
    row.hidden = hidden;
    const sender = document.createElement('span');
    sender.className = 'sr-only';
    sender.textContent = role === 'user' ? 'You: ' : `${character.name}: `;
    const bubble = document.createElement('p');
    bubble.className = 'chat-bubble';
    bubble.textContent = text;
    row.append(sender, bubble);
    conversation.insertBefore(row, progress);
    return { row, bubble };
  }

  function scrollToLatest() {
    conversation.scrollTop = conversation.scrollHeight;
  }

  function cancel() {
    if (!pending) return;
    pending.controller.abort();
    if (pending.reply.row.hidden) pending.reply.row.remove();
    pending = undefined;
    setPhase('idle');
  }

  function reset() {
    cancel();
    history = [];
    engine.textContent = endpoint ? 'On-device AI' : 'Studio guide';
    input.value = '';
    announcement.textContent = '';
    for (const message of conversation.querySelectorAll('.chat-message')) message.remove();
    append('assistant', `Hi, I’m ${character.name}. Want help picking an avatar, drafting a welcome, or exploring chat states?`);
    setPhase('idle');
  }

  function setCharacter(monster) {
    const changed = character.id !== monster.id;
    character = monster;
    chooser.value = monster.id;
    name.textContent = monster.name;
    avatar.setAttribute('type', monster.id);
    progressAvatar.setAttribute('type', monster.id);
    input.placeholder = `Message ${monster.name}…`;
    if (changed || !conversation.querySelector('.chat-message')) reset();
  }

  async function sendTurn(prompt) {
    if (pending || !prompt) return;
    const controller = new AbortController();
    const { signal } = controller;
    const current = character;
    append('user', prompt);
    const reply = append('assistant', '', true);
    const run = { controller, reply };
    pending = run;
    setPhase('thinking');
    scrollToLatest();
    const briefPause = wait(840);
    let text = '';
    let workingAt = 0;

    async function display(snapshots) {
      for await (const snapshot of snapshots) {
        await briefPause;
        signal.throwIfAborted();
        const nearBottom = conversation.scrollHeight - conversation.scrollTop - conversation.clientHeight < 55;
        if (reply.row.hidden) {
          workingAt = performance.now();
          setPhase('working', replyActivity(prompt));
        }
        reply.row.hidden = false;
        reply.bubble.textContent = text = snapshot;
        if (nearBottom) scrollToLatest();
      }
    }

    try {
      if (endpoint) {
        engine.textContent = 'On-device AI';
        try {
          await display(nativeSnapshots(endpoint, {
            character: { name: current.name, family: current.family, description: current.description },
            history,
            prompt,
          }, signal));
          if (!text) throw new Error('The local model returned an empty reply.');
        } catch (error) {
          if (signal.aborted || text) throw error;
          engine.textContent = 'Studio guide';
          await display(guideSnapshots(prompt, current, history, signal));
        }
      } else {
        await display(guideSnapshots(prompt, current, history, signal));
      }
      signal.throwIfAborted();
      history = [...history, { role: 'user', text: prompt },
        { role: 'assistant', text: Array.from(text).slice(0, 850).join('') }].slice(-8);
      announcement.textContent = `${current.name}: ${text}`;
      await wait(Math.max(0, 750 - (performance.now() - workingAt)));
    } catch {
      if (signal.aborted) return;
      reply.row.hidden = false;
      reply.bubble.textContent = text ? `${text}\n\nThe reply ended early.` : 'The reply stalled. Try sending your message again.';
      announcement.textContent = reply.bubble.textContent;
      scrollToLatest();
    } finally {
      if (pending === run) {
        pending = undefined;
        setPhase('idle');
      }
    }
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const prompt = input.value.trim();
    if (!prompt || pending) return;
    input.value = '';
    void sendTurn(prompt);
  });
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      form.requestSubmit();
    }
  });
  chooser.addEventListener('change', () => setCharacter(getMonster(chooser.value)));
  stop.addEventListener('click', () => { cancel(); input.focus(); });
  byId('chat-reset').addEventListener('click', () => { reset(); input.focus(); });
  section.querySelector('.chat-starters').addEventListener('click', (event) => {
    const button = event.target.closest('[data-prompt]');
    if (button && !pending) {
      input.value = button.dataset.prompt;
      form.requestSubmit();
      input.focus();
    }
  });

  setCharacter(character);
  return { setCharacter };
}
