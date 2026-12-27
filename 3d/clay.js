import {
  BufferAttribute, BufferGeometry, GLTFLoader, Group, Mesh, ShaderMaterial, Vector2,
} from './vendor/stage-runtime.js';
import { loadModel } from './model-source.js';
import { AvatarMotion } from './motion.js';

import { acting } from './acting.js';
const loader = new GLTFLoader();
const templates = new Map();

// Our exports have a fixed clay shell and two translated blinking eyes under
// the same Form. Pack them once, leaving the authored animation nodes intact.
function batch({ scene, animations }) {
  const parts = [];
  scene.traverse(node => { if (node.isMesh) parts.push(node); });
  const form = parts[0].parent;
  const count = parts.reduce((sum, p) => sum + p.geometry.attributes.position.count, 0);
  const position = new Float32Array(count * 3);
  const normal = new Int8Array(count * 3);
  const pigment = new Uint8Array(count * 4);
  const indices = new Uint16Array(parts.reduce((sum, p) => sum + p.geometry.index.count, 0));
  let offset = 0, start = 0;
  for (const part of parts) {
    const { position: p, normal: n, color: c } = part.geometry.attributes;
    const { index } = part.geometry;
    const side = part.userData.eyeSide;
    for (let i = 0; i < p.count; i++) {
      const v = offset + i;
      position[v*3] = p.getX(i) + part.position.x;
      position[v*3+1] = p.getY(i) + part.position.y;
      position[v*3+2] = p.getZ(i) + part.position.z;
      normal[v*3] = n.getX(i) * 127;
      normal[v*3+1] = n.getY(i) * 127;
      normal[v*3+2] = n.getZ(i) * 127;
      pigment[v*4] = c.getX(i) * 255;
      pigment[v*4+1] = c.getY(i) * 255;
      pigment[v*4+2] = c.getZ(i) * 255;
      pigment[v*4+3] = side === 'left' ? 128 : side === 'right' ? 255 : 0;
    }
    for (let i = 0; i < index.count; i++) indices[start++] = index.getX(i) + offset;
    offset += p.count;
    form.remove(part);
    if (side) {
      const joint = new Group();
      joint.name = part.name;
      joint.position.copy(part.position);
      joint.userData = part.userData;
      form.add(joint);
    }
  }
  const geometry = new BufferGeometry();
  geometry.setIndex(new BufferAttribute(indices, 1));
  geometry.setAttribute('position', new BufferAttribute(position, 3));
  geometry.setAttribute('normal', new BufferAttribute(normal, 3, true));
  geometry.setAttribute('pigment', new BufferAttribute(pigment, 4, true));
  return { geometry, scene, animations, bounds: {}, instances: 0 };
}

const vertexShader = `
  ${acting}
  attribute vec4 pigment;
  uniform vec2 opening;
  uniform float pivot;
  varying vec3 tint, surface, clay;
  varying float enamel;
  void main() {
    vec3 p = position, n = normal;
    enamel = step(.25, pigment.a);
    if (enamel > .5) {
      float scale = pigment.a > .75 ? opening.y : opening.x;
      p.y = pivot + (p.y - pivot) * scale;
      n.y /= max(scale, .12);
    }
    perform(p,n,pigment.a);
    clay = position;
    surface = normalMatrix * n;
    tint = pigment.rgb;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.);
  }
`;

