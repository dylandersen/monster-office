// Live chat poses are layered onto the same rig used by the Blender turntable.
export const avatarStates = Object.freeze(['idle', 'listening', 'thinking', 'reading', 'working', 'waiting', 'celebrating']);
export const transitionSeconds = 0.24;
const roles = ['spin', 'bounce', 'blink'];
const transformKeys = ['position', 'quaternion', 'scale'];

const calm = { x: 0, lift: 0, yaw: 0, pitch: 0, roll: 0, height: 1, width: 1, left: 1, right: 1 };
const poseKeys = Object.keys(calm);
const ponder = { ...calm, yaw: 0.23, pitch: -0.20, roll: 0.11, left: 0.91, right: 0.77 };
const focus = { ...calm, pitch: 0.055, roll: -0.03, left: 0.92, right: 0.92 };
const attentive = { ...calm, roll: -0.155, yaw: 0.13, pitch: -0.065, height: 1.03, left: 1.08, right: 1.04 };
const scan = { ...calm, yaw: -0.15, pitch: 0.19, left: 0.83, right: 0.83 };
const expectant = { ...calm, yaw: -0.24, pitch: -0.045, roll: -0.045, height: 0.96, width: 1.025, left: 0.72, right: 0.86 };
const pleased = { ...calm, pitch: -0.17, roll: 0.115, height: 1.045, width: 0.98, left: 0.55, right: 0.55 };

// A listening lean, two acknowledgements, then an attentive hold.
const listeningKeys = [
  [0, calm],
  [0.47, attentive],
  [1.28, { ...attentive, yaw: 0.155, roll: -0.17 }],
  [1.51, { ...attentive, pitch: 0.125, height: 0.965, left: 0.78, right: 0.78 }],
  [1.72, { ...attentive, pitch: -0.055, height: 1.018 }],
  [1.89, { ...attentive, pitch: 0.085, height: 0.98 }],
  [2.18, attentive],
  [3.25, calm],
];

// Trace two lines, snapping back to the margin faster than the reading pass.
const readingKeys = [
  [0, { ...scan, pitch: 0.125 }],
  [0.9, { ...scan, yaw: 0.17, pitch: 0.125 }],
  [1.06, scan],
  [1.87, { ...scan, yaw: 0.115, pitch: 0.215 }],
  [2.15, { ...scan, yaw: 0.115, pitch: 0.215 }],
  [2.49, { ...calm, pitch: 0.035 }],
  [2.95, { ...scan, pitch: 0.125 }],
];

const waitingKeys = [
  [0, calm],
  [0.84, { ...calm, height: 1.035, width: 0.985, pitch: -0.055 }],
  [1.42, { ...expectant, left: 0.53, right: 0.53 }],
  [1.81, expectant],
  [2.96, { ...expectant, yaw: -0.27 }],
  [3.42, { ...calm, yaw: 0.175, roll: 0.055, left: 0.88, right: 0.75 }],
  [4.03, { ...calm, yaw: 0.16, roll: 0.055 }],
  [4.64, calm],
];

const celebratingKeys = [
  [0, calm],
  [0.19, { ...calm, pitch: 0.1, height: 0.87, width: 1.085, left: 0.72, right: 0.72 }],
  [0.32, { ...pleased, lift: 0.21, height: 1.105, width: 0.95, roll: 0.05 }],
  [0.51, { ...pleased, lift: 0.37, yaw: -0.115, roll: 0.16, height: 1.015 }],
  [0.71, { ...pleased, lift: 0.12, roll: 0.05, height: 1.065 }],
  [0.82, { ...calm, height: 0.9, width: 1.07, left: 0.48, right: 0.48 }],
  [1.05, { ...pleased, lift: 0.1, roll: -0.135 }],
  [1.24, { ...pleased, height: 0.98, width: 1.01, roll: -0.085 }],
  [1.56, { ...pleased, roll: -0.04, left: 0.94, right: 0.94 }],
  [2.4, calm],
];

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

const still = { idle: calm, listening: attentive, thinking: ponder, reading: scan, working: focus, waiting: expectant, celebrating: pleased };
const clips = { listening: listeningKeys, reading: readingKeys, thinking: thinkingKeys, working: workingKeys, waiting: waitingKeys, celebrating: celebratingKeys };
const ease = (t) => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
const loop = (time, duration) => time % duration;

function keyPose(keys, time, pose) {
  const t = loop(time, keys.at(-1)[0]);
  let end = 1;
  while (keys[end][0] <= t) end++;
  const [from, startPose] = keys[end - 1];
  const [to, endPose] = keys[end];
  const weight = ease((t - from) / (to - from));
  for (const key of poseKeys) pose[key] = lerp(startPose[key], endPose[key], weight);
}

export function chatPose(state, elapsed, animated, pose = {}) {
  if (!animated) return Object.assign(pose, still[state] ?? calm);

  if (Object.hasOwn(clips, state)) {
    keyPose(clips[state], elapsed, pose);
    if (state === 'working') {
      const mirror = Math.floor(elapsed / workingKeys.at(-1)[0]) % 2 ? -1 : 1;
      pose.x *= mirror;
      pose.roll = focus.roll + (pose.roll - focus.roll) * mirror;
      pose.yaw *= mirror;
    }
  } else {
    Object.assign(pose, calm);
    pose.yaw = Math.sin(elapsed * 0.98) * 0.063;
    pose.pitch = Math.sin(elapsed * 1.4) * 0.024;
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

function inlinePose(pose, out = {}, seated = false) {
  // The office has fixed laptop and cushion contact points. Express the
  // gesture mostly through the eyes and head angle while keeping the base put.
  out.x = pose.x * (seated ? 0.18 : 0.28);
  out.lift = pose.lift * (seated ? 0.05 : 0.28);
  out.yaw = pose.yaw * (seated ? 0.59 : 0.86);
  out.pitch = pose.pitch * (seated ? 0.5 : 0.78);
  out.roll = pose.roll * (seated ? 0.47 : 0.68);
  out.height = lerp(1, pose.height, seated ? 0.34 : 0.66);
  out.width = lerp(1, pose.width, seated ? 0.32 : 0.66);
  out.left = pose.left;
  out.right = pose.right;
  return out;
}

const inlineExtremes = [
  ...Object.values(still),
  ...Object.values(clips).flatMap(keys => keys.map(([, pose]) => pose)),
  ...workingKeys.map(([, pose]) => ({ ...pose, x: -pose.x, roll: 2 * focus.roll - pose.roll, yaw: -pose.yaw })),
].map(pose => inlinePose(pose));

function applyChatPose(role, node, pose) {
  if (role === 'spin') node.rotateY(pose.yaw);
  if (role === 'bounce') {
    node.position.x += pose.x;
    node.position.y += pose.lift;
    node.rotation.set(pose.pitch, 0, pose.roll);
    node.scale.x *= pose.width;
    node.scale.y *= pose.height;
    node.scale.z *= pose.width;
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
  #pose = { ...calm };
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
    for (const compact of inlineExtremes) {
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
    const { state, bounce, blink, animated, inline, seated } = this.#mode;
    if (animated && dt > 0) {
      for (const role of roles) {
        if (this.#mode[role]) this.#time[role] = loop(this.#time[role] + dt, this.#duration);
      }
      this.#time.state += dt;
    }
    let pose = state ? chatPose(state, this.#time.state, animated, this.#pose) : null;
    if (pose && (inline || seated)) pose = inlinePose(pose, this.#pose, seated);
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
