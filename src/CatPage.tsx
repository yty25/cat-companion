import { useEffect, useId, useRef, useState, type KeyboardEvent } from 'react'
import { Cat, ScanFace, RotateCcw, ZoomIn, ZoomOut } from 'lucide-react'
import { complete, createCatStage, gazeStudy, legacyModel, prism, studyFolder } from './cat-stage'
import './cat.css'

const openPortrait = new URLSearchParams(window.location.search).get('view') === 'face'
const posterUrl = import.meta.env.BASE_URL + (prism && complete
  ? `studies/prism42/${openPortrait ? 'front' : 'standing'}.webp`
  : legacyModel
  ? (openPortrait ? 'studies/veil23/after-front.webp?v=23' : 'models/cat-companion.png?v=23')
  : studyFolder === 'window40' || studyFolder === 'silvertip39' || studyFolder === 'helix38'
    ? (openPortrait ? `studies/${studyFolder}/new-front.webp` : `models/companion-${studyFolder}.webp`)
    : `studies/${studyFolder}/${openPortrait ? 'front' : 'standing'}.webp`)
const latest = studyFolder === 'window40'
const comparison = prism ? 'prism42' : gazeStudy ? 'lumen41' : studyFolder
const altQuality = new URL(window.location.href)
if (complete) altQuality.searchParams.set('quality', 'lite')
else altQuality.searchParams.delete('quality')

const looks = [
  { name: 'left', label: '看左' },
  { name: 'center', label: '正前' },
  { name: 'right', label: '看右' },
  { name: 'up', label: '看上' },
] as const
type Look = typeof looks[number]['name']
const expressions = [
  { name: 'level', label: '平视' },
  { name: 'alert', label: '好奇' },
  { name: 'relax', label: '放松' },
  { name: 'daylight', label: '日光' },
  { name: 'dim', label: '暗光' },
] as const
type Expression = typeof expressions[number]['name']
const motionPreference = '(prefers-reduced-motion: reduce)'
const directions: Record<string, [number, number] | undefined> = {
  ArrowLeft: [1, 0], ArrowRight: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1],
}

