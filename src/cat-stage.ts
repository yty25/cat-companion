import {
  ACESFilmicToneMapping, Box3, Color, DirectionalLight, Group,
  HemisphereLight, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry,
  Scene, Texture, TextureLoader, Vector3, WebGLRenderer, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const modelUrl = import.meta.env.BASE_URL + 'models/cat-companion.glb?v=2'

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
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.0
  const scene = new Scene()
  const camera = new PerspectiveCamera(35, 1, .02, 20)
  const controls = new OrbitControls(camera, canvas)
  controls.enablePan = false
  controls.maxPolarAngle = Math.PI * .54
  controls.minPolarAngle = Math.PI * .15
  controls.enabled = false

  scene.add(new HemisphereLight(new Color('#fffaf4'), new Color('#c3c9d0'), 2.1))
  const key = new DirectionalLight('#fff5e9', 1.35)
  key.position.set(-1.5, 1.8, 2)
  const fill = new DirectionalLight('#e8f1ff', .78)
  fill.position.set(1.4, .8, -1)
  const cat = new Group()
  const shadowMap = new TextureLoader().load(import.meta.env.BASE_URL + 'models/contact.png?v=2', () => {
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

  const render = () => renderer.render(scene, camera)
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
    camera.fov = 2 * Math.atan(Math.tan(35 * Math.PI / 360) / Math.min(1, camera.aspect)) * 180 / Math.PI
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
    const distance = extent * 1.98
    shadow.visible = true
    // The baked footprint includes a 9 cm border on each side in model space.
    shadow.scale.set(size.x + .18, size.z + .18, 1)
    controls.target.set(0, size.y * .5, 0)
    camera.position.set(0, size.y * .64, distance)
    // The landmark sits on the nose bridge of the fitted seated mesh (glTF metres).
    faceTarget.set(-.005, .374, .093).add(model.position)
    portraitDistance = size.y * .73
    controls.minDistance = extent * .48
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
