// Run from the project root with node tests/seating.mjs. No WebGL or server needed.
import {deform} from '../3d/acting.js';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Box3, GLTFLoader, Matrix4, Scene, Vector3 } from '../3d/vendor/stage-runtime.js';
import { createActor } from '../3d/clay.js';
import { monsterList } from '../avatar/monsters.js';
import { avatarStates } from '../3d/motion.js';
import { furnish } from '../office/furniture.js';
import { seatsFor, starter, states } from '../office/layout.js';
import { fitActor, seatActor } from '../office/seating.js';

globalThis.document = {createElement: () => ({getContext: () => ({
  createRadialGradient: () => ({addColorStop() {}}), fillRect() {},
})})};
GLTFLoader.prototype.loadAsync = function (url) {
  const bytes = readFileSync(new URL(url));
  return this.parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
};

const {items} = starter();
const room = new Scene();
const dispose = furnish(room, items);
const seats = seatsFor(items);
assert.deepEqual(states, avatarStates);
assert.equal(states.length, 7);
assert.equal(monsterList.length, 60);

// Project each solid instance into the seat's local coordinates. Using the actual
// furniture keeps the test sensitive to changes to the cushions, backs, armrests,
// tabletop, laptop base, screen, keycaps and any additional items on the table.
function obstacles(seat, inverse) {
  const result = [];
  const matrix = new Matrix4(), v = new Vector3();
  room.traverse(mesh => {
    if (!mesh.isInstancedMesh || mesh.material.transparent) return;
    const pos = mesh.geometry.attributes.position;
    for (let i = 0; i < mesh.count; i++) {
      if (mesh.userData.owners[i] !== seat.owner) continue;
      mesh.getMatrixAt(i, matrix);
      matrix.premultiply(inverse);
      const box = new Box3();
      for (let j = 0; j < pos.count; j++) box.expandByPoint(v.fromBufferAttribute(pos, j).applyMatrix4(matrix));
      if (box.max.y > seat.y - .02 && box.max.x > -1.3 && box.min.x < 1.3) result.push(box);
    }
  });
  assert.ok(result.some(({min, max}) => min.x < 0 && max.x > 0 && min.z < 0 && max.z > 0 &&
    Math.abs(max.y - seat.y) < .02), 'Expected a cushion under ' + seat.name);
  return result;
}

// Test triangles against conservative bounds, not just the avatar's bounding
// box. For example, a wing may extend above the armrest without cutting into it.
const triangle = {a:null, b:null, c:null};
function overlaps(vertices, indices, box) {
  const {min, max} = box;
  for (let i = 0; i < indices.length; i += 3) {
    const a = vertices[indices[i]], b = vertices[indices[i+1]], c = vertices[indices[i+2]];
    if (Math.min(a.y,b.y,c.y) > max.y || Math.max(a.y,b.y,c.y) < min.y ||
        Math.min(a.z,b.z,c.z) > max.z || Math.max(a.z,b.z,c.z) < min.z ||
        Math.min(a.x,b.x,c.x) > max.x || Math.max(a.x,b.x,c.x) < min.x) continue;
    triangle.a = a;
    triangle.b = b;
    triangle.c = c;
    if (box.intersectsTriangle(triangle)) return true;
  }
  return false;
}

const checks = seats.map(seat => {
  const inverse = new Matrix4().makeRotationY(seat.yaw).setPosition(seat.x, 0, seat.z).invert();
  const kind = items.find(item => item.id === seat.owner).type;
  return {seat, kind, inverse, boxes:obstacles(seat, inverse), envelope:new Box3()};
});
for (const kind of ['desk','sofa','meeting','ottoman']) assert.ok(checks.some(c => c.kind === kind), kind);

const matrix = new Matrix4(), bounds = new Box3();
const problems = new Map();
let samples = 0, minGap = Infinity, maxGap = -Infinity;
// Zooming in switches from the compact export to a denser model with a
// different silhouette. Test both against the same seats.
for (const small of [true, false]) for (const {id} of monsterList) {
  const actor = await createActor(id, small);
  fitActor(actor, id);
  const {attributes, index} = actor.body.geometry;
  const {pivot, opening} = actor.body.material.uniforms;
  const vertices = Array.from({length:attributes.position.count}, () => new Vector3());
  for (const {seat, kind, inverse, boxes, envelope} of checks) {
    for (const state of states) {
      actor.state = state;
      // Include the static pose, the transition and five seconds of motion.
      for (let frame = 0; frame <= 75; frame++) {
        if (frame < 2) actor.motion.configure({state, inline:true, seated:true, animated:frame !== 0});
        seatActor(actor, seat, frame ? 1/15 : 0);
        actor.body.updateWorldMatrix(true, false);
        matrix.multiplyMatrices(inverse, actor.body.matrixWorld);
        bounds.makeEmpty();
        for (let i = 0; i < vertices.length; i++) {
          const v = vertices[i].fromBufferAttribute(attributes.position, i);
          const eye = attributes.pigment.array[i*4+3];
          if (eye) v.y = pivot.value + (v.y - pivot.value) * (eye > 192 ? opening.value.y : opening.value.x);
          deform(v,eye,actor.body.material.uniforms);
          bounds.expandByPoint(v.applyMatrix4(matrix));
        }
        envelope.union(bounds);
        samples++;
        const gap = bounds.min.y - seat.y;
        minGap = Math.min(minGap, gap);
        maxGap = Math.max(maxGap, gap);
        const fail = reason => {
          const key = [small ? 'compact' : 'full',kind,id,reason].join(' ');
          if (!problems.has(key)) problems.set(key, seat.name + ', ' + state + ' at ' + (frame/15).toFixed(3));
        };
        if (!(gap > 0 && gap < .02)) fail('cushion gap ' + gap.toFixed(4));
        for (const box of boxes) {
          if (bounds.intersectsBox(box) && overlaps(vertices,index.array,box)) {
            fail('overlap ' + [...box.min, ...box.max].map(n=>n.toFixed(3)).join(' '));
          }
        }
      }
    }
  }
  // The headset follows the same animated transform across activity changes.
  let headset;
  for (const state of ['listening', 'working', 'listening']) {
    actor.state = state;
    actor.motion.configure({state, inline:true, seated:true, animated:true});
    seatActor(actor, checks[0].seat, 1/60);
    headset ??= actor.headset;
    assert.equal(actor.headset, headset);
    assert.equal(headset.parent, actor.body.parent);
    assert.equal(headset.visible, state === 'listening');
    headset.geometry.computeBoundingSphere();
    const {radius} = headset.geometry.boundingSphere;
    assert.ok(Number.isFinite(radius) && radius > 0, id);
  }
  actor.dispose();
}
dispose();
// Disjoint envelopes guarantee that any two sampled poses can sit beside
// each other, including when their animations start at different times.
function separated(a, b) {
  const intoA = b.inverse.clone().invert().premultiply(a.inverse);
  return !a.envelope.intersectsBox(b.envelope.clone().applyMatrix4(intoA));
}
for (const [i, a] of checks.entries()) {
  for (const b of checks.slice(i + 1)) {
    assert.ok(separated(a, b) || separated(b, a), a.seat.name + ' overlaps ' + b.seat.name);
  }
}
console.log({samples, seats:seats.length, minGap, maxGap});
assert.deepEqual([...problems], []);
