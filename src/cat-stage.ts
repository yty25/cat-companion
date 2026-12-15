import {
  AgXToneMapping, Box3, Color, DirectionalLight, Group,
  HemisphereLight, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry,
  Scene, Texture, TextureLoader, Vector3, WebGLRenderer, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const fieldOfView = 24
const modelUrl = import.meta.env.BASE_URL + 'models/cat-companion.glb?v=4'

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
  const shadowMap = new TextureLoader().load(import.meta.env.BASE_URL + 'models/contact.png?v=4', () => {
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
    portraitDistance = size.y * 1.31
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
