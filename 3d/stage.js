import {
  ACESFilmicToneMapping, Box3, CanvasTexture,
  DirectionalLight, GLTFLoader, Group, HemisphereLight, Mesh, MeshBasicMaterial,
  OrthographicCamera, PlaneGeometry, Scene, WebGLRenderer,
} from './vendor/stage-runtime.js';
import { AvatarMotion, transitionSeconds } from './motion.js';
import { loadModel } from './model-source.js';

const loader = new GLTFLoader();

function destroyModel(root) {
  const materials = new Set();
  root.traverse((object) => {
    if (!object.isMesh) return;
    object.geometry.dispose();
    for (const material of [object.material].flat()) materials.add(material);
  });
  for (const material of materials) material.dispose();
}

function light(scene, color, intensity, position) {
  const source = new DirectionalLight(color, intensity);
  source.position.set(...position);
  scene.add(source);
}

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
  let radius = 0;
  model.traverse((mesh) => {
    if (!mesh.isMesh) return;
    const positions = mesh.geometry.getAttribute('position');
    for (let i = 0; i < positions.count; i++) {
      point.fromBufferAttribute(positions, i).applyMatrix4(mesh.matrixWorld);
      radius = Math.max(radius, Math.hypot(point.x, point.z));
    }
  });
  // Allow independent yaw, lateral travel and the full height of the baked jump.
  const reach = radius * 1.08 + 0.11 + bounds.max.y * 0.06;
  bounds.min.x = -reach;
  bounds.max.x = reach;
  bounds.min.y -= 0.07;
  bounds.max.y = bounds.max.y * 1.05 + 0.50;
  return bounds;
}

/** One transparent WebGL canvas with a fitted camera and a Blender-authored model. */
export class MonsterStage {
  #renderer;
  #scene = new Scene();
  #camera = new OrthographicCamera(-1.31, 1.31, 1.31, -1.31, 0.1, 25);
  #turntable = new Group();
  #shadow = contactShadow();
  #model;
  #motion;
  #hopper;
  #framing = 'stage';
  #inlineBounds;
  #orbitBounds;
  #turntableFit = true;
  #portraitZoom = 0;
  #zoomTime;
  #request = 0;
  #disposed = false;
  #width = 0;
  #height = 0;

  constructor(canvas) {
    this.#renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
    this.#renderer.toneMapping = ACESFilmicToneMapping;
    this.#renderer.toneMappingExposure = 1.17;
    this.#renderer.setClearColor(0, 0);
    this.#scene.add(this.#shadow, this.#turntable, new HemisphereLight(0xfff8eb, 0xc2cbdc, 1.66));
    light(this.#scene, 0xfff4e6, 2.1, [-2.6, 4.9, 3.4]);
    light(this.#scene, 0xd5e9ff, 0.6, [3.2, 2.2, 1.8]);
    light(this.#scene, 0xefffe9, 1.23, [1.6, 3.0, -3.1]);
    this.#shadow.visible = false;
  }

  async load(id) {
    const sequence = ++this.#request;
    const asset = await loadModel(loader, id);

    if (sequence !== this.#request || this.#disposed) {
      destroyModel(asset.scene);
      return false;
    }

    this.#removeModel();
    this.#model = asset.scene;
    this.#turntable.rotation.y = 0;
    this.#turntable.add(this.#model);
    this.#shadow.visible = this.#framing === 'stage';
    this.#motion = new AvatarMotion(this.#model, asset.animations);
    this.#model.traverse((object) => {
      if (object.userData.motion === 'bounce') this.#hopper = object;
    });
    if (this.#framing === 'portrait') this.#orbitBounds = orbitBounds(this.#model);

    this.#fitCamera();
    this.paint();
    return true;
  }

  setMotion(mode) {
    this.#motion?.configure(mode);
    const turntableFit = !mode.state;
    if (this.#turntableFit !== turntableFit) {
      this.#turntableFit = turntableFit;
      const settle = this.#model && this.#framing === 'portrait' && !turntableFit && mode.animated;
      this.#zoomTime = settle ? -transitionSeconds : undefined;
      this.#portraitZoom = settle || turntableFit ? 0 : 1;
      if (this.#framing === 'portrait') this.#fitCamera();
    }
    this.paint();
  }

  setFraming(framing) {
    if (this.#framing === framing) return;
    this.#framing = framing;
    this.#shadow.visible = Boolean(this.#model) && framing === 'stage';
    this.#fitCamera();
  }

  turnBy(radians) {
    this.#turntable.rotation.y += radians;
    this.paint();
  }

  resetView() {
    this.#turntable.rotation.y = 0;
    this.#motion?.reset();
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
    if (this.#framing !== 'stage' && this.#model) {
      const zoom = this.#framing === 'inline' ? 1 : this.#portraitZoom;
      if (zoom < 1) {
        this.#orbitBounds ??= orbitBounds(this.#model);
      }
      if (zoom > 0 && !this.#inlineBounds) {
        this.#inlineBounds = new Box3();
        this.#motion.measureInline(() => this.#inlineBounds.expandByObject(this.#model, true));
      }
      const from = zoom < 1 ? this.#orbitBounds : this.#inlineBounds;
      const to = zoom > 0 ? this.#inlineBounds : from;
      const left = from.min.x + (to.min.x - from.min.x) * zoom;
      const right = from.max.x + (to.max.x - from.max.x) * zoom;
      const bottom = from.min.y + (to.min.y - from.min.y) * zoom;
      const top = from.max.y + (to.max.y - from.max.y) * zoom;
      const x = (right + left) / 2;
      const y = (top + bottom) / 2;
      half = Math.max((right - left) / aspect, top - bottom) * 0.53;
      this.#camera.position.set(x, y, 6);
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
    if (this.#disposed || !this.#width || !this.#height) return;
    this.#motion?.update(dt);
    if (this.#zoomTime !== undefined && dt > 0) {
      this.#zoomTime += dt;
      const progress = Math.max(0, Math.min(1, this.#zoomTime / 0.22));
      this.#portraitZoom = progress * progress * (3 - 2 * progress);
      if (progress > 0) this.#fitCamera();
      if (progress === 1) this.#zoomTime = undefined;
    }
    const lift = this.#hopper?.position.y ?? 0;
    this.#shadow.position.x = this.#hopper?.position.x ?? 0;
    this.#shadow.material.opacity = 0.73 - lift * 0.81;
    this.#shadow.scale.setScalar(0.98 + lift * 0.36);
    this.#renderer.render(this.#scene, this.#camera);
  }

  #removeModel() {
    if (!this.#model) return;
    this.#turntable.remove(this.#model);
    destroyModel(this.#model);
    this.#motion = undefined;
    this.#model = undefined;
    this.#hopper = undefined;
    this.#inlineBounds = undefined;
    this.#orbitBounds = undefined;
  }

  dispose() {
    this.#disposed = true;
    this.#removeModel();
    this.#shadow.geometry.dispose();
    this.#shadow.material.map.dispose();
    this.#shadow.material.dispose();
    this.#renderer.dispose();
    this.#renderer.forceContextLoss();
  }
}
