// Live chat poses are layered onto the same rig used by the Blender turntable.
export const avatarStates = Object.freeze(['idle', 'thinking', 'working']);
export const transitionSeconds = 0.24;
const roles = ['spin', 'bounce', 'blink'];
const transformKeys = ['position', 'quaternion', 'scale'];

const calm = { x: 0, lift: 0, yaw: 0, pitch: 0, roll: 0, height: 1, width: 1, left: 1, right: 1 };
const ponder = { ...calm, yaw: 0.23, pitch: -0.20, roll: 0.11, left: 0.91, right: 0.77 };
const focus = { ...calm, pitch: 0.055, roll: -0.03, left: 0.92, right: 0.92 };

const thinkingKeys = [
  [0, { ...calm, left: 0.96, right: 0.96 }],
  [0.32, { ...calm, yaw: -0.09, pitch: 0.07, roll: -0.025, left: 0.84, right: 0.86 }],
  [0.92, ponder],
  [1.74, { ...ponder, yaw: 0.26, pitch: -0.21, roll: 0.12 }],
  [2.28, { ...calm, yaw: -0.16, pitch: -0.115, roll: -0.10, left: 0.79, right: 0.94 }],
  [2.83, { ...calm, yaw: -0.17, pitch: -0.11, roll: -0.095, left: 0.80, right: 0.94 }],
  [3.3, { ...calm, left: 0.96, right: 0.96 }],
];

const workingKeys = [
  [0, focus],
  [0.18, { ...focus, pitch: 0.14, height: 0.925, width: 1.055, left: 0.83, right: 0.83 }],
  [0.27, { ...focus, lift: 0.055, pitch: 0.045, height: 1.06, width: 0.985 }],
  [0.48, { ...focus, x: 0.055, lift: 0.255, yaw: 0.11, pitch: -0.09, roll: -0.065, height: 1.04 }],
  [0.68, { ...focus, x: 0.11, lift: 0.06, yaw: 0.15, pitch: 0.015, roll: -0.065, height: 1.035 }],
  [0.76, { ...focus, x: 0.11, yaw: 0.13, pitch: 0.11, roll: -0.02, height: 0.92, width: 1.075 }],
  [0.98, { ...focus, x: 0.07, yaw: 0.055, pitch: -0.035, roll: 0.02, height: 1.023 }],
  [1.23, focus],
  [1.44, focus],
];

const ease = (t) => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
const loop = (time, duration) => time % duration;

function keyPose(keys, time) {
  const t = loop(time, keys.at(-1)[0]);
  const end = keys.findIndex(([at]) => at > t);
  const [from, startPose] = keys[end - 1];
  const [to, endPose] = keys[end];
  const weight = ease((t - from) / (to - from));
  return Object.fromEntries(Object.keys(calm).map((key) => [key, lerp(startPose[key], endPose[key], weight)]));
}

export function chatPose(state, elapsed, animated) {
  if (!animated) return state === 'thinking' ? ponder : state === 'working' ? focus : calm;

  let pose;
  if (state === 'working') {
    pose = keyPose(workingKeys, elapsed);
    const mirror = Math.floor(elapsed / workingKeys.at(-1)[0]) % 2 ? -1 : 1;
    pose.x *= mirror;
    pose.roll *= mirror;
    pose.yaw *= mirror;
  } else if (state === 'thinking') {
    pose = keyPose(thinkingKeys, elapsed);
  } else {
    pose = { ...calm, yaw: Math.sin(elapsed * 0.98) * 0.063, pitch: Math.sin(elapsed * 1.4) * 0.024 };
  }

  const breath = Math.sin(elapsed * 2.6) * (state === 'working' ? 0.007 : 0.017);
  pose.height += breath;
  pose.width -= breath * 0.38;
  const blinkTime = loop(elapsed + 1.5, 4.4);
  const blink = blinkTime < 0.18 ? Math.sin(Math.PI * blinkTime / 0.18) ** 2 : 0;
  pose.left *= 1 - blink * 0.87;
  pose.right *= 1 - blink * 0.87;
  return pose;
}

function inlinePose(pose) {
  return {
    ...pose,
    x: pose.x * 0.28,
    lift: pose.lift * 0.28,
    yaw: pose.yaw * 0.86,
    pitch: pose.pitch * 0.78,
    roll: pose.roll * 0.68,
    height: lerp(1, pose.height, 0.66),
    width: lerp(1, pose.width, 0.66),
  };
}

