import { getMonster } from '../avatar/index.js';
import { avatarStates } from './motion.js';

const elements = new Set();
let frame = 0;
let previous = 0;

function tick(now) {
  const dt = previous ? Math.min((now - previous) / 1000, 0.06) : 0;
  previous = now;
  for (const element of elements) element.paint(dt);
  frame = elements.size && !document.hidden ? requestAnimationFrame(tick) : 0;
  if (!frame) previous = 0;
}

if (typeof customElements !== 'undefined' && !customElements.get('monster-avatar-3d')) {
  document.addEventListener('visibilitychange', () => {
    previous = 0;
    if (document.hidden) {
      cancelAnimationFrame(frame);
      frame = 0;
    } else if (!frame && elements.size) {
      frame = requestAnimationFrame(tick);
    }
  });

  customElements.define('monster-avatar-3d', class extends HTMLElement {
    static observedAttributes = ['type', 'state', 'size', 'spin', 'bounce', 'paused', 'inline', 'framing'];
    #stage;
    #viewport;
    #resize;
    #visible = false;
    #canvas;
    #fallback;
    #ready = false;
    #drag;
    #loaded;
    #loading;
    #request = 0;
    #label;
    #preference = matchMedia('(prefers-reduced-motion: reduce)');
    #motionChange = () => this.#syncMotion();

    constructor() {
      super();
      const root = this.attachShadow({ mode: 'open' });
      const style = document.createElement('style');
      style.textContent = `:host{display:inline-block;position:relative;width:var(--monster-size,64px);aspect-ratio:1;vertical-align:middle;line-height:0}canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}bot-avatar{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:82%;aspect-ratio:1;pointer-events:none}:host([inline]) bot-avatar,:host([framing="portrait"]) bot-avatar{width:100%}canvas[hidden],bot-avatar[hidden]{display:none}`;
      this.#canvas = this.#newCanvas();
      this.#fallback = document.createElement('bot-avatar');
      this.#fallback.setAttribute('aria-hidden', 'true');
      this.#fallback.setAttribute('paused', '');
      root.append(style, this.#fallback, this.#canvas);
      this.addEventListener('pointerdown', this.#onDown);
      this.addEventListener('pointermove', this.#onMove);
      this.addEventListener('lostpointercapture', () => { this.#drag = undefined; });
      this.addEventListener('keydown', this.#onKey);
    }

    connectedCallback() {
      if (!this.hasAttribute('role')) this.setAttribute('role', this.hasAttribute('interactive') ? 'group' : 'img');
      this.#preference.addEventListener('change', this.#motionChange);
      this.#viewport = new IntersectionObserver(([entry]) => {
        this.#visible = entry.isIntersecting;
        if (this.#visible) this.#load();
        this.#syncMotion();
      });
      this.#viewport.observe(this);
      this.#resize = new ResizeObserver(([entry]) => {
        this.#stage?.resize(entry.contentRect.width, entry.contentRect.height);
      });
      this.#resize.observe(this);
      this.#syncAttributes();
    }

    disconnectedCallback() {
      this.#viewport.disconnect();
      this.#resize.disconnect();
      this.#preference.removeEventListener('change', this.#motionChange);
      elements.delete(this);
      this.#stage?.dispose();
      this.#stage = undefined;
      this.#loading = this.#loaded = undefined;
      this.#visible = this.#ready = false;
      this.#request += 1;
      const canvas = this.#newCanvas();
      this.#canvas.replaceWith(canvas);
      this.#canvas = canvas;
      this.#fallback.hidden = false;
    }

    #newCanvas() {
      const canvas = document.createElement('canvas');
      canvas.hidden = true;
      canvas.setAttribute('part', 'canvas');
      canvas.setAttribute('aria-hidden', 'true');
      return canvas;
    }

    attributeChangedCallback(name) {
      if (!this.isConnected || !this.#viewport) return;
      if (name === 'type' || name === 'size') this.#syncAttributes();
      else this.#syncMotion();
    }

    #syncAttributes() {
      const design = getMonster(this.getAttribute('type'));
      const raw = this.getAttribute('size')?.trim();
      const length = /^\d+(\.\d+)?$/.test(raw) ? `${raw}px` : raw;
      if (length && CSS.supports('width', length)) this.style.setProperty('--monster-size', length);
      else this.style.removeProperty('--monster-size');
      this.#fallback.setAttribute('type', design.id);
      this.#syncMotion();
      if (this.#visible) this.#load();
    }

    async #load() {
      const { id } = getMonster(this.getAttribute('type'));
      if (id === this.#loaded || id === this.#loading) return;
      const request = ++this.#request;
      this.#loading = id;
      this.#loaded = undefined;
      this.#ready = false;
      this.#canvas.hidden = true;
      this.#fallback.hidden = false;
      this.#syncMotion();
      this.#status('loading', id);

      try {
        if (!this.#stage) {
          const { MonsterStage } = await import('./stage.js');
          if (request !== this.#request) return;
          this.#stage = new MonsterStage(this.#canvas);
          this.#syncMotion();
        }
        const ready = await this.#stage.load(id);
        if (!ready || request !== this.#request) return;
        this.#canvas.hidden = false;
        this.#fallback.hidden = true;
        this.#stage.resize(this.clientWidth, this.clientHeight);
        this.#ready = true;
        this.#loaded = id;
        this.#syncMotion();
        this.#status('ready', id);
      } catch {
        if (request === this.#request) this.#status('fallback', id);
      } finally {
        if (request === this.#request) this.#loading = undefined;
      }
    }

    #status(state, id) {
      this.dispatchEvent(new CustomEvent('monster-preview', { detail: { state, id } }));
    }

    #syncMotion() {
      const requested = this.getAttribute('state');
      const inline = this.hasAttribute('inline');
      const portrait = this.getAttribute('framing') === 'portrait';
      const state = avatarStates.includes(requested) ? requested : inline ? 'idle' : null;
      const paused = this.hasAttribute('paused');
      const turntable = requested === 'turntable';
      const spin = state === null && (turntable || this.hasAttribute('spin'));
      const bounce = state === null && (turntable || this.hasAttribute('bounce'));
      // Studio controls explicitly enable motion. An embedded turntable follows the OS.
      const animated = !this.#preference.matches || (!turntable && (spin || bounce));
      const blink = state === null && animated;
      this.#fallback.setAttribute('state', state === 'thinking' || state === 'working' ? state : 'default');
      this.#fallback.toggleAttribute('paused', paused || state === null);
      this.#fallback.toggleAttribute('inline', inline || portrait);

      if (!this.hasAttribute('aria-label') || this.#label === this.getAttribute('aria-label')) {
        const { name } = getMonster(this.getAttribute('type'));
        this.#label = state ? `${name}, ${state}` : `${name} in 3D`;
        this.setAttribute('aria-label', this.#label);
      }

      this.#stage?.setFraming(inline ? 'inline' : portrait ? 'portrait' : 'stage');
      this.#stage?.setMotion({ state, spin, bounce, blink, animated, inline: inline || portrait });
      if (this.#ready && this.#visible && !paused && animated) {
        elements.add(this);
        if (!frame && !document.hidden) frame = requestAnimationFrame(tick);
      } else {
        elements.delete(this);
      }
    }

    #onDown = (event) => {
      if (!this.#ready || !this.hasAttribute('interactive') || event.button !== 0) return;
      this.#drag = { id: event.pointerId, x: event.clientX };
      this.setPointerCapture(event.pointerId);
    };

    #onMove = (event) => {
      if (this.#drag?.id !== event.pointerId) return;
      this.#stage.turnBy((event.clientX - this.#drag.x) * 0.018);
      this.#drag.x = event.clientX;
    };

    #onKey = (event) => {
      if (!this.#ready || !this.hasAttribute('interactive') || event.target !== this) return;
      const turn = { ArrowLeft: -0.26, ArrowRight: 0.26 }[event.key];
      if (!turn) return;
      event.preventDefault();
      this.#stage.turnBy(turn);
    };

    resetView() {
      this.#stage?.resetView();
    }

    paint(dt) {
      this.#stage?.paint(dt);
    }
  });
}
