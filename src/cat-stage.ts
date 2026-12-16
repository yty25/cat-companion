import {
  AgXToneMapping, Box3, Color, DirectionalLight, DynamicDrawUsage, FrontSide, Group,
  HemisphereLight, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry,
  Scene, Texture, TextureLoader, Vector3, WebGLRenderer, type Material, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const fieldOfView = 24
const modelUrl = import.meta.env.BASE_URL + 'models/cat-companion.glb?v=12'

// Each lock consists of two quads, each exported as a pair of triangles.
// Keep the overlapping translucent locks in depth order as the camera moves.
function layerCoat(mesh: Mesh) {
  const { material, geometry } = mesh
  if (Array.isArray(material) || material.name !== 'Web pigment and fibres') return
  const index = geometry.index
  if (!index || index.count % 12 !== 0) return
  material.forceSinglePass = true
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

function addCornealReflection(material: Material, daylight: { value: number }) {
  if (!['Iris from portrait L', 'Iris from portrait R'].includes(material.name)) return
  material.onBeforeCompile = shader => {
    shader.uniforms.eyeSign = { value: material.name.endsWith('L') ? 1 : -1 }
    shader.uniforms.daylight = daylight
    // Same angular pupil radius as the Blender material. Only the pigment
    // moves. The iris rim and the reflected window retain their positions.
    shader.fragmentShader = `
      uniform float eyeSign;
      uniform float daylight;
      vec2 irisUv(vec2 uv) {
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
        vec3 sight = normalize((vec4(vViewPosition, 0.0) * viewMatrix).xyz);
        vec3 reflected = normalize(reflect(-sight, cornea) + vec3(0.03435 * eyeSign, 0.0, 0.0));
        vec3 pane = normalize(vec3(-0.206, 0.241, 1.0));
        vec3 rightward = normalize(cross(vec3(0.0, 1.0, 0.0), pane));
        vec2 offset = vec2(dot(reflected, rightward), dot(reflected, cross(pane, rightward)));
        float visible = smoothstep(0.60, 0.94, dot(reflected, pane))
                      * smoothstep(0.15, 0.72, dot(sight, cornea));
        vec2 halfSize = vec2(0.089, 0.049);
        vec2 blur = vec2(0.021) + 0.47 * fwidth(offset);
        vec2 edge = 1.0 - smoothstep(halfSize - blur, halfSize + blur, abs(offset));
        vec2 halo = offset / vec2(0.46, 0.22);
        vec2 spark = (offset + vec2(0.196, 0.028)) / (vec2(0.033, 0.037) + 0.28 * fwidth(offset));
        float glint = 2.65 * edge.x * edge.y + 1.14 * exp(-dot(spark, spark));
        vec2 bar = (offset - vec2(0.245, 0.073)) / vec2(0.029, 0.158);
        glint += 0.026 * exp(-dot(bar, bar));
        vec2 distant = (offset - vec2(0.739, -0.189)) / (vec2(0.045, 0.042) + 0.26 * fwidth(offset));
        vec2 upright = (offset - vec2(-0.225, 0.174)) / vec2(0.032, 0.185);
        glint += 0.196 * exp(-dot(distant,distant)) + 0.059 * exp(-dot(upright,upright));
        float sky = 0.005 * smoothstep(-0.11, 0.66, reflected.y);
        outgoingLight += vec3(0.88, 0.95, 1.0) * (visible * (glint + 0.008 * exp(-dot(halo, halo))) + sky);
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
  material.opacity = .65
  material.side = FrontSide
  material.depthWrite = false
  material.onBeforeCompile = shader => {
    shader.vertexShader = shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      float distanceToHair = -(modelViewMatrix * vec4(position, 1.0)).z;
      float span = distanceToHair / projectionMatrix[1][1];
      transformed += objectNormal * min(0.00016, 0.00126 * span);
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

export function createCatStage(canvas: HTMLCanvasElement, onReady: () => void, onError: () => void) {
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
  const upperLids: { weights: number[], index: number }[] = []
  const shadowMap = new TextureLoader().load(import.meta.env.BASE_URL + 'models/contact.png?v=12', () => {
    if (!disposed) render()
  })
  const shadow = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({
    map: shadowMap, transparent: true, depthWrite: false, toneMapped: false,
  }))
  shadow.rotation.x = -Math.PI / 2
  shadow.position.y = -.0005
  shadow.visible = false
  scene.add(key, fill, shadow, cat)

  let model: Object3D | undefined
  const faceTarget = new Vector3()
  let portraitDistance = 0
  let motion = false
  let disposed = false
  let animation = 0

  // Keep the brush inside the frame when rotating to either side on a phone.
  function render() {
    const widthFactor = Math.abs(Math.sin(controls.getAzimuthalAngle()))
    const profile = Math.max(0, (widthFactor - .4) / .6)
    const fit = controls.target.distanceTo(faceTarget) < .001 ? 1 : 1 + .26 * profile
    const tangent = Math.tan(fieldOfView * Math.PI / 360) * fit / Math.min(1, camera.aspect)
    const fov = 2 * Math.atan(tangent) * 180 / Math.PI
    if (Math.abs(camera.fov - fov) > .001) {
      camera.fov = fov
      camera.updateProjectionMatrix()
    }
    renderer.render(scene, camera)
  }
  const animate = (time: number) => {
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
  new GLTFLoader().load(modelUrl, gltf => {
    if (disposed) {
      disposeModel(gltf.scene)
      return
    }
    const bounds = new Box3().setFromObject(gltf.scene)
    if (bounds.isEmpty()) {
      disposeModel(gltf.scene)
      onError()
      return
    }
    gltf.scene.traverse(object => {
      if (!(object instanceof Mesh)) return
      const materials = Array.isArray(object.material) ? object.material : [object.material]
      materials.forEach(material => addCornealReflection(material, daylight))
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
    const distance = Math.max(size.y, projectedWidth) * .57 / Math.tan(fieldOfView * Math.PI / 360) + .08
    shadow.visible = true
    // The baked footprint includes a 9 cm border on each side in model space.
    shadow.scale.set(size.x + .18, size.z + .18, 1)
    controls.target.set(-size.x * .07, size.y * .51, size.z * .023)
    camera.position.copy(controls.target).add(new Vector3(distance * .40, distance * .16, distance * .92))
    // The landmark sits on the nose bridge of the standing mesh (glTF metres).
    faceTarget.set(0, .274, .241).add(model.position)
    portraitDistance = size.y * 1.12
    controls.minDistance = size.y * .52
    controls.maxDistance = extent * 4.5
    controls.enabled = true
    controls.update()
    controls.saveState()
    resize()
    syncMotion()
    onReady()
  }, undefined, () => { if (!disposed) onError() })

  return {
    setMotion(enabled: boolean) {
      motion = enabled
      syncMotion()
    },
    reset: () => controls.reset(),
    expression(name: 'level' | 'relax' | 'daylight' | 'dim') {
      daylight.value = name === 'daylight' ? 1 : name === 'relax' ? .12 : name === 'dim' ? -1 : 0
      const fall = name === 'relax' ? 1 : name === 'daylight' ? .15 : name === 'dim' ? .11 : 0
      for (const { weights, index } of upperLids) weights[index] = fall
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
