import { getMonster } from './monsters.js';
import { drawAvatar, normalizeState, stateLabels, stillPose } from './render.js';

let seed = 0;
let frame = 0;
let previous = 0;
let motionQuery;
let visibilityObserver;
const animating = new Set();
const connected = new Set();

function schedule() {
  if (!frame && animating.size && !document.hidden) frame = requestAnimationFrame(tick);
}

function tick(now) {
  frame = 0;
  const dt = previous ? Math.min((now - previous) / 1000, 0.05) : 1 / 60;
  previous = now;
  for (const avatar of animating) avatar.updateFrame(dt);
  if (!animating.size) previous = 0;
  schedule();
}

function setupObservers() {
  if (motionQuery) return;
  motionQuery = matchMedia('(prefers-reduced-motion: reduce)');
  motionQuery.addEventListener('change', () => {
    for (const avatar of connected) avatar.refresh();
  });
  document.addEventListener('visibilitychange', () => {
    previous = 0;
    if (document.hidden) {
      cancelAnimationFrame(frame);
      frame = 0;
    } else {
      schedule();
    }
  });

  if ('IntersectionObserver' in window) {
    visibilityObserver = new IntersectionObserver((entries) => {
      for (const { target, isIntersecting } of entries) target.setVisible(isIntersecting);
    });
  }
}

/** Register the element under its default tag, or a custom tag to avoid conflicts. */
export function registerBotAvatar(tag = 'bot-avatar') {
  if (typeof customElements === 'undefined') return undefined;
  const existing = customElements.get(tag);
  if (existing) return existing;

  class BotAvatarElement extends HTMLElement {
    static observedAttributes = ['type', 'state', 'size', 'paused', 'inline'];

    #canvas;
    #context;
    #resizeObserver;
    #visible = false;
    #size = 0;
    #state = 'default';
    #monster = getMonster();
    #label;
    #gaze = [0, 0];
    #pose = { ...stillPose('default'), seed: (++seed * 2.39996) % 6.28318 };

    constructor() {
      super();
      const root = this.attachShadow({ mode: 'open' });
      const style = document.createElement('style');
      style.textContent = `:host{display:inline-block;width:var(--bot-avatar-size,64px);aspect-ratio:1;vertical-align:middle;line-height:0}canvas{display:block;width:100%;height:100%}`;
      this.#canvas = document.createElement('canvas');
      this.#canvas.setAttribute('aria-hidden', 'true');
      this.#context = this.#canvas.getContext('2d');
      root.append(style, this.#canvas);

      this.addEventListener('pointermove', (event) => {
        if (event.pointerType === 'touch' || !this.#pose.animated) return;
        const rect = this.getBoundingClientRect();
        this.#gaze = [
          Math.max(-1, Math.min(1, 2 * (event.clientX - rect.left) / rect.width - 1)),
          Math.max(-1, Math.min(1, 2 * (event.clientY - rect.top) / rect.height - 1)),
        ];
      }, { passive: true });

      this.addEventListener('pointerleave', () => { this.#gaze = [0, 0]; });
    }

    connectedCallback() {
      setupObservers();
      connected.add(this);
      this.#visible = !visibilityObserver;

      if (!this.hasAttribute('role')) this.setAttribute('role', 'img');
      this.#syncAttributes();
      Object.assign(this.#pose, stillPose(this.#state), { seed: this.#pose.seed });
      this.#resize(this.clientWidth);
      this.#resizeObserver = new ResizeObserver(([entry]) => this.#resize(entry.contentRect.width));
      this.#resizeObserver.observe(this);
      visibilityObserver?.observe(this);
      this.refresh();
    }

    disconnectedCallback() {
      this.#resizeObserver?.disconnect();
      visibilityObserver?.unobserve(this);
      connected.delete(this);
      animating.delete(this);

      if (!animating.size) {
        cancelAnimationFrame(frame);
        frame = previous = 0;
      }
    }

    attributeChangedCallback() {
      if (!this.isConnected || !connected.has(this)) return;
      this.#syncAttributes();
      this.refresh();
    }

    #syncAttributes() {
      this.#monster = getMonster(this.getAttribute('type'));
      this.#state = normalizeState(this.getAttribute('state'));
      const rawSize = this.getAttribute('size')?.trim();
      const size = /^\d+(\.\d+)?$/.test(rawSize) ? `${rawSize}px` : rawSize;
      if (size && CSS.supports('width', size)) this.style.setProperty('--bot-avatar-size', size);
      else this.style.removeProperty('--bot-avatar-size');

      const currentLabel = this.getAttribute('aria-label');
      if (currentLabel === null || currentLabel === this.#label) {
        this.#label = `${this.#monster.name}, ${stateLabels[this.#state].toLowerCase()}`;
        this.setAttribute('aria-label', this.#label);
      }
    }

    #resize(width) {
      const size = Math.min(720, Math.round(width * Math.min(window.devicePixelRatio || 1, 2)));
      if (!size || size === this.#size) return;
      this.#size = this.#canvas.width = this.#canvas.height = size;
      this.#paint();
    }

    setVisible(visible) {
      this.#visible = visible;
      this.refresh();
    }

    refresh() {
      if (!connected.has(this)) return;
      const animated = !this.hasAttribute('paused') && !motionQuery.matches;
      this.#pose.animated = animated;

      if (animated && this.#visible) {
        animating.add(this);
        schedule();
      } else {
        animating.delete(this);
        Object.assign(this.#pose, stillPose(this.#state), { seed: this.#pose.seed, animated });
      }
      this.#paint();
    }

    updateFrame(dt) {
      const ease = 1 - Math.exp(-dt * 13);
      const pose = this.#pose;
      pose.elapsed += dt;
      pose.think += (Number(this.#state === 'thinking') - pose.think) * ease;
      pose.work += (Number(this.#state === 'working') - pose.work) * ease;
      pose.sleep += (Number(this.#state === 'sleeping') - pose.sleep) * ease;
      pose.gazeX += (this.#gaze[0] - pose.gazeX) * ease;
      pose.gazeY += (this.#gaze[1] - pose.gazeY) * ease;
      this.#paint();
    }

    #paint() {
      if (!this.#size || !this.#context) return;
      this.#context.clearRect(0, 0, this.#size, this.#size);
      drawAvatar(this.#context, {
        type: this.#monster.id, size: this.#size, pose: this.#pose, inline: this.hasAttribute('inline'),
      });
    }
  }

  customElements.define(tag, BotAvatarElement);
  return BotAvatarElement;
}
