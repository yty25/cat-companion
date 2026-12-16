import {
  Box3, DoubleSide, Float32BufferAttribute, InstancedBufferAttribute, InstancedBufferGeometry,
  InstancedInterleavedBuffer, InterleavedBufferAttribute, Mesh, ShaderMaterial, Vector2, Vector3,
} from 'three'

export const strandCount = 546291
export const pointCount = strandCount * 5
const n = strandCount
const sizes = { fur: n * 96, motion: 32955 * 64, light: n * 4, tints: 1845 * 16 }
type Key = keyof typeof sizes

async function requestFile(key: Key, signal: AbortSignal, update: (bytes: number) => void) {
  const revision = key === 'tints' ? 'prism42' : 'window40'
  const source = await fetch(import.meta.env.BASE_URL + `models/companion-${revision}-${key}.bin`, { signal })
  if (!source.ok) throw new Error('Missing ' + key)
  const expected = sizes[key]
  if (!source.body) {
    const data = await source.arrayBuffer()
    if (data.byteLength !== expected) throw new Error('Invalid coat data')
    update(expected)
    return data
  }
  const bytes = new Uint8Array(expected)
  const reader = source.body.getReader()
  let at = 0
  while (at < expected) {
    const { done, value } = await reader.read()
    if (done) break
    bytes.set(value, at)
    at += value.byteLength
    update(value.byteLength)
  }
  if (at !== expected || !(await reader.read()).done) throw new Error('Invalid ' + key + ' length')
  return bytes.buffer
}

// Only RGB changed in the full coat. Apply one sorted record per affected
// strand before constructing the GPU buffers. Never mutate a cached response.
function applyTints(fur: ArrayBuffer, records: ArrayBuffer) {
  const rgba = new Float32Array(fur, n * 80)
  const data = new DataView(records)
  let last = -1
  for (let at = 0; at < records.byteLength; at += 16) {
    const id = data.getUint32(at, true)
    if (id <= last || id >= n) throw new Error('Invalid pigment index')
    last = id
    for (let k = 0; k < 3; k++) {
      const value = data.getFloat32(at + 4 * (k + 1), true)
      if (!Number.isFinite(value) || value < 0 || value > 1) throw new Error('Invalid pigment channel')
      rgba[id * 4 + k] = value
    }
  }
}