function applyChatPose(role, node, pose) {
  if (role === 'spin') node.rotateY(pose.yaw);
  if (role === 'bounce') {
    node.position.x += pose.x;
    node.position.y += pose.lift;
    node.rotation.set(pose.pitch, 0, pose.roll);
    node.scale.multiply({ x: pose.width, y: pose.height, z: pose.width });
  }
  if (role === 'blink') node.scale.y *= node.userData.eyeSide === 'right' ? pose.right : pose.left;
}

const snapshot = (node) => ({
  position: node.position.clone(),
  quaternion: node.quaternion.clone(),
  scale: node.scale.clone(),
});

/** Scrub the baked GLB tracks or apply a live chat pose to the same joints. */
export class AvatarMotion {
  #parts = new Map();
  #duration = 4;
  #time = { spin: 0, bounce: 0, blink: 0, state: 0 };
  #mode = { state: null, spin: false, bounce: false, blink: false, animated: false, inline: false };
  #transition;

  constructor(model, animations) {
    model.traverse((node) => {
      const role = node.userData.motion;
      if (roles.includes(role)) this.#parts.set(node.name, { role, node, rest: snapshot(node), tracks: [] });
    });
    for (const clip of animations) {
      this.#duration = clip.duration || this.#duration;
      for (const track of clip.tracks) {
        const dot = track.name.lastIndexOf('.');
        const part = this.#parts.get(track.name.slice(0, dot));
        const key = track.name.slice(dot + 1);
        if (part && transformKeys.includes(key)) {
          part.tracks.push({ key, sample: track.createInterpolant() });
        }
      }
    }
  }

  configure(mode) {
    const old = this.#mode;
    if (Object.keys(mode).every((key) => old[key] === mode[key])) return;
    if (mode.state !== old.state) this.#time = { spin: 0, bounce: 0, blink: 0, state: 0 };
    if (mode.bounce && !old.bounce) this.#time.bounce = this.#time.spin;

    // Capture what is on screen so rapid state changes pick up from the
    // current pose, including a hop already in the air or a turn past 180°.
    if (mode.animated) {
      this.#transition = { elapsed: 0, from: new Map() };
      for (const [name, { node }] of this.#parts) this.#transition.from.set(name, snapshot(node));
    } else {
      this.#transition = undefined;
    }
    this.#mode = mode;
  }

  reset() {
    this.#time = { spin: 0, bounce: 0, blink: 0, state: 0 };
    this.#transition = undefined;
  }

  measureInline(measure) {
    // The camera stays fixed while the full range of chat gestures fits in it.
    const parts = [...this.#parts.values()].map((part) => ({ ...part, current: snapshot(part.node) }));
    const poses = [
      calm,
      ...thinkingKeys.map(([, pose]) => pose),
      ...workingKeys.flatMap(([, pose]) => [pose, { ...pose, x: -pose.x, roll: -pose.roll, yaw: -pose.yaw }]),
    ];
    for (const pose of poses) {
      const compact = inlinePose(pose);
      for (const { role, node, rest } of parts) {
        for (const key of transformKeys) node[key].copy(rest[key]);
        applyChatPose(role, node, compact);
      }
      measure();
    }
    for (const { node, current } of parts) {
      for (const key of transformKeys) node[key].copy(current[key]);
    }
  }

  update(dt) {
    const { state, spin, bounce, blink, animated, inline } = this.#mode;
    if (animated && dt > 0) {
      const advance = { spin, bounce, blink };
      for (const role of roles) {
        if (advance[role]) this.#time[role] = loop(this.#time[role] + dt, this.#duration);
      }
      this.#time.state += dt;
    }
    let pose = state ? chatPose(state, this.#time.state, animated) : null;
    if (pose && inline) pose = inlinePose(pose);
    const transition = this.#transition;
    if (transition) transition.elapsed += dt;
    const blend = transition ? ease(Math.min(1, transition.elapsed / transitionSeconds)) : 1;

    for (const [name, { role, node, rest, tracks }] of this.#parts) {
      for (const key of transformKeys) node[key].copy(rest[key]);

      if (pose) {
        applyChatPose(role, node, pose);
      } else if (role === 'spin' || (role === 'bounce' && bounce) || (role === 'blink' && blink)) {
        for (const { key, sample } of tracks) node[key].fromArray(sample.evaluate(this.#time[role]));
      }

      if (blend < 1) {
        const from = transition.from.get(name);
        node.position.lerp(from.position, 1 - blend);
        node.scale.lerp(from.scale, 1 - blend);
        node.quaternion.slerp(from.quaternion, 1 - blend);
      }
    }
    if (blend === 1) this.#transition = undefined;
  }
}