export default function CatPage() {
  const canvas = useRef<HTMLCanvasElement>(null)
  const stage = useRef<ReturnType<typeof createCatStage> | null>(null)
  const instructions = useId()
  const [attempt, setAttempt] = useState(0)
  const [percent, setPercent] = useState(0)
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading')
  const [near, setNear] = useState(false)
  const [tracking, setTracking] = useState(() => complete && new URLSearchParams(window.location.search).get('track') === '1')
  const [look, setLook] = useState<Look>('center')
  const [expression, setExpression] = useState<Expression>('level')
  const [reducedBySystem, setReducedBySystem] = useState(() => window.matchMedia(motionPreference).matches)
  const [reducedByChoice, setReducedByChoice] = useState<boolean | null>(null)
  const reducedMotion = reducedByChoice ?? (complete || reducedBySystem)
  const ready = status === 'ready'

  useEffect(() => {
    const preference = window.matchMedia(motionPreference)
    const handleChange = (event: MediaQueryListEvent) => setReducedBySystem(event.matches)
    preference.addEventListener('change', handleChange)
    return () => preference.removeEventListener('change', handleChange)
  }, [])

  useEffect(() => {
    const element = canvas.current
    if (!element) return
    let contextLost = false
    const onError = () => setStatus('error')
    const onContextLost = (event: Event) => {
      event.preventDefault()
      contextLost = true
      onError()
    }
    try {
      stage.current = createCatStage(element, () => {
        if (contextLost) return
        if (expression !== 'level') stage.current?.expression(expression)
        if (look !== 'center') stage.current?.look(look)
        if (near) stage.current?.focusNear(true)
        if (tracking) stage.current?.track(true)
        if (openPortrait || tracking || near || look !== 'center' || expression !== 'level') stage.current?.portrait()
        setStatus('ready')
      }, onError, part => setPercent(Math.min(100, Math.floor(part * 100))))
    } catch {
      onError()
    }
    element.addEventListener('webglcontextlost', onContextLost)
    return () => {
      element.removeEventListener('webglcontextlost', onContextLost)
      stage.current?.dispose()
      stage.current = null
    }
  }, [attempt])

  useEffect(() => {
    stage.current?.setMotion(ready && !reducedMotion)
  }, [ready, reducedMotion, attempt])

  function handleKeyboard(event: KeyboardEvent<HTMLCanvasElement>) {
    const view = stage.current
    if (!ready || !view) return
    const direction = directions[event.key]
    if (direction) view.rotate(...direction)
    else if (event.key === '+' || event.key === '=' || event.key === '-') view.zoom(event.key !== '-')
    else return
    event.preventDefault()
  }

  function selectExpression(name: Expression) {
    const view = stage.current
    if (!ready || !view) return
    view.expression(name)
    view.portrait()
    setExpression(name)
  }

  function selectLook(name: Look) {
    const view = stage.current
    if (!ready || !view) return
    view.look(name)
    view.portrait()
    setTracking(false)
    setLook(name)
  }

  function toggleTracking() {
    const view = stage.current
    if (!ready || !view) return
    view.track(!tracking)
    if (!tracking) view.portrait()
    setTracking(!tracking)
  }

  function handleExpressionKeys(event: KeyboardEvent<HTMLDivElement>) {
    if (!ready || !(event.target instanceof HTMLButtonElement)) return
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return
    event.preventDefault()
    const buttons = Array.from(event.currentTarget.querySelectorAll('button'))
    const step = event.key === 'ArrowLeft' ? -1 : 1
    const next = buttons[(buttons.indexOf(event.target) + step + buttons.length) % buttons.length]
    next.focus()
    next.click()
  }

  return <section className="cat-room" aria-labelledby="cat-title" onKeyDown={event => {
    if (event.key === 'Escape' && tracking) toggleTracking()
  }}>
    <header className="cat-room-title">
      <span className="cat-room-icon" aria-hidden="true"><Cat size={25} strokeWidth={1.65} /></span>
      <h1 id="cat-title">数字猫咪</h1>
      <a className="cat-room-study" href={import.meta.env.BASE_URL + `studies/${comparison}/`}>面部对比 ↗</a>
    </header>
    {latest && <div className="quality-line">
      <div><strong>{complete ? '完整模型' : '轻量模型'}</strong>
        <span>{complete ? '546,291 根毛发' : '36,600 张毛片'}</span>
      </div>
      <a href={altQuality.href}>{complete ? '切换轻量版' : '切换完整版'}</a>
    </div>}
    <div className="cat-room-viewer" data-ready={ready} data-tracking={tracking && ready}>
      {!ready && <img className="cat-room-poster" src={posterUrl} alt="数字猫咪的静态预览" />}
      <canvas ref={canvas} key={attempt} className="cat-room-canvas"
        role="img" aria-label="数字猫咪的互动 3D 模型" aria-describedby={instructions}
        aria-hidden={!ready} tabIndex={ready ? 0 : -1} onKeyDown={handleKeyboard} />
      {tracking && ready && <p className="cat-room-track-hint" role="status">移动鼠标或轻点画面，让猫咪看这里</p>}
      {status === 'loading' && <p className="cat-room-status" role="status">{complete ? (percent === 100 ? '正在绘制完整毛发…' : '正在加载完整版 · ' + percent + '%') : '正在加载 3D 模型…'}</p>}
      {status === 'error' && <div className="cat-room-status">
        <p role="status">3D 模型暂时无法显示。当前为静态预览。</p>
        <button type="button" onClick={() => {
          setPercent(0)
          setStatus('loading')
          setAttempt(current => current + 1)
        }}>重新加载 3D</button>
      </div>}
    </div>
    <div className="cat-room-controls">
      <div className="cat-room-actions" role="group" aria-label="视角控制">
        <button type="button" disabled={!ready} onClick={() => stage.current?.zoom(true)} aria-label="放大"><ZoomIn size={18} aria-hidden="true" /></button>
        <button type="button" disabled={!ready} onClick={() => stage.current?.zoom(false)} aria-label="缩小"><ZoomOut size={18} aria-hidden="true" /></button>
        <button type="button" disabled={!ready} onClick={() => stage.current?.portrait()}><ScanFace size={17} aria-hidden="true" />看脸</button>
        <button type="button" disabled={!ready} onClick={() => stage.current?.reset()}><RotateCcw size={17} aria-hidden="true" />重置视角</button>
      </div>
      <div className="cat-room-expressions" role="group" aria-label="选择神态并查看脸部近景" onKeyDown={handleExpressionKeys}>
        <span aria-hidden="true">神态</span>
        {expressions.map(({ name, label }) =>
          <button type="button" key={name} data-expression={name} disabled={!ready}
            aria-pressed={expression === name} onClick={() => selectExpression(name)}>{label}</button>
        )}
      </div>
      <div className="cat-room-expressions cat-room-gaze" role="group" aria-label="选择视线方向并查看脸部近景" onKeyDown={handleExpressionKeys}>
        <span aria-hidden="true">视线</span>
        {looks.map(({ name, label }) =>
          <button type="button" key={name} className="gaze-option" data-look={name} disabled={!ready}
            aria-pressed={!tracking && look === name} onClick={() => selectLook(name)}>{label}</button>
        )}
        {complete && <button type="button" data-look="track" disabled={!ready} aria-pressed={tracking}
          aria-describedby={instructions} onClick={toggleTracking}>追视</button>}
      </div>
      <div className="cat-room-toggles">
        <label className="cat-room-motion">
          <input type="checkbox" name="near" checked={near} disabled={!ready} onChange={event => {
            const enabled = event.target.checked
            stage.current?.focusNear(enabled)
            if (!tracking) stage.current?.portrait()
            setNear(enabled)
          }} />
          看近处
        </label>
        <label className="cat-room-motion">
          <input type="checkbox" checked={reducedMotion} onChange={event => setReducedByChoice(event.target.checked)} />
          减少动态效果
        </label>
      </div>
    </div>
    <p id={instructions} className="cat-room-hint">
      {tracking && '移动鼠标或轻点画面选择注视点。按 Esc 或再点追视退出。'}
      拖动旋转，滚轮或双指缩放。键盘可用方向键和 <span className="cat-shortcuts">+ / −</span>。
    </p>
    {latest && <p className="model-links">
      <a href={prism
        ? 'https://github.com/yty25/cat-companion/releases/download/prism42/companion-prism42.blend'
        : gazeStudy
        ? 'https://github.com/yty25/cat-companion/releases/download/lumen41/companion-lumen41.blend'
        : 'https://github.com/yty25/cat-companion/releases/download/window40/companion-window40.blend'}>下载 Blender 母版</a>
      <span> · </span><a href={import.meta.env.BASE_URL + `studies/${comparison}/#portrait`}>查看实渲</a>
    </p>}
    <p className="cat-room-note">
      <a href={import.meta.env.BASE_URL + 'studies/prism42/'}>第 42 版 · 蓝灰虹膜与鼻梁白斑</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/lumen41/'}>第 41 版 · 双眼追视与仰视灯光</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/window40/'}>第 40 版 · 窗光与虹膜</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/silvertip39/'}>第 39 版 · 脸颊与围脖</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/helix38/'}>第 38 版 · 耳廓与脸纹</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/glint37/'}>第 37 版 · 泪线与虹膜</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/willow36/'}>第 36 版 · 眉弓与脸颊</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/mist35/'}>第 35 版 · 看双眼和额心白纹</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/rose34/'}>第 34 版 · 鼻尖、胡须垫与放松的眼神</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/glass33/?angle=ceiling&version=split&detail=eyes#compare'}>第 33 版 · 放大看仰头时的眼神</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/lace32/?angle=front&version=split&detail=blaze#compare'}>第 32 版 · 放大看眉毛与白纹</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/iris31/'}>第 31 版 Blender 对照 · 虹膜与鬓毛</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/chin30/orbit/'}>第 30 版 · 从 23 个角度看脸</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/dew29/'}>第 29 版 Blender 对照 · 眼神与颊毛</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/silk27/'}>第 27 版预览 · 眼神与眉间白纹</a>
      <br />
      <a href={import.meta.env.BASE_URL + 'studies/veil23/?angle=nook&version=split'}>低头近照</a>
      {' · '}
      <a href={import.meta.env.BASE_URL + 'studies/veil23/#focus-distance'}>远近对照</a>
      {' · '}
      <a href={import.meta.env.BASE_URL + 'studies/veil23/#light'}>换灯看眼神</a>
      {' · '}
      <a href={import.meta.env.BASE_URL + 'studies/veil23/#lift'}>歪头和抬头</a>
      {' · '}
      <a href={import.meta.env.BASE_URL + 'studies/veil23/?angle=upward&version=split'}>仰头对比</a>
      {' · '}
      <a href={import.meta.env.BASE_URL + 'studies/veil23/#gaze'}>视线特写</a>
      {' · '}
      <a href={import.meta.env.BASE_URL + 'studies/veil23/#ceiling'}>室内仰头</a>
      {' · '}
      <a href={import.meta.env.BASE_URL + 'studies/veil23/#window'}>窗光正脸</a>
      <br />{complete ? '体型按照片估算。完整网格与全部发丝在浏览器中实时绘制，光照效果与 Blender 渲染略有不同。' : '体型按照片估算，当前使用轻量毛片。'}
    </p>
  </section>
}
