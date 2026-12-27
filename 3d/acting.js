// The lower .36 model units are a rigid seat-contact patch. Preserve that
// patch in both renderers, including during a twist or a wing beat.
export const acting = `
uniform vec4 spine; // sideways lean, forward bend, twist, secondary motion
uniform vec4 facePose; // eye line, horizontal gaze, vertical gaze, smile
uniform vec4 proportions; // base, height, half-width, mouth center X
void perform(inout vec3 p, inout vec3 n, float eye) {
  float h = p.y - proportions.x;
  float lift = smoothstep(.36, max(.65, proportions.y), h);
  float side = smoothstep(.52, .96, abs(p.x)/proportions.z);
  float loose = max(side, smoothstep(.76, 1., h/proportions.y));
  float lag = loose * spine.w * smoothstep(.36,.57,h);
  float a = lift * spine.z - lag*.42;
  mat2 turn = mat2(cos(a),-sin(a),sin(a),cos(a));
  vec2 gaze = facePose.yz;
  if (eye > .25) {
    p.xy += gaze;
    p.z -= dot(p.xy-vec2(proportions.w,facePose.x-.09),gaze)*.94;
    p.z += .003;
  } else {
    // Painted mouth sits on a separate raised island, close to the centerline.
    vec2 uv = p.xy-vec2(proportions.w,facePose.x-.28);
    float smile = (1.-smoothstep(.13,.20,length(uv))) * smoothstep(.10,.24,p.z) * facePose.w;
    p.xy += vec2(-uv.x*.22,uv.y*.74)*smile;
    p.z += abs(smile)*.006;
  }
  p.xz = turn*p.xz + spine.xy*lift;
  p.x -= lag*.48;
  p.y += lag*side*.72;
  n.xz = turn*n.xz;
  n.y -= dot(n.xz,spine.xy)*lift;
}
`;
