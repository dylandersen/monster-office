import {
  Box3, CanvasTexture, Group, Mesh, MeshBasicMaterial,
  OrthographicCamera, PlaneGeometry, Scene, WebGLRenderer,
} from './vendor/stage-runtime.js';
import { transitionSeconds } from './motion.js';
import { createActor } from './clay.js';

function contactShadow() {
  const stamp = document.createElement('canvas');
  stamp.width = stamp.height = 64;
  const ctx = stamp.getContext('2d');
  const gradient = ctx.createRadialGradient(32, 32, 1, 32, 32, 32);
  gradient.addColorStop(0, 'rgb(37 44 50 / 0.53)');
  gradient.addColorStop(0.45, 'rgb(37 44 50 / 0.29)');
  gradient.addColorStop(1, 'rgb(37 44 50 / 0)');
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 64, 64);

  const texture = new CanvasTexture(stamp);
  const floor = new Mesh(new PlaneGeometry(2.05, 1.64), new MeshBasicMaterial({
    map: texture, transparent: true, depthWrite: false, opacity: 0.78,
  }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.014;
  return floor;
}

function orbitBounds(model) {
  const bounds = new Box3().setFromObject(model, true);
  const point = model.position.clone();
  const centerY = (bounds.min.y + bounds.max.y) * 0.5;
  let radius = 0, sphere = 0;
  model.traverse((mesh) => {
    if (!mesh.isMesh) return;
    const positions = mesh.geometry.getAttribute('position');
    for (let i = 0; i < positions.count; i++) {
      point.fromBufferAttribute(positions, i).applyMatrix4(mesh.matrixWorld);
      const radial = point.x ** 2 + point.z ** 2;
      radius = Math.max(radius, radial);
      sphere = Math.max(sphere, radial + (point.y - centerY) ** 2);
    }
  });
  // Allow independent yaw, lateral travel and the full height of the baked jump.
  const reach = Math.sqrt(radius) * 1.08 + 0.11 + bounds.max.y * 0.06;
  bounds.min.x = -reach;
  bounds.max.x = reach;
  bounds.min.y -= 0.07;
  bounds.max.y = bounds.max.y * 1.05 + 0.50;
  return { box: bounds, centerY, sphere: Math.sqrt(sphere) };
}

/** One transparent WebGL canvas with a fitted camera and a Blender-authored model. */
export class MonsterStage {
  #renderer;
  #scene = new Scene();
  #camera = new OrthographicCamera(-1.31, 1.31, 1.31, -1.31, 0.1, 25);
  #turntable = new Group();
  #tilt = 0;
  #shadow = contactShadow();
  #actor;
  #framing = 'stage';
  #turntableFit = true;
  #portraitZoom = 0;
  #zoomTime;
  #request = 0;
  #disposed = false;
  #width = 0;
  #height = 0;

  constructor(canvas, renderer) {
    this.#renderer = renderer ?? new WebGLRenderer({ canvas, alpha: true, antialias: true });
    this.#renderer.setClearColor?.(0, 0);
    this.#scene.add(this.#shadow, this.#turntable);
    this.#shadow.visible = false;
  }

  get software() { return Boolean(this.#renderer.isSoftwareRenderer); }

  async load(id, small = false) {
    const sequence = ++this.#request;
    const actor = await createActor(id, small || this.software);
    if (sequence !== this.#request || this.#disposed) {
      actor.dispose();
      return false;
    }
    this.#actor?.dispose();
    this.#actor = actor;
    this.#turntable.rotation.y = 0;
    this.#tilt = 0;
    if (this.#framing === 'portrait') actor.bounds.orbit ??= orbitBounds(actor.model);
    this.#turntable.add(actor.model);
    this.#shadow.visible = this.#framing === 'stage';
    this.#fitCamera();
    this.paint();
    return true;
  }

  setMotion(mode) {
    this.#actor?.motion.configure(mode);
    const turntableFit = !mode.state;
    if (this.#turntableFit !== turntableFit) {
      this.#turntableFit = turntableFit;
      const settle = this.#actor && this.#framing === 'portrait' && !turntableFit && mode.animated;
      this.#zoomTime = settle ? -transitionSeconds : undefined;
      this.#portraitZoom = settle || turntableFit ? 0 : 1;
      if (this.#framing === 'portrait') this.#fitCamera();
    }
    this.paint();
  }

  setFraming(framing) {
    if (this.#framing === framing) return;
    this.#framing = framing;
    this.#shadow.visible = Boolean(this.#actor) && framing === 'stage';
    this.#fitCamera();
  }

  turnBy(radians, tilt = 0) {
    this.#turntable.rotation.y = (this.#turntable.rotation.y + radians) % (2 * Math.PI);
    this.#tilt = Math.max(-0.68, Math.min(0.68, this.#tilt + tilt));
    this.#fitCamera();
    this.paint();
  }

  resetView() {
    this.#turntable.rotation.y = 0;
    this.#tilt = 0;
    this.#actor?.motion.reset();
    this.#fitCamera();
    this.paint();
  }

  resize(width, height) {
    if (!width || !height) return;
    this.#width = width;
    this.#height = height;
    // Supersample small portraits so thin features move smoothly on 1× screens.
    const smallPortrait = Math.max(width, height) <= 96;
    this.#renderer.setPixelRatio(smallPortrait ? 2 : Math.min(2, window.devicePixelRatio || 1));
    this.#renderer.setSize(width, height, false);
    this.#fitCamera();
    this.paint();
  }

  #fitCamera() {
    const aspect = this.#width && this.#height ? this.#width / this.#height : 1;
    let half = 1.31;
    if (this.#framing !== 'stage' && this.#actor) {
      const { model, bounds } = this.#actor;
      const zoom = this.#framing === 'inline' ? 1 : this.#portraitZoom;
      const orbit = Math.min(1, (Math.abs(this.#turntable.rotation.y) + Math.abs(this.#tilt)) * 3);
      if (zoom < 1 || orbit) {
        bounds.orbit ??= orbitBounds(model);
      }
      if (zoom > 0 && !bounds.inline) {
        bounds.inline = new Box3();
        this.#actor.motion.measureInline(() => bounds.inline.expandByObject(model, true));
        // Allow the shader-driven bend and delayed tips to outrun the rest mesh.
        bounds.inline.expandByScalar(.084);
      }
      const from = zoom < 1 ? bounds.orbit.box : bounds.inline;
      const to = zoom > 0 ? bounds.inline : from;
      const left = from.min.x + (to.min.x - from.min.x) * zoom;
      const right = from.max.x + (to.max.x - from.max.x) * zoom;
      const bottom = from.min.y + (to.min.y - from.min.y) * zoom;
      const top = from.max.y + (to.max.y - from.max.y) * zoom;
      const x = (right + left) * 0.5 * (1 - orbit);
      const y = (top + bottom) / 2;
      half = Math.max((right - left) / aspect, top - bottom) * 0.53;
      // Tilt about the center of the portrait, not the creature's feet.
      if (orbit) {
        const { sphere, centerY } = bounds.orbit;
        const safe = (sphere * 1.1 + Math.abs(centerY - y) + 0.04) / Math.min(1, aspect);
        half += Math.max(0, safe - half) * orbit;
      }
      this.#camera.position.set(x, y + 6 * Math.sin(this.#tilt), 6 * Math.cos(this.#tilt));
      this.#camera.lookAt(x, y, 0);
    } else {
      this.#camera.position.set(0, 2.12, 6);
      this.#camera.lookAt(0, 1.07, 0);
    }
    this.#camera.left = -half * aspect;
    this.#camera.right = half * aspect;
    this.#camera.top = half;
    this.#camera.bottom = -half;
    this.#camera.updateProjectionMatrix();
  }

  paint(dt = 0) {
    if (this.#disposed || !this.#actor || !this.#width || !this.#height) return;
    this.#actor.update(dt);
    if (this.#zoomTime !== undefined && dt > 0) {
      this.#zoomTime += dt;
      const progress = Math.max(0, Math.min(1, this.#zoomTime / 0.22));
      this.#portraitZoom = progress * progress * (3 - 2 * progress);
      if (progress > 0) this.#fitCamera();
      if (progress === 1) this.#zoomTime = undefined;
    }
    if (this.#shadow.visible) {
      const { position } = this.#actor.hopper;
      this.#shadow.position.x = position.x;
      this.#shadow.material.opacity = 0.73 - position.y * 0.81;
      this.#shadow.scale.setScalar(0.98 + position.y * 0.36);
    }
    this.#renderer.render(this.#scene, this.#camera);
  }

  dispose() {
    this.#disposed = true;
    this.#actor?.dispose();
    this.#shadow.geometry.dispose();
    this.#shadow.material.map.dispose();
    this.#shadow.material.dispose();
    this.#renderer.dispose();
    this.#renderer.forceContextLoss?.();
  }
}
