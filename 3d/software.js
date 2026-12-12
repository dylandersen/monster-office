import { Matrix4 } from './vendor/stage-runtime.js';

// Only loaded for interactive previews without a usable WebGL 2 context.
// Rasterize the actual compact GLB. A depth buffer preserves the eyes, rings
// and other overlapping pieces as the user turns the model in either axis.
export class SoftwareRenderer {
  isSoftwareRenderer = true;
  #ctx;
  #image;
  #depth;
  #vertices = new Float32Array(0);
  #modelView = new Matrix4();
  #inverse = new Matrix4();

  constructor(canvas) {
    this.#ctx = canvas.getContext('2d');
    if (!this.#ctx) throw new Error('No canvas context available');
  }

  setPixelRatio(ratio) { this.ratio = ratio; }

  setSize(w, h) {
    const scale = Math.min(this.ratio, 540 / Math.max(w, h));
    const width = Math.max(1, Math.round(w * scale));
    const height = Math.max(1, Math.round(h * scale));
    const { canvas } = this.#ctx;
    if (this.#image && canvas.width === width && canvas.height === height) return;
    canvas.width = width;
    canvas.height = height;
    this.#image = this.#ctx.createImageData(width, height);
    this.#depth = new Float32Array(width * height);
  }

  render(scene, camera) {
    scene.updateMatrixWorld();
    camera.updateMatrixWorld();
    this.#image.data.fill(0);
    this.#depth.fill(-Infinity);
    scene.traverseVisible(mesh => {
      if (!mesh.isMesh || !mesh.geometry.attributes.pigment) return;
      this.#modelView.multiplyMatrices(camera.matrixWorldInverse, mesh.matrixWorld);
      this.#inverse.copy(this.#modelView).invert();
      this.#project(mesh, camera.projectionMatrix.elements);
      this.#rasterize(mesh.geometry.index.array);
    });
    this.#ctx.putImageData(this.#image, 0, 0);
  }

  #project(mesh, projection) {
    const { position, normal, pigment } = mesh.geometry.attributes;
    const { pivot, opening } = mesh.material.uniforms;
    const { width, height } = this.#image;
    const m = this.#modelView.elements, inv = this.#inverse.elements;
    const scaleX = width * 0.5 * projection[0], scaleY = height * 0.5 * projection[5];
    if (this.#vertices.length < position.count * 6) this.#vertices = new Float32Array(position.count * 6);
    const out = this.#vertices;
    for (let i = 0; i < position.count; i++) {
      const offset = i * 6;
      const side = pigment.getW(i);
      const lid = !side ? 1 : side > 0.75 ? opening.value.y : opening.value.x;
      const x = position.getX(i), z = position.getZ(i);
      const y = pivot.value + (position.getY(i) - pivot.value) * lid;
      out[offset] = width * 0.5 + (m[0]*x + m[4]*y + m[8]*z + m[12]) * scaleX;
      out[offset+1] = height * 0.5 - (m[1]*x + m[5]*y + m[9]*z + m[13]) * scaleY;
      out[offset+2] = m[2]*x + m[6]*y + m[10]*z + m[14];

      const a = normal.getX(i), b = normal.getY(i) / Math.max(.12, lid), c = normal.getZ(i);
      let nx = inv[0]*a + inv[1]*b + inv[2]*c;
      let ny = inv[4]*a + inv[5]*b + inv[6]*c;
      let nz = inv[8]*a + inv[9]*b + inv[10]*c;
      const norm = 1 / Math.sqrt(nx*nx + ny*ny + nz*nz);
      nx *= norm;
      ny *= norm;
      nz *= norm;
      const key = Math.max(0, Math.min(1, (-.49*nx + .68*ny + .54*nz) * .68 + .38));
      const edge = 1 - Math.max(0, nz);
      const rim = edge * edge * Math.max(0, .5 + .48*ny + .35*nx);
      const spec = Math.pow(Math.max(0, -.31*nx + .44*ny + .843*nz), side ? 40 : 16);
      const r = pigment.getX(i), g = pigment.getY(i), blue = pigment.getZ(i);
      out[offset+3] = display(side ? 1.18*r + .28*spec + .065*rim : r*(.40+.88*key+.40*rim) + .18*rim + .082*spec);
      out[offset+4] = display(side ? 1.18*g + .29*spec + .06*rim : g*(.34+.86*key+.40*rim) + .14*rim + .076*spec);
      out[offset+5] = display(side ? 1.18*blue + .33*spec + .105*rim : blue*(.51+.59*key+.40*rim) + .16*rim + .066*spec);
    }
  }

  #rasterize(indices) {
    const { data, width, height } = this.#image;
    const depth = this.#depth, v = this.#vertices;
    for (let i = 0; i < indices.length; i += 3) {
      const a = indices[i]*6, b = indices[i+1]*6, c = indices[i+2]*6;
      const x = v[a], y = v[a+1];
      const bx = v[b]-x, by = v[b+1]-y, cx = v[c]-x, cy = v[c+1]-y;
      const area = bx*cy - by*cx;
      if (area >= -1e-7) continue; // Front faces wind clockwise after flipping screen Y.
      const x0 = Math.max(0, Math.floor(x + Math.min(0,bx,cx)));
      const x1 = Math.min(width, Math.ceil(x + Math.max(0,bx,cx)));
      const y0 = Math.max(0, Math.floor(y + Math.min(0,by,cy)));
      const y1 = Math.min(height, Math.ceil(y + Math.max(0,by,cy)));
      const du = cy / area, dv = -by / area;
      for (let py = y0; py < y1; py++) {
        let u = (x0 + .5 - x) * du - (py + .5 - y) * cx / area;
        let w = (x0 + .5 - x) * dv + (py + .5 - y) * bx / area;
        for (let px = x0; px < x1; px++, u += du, w += dv) {
          const t = 1 - u - w;
          if (u < -1e-6 || w < -1e-6 || t < -1e-6) continue;
          const p = py * width + px;
          const z = t*v[a+2] + u*v[b+2] + w*v[c+2];
          if (z <= depth[p]) continue;
          depth[p] = z;
          data[4*p] = t*v[a+3] + u*v[b+3] + w*v[c+3];
          data[4*p+1] = t*v[a+4] + u*v[b+4] + w*v[c+4];
          data[4*p+2] = t*v[a+5] + u*v[b+5] + w*v[c+5];
          data[4*p+3] = 255;
        }
      }
    }
  }

  dispose() {
    this.#image = this.#depth = this.#vertices = null;
  }
}

function display(color) {
  const highlight = Math.max(0, color - .72);
  return 255 * Math.sqrt(Math.min(color, .72) + highlight / (1 + 3.3*highlight));
}
