import {
  AgXToneMapping, Box3, ClampToEdgeWrapping, Color, DirectionalLight, DynamicDrawUsage, FrontSide, Group,
  HemisphereLight, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry,
  Scene, Texture, TextureLoader, Vector2, Vector3, WebGLRenderer, type Material, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

import { loadStrands, pointCount, strandCount } from './strand-coat'

const fieldOfView = 24
const revision = new URLSearchParams(window.location.search).get('v') || '42'
const studyFolders = new Map([
  ['42', 'window40'], ['41', 'window40'], ['40', 'window40'],
  ['39', 'silvertip39'], ['38', 'helix38'], ['33', 'glass33'], ['32', 'lace32'],
  ['31', 'chin30'], ['30', 'chin30'], ['27', 'silk27'], ['26', 'cedar26'], ['23', 'veil23'],
])
export const studyFolder = studyFolders.get(revision) ?? 'glass33'
export const prism = revision === '42'
export const gazeStudy = prism || revision === '41'
export const legacyModel = studyFolder === 'veil23'
const cedarModel = studyFolder === 'cedar26'
const windowEyes = studyFolder === 'window40'
const helixEyes = windowEyes || studyFolder === 'silvertip39' || studyFolder === 'helix38'
const glassEyes = helixEyes || studyFolder === 'glass33'
const fullCoat = studyFolder === 'chin30' || studyFolder === 'lace32' || glassEyes
export const complete = windowEyes && new URLSearchParams(window.location.search).get('quality') !== 'lite'
const modelFile = complete
  ? (prism ? 'companion-prism42-full.glb' : 'companion-window40-full.glb')
  : (legacyModel ? 'cat-companion.glb?v=23' : `companion-${studyFolder}.glb`)
const modelUrl = import.meta.env.BASE_URL + 'models/' + modelFile

// Each lock consists of two quads, each exported as a pair of triangles.
// Keep the overlapping translucent locks in depth order as the camera moves.
function layerCoat(mesh: Mesh) {
  const { material, geometry } = mesh
  if (Array.isArray(material) || material.name !== 'Web pigment and fibres') return
  const index = geometry.index
  if (!index || index.count % 12 !== 0) return
  material.forceSinglePass = true
  // At grazing angles a minified hair ribbon can sample both its root
  // and its tip. Preserve lengthwise detail and taper the edges in UVs.
  if ("map" in material && material.map instanceof Texture) {
    material.map.anisotropy = 4
    material.map.wrapS = material.map.wrapT = ClampToEdgeWrapping
    material.map.needsUpdate = true
  }

  material.onBeforeCompile = shader => {
    if (studyFolder === 'silk27' || fullCoat) {
      shader.defines = { ...shader.defines, SILK_COAT: 1 }
      if (fullCoat) shader.defines.CHIN_COAT = 1
      shader.vertexShader = 'varying float silkBrow;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
        #include <begin_vertex>
        float temple = smoothstep(.009, .027, abs(position.x)) * (1. - smoothstep(.050, .068, abs(position.x)));
        silkBrow = smoothstep(.264, .285, position.y) * smoothstep(.176, .207, position.z) * temple;
      `)
      shader.fragmentShader = 'varying float silkBrow;\n' + shader.fragmentShader
    }
    shader.fragmentShader = shader.fragmentShader.replace('#include <alphatest_fragment>', `
      #ifdef USE_MAP
        float edgeWidth = 0.17 + 0.14 * vMapUv.y;
        float edgeDist = min(vMapUv.x, 1.0 - vMapUv.x);
        float width = smoothstep(0., edgeWidth, edgeDist);
        float root = smoothstep(0., .14, vMapUv.y);
        float taper = 1. - smoothstep(.53, 1., vMapUv.y);
        #ifdef SILK_COAT
          float tip = 1. - smoothstep(.40, 1., vMapUv.y);
          float lift = .44 * smoothstep(.12, .49, edgeDist);
          float density = mix(1.18 * taper, (.32 + lift) * tip, silkBrow);
          #ifdef CHIN_COAT
            // Break up the outer edge of a clump without aliasing on small screens.
            float detail = 1. - smoothstep(.07, .3, fwidth(vMapUv.x));
            float fibres = sin(33. * vMapUv.x + .81 * sin(5. * vMapUv.y)) *
                           cos(18. * vMapUv.x - vMapUv.y);
            float edge = smoothstep(.02, .38, edgeDist);
            float flow = mix(1., 1. + .53 * fibres, detail);
            density *= mix(.80, 1.14, edge) * flow;
            diffuseColor.rgb *= 1. + .087 * detail * fibres;
          #endif
          diffuseColor.a = min(.96, diffuseColor.a * density * width * root);
        #else
          diffuseColor.a = min(1., diffuseColor.a * (1.23 * width * root * taper));
        #endif
      #endif
      #include <alphatest_fragment>
    `)
  }
  index.setUsage(DynamicDrawUsage)
  const points = geometry.getAttribute('position')
  const original = index.array.slice()
  const count = original.length / 12
  const centres = new Float32Array(count * 3)
  for (let i = 0; i < count; ++i) {
    for (let j = 0; j < 12; ++j) {
      const k = original[12 * i + j]
      centres[3 * i] += points.getX(k) / 12
      centres[3 * i + 1] += points.getY(k) / 12
      centres[3 * i + 2] += points.getZ(k) / 12
    }
  }
  const buckets = new Uint32Array(1024)
  const depth = new Uint16Array(count)
  const view = new Vector3()
  const previous = new Vector3()
  geometry.computeBoundingSphere()
  const { center, radius } = geometry.boundingSphere!
  mesh.onBeforeRender = (_, _scene, camera) => {
    // The standing mesh uses unrotated world axes. Ignore the tiny change
    // in height from breathing so a stationary view needs no index uploads.
    view.setFromMatrixColumn(camera.matrixWorld, 2)
    if (view.dot(previous) > .99985) return
    previous.copy(view)
    const scale = (buckets.length - 1) / (2 * radius)
    const offset = radius - view.dot(center)
    buckets.fill(0)
    for (let i = 0; i < count; ++i) {
      const distance = centres[3 * i] * view.x + centres[3 * i + 1] * view.y + centres[3 * i + 2] * view.z
      depth[i] = (distance + offset) * scale
      buckets[depth[i]] += 12
    }
    let start = 0
    for (let i = 0; i < buckets.length; ++i) {
      const length = buckets[i]
      buckets[i] = start
      start += length
    }
    for (let i = 0; i < count; ++i) {
      const cursor = buckets[depth[i]]
      for (let j = 0; j < 12; ++j) index.array[cursor + j] = original[12 * i + j]
      buckets[depth[i]] += 12
    }
    index.needsUpdate = true
  }
}

function addCornealReflection(material: Material, daylight: { value: number }, gaze: { value: Vector2 }, convergence: { value: number }) {
  if (!['Iris from portrait L', 'Iris from portrait R'].includes(material.name)) return
  material.onBeforeCompile = shader => {
    // Keep the historical comparison links on their original lighting.
    if (!legacyModel) shader.defines = { ...shader.defines, CEDAR_EYES: 1 }
    if (!legacyModel && !cedarModel) shader.defines = { ...shader.defines, SILK_EYES: 1 }
    if (fullCoat) shader.defines = { ...shader.defines, CHIN_EYES: 1 }
    if (studyFolder === 'lace32' || glassEyes) shader.defines = { ...shader.defines, LACE_EYES: 1 }
    if (windowEyes) shader.defines = { ...shader.defines, WINDOW_EYES: 1 }
    if (helixEyes) shader.defines = { ...shader.defines, HELIX_EYES: 1 }
    if (glassEyes) shader.defines = { ...shader.defines, GLASS_EYES: 1 }
    shader.uniforms.eyeSign = { value: material.name.endsWith('L') ? 1 : -1 }
    shader.uniforms.daylight = daylight
    shader.uniforms.gaze = gaze
    shader.uniforms.convergence = convergence
    // Same angular pupil radius as the Blender material. Only the pigment
    // moves. The iris rim and the reflected window retain their positions.
    shader.fragmentShader = `
      uniform float eyeSign;
      uniform float daylight;
      uniform vec2 gaze;
      uniform float convergence;
      vec2 irisUv(vec2 uv) {
        // A glTF texture's vertical axis is opposite to Blender's. Highlights stay on the cornea.
        uv -= vec2(.080, -.060) * gaze;
        uv.x += .040 * eyeSign * clamp(convergence, 0.0, 1.0);
        vec2 radial = uv - 0.5;
        float r = length(radial);
        vec2 ray = radial / max(r, 0.00001);
        float contracted = 1.0 / max(1.0, length(ray * vec2(7.69, 5.38)));
        // Negative values enlarge the pupil uniformly. Positive values narrow it into an oval.
        float pupil = mix(0.296, contracted, max(0.0, daylight)) - 0.059 * min(daylight, 0.0);
        float blend = clamp(min(r / pupil, (0.423 - r) / max(0.001, 0.423 - pupil)), 0.0, 1.0);
        return uv + ray * blend * (0.296 - pupil);
      }
    ` + shader.fragmentShader
      .replace('#include <map_fragment>', `
        #ifdef USE_MAP
          diffuseColor *= texture2D(map, irisUv(vMapUv));
        #endif
      `)
      .replace('#include <emissivemap_fragment>', `
        #ifdef USE_EMISSIVEMAP
          totalEmissiveRadiance = texture2D(emissiveMap, irisUv(vEmissiveMapUv)).rgb * (0.151 + 0.44 * max(0.0, daylight) + 0.112 * min(0.0, daylight));
        #endif
      `)
    // Undo the offset of the pigment within each 18.63 × 18.25 mm UV map.
    // The corneal dome still has its origin at the centre of the eyeball.
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `
      #ifdef USE_MAP
        vec2 dome = (vMapUv - 0.5) * vec2(1.863, -1.825)
                  + vec2(-0.069 * eyeSign - 0.014, -0.012 + 0.006 * eyeSign);
        vec3 cornea = normalize(vec3(dome, sqrt(max(0.04, 1.016064 - dot(dome, dome)))));
        // The subtle convex patch in the Blender master is local to each eye.
        // Its analytic slope fades smoothly out before the eyelid contact ring.
        vec2 mm = dome * 10.0;
        vec2 offset = mm - vec2(eyeSign > 0.0 ? .268 : -.55, .12 * eyeSign);
        float radius = length(mm);
        float edge = clamp((radius - 3.2) / 2.35, 0.0, 1.0);
        float width = eyeSign > 0.0 ? 3.54 : 3.93;
        vec2 square = vec2(1., .946 * .946) * (width * width);
        float domeLift = (eyeSign > 0.0 ? .129 : .101) * exp(-dot(offset / square, offset));
        float taper = 1.0 - edge * edge * (3.0 - 2.0 * edge);
        vec2 slope = 2.0 * taper * offset / square
                   + 6.0 * edge * (1.0 - edge) * mm / (2.35 * max(.001, radius));
        vec3 film = normalize(cornea + vec3(cornea.z * domeLift * slope, 0.0));
        vec3 sight = normalize((vec4(vViewPosition, 0.0) * viewMatrix).xyz);
        // Trace the view reflection to the three nearby panels. Blender's
        // (x,y,z) becomes glTF (x,z,-y). Use eye-relative positions to
        // avoid the offset applied when the model is fitted to the canvas.
        vec3 ray = reflect(-sight, film);
        vec3 origin = vec3(.0193 * eyeSign, .2758, .2361) + .01008 * cornea;
        origin.z += .001 * domeLift * taper;
        float visible = smoothstep(.13,.36,ray.z) * smoothstep(.12,.68,dot(sight,film));
        vec3 travel = ray / max(.12,ray.z);
        vec2 key = origin.xy + travel.xy * (.858-origin.z) - vec2(-.173,.511);
        vec2 second = origin.xy + travel.xy * (.867-origin.z) - vec2(-.285,.536);
        vec2 lamp = origin.xy + travel.xy * (.808-origin.z) - vec2(.132,.373);
        vec2 side = origin.xy + travel.xy * (.961-origin.z) - vec2(.501,.397);
        vec2 pane = origin.xy + travel.xy * (.953-origin.z) - vec2(-.126,.602);
        #ifdef WINDOW_EYES
          // The five physical window surfaces move together, independently of the lamp.
          vec2 shift = vec2(.039,-.135);
          key -= shift;
          second -= shift;
          pane -= shift;
        #endif
        // Smooth these tiny reflections at phone resolutions. The falloff
        // models the convex, moist surface outside the flatter central iris.
        vec2 blur = .36 * fwidth(key);
        vec2 bright = key / (vec2(.073,.038) + blur);
        #ifdef WINDOW_EYES
          bright = key / (vec2(.091,.048) + blur);
        #endif
        vec2 reveal = second / (vec2(.014,.022) + blur);
        vec2 warm = lamp / (vec2(.020,.015) + blur);
        vec2 right = side / (vec2(.025,.038) + blur);
        vec2 sky = 1.0 - smoothstep(vec2(.236,.137), vec2(.334,.207), abs(pane));
        float direct = 2.33 / (1.0 + pow(length(bright),6.7));
        direct += .043 / (1.0 + pow(length(reveal),5.0));
        float bounce = .019 / (1.0 + pow(length(warm),5.0));
        float other = .044 * exp(-dot(right,right));
        vec3 room = vec3(.888,.934,1.) * (direct + .0016 * sky.x * sky.y);
        room += vec3(1.,.878,.749) * bounce + vec3(.9,.96,1.) * other;
        #ifdef CEDAR_EYES
          // The window divider lives in reflected light space, not on the iris texture.
          #ifdef HELIX_EYES
            // A sill and a partially drawn curtain cross the window in reflection
            // space. Keep the smaller, warm lamp reflection independent.
            float sill = smoothstep(-.86, -.44, bright.y - .09 * bright.x);
            float drape = smoothstep(-.97, -.61, bright.x + .055 * sin(4. * bright.y));
            #ifdef WINDOW_EYES
              vec2 cut = origin.xy + travel.xy * (.356-origin.z);
              float blind = mix(1.,.151,smoothstep(.035,.053,cut.x+.158*cut.y));
              room -= vec3(.888,.934,1.) * direct * (1.-.91*blind*(.68+.32*sill));
            #else
              room -= vec3(.888,.934,1.) * direct * (.53 * (1. - sill * drape));
            #endif
          #endif
          float frame = smoothstep(.035, .182, abs(bright.x + .14 * bright.y + .48));
          #ifdef GLASS_EYES
            // Reflected panels move with the camera. Keep the broad corner dim.
            float haze = 1. / (1. + dot(bright,bright) * 1.4);
            room = mix(room, vec3(.098,.121,.146) * haze, .16) * mix(.33,1.,frame);
          #else
            room *= mix(.05, 1., frame);
          #endif
          vec2 pigment = irisUv(vMapUv) - vec2(.5);
          float iris = length(pigment);
          float ring = smoothstep(.247,.309,iris) * (1. - smoothstep(.34,.46,iris));
          float glimmer = sin(48. * pigment.x + 3. * sin(26. * pigment.y + eyeSign));
          float cover = 1. - smoothstep(-.04,.34,film.y);
          outgoingLight *= mix(1., .59 + .31 * cover + .074 * glimmer, ring);
          #ifdef SILK_EYES
            // Separate illumination of the pupil from the surrounding blue-grey pigment.
            float value = dot(outgoingLight, vec3(.2126,.7152,.0722));
            outgoingLight = mix(outgoingLight, vec3(value), .16 * ring);
            vec3 stroma = texture2D(map, .5 + 1.108 * pigment).rgb;
            float transition = smoothstep(.15,.279,iris) * (1. - smoothstep(.322,.417,iris));
            outgoingLight = mix(outgoingLight, stroma * vec3(.77,.84,.895), transition * .28);
            outgoingLight *= 1. + .036 * ring;
            #ifdef CHIN_EYES
              // Fade the pupil scatter independently of the reflected window.
              float veil = mix(.0058, .0092, smoothstep(-.21,.16,film.y));
              float sector = sin(12. * pigment.y + eyeSign + sin(19. * pigment.x));
              float shade = mix(1.19, .90, cover) + .075 * sector;
              outgoingLight += vec3(.020,.031,.046) * (1. - cover) * ring;
              outgoingLight *= mix(1., shade, ring);
              #ifdef LACE_EYES
                // Soften the upper lid shadow without lifting the central pupil.
                float upper = (1. - cover) * smoothstep(.25,.32,iris) * (1. - smoothstep(.336,.418,iris));
                float returnLight = (.76 + .24 * glimmer) * (.83 + .17 * daylight);
                outgoingLight += vec3(.022,.034,.049) * upper * returnLight;
                #ifdef GLASS_EYES
                  // Sample the iris in the moving pigment plane. Its fine ridges
                  // lose contrast below pixel scale and cannot move the glint.
                  vec2 radial = pigment / max(.001, iris);
                  float ridges = sin(dot(radial,vec2(23.,11.)) + eyeSign + 2. * sector)
                             + .64 * sin(dot(radial,vec2(-29.,43.)) - 1.6 * eyeSign);
                  ridges *= 1. - smoothstep(.025,.115,length(fwidth(radial)));
                  float socket = smoothstep(-.24,.242,pigment.y - .48 * pigment.x * eyeSign);
                  float scatter = 1. - smoothstep(-.32,.21,pigment.x * eyeSign);
                  float limbus = smoothstep(.183,.307,iris) * smoothstep(.312,.412,iris);
                  float gain = .055 * ridges + .205 * socket * scatter;
                  outgoingLight *= 1. + (.24 * ring + limbus) * (gain - .24);
                  outgoingLight += vec3(.004,.006,.008) * socket * transition;
                  #ifdef HELIX_EYES
                    float lowArc = (1. - smoothstep(-.19, .032, film.y))
                                 * smoothstep(.233,.305,iris) * (1. - smoothstep(.344,.404,iris));
                    outgoingLight += vec3(.018,.025,.034) * lowArc * (.84 + .16 * ridges);
                    #ifdef WINDOW_EYES
                      float ambient = smoothstep(-.66,.33,daylight);
                      outgoingLight += vec3(.014,.020,.028) * lowArc * ambient;
                      veil += .009 * ambient;
                    #endif
                  #endif
                  veil *= .92;
                #endif
              #endif
            #else
              float veil = mix(.022,.032, smoothstep(-.21,.16,film.y));
            #endif
            outgoingLight += veil * vec3(.81,.838,.915) *
              (1. - smoothstep(.20,.372,iris)) * (1. + .40 * daylight);
          #else
          outgoingLight += (.012 + .006 * film.y) * vec3(.87,.92,1.) *
            (1. - smoothstep(.23,.36,iris)) * (1. + .48 * daylight);
          #endif
        #endif
        outgoingLight += visible * room + vec3(.0026,.0031,.0034) * smoothstep(-.16,.51,ray.y);
      #endif
      #include <opaque_fragment>
    `)
  }
}

// Preserve the taper in the asset. At phone resolution a hair becomes
// narrower than one sample and breaks into dots, so widen its projected
// silhouette a little while reducing coverage. Draw only its front faces.
function softenWhiskers(material: Material) {
  if (material.name !== 'vibrissae') return
  material.transparent = true
  material.opacity = .59
  material.side = FrontSide
  material.depthWrite = false
  material.onBeforeCompile = shader => {
    shader.vertexShader = shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      float distanceToHair = -(modelViewMatrix * vec4(position, 1.0)).z;
      float span = distanceToHair / projectionMatrix[1][1];
      transformed += objectNormal * min(0.000135, 0.00106 * span);
    `)
  }
}

function disposeModel(model: Object3D) {
  model.traverse(object => {
    if (!(object instanceof Mesh)) return
    object.geometry.dispose()
    const materials = Array.isArray(object.material) ? object.material : [object.material]
    for (const material of materials) {
      for (const value of Object.values(material)) {
        if (value instanceof Texture) value.dispose()
      }
      material.dispose()
    }
  })
}

export function createCatStage(canvas: HTMLCanvasElement, onReady: () => void, onError: () => void, progress: (fraction: number) => void) {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true })
  renderer.toneMapping = AgXToneMapping
  renderer.toneMappingExposure = 1.0
  const scene = new Scene()
  const camera = new PerspectiveCamera(fieldOfView, 1, .02, 20)
  const controls = new OrbitControls(camera, canvas)
  controls.enablePan = false
  controls.maxPolarAngle = Math.PI * .54
  controls.minPolarAngle = Math.PI * .15
  controls.enabled = false

  scene.add(new HemisphereLight(new Color('#fffaf4'), new Color('#c3c9d0'), 2.35))
  const key = new DirectionalLight('#fff5e9', 1.55)
  key.position.set(-1.5, 1.8, 2)
  const fill = new DirectionalLight('#e8f1ff', .78)
  fill.position.set(1.4, .8, -1)
  const cat = new Group()
  const daylight = { value: 0 }
  const convergence = { value: 0 }
  const manualGaze = new Vector2()
  const leftGaze = { value: new Vector2() }
  const rightGaze = { value: new Vector2() }
  let near = false
  let tracking = false
  const pointer = new Vector2()
  const eyeCentre = new Vector3(0, .2758, .2361)
  const goal = new Vector3()
  const direction = new Vector3()
  const upperLids: { weights: number[], index: number }[] = []
  const shadowMap = new TextureLoader().load(import.meta.env.BASE_URL + 'models/contact.png?v=23', () => {
    if (!disposed) render()
  })
  const shadow = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({
    map: shadowMap, transparent: true, depthWrite: false, toneMapped: false,
  }))
  shadow.rotation.x = -Math.PI / 2
  shadow.position.y = -.0005
  shadow.visible = false
  scene.add(key, fill, shadow, cat)

  const controller = new AbortController()
  let coat: Awaited<ReturnType<typeof loadStrands>> | null = null
  let model: Object3D | undefined
  const faceTarget = new Vector3()
  let portraitDistance = 0
  let motion = false
  let disposed = false
  let animation = 0

  function aimEyes() {
    if (!tracking || !model) return
    camera.updateMatrixWorld()
    // Read the screen offset at the eyes' depth, then place it on a parallel
    // plane in front of the face. Zooming through the focus plane stays safe.
    if (model.worldToLocal(direction.copy(camera.position)).z <= eyeCentre.z) return
    const depth = model.localToWorld(goal.copy(eyeCentre)).project(camera).z
    goal.set(pointer.x, pointer.y, depth).unproject(camera)
    model.worldToLocal(goal).sub(eyeCentre)
    goal.z = near ? .23 : .68
    // The existing shader converts normalized travel to UVs and reverses V.
    direction.copy(goal)
    direction.x -= .0193
    direction.normalize()
    leftGaze.value.set(.48 * direction.x / .08, .48 * direction.y / .06).clampScalar(-1, 1)
    direction.copy(goal)
    direction.x += .0193
    direction.normalize()
    rightGaze.value.set(.48 * direction.x / .08, .48 * direction.y / .06).clampScalar(-1, 1)
  }

  function track(enabled: boolean) {
    tracking = enabled
    pointer.set(0, 0)
    tap = null
    convergence.value = !tracking && near ? 1 : 0
    if (!tracking) {
      leftGaze.value.copy(manualGaze)
      rightGaze.value.copy(manualGaze)
    }
    render()
  }

  // Let OrbitControls own all drags and pinches. Only a single tap or a
  // hovering pointer moves the focus, with no animation loop while idle.
  let tap: PointerEvent | null = null
  function pointAt(event: PointerEvent) {
    const rect = canvas.getBoundingClientRect()
    if (!rect.width || !rect.height) return
    const x = 2 * (event.clientX - rect.left) / rect.width - 1
    const y = 1 - 2 * (event.clientY - rect.top) / rect.height
    if (Math.abs(x) > 1 || Math.abs(y) > 1 || (pointer.x === x && pointer.y === y)) return
    pointer.set(x, y)
    render()
  }
  function moved(event: PointerEvent) {
    return !tap || tap.pointerId !== event.pointerId || Math.hypot(event.clientX - tap.clientX, event.clientY - tap.clientY) > 6
  }
  if (complete) {
    const options = { signal: controller.signal }
    canvas.addEventListener('pointerdown', event => {
      tap = tracking && event.isPrimary && event.button === 0 ? event : null
    }, options)
    canvas.addEventListener('pointermove', event => {
      if (!tracking) return
      if (tap && moved(event)) tap = null
      if (!event.buttons && event.pointerType !== 'touch') pointAt(event)
    }, options)
    canvas.addEventListener('pointerup', event => {
      if (tracking && !moved(event)) pointAt(event)
      tap = null
    }, options)
    canvas.addEventListener('pointercancel', () => { tap = null }, options)
  }

  // Keep the brush inside the frame when rotating to either side on a phone.
  // Merge quick successive control changes into one full-resolution draw.
  let drawFrame = 0
  function render() {
    if (disposed) return
    if (complete) {
      if (!drawFrame) drawFrame = requestAnimationFrame(draw)
    } else draw()
  }
  function draw() {
    drawFrame = 0
    if (disposed) return
    const widthFactor = Math.abs(Math.sin(controls.getAzimuthalAngle()))
    const profile = Math.max(0, (widthFactor - .4) / .6)
    const fit = controls.target.distanceTo(faceTarget) < .001 ? 1 : 1 + .26 * profile
    const tangent = Math.tan(fieldOfView * Math.PI / 360) * fit / Math.min(1, camera.aspect)
    const fov = 2 * Math.atan(tangent) * 180 / Math.PI
    if (Math.abs(camera.fov - fov) > .001) {
      camera.fov = fov
      camera.updateProjectionMatrix()
    }
    aimEyes()
    renderer.render(scene, camera)
  }
  let lastMotion = 0
  const animate = (time: number) => {
    if (complete && time - lastMotion < 80) {
      animation = requestAnimationFrame(animate)
      return
    }
    lastMotion = time
    cat.scale.y = 1 + Math.sin(time * .002) * .006
    render()
    animation = requestAnimationFrame(animate)
  }
  const syncMotion = () => {
    cancelAnimationFrame(animation)
    if (motion && model && !document.hidden) {
      animation = requestAnimationFrame(animate)
    } else {
      cat.scale.y = 1
      render()
    }
  }

  function resize() {
    const { width, height } = canvas.getBoundingClientRect()
    if (!width || !height) return
    camera.aspect = width / height
    camera.updateProjectionMatrix()
    renderer.setPixelRatio(Math.min(Math.max(window.devicePixelRatio, 1.5), 2))
    renderer.setSize(width, height, false)
    render()
  }

  const observer = new ResizeObserver(resize)
  observer.observe(canvas)
  controls.addEventListener('change', render)
  document.addEventListener('visibilitychange', syncMotion)
  let surfacePart = 0, coatPart = 0
  function report() {
    if (!disposed) progress(complete ? .255 * surfacePart + .745 * coatPart : surfacePart)
  }
  const base = new GLTFLoader().loadAsync(modelUrl, e => {
    if (e.total > 0) surfacePart = e.loaded / e.total
    report()
  })
  const fibres = complete ? loadStrands(controller.signal, part => {coatPart = part; report()}, prism) : Promise.resolve(null)
  Promise.all([base, fibres]).then(([gltf, strands]) => {
    coat = strands
    if (coat) {
      gltf.scene.add(coat)
      canvas.dataset.strands = String(strandCount)
      canvas.dataset.points = String(pointCount)
    }
    if (disposed) {
      disposeModel(gltf.scene)
      return
    }
    const bounds = new Box3().setFromObject(gltf.scene)
    if (coat && coat.geometry.boundingBox) bounds.union(coat.geometry.boundingBox)
    if (bounds.isEmpty()) {
      disposeModel(gltf.scene)
      onError()
      return
    }
    gltf.scene.traverse(object => {
      if (!(object instanceof Mesh) || object === coat) return
      const materials = Array.isArray(object.material) ? object.material : [object.material]
      materials.forEach(material => addCornealReflection(material, daylight,
        material.name.endsWith('L') ? leftGaze : rightGaze, convergence))
      const index = object.morphTargetDictionary?.Relax
      if (index !== undefined && object.morphTargetInfluences) {
        upperLids.push({ weights: object.morphTargetInfluences, index })
      }
      materials.forEach(softenWhiskers)
      layerCoat(object)
    })
    const size = bounds.getSize(new Vector3())
    const center = bounds.getCenter(new Vector3())
    model = gltf.scene
    model.position.sub(new Vector3(center.x, bounds.min.y, center.z))
    cat.add(model)
    const extent = Math.max(size.x, size.y, size.z)
    const projectedWidth = size.x * .92 + size.z * .40
    const distance = Math.max(size.y, projectedWidth) * (complete ? .49 : .57) / Math.tan(fieldOfView * Math.PI / 360) + .08
    shadow.visible = true
    // The baked footprint includes a 9 cm border on each side in model space.
    shadow.scale.set(size.x + .18, size.z + .18, 1)
    controls.target.set(-size.x * (complete ? .015 : .07), size.y * .51, size.z * .023)
    camera.position.copy(controls.target).add(new Vector3(distance * .40, distance * .16, distance * .92))
    // The landmark sits on the nose bridge of the standing mesh (glTF metres).
    faceTarget.set(0, .274, .241).add(model.position)
    portraitDistance = size.y * (complete ? 1.23 : 1.12)
    controls.minDistance = size.y * .52
    controls.maxDistance = extent * 4.5
    controls.enabled = true
    controls.update()
    controls.saveState()
    resize()
    syncMotion()
    onReady()
  }).catch(error => {
    controller.abort()
    if (!disposed) {
      console.error('Could not prepare cat', error)
      onError()
    }
  })

  return {
    setMotion(enabled: boolean) {
      motion = enabled
      syncMotion()
    },
    reset: () => controls.reset(),
    track,
    focusNear(enabled: boolean) {
      near = enabled
      convergence.value = !tracking && near ? 1 : 0
      render()
    },
    look(name: 'left' | 'center' | 'right' | 'up') {
      manualGaze.set(name === 'left' ? -1 : name === 'right' ? 1 : 0, name === 'up' ? 1 : 0)
      track(false)
    },
    expression(name: 'level' | 'alert' | 'relax' | 'daylight' | 'dim') {
      daylight.value = name === 'daylight' ? 1 : name === 'relax' ? .12 : name === 'dim' ? -1 : 0
      const fall = name === 'alert' ? -.175 : name === 'relax' ? 1 : name === 'daylight' ? .15 : name === 'dim' ? .11 : 0
      for (const { weights, index } of upperLids) weights[index] = fall
      if (coat) coat.material.uniforms.fall.value = fall
      render()
    },
    portrait() {
      if (!model) return
      controls.target.copy(faceTarget)
      camera.position.copy(faceTarget)
      camera.position.z += portraitDistance
      camera.position.y += portraitDistance * .035
      controls.update()
    },
    zoom(inward: boolean) {
      if (inward) controls.dollyIn(1 / 1.17)
      else controls.dollyOut(1 / 1.17)
    },
    rotate(horizontal: number, vertical: number) {
      if (horizontal) controls.rotateLeft(horizontal * .17)
      if (vertical) controls.rotateUp(vertical * .17)
    },
    dispose() {
      disposed = true
      controller.abort()
      cancelAnimationFrame(drawFrame)
      cancelAnimationFrame(animation)
      document.removeEventListener('visibilitychange', syncMotion)
      observer.disconnect()
      controls.dispose()
      if (model) disposeModel(model)
      disposeModel(shadow)
      renderer.dispose()
    },
  }
}