// All five controls and their measured radii are retained. Each control gets
// two camera-facing edges in the vertex shader. The fixed index buffer is
// shared by every fibre. No pre-baked textures or representative clumps.
export async function loadStrands(signal: AbortSignal, progress: (part: number) => void, prism: boolean) {
  let loaded = 0
  const total = sizes.fur + sizes.motion + sizes.light + (prism ? sizes.tints : 0)
  function get(key: Key) {
    return requestFile(key, signal, more => { loaded += more; progress(loaded / total) })
  }
  const [fur, motion, light, tints] = await Promise.all([
    get('fur'), get('motion'), get('light'), prism ? get('tints') : null,
  ])
  if (signal.aborted) throw new DOMException('Cancelled', 'AbortError')
  if (tints) applyTints(fur, tints)
  const moved = new Uint32Array(motion, 0, sizes.motion / 64)
  const offsets = new Float32Array(motion, moved.byteLength)
  const expanded = new Float32Array(n * 15)
  for (let j = 0; j < moved.length; j++) {
    const id = moved[j]
    if (id >= n || (j > 0 && id <= moved[j - 1])) throw new Error('Invalid strand ID')
    expanded.set(offsets.subarray(j * 15, j * 15 + 15), id * 15)
  }
  const paths = new InstancedInterleavedBuffer(new Float32Array(fur, 0, n * 20), 20)
  const deltas = new InstancedInterleavedBuffer(expanded, 15)
  const g = new InstancedBufferGeometry()
  const ends: number[] = [], index: number[] = []
  for (let j = 0; j < 9; j++) {
    ends.push(j / 2, -1, 0, j / 2, 1, 0)
    if (j) {
      const k = j * 2
      index.push(k - 2, k - 1, k, k, k - 1, k + 1)
    }
  }
  for (let j = 0; j < 5; j++) {
    g.setAttribute('p' + j, new InterleavedBufferAttribute(paths, 4, j * 4))
    g.setAttribute('d' + j, new InterleavedBufferAttribute(deltas, 3, j * 3))
  }
  g.instanceCount = n
  g.setAttribute('position', new Float32BufferAttribute(ends, 3))
  g.setAttribute('pigment', new InstancedBufferAttribute(new Float32Array(fur, n * 80), 4))
  g.setAttribute('exposure', new InstancedBufferAttribute(new Uint8Array(light), 4, true))
  g.setIndex(index)
  g.boundingBox = new Box3(new Vector3(-.125,0,-.497), new Vector3(.224,.335,.27))
  const size = new Vector2()
  const material = new ShaderMaterial({
    side: DoubleSide, toneMapped: false, alphaToCoverage: false,
    uniforms: { fall: { value: 0 }, screen: { value: size } },
    vertexShader: `
      attribute vec4 p0,p1,p2,p3,p4,pigment,exposure;
      attribute vec3 d0,d1,d2,d3,d4;
      uniform float fall;
      uniform vec2 screen;
      varying vec3 tint;
      varying vec3 edge;
      void main() {
        float i = position.x;
        vec3 a=p0.xyz+d0*fall, b=p1.xyz+d1*fall, c=p2.xyz+d2*fall;
        vec3 d=p3.xyz+d3*fall, e=p4.xyz+d4*fall;
        vec3 center, tangent;
        float radius,lit;
        if(i<.5){center=a;tangent=b-a;radius=p0.w;lit=exposure.x;}
        else if(i<1.5){center=b;tangent=c-a;radius=p1.w;lit=exposure.y;}
        else if(i<2.5){center=c;tangent=d-b;radius=p2.w;lit=.5*(exposure.y+exposure.z);}
        else if(i<3.5){center=d;tangent=e-c;radius=p3.w;lit=exposure.z;}
        else{center=e;tangent=e-d;radius=p4.w;lit=exposure.w;}
        // Catmull-Rom midpoints pass through all five original control points.
        if (fract(i) > .1) {
          if (i<1.) {center=(7.*a+10.*b-c)*.0625; tangent=b-a; radius=.5*(p0.w+p1.w);lit=.5*(exposure.x+exposure.y);}
          else if(i<2.) {center=(9.*b+9.*c-a-d)*.0625; tangent=c-b; radius=.5*(p1.w+p2.w);lit=mix(exposure.y,exposure.z,.25);}
          else if(i<3.) {center=(9.*c+9.*d-b-e)*.0625; tangent=d-c; radius=.5*(p2.w+p3.w);lit=mix(exposure.y,exposure.z,.75);}
          else {center=(10.*d+7.*e-c)*.0625;tangent=e-d;radius=.5*(p3.w+p4.w);lit=.5*(exposure.z+exposure.w);}
        }
        vec4 eye = modelViewMatrix*vec4(center,1.);
        vec3 dir = mat3(modelViewMatrix)*tangent;
        vec2 axis = dir.xy - eye.xy*(dir.z/min(eye.z,-.001));
        vec2 normal = vec2(-axis.y,axis.x)*inversesqrt(max(dot(axis,axis),1.e-18));
        gl_Position = projectionMatrix*eye;
        float r = radius * (.5*screen.y*projectionMatrix[1][1]) / max(gl_Position.w,.001);
        float span = r + .07 + .195 * (1.-smoothstep(2.,4.,i));
        gl_Position.xy += normal*position.y*span*gl_Position.w*2./screen;
        edge=vec3(position.y*span,r,fract(float((gl_InstanceID*19997)%8191)/8191.));
        float shaft=i*.25;
        float fibre=fract(float(gl_InstanceID)*.618034);
        vec3 hair=tangent*inversesqrt(max(dot(tangent,tangent),1.e-16));
        float axisLight=dot(hair,vec3(-.43,.64,.63));
        float gloss=sqrt(max(0.,1.-axisLight*axisLight));
        float light=(.44+lit*.65) * (.87+.13*gloss) * (.78+.22*shaft+.10*fibre);
        vec3 dye=clamp(pigment.rgb,vec3(0.),vec3(1.15));
        tint = dye*light*vec3(.985,.99,.998) + (.001+.006*lit*gloss)*vec3(.85,.89,1.);
      }
    `,
    fragmentShader: `
      varying vec3 tint;
      varying vec3 edge;

      void main() {
        float a=clamp(edge.y+.54-abs(edge.x),0.,1.);
        float cut = .026 + .23*edge.z;
        if(a<cut) discard;
        gl_FragColor=vec4(tint,1.);
        #include <colorspace_fragment>
      }
    `,
  })
  const mesh = new Mesh(g,material)
  mesh.name = 'Window 40 · 546291 strands'
  mesh.frustumCulled = false
  mesh.renderOrder = 2
  mesh.onBeforeRender = renderer => {
    renderer.getDrawingBufferSize(size)
  }
  return mesh
}
