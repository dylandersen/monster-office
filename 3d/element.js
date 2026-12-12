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
    #useSoftware = false;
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
      for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) {
        this.addEventListener(event, e => { if (e.pointerId === this.#drag?.id) this.#drag = undefined; });
      }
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
      // Interactive previews must be ready for the first pointer event, even
      // in an embedded frame that delays intersection notifications.
      if (this.hasAttribute('interactive')) this.#visible = true;
      this.#resize = new ResizeObserver(([entry]) => {
        this.#stage?.resize(entry.contentRect.width, entry.contentRect.height);
        if (this.#visible && entry.contentRect.width) this.#load();
      });
      this.#resize.observe(this);
      this.#syncAttributes();
    }

    disconnectedCallback() {
      this.#viewport.disconnect();
      this.#resize.disconnect();
      this.#preference.removeEventListener('change', this.#motionChange);
      elements.delete(this);
      this.#drag = undefined;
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
      canvas.addEventListener('webglcontextlost', () => {
        if (this.isConnected && canvas === this.#canvas && this.hasAttribute('interactive')) {
          this.#useSoftware = true;
          this.#replaceCanvas();
          this.#loading = this.#loaded = undefined;
          this.#load();
        }
      });
      return canvas;
    }

    #replaceCanvas() {
      const old = this.#canvas;
      this.#canvas = this.#newCanvas();
      old.replaceWith(this.#canvas);
      this.#stage?.dispose();
      this.#stage = undefined;
      this.#drag = undefined;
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
      const small = Math.max(this.clientWidth, this.clientHeight) <= 96;
      const key = small ? 'small/' + id : id;
      if (key === this.#loaded || key === this.#loading) return;
      const request = ++this.#request;
      this.#loading = key;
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
          if (!this.#useSoftware) {
            try {
              this.#stage = new MonsterStage(this.#canvas);
            } catch (error) {
              if (!this.hasAttribute('interactive')) throw error;
              this.#useSoftware = true;
              this.#replaceCanvas();
            }
          }
          if (this.#useSoftware) {
            const { SoftwareRenderer } = await import('./software.js');
            if (request !== this.#request) return;
            this.#stage = new MonsterStage(this.#canvas, new SoftwareRenderer(this.#canvas));
          }
          this.#syncMotion();
        }
        const ready = await this.#stage.load(id, small);
        if (!ready || request !== this.#request) return;
        this.#canvas.hidden = false;
        this.#fallback.hidden = true;
        this.#stage.resize(this.clientWidth, this.clientHeight);
        this.#ready = true;
        this.#loaded = key;
        this.#syncMotion();
        this.#status('ready', id);
      } catch (error) {
        if (request !== this.#request) return;
        this.#canvas.hidden = true;
        this.#fallback.hidden = false;
        this.#ready = false;
        this.#loaded = undefined;
        elements.delete(this);
        if (this.hasAttribute('interactive')) console.warn('Could not open the 3D model.', error);
        this.#status('fallback', id);
      } finally {
        if (request === this.#request) this.#loading = undefined;
      }
    }

    #status(state, id) {
      this.dispatchEvent(new CustomEvent('monster-preview', { detail: { state, id, software: this.#useSoftware } }));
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
      const fallback = { thinking:'thinking', reading:'thinking', listening:'thinking', working:'working', celebrating:'working' };
      this.#fallback.setAttribute('state', fallback[state] ?? 'default');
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
      if (!this.#ready || !this.hasAttribute('interactive') || event.button !== 0 || event.isPrimary === false) return;
      this.#drag = { id: event.pointerId, x: event.clientX, y: event.clientY, moving: false };
      this.setPointerCapture(event.pointerId);
    };

    #onMove = (event) => {
      if (this.#drag?.id !== event.pointerId) return;
      if (!this.#ready || this.#drag?.id !== event.pointerId) return;
      const dx = event.clientX - this.#drag.x;
      const dy = event.clientY - this.#drag.y;
      if (!dx && !dy) return;
      if (!this.#drag.moving) {
        this.#drag.moving = true;
        this.dispatchEvent(new Event('monster-turn'));
      }
      const rate = Math.PI * 2 / Math.max(220, this.clientWidth);
      this.#stage.turnBy(dx * rate, dy * rate * 0.55);
      this.#drag.x = event.clientX;
      this.#drag.y = event.clientY;
    };

    #onKey = (event) => {
      if (!this.#ready || !this.hasAttribute('interactive') || event.target !== this) return;
      if (event.key === 'Home') {
        event.preventDefault();
        this.resetView();
        return;
      }
      const yaw = { ArrowLeft: -0.26, ArrowRight: 0.26 }[event.key] || 0;
      const tilt = { ArrowUp: -0.14, ArrowDown: 0.14 }[event.key] || 0;
      if (!yaw && !tilt) return;
      event.preventDefault();
      this.dispatchEvent(new Event('monster-turn'));
      this.#stage.turnBy(yaw, tilt);
    };

    resetView() {
      this.#stage?.resetView();
    }

    paint(dt) {
      this.#stage?.paint(dt);
    }
  });
}
