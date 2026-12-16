import {
  AgXToneMapping, Box3, Color, DirectionalLight, FrontSide, Group,
  HemisphereLight, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry,
  Scene, Texture, TextureLoader, Vector3, WebGLRenderer, type Material, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const fieldOfView = 24
const modelUrl = import.meta.env.BASE_URL + 'models/cat-companion.glb?v=8'

function addCornealReflection(material: Material) {
  if (!['Iris from portrait L', 'Iris from portrait R'].includes(material.name)) return
  material.onBeforeCompile = shader => {
    // The eye UVs span 17.85 mm. Reconstruct a smooth corneal dome above
    // the recessed iris. The contact line with the skin stays in the mesh.
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `
      #ifdef USE_MAP
        vec2 dome = (vMapUv - 0.5) * vec2(1.785, -1.785);
        vec3 cornea = normalize(vec3(dome, sqrt(max(0.04, 1.016064 - dot(dome, dome)))));
        vec3 sight = normalize((vec4(vViewPosition, 0.0) * viewMatrix).xyz);
        vec3 reflected = reflect(-sight, cornea);
        vec3 pane = normalize(vec3(-0.182, 0.214, 1.0));
        vec3 rightward = normalize(cross(vec3(0.0, 1.0, 0.0), pane));
        vec2 offset = vec2(dot(reflected, rightward), dot(reflected, cross(pane, rightward)));
        float visible = smoothstep(0.60, 0.94, dot(reflected, pane))
                      * smoothstep(0.15, 0.72, dot(sight, cornea));
        vec2 halfSize = vec2(0.111, 0.055);
        vec2 blur = vec2(0.021) + 0.47 * fwidth(offset);
        vec2 edge = 1.0 - smoothstep(halfSize - blur, halfSize + blur, abs(offset));
        vec2 halo = offset / vec2(0.46, 0.22);
        vec2 spark = (offset + vec2(0.206, 0.013)) / (vec2(0.033, 0.037) + 0.28 * fwidth(offset));
        float glint = 2.1 * edge.x * edge.y + 1.05 * exp(-dot(spark, spark));
        float sky = 0.009 * smoothstep(-0.11, 0.66, reflected.y);
        outgoingLight += vec3(0.88, 0.95, 1.0) * (visible * (glint + 0.026 * exp(-dot(halo, halo))) + sky);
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
  const shadowMap = new TextureLoader().load(import.meta.env.BASE_URL + 'models/contact.png?v=8', () => {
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
      materials.forEach(addCornealReflection)
      materials.forEach(softenWhiskers)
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