// A warm softbox, lavender fill and a thin strip of reflected light on the rim.
// The light follows the camera. Grain lives in local space so it turns with the clay.
const fragmentShader = `
  varying vec3 tint, surface, clay;
  varying float enamel;
  void main() {
    vec3 n = normalize(surface);
    float key = clamp(dot(n, vec3(-.49, .68, .54)) * .68 + .38, 0., 1.);
    float edge = 1. - clamp(n.z, 0., 1.);
    float rim = edge * edge * max(.0, .5 + n.y*.48 + n.x*.35);
    float spec = max(0., dot(n, vec3(-.31, .44, .843)));
    spec *= spec;
    spec *= spec;
    spec *= spec;
    vec3 illumination = mix(vec3(.40,.34,.51), vec3(1.28,1.20,1.10), key);
    vec3 color = tint * illumination;
    color += (tint*.40 + vec3(.18,.14,.16)) * rim;
    if (enamel > .5) {
      color = tint * 1.18 + vec3(.28,.29,.33) * pow(spec, 5.) + vec3(.065,.06,.105) * rim;
    } else {
      color += vec3(.082,.076,.066) * spec * spec;
      #ifndef SMALL
        vec3 q = fract(floor(clay * 245.) * vec3(.1031,.1030,.0973));
        q += dot(q, q.yxz + 33.33);
        color *= .954 + .092 * fract((q.x + q.y) * q.z);
      #endif
    }
    // Soft shoulder on bright pastels, followed by display encoding.
    vec3 bright = max(color - .72, vec3(0.));
    color = min(color, vec3(.72)) + bright / (1. + 3.3 * bright);
    gl_FragColor = vec4(sqrt(color), 1.);
  }
`;

/** Share parsed geometry and clips, never the transforms or blink uniforms. */
export async function createActor(id, small = false) {
  const key = small ? 'small/' + id : id;
  let pending = templates.get(key);
  if (!pending) {
    pending = loadModel(loader, key).then(batch);
    templates.set(key, pending);
    pending.catch(() => templates.delete(key));
  }
  const template = await pending;
  const { scene, geometry, animations, bounds } = template;
  template.instances++;
  const model = scene.clone();
  const eyes = {};
  let hopper;
  model.traverse(node => {
    if (node.userData.eyeSide) eyes[node.userData.eyeSide] = node;
    if (node.userData.motion === 'bounce') hopper = node;
  });
  const opening = new Vector2(1, 1);
  if(!geometry.boundingBox)geometry.computeBoundingBox();
  const {min,max}=geometry.boundingBox;
  const pivot=eyes.left.position.y;
  const spine=new Float32Array(4), facePose=new Float32Array([pivot,0,0,0]);
  const proportions=[min.y,max.y-min.y,(max.x-min.x)*.5,(eyes.left.position.x+eyes.right.position.x)*.5];
  const seed=[...id].reduce((a,c)=>a+c.charCodeAt(0),0);
  let clock=seed*.13;
  const material = new ShaderMaterial({
    vertexShader, fragmentShader,
    defines: small ? { SMALL: 1 } : {},
    uniforms: {spine:{value:spine},facePose:{value:facePose},proportions:{value:proportions},opening: { value: opening }, pivot: { value: eyes.left.position.y } },
  });
  const mesh = new Mesh(geometry, material);
  eyes.left.parent.add(mesh);
  const motion = new AvatarMotion(model, animations);
  return {
    model, motion, hopper, bounds,
    spine,facePose,
    update(dt) {
      clock+=dt;
      const t=clock*(.84+seed%8*.045), state=this.routineState??this.state;
      const wave=Math.sin(t*2.6);
      const read=state==='reading', think=state==='thinking', work=state==='working';
      const glance=read?Math.sin(t*3.5):Math.tanh(3*Math.sin(t*.96));
      const scale=this.body?.geometry===geometry ? .53:1;
      spine[0]=(.052*wave+.036*glance)*scale;
      spine[1]=(.04*Math.cos(t*2.6)+(work?.064:think?-.05:0))*scale;
      spine[2]=(.13*glance+.042*wave)*scale;
      spine[3]=scale*(.095*Math.sin(t*3.1-.76)+.038*Math.sin(t*6.2-.3));
      facePose[1]=glance*.021;
      facePose[2]=think?.026:read||work?-.019:Math.cos(t*1.7)*.012;
      facePose[3]=state==='celebrating'?.8+.26*wave:wave*.32;
      motion.update(dt);
      opening.set(eyes.left.scale.y, eyes.right.scale.y);
    },
    dispose() {
      model.removeFromParent();
      material.dispose();
      if (--template.instances === 0) geometry.dispose();
    },
  };
}
